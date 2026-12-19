# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

from datetime import date
import json
import frappe
from frappe.model.document import Document
from frappe import _
from frappe.desk.doctype.notification_log.notification_log import (
	enqueue_create_notification,
 	get_title,
)
from frappe.desk.form.assign_to import notify_assignment

class HnsAuditSystem(Document):
	# ----------------------------------------------- Email & Notification Send ------------------------------------------------------- #
	def after_insert(self):
		doc_type = self.reference_doctype
		doc_name = self.reference_voucher
		raise_to = self.raise_to

		allocated_to = [user.strip() for user in raise_to.split(",")]
  
		user_name = frappe.get_cached_value("User", frappe.session.user, "full_name")
		assigned_user = frappe.db.get_value("User", allocated_to, ["language", "enabled"], as_dict=True)

		description_html = f"<div>{self.audit_remark}</div>" if self.audit_remark else None
  
		user_name = frappe.bold(user_name)
		document_type = frappe.bold(_(doc_type, lang=assigned_user.language))
		title =  doc_name
		subject = _("{0} New Raise Query {1} {2} to you", lang=assigned_user.language).format(
			user_name, document_type, title
		)
		notification_doc = {
			"type": "",
			"document_type": doc_type,
			"subject": subject,
			"document_name": doc_name,
			"from_user": frappe.session.user,
			"email_content": description_html,
		}
  
		enqueue_create_notification(allocated_to, notification_doc)
	# ----------------------------------------------- Email & Notification Send END------------------------------------------------------- #

# ----------------------------------------------------------- Raise Query API ---------------------------------------------------- # 
@frappe.whitelist()
def hns_audit_system_update(reference_doctype,audit_type,audit_remark,reference_voucher,category,raise_to_data,details=""):
	reference_doctype = frappe.form_dict.reference_doctype
	reference_voucher = frappe.form_dict.reference_voucher
	audit_type = frappe.form_dict.audit_type
	category = frappe.form_dict.category
	audit_remark = frappe.form_dict.audit_remark
	details = frappe.form_dict.details
	raise_to_data = frappe.form_dict.raise_to_data

	hns_audit_system = frappe.new_doc("Hns Audit System")
	hns_audit_system.reference_doctype = reference_doctype
	hns_audit_system.reference_voucher = reference_voucher
	hns_audit_system.audit_type = audit_type
	hns_audit_system.category = category
	hns_audit_system.audit_remark = audit_remark
	hns_audit_system.details = details
	hns_audit_system.raise_to = raise_to_data

	s_name = frappe.db.get_value("Hns Analytics Master",{"name": category},"short_name")
	hns_audit_system.status = "Close" if s_name == "All Ok" else "Pending"
	hns_audit_system.insert()
# ------------------------------------------ Raise Query API END ------------------------------------------------------- #

# ----------------------------------------------- Show Query API ------------------------------------------------------- #
@frappe.whitelist()
def get_hns_audit_data_and_show(reference_voucher):
    
	current_user = frappe.session.user
	all_audit_record = frappe.get_all(
		"Hns Audit System",
		filters={"reference_voucher": reference_voucher},
		fields=[
			"name", "audit_type", "category", "reference_voucher", "status",
			"action_remark", "audit_remark", "details", "raise_to"
		]
	)

	user_filtered_records = []
	for row in all_audit_record:
		raise_to_users = [u.strip() for u in (row.get("raise_to") or "").split(",") if u.strip()]
		if current_user in raise_to_users:
			user_filtered_records.append(row)
   
	return user_filtered_records
# ----------------------------------------------- Show Query API END------------------------------------------------------- #

# ----------------------------------------------- Action Query API ------------------------------------------------------- #
@frappe.whitelist()
def get_hns_audit_data(reference_voucher):
	audit_records = frappe.get_all(
		"Hns Audit System",
		filters={"reference_voucher": reference_voucher, "status": ["in", ["Pending"]]},
		fields=["name", "audit_type","category", "reference_voucher", "status","audit_remark","details"]
	)
	return audit_records

@frappe.whitelist()
def save_hns_audit_system(child_tb):
	child_tb = json.loads(child_tb)
	for row in child_tb:
		if row.get("action_remark"):
			date = frappe.utils.nowdate()
			formt_date = frappe.utils.formatdate(date,'dd-MMM-yyyy')
			time = str(frappe.utils.nowtime()).split(".")[0]
			
			user = frappe.session.user
			remark = row.get("action_remark")
   
			final_remark = (
				"---------------------------------------\n"
				f"Date   : {formt_date} {time}\n"
				f"User   : {user}\n"
				f"Reason : {remark}"
			)
			
			if row.get("name"):
				existing_remark = frappe.db.get_value("Hns Audit System", row["name"], "action_remark") or ""
				new_remark = f"{existing_remark}\n{final_remark}".strip()
				frappe.db.set_value("Hns Audit System", row["name"], {
					"action_remark": new_remark,
				})
	return True
# ----------------------------------------------- Action Query API END -------------------------------------------------- #

# ----------------------------------------------- Close Query API ------------------------------------------------------- #
@frappe.whitelist()
def action_remrak_history_and_status(reference_voucher):
    
    audit_records = frappe.get_all(
        "Hns Audit System",
        filters={"reference_voucher": reference_voucher, "status": ["in", ["Pending"]]},
        fields=["name", "audit_type","category", "reference_voucher", "status","audit_remark","details","action_remark"]
    )
    
    return audit_records

@frappe.whitelist()
def status_and_action_remark_save(child_tb):
	child_tb = json.loads(child_tb)
	for row in child_tb:
		if row.get("action_remark_s"):
      
			date = frappe.utils.nowdate()
			formt_date = frappe.utils.formatdate(date,'dd-MMM-yyyy')
			time = str(frappe.utils.nowtime()).split(".")[0]
			user = frappe.session.user
			remark = row.get("action_remark_s")
   
			final_remark = (
				"---------------------------------------\n"
				f"Date   : {formt_date} {time}\n"
				f"User   : {user}\n"
				f"Reason : {remark}"
			)
				
			if row.get("name"):
				existing_remark = frappe.db.get_value("Hns Audit System", row["name"], "action_remark") or ""
				new_remark = f"{existing_remark}\n{final_remark}".strip()
				frappe.db.set_value("Hns Audit System", row["name"], {
					"status": row.get("status"),
					"action_remark": new_remark,
				})
	return True
# ----------------------------------------------- Close Query API ------------------------------------------------------- #