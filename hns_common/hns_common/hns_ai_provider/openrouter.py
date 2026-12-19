from frappe.utils import get_url
from hns_common.hns_ai_provider.doctype.hns_ai_provider.hns_ai_provider import (
    build_ai_response,
    send_ai_post_request,
)


def _build_openrouter_headers(api_key):
    return {
        "Authorization": f"Bearer {api_key}",
        "HTTP-Referer": get_url() or "http://localhost:8000",
        "X-Title": "ERPNext AI Document Processor",
        "Content-Type": "application/json",
    }


def _build_openrouter_content(prompt, base64_data=None, mime_type=None):
    content_parts = [{"type": "text", "text": prompt}]
    if not base64_data:
        return content_parts

    resolved_mime = mime_type or "image/png"
    if resolved_mime == "application/pdf":
        content_parts.append({
            "type": "file",
            "file": {"filename": "document.pdf", "file_data": f"data:application/pdf;base64,{base64_data}"},
        })
    else:
        content_parts.append({
            "type": "image_url",
            "image_url": {"url": f"data:{resolved_mime};base64,{base64_data}"},
        })
    return content_parts


def _extract_openrouter_response(raw_response):
    if raw_response and raw_response.get("choices"):
        return raw_response["choices"][0]["message"]["content"].strip(), raw_response.get("usage") or {}
    return None


def call_openrouter_api(provider_config, prompt, base64_data=None, mime_type=None, temperature=0.1):
    headers = _build_openrouter_headers(provider_config["api_key"])
    content_parts = _build_openrouter_content(prompt, base64_data=base64_data, mime_type=mime_type)
    payload = {"model": provider_config["model"], "messages": [{"role": "user", "content": content_parts}]}
    if temperature is not None:
        payload["temperature"] = temperature

    result_text, usage_data, raw_response, last_error = send_ai_post_request(
        provider_config["base_url"], headers, payload, _extract_openrouter_response
    )
    return build_ai_response(provider_config, provider_config["model"], result_text, usage_data, raw_response, last_error)
