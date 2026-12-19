import frappe
from frappe.integrations.utils import make_post_request
from frappe.model.document import Document
from frappe.utils import cint


class HnsAIProvider(Document):
	def validate(self):
		self.validate_defaults()

	def validate_defaults(self):
		if not self.access_list:
			return

		for access in self.access_list:
			if not access.is_default:
				continue

			if access.access_type == "User" and access.user:
				self.clear_other_defaults("User", access.user)
			elif access.access_type == "Role" and access.role:
				self.clear_other_defaults("Role", access.role)

	def clear_other_defaults(self, access_type, entity_name):
		entity_field = "user" if access_type == "User" else "role"
		records = frappe.get_all(
			"Hns AI Provider Access",
			filters={
				"parent": ("!=", self.name),
				"access_type": access_type,
				entity_field: entity_name,
				"is_default": 1,
			},
		)
		for record in records:
			frappe.db.set_value("Hns AI Provider Access", record.name, "is_default", 0)


def _get_user_provider_access(user):
	user_roles = frappe.get_all(
		"Has Role",
		filters={"parent": user, "parenttype": "User"},
		pluck="role",
		ignore_permissions=True,
	)
	user_rows = frappe.get_all(
		"Hns AI Provider Access",
		filters={"parenttype": "Hns AI Provider", "access_type": "User", "user": user},
		fields=["parent", "is_default"],
		ignore_permissions=True,
	)
	role_rows = (
		frappe.get_all(
			"Hns AI Provider Access",
			filters={"parenttype": "Hns AI Provider", "access_type": "Role", "role": ("in", user_roles)},
			fields=["parent", "is_default"],
			ignore_permissions=True,
		)
		if user_roles
		else []
	)
	return user_rows, role_rows


@frappe.whitelist()
def get_default_ai_provider():
	try:
		user = frappe.session.user
		if user == "Guest":
			return {"exists": False, "user": user, "default_provider": None, "providers": []}

		user_rows, role_rows = _get_user_provider_access(user)
		allowed_names = list({row.parent for row in (user_rows + role_rows)})
		providers = (
			frappe.get_all(
				"Hns AI Provider",
				filters={"is_active": 1, "name": ("in", allowed_names)},
				fields=["name", "provider_name", "provider", "model"],
				order_by="creation desc",
				ignore_permissions=True,
			)
			if allowed_names
			else []
		)

		active_names = {provider.name for provider in providers}
		user_defaults = [row.parent for row in user_rows if row.is_default and row.parent in active_names]
		role_defaults = [row.parent for row in role_rows if row.is_default and row.parent in active_names]
		default_provider = (user_defaults or role_defaults or [p.name for p in providers] or [None])[0]

		for provider in providers:
			provider["is_default"] = 1 if provider.name == default_provider else 0

		return {
			"exists": bool(providers),
			"user": user,
			"default_provider": default_provider,
			"providers": providers,
		}
	except Exception as error:
		frappe.log_error(title="Get Default AI Provider Error", message=str(error))
		return {"exists": False, "error": str(error), "default_provider": None, "providers": []}


def get_ai_provider_config(ai_provider=None):
	provider_info = get_default_ai_provider() or {}
	resolved_name = (ai_provider or provider_info.get("default_provider") or "").strip()
	if not resolved_name:
		frappe.throw("AI Provider is required.")

	accessible_names = [p.get("name") for p in (provider_info.get("providers") or []) if p.get("name")]
	if resolved_name not in accessible_names:
		frappe.throw(f"Selected Hns AI Provider is inactive or not accessible for your user: {resolved_name}")

	provider_doc = frappe.get_doc("Hns AI Provider", resolved_name)
	if cint(provider_doc.is_active) != 1:
		frappe.throw(f"Selected Hns AI Provider is inactive: {provider_doc.provider_name or provider_doc.name}")

	service = (provider_doc.provider or "").strip()
	model = (provider_doc.model or "").strip()
	base_url = (provider_doc.base_url or "").strip().rstrip("/")
	api_key = (provider_doc.get_password("api_key") or "").strip()

	for label, value in (("Provider type", service), ("Model", model), ("API Key", api_key), ("Base URL", base_url)):
		if not value:
			frappe.throw(f"{label} is missing in Hns AI Provider: {provider_doc.provider_name or provider_doc.name}")

	return {
		"provider_doc": provider_doc,
		"service": service,
		"model": model,
		"base_url": base_url,
		"api_key": api_key,
	}


def build_ai_response(provider_config, model, result_text, usage_data, raw_response, last_error):
	return {
		"success": bool(result_text),
		"text": result_text,
		"usage": usage_data,
		"model": model,
		"service": provider_config["service"],
		"provider": provider_config["provider_doc"].name,
		"raw_response": raw_response,
		"error": last_error,
	}


def send_ai_post_request(url, headers, payload, extract_response):
	result_text = ""
	usage_data = {}
	last_error = None
	raw_response = None

	try:
		raw_response = make_post_request(url, headers=headers, json=payload)
		extracted = extract_response(raw_response)
		if extracted:
			result_text, usage_data = extracted
		elif isinstance(raw_response, dict) and raw_response.get("error"):
			error_detail = raw_response.get("error")
			last_error = error_detail.get("message") if isinstance(error_detail, dict) else str(error_detail)
	except Exception as error:
		last_error = str(error)
		frappe.log_error(title="AI Provider Request Error", message=frappe.get_traceback())

	return result_text, usage_data, raw_response, last_error


def generate_ai_response(
	prompt,
	ai_provider=None,
	provider_config=None,
	base64_data=None,
	mime_type=None,
	response_mime_type=None,
	temperature=0.1,
):
	if not prompt or not str(prompt).strip():
		frappe.throw("Prompt is required for AI request.")

	resolved_config = provider_config or get_ai_provider_config(ai_provider)
	service_lower = resolved_config["service"].lower()

	if "openrouter" in service_lower:
		from hns_common.hns_ai_provider.openrouter import call_openrouter_api

		return call_openrouter_api(
			resolved_config,
			prompt=prompt,
			base64_data=base64_data,
			mime_type=mime_type,
			temperature=temperature,
		)
	if "gemini" in service_lower:
		from hns_common.hns_ai_provider.gemini import call_gemini_api

		return call_gemini_api(
			resolved_config,
			prompt=prompt,
			base64_data=base64_data,
			mime_type=mime_type,
			response_mime_type=response_mime_type,
			temperature=temperature,
		)

	frappe.throw(f"Unsupported AI Provider type: {resolved_config['service']}")
