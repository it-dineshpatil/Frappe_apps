import io
import os
import zipfile

import frappe
from frappe import _


@frappe.whitelist()
def get_report_prompts(report_name):
    if not report_name:
        return []
    try:
        return frappe.get_all(
            "Hns AI Report Prompt",
            filters={"report": report_name, "is_active": 1},
            fields=["name", "report", "short_name", "prompt"],
            order_by="creation asc",
            ignore_permissions=True,
        )
    except Exception as e:
        frappe.log_error(title="get_report_prompts Error", message=str(e))
        return []


@frappe.whitelist()
def add_report_prompt(report_name, prompt, short_name=None):
    if not report_name or not prompt:
        frappe.throw(_("Report and prompt are required."))
    try:
        short_name_val = (short_name or "").strip()
        if not short_name_val:
            short_name_val = prompt.strip()[:50]

        doc = frappe.get_doc({
            "doctype": "Hns AI Report Prompt",
            "report": report_name,
            "short_name": short_name_val,
            "prompt": prompt.strip(),
            "is_active": 1,
        })
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
        return doc.as_dict()
    except frappe.ValidationError:
        raise
    except Exception as e:
        frappe.log_error(title="add_report_prompt Error", message=str(e))
        frappe.throw(_("Could not save prompt: {0}").format(str(e)))


@frappe.whitelist()
def update_report_prompt(prompt_name, prompt, short_name=None):
    if not prompt_name or not prompt:
        frappe.throw(_("Prompt name and prompt are required."))
    try:
        doc = frappe.get_doc("Hns AI Report Prompt", prompt_name)
        if short_name:
            doc.short_name = short_name.strip()
        doc.prompt = prompt.strip()
        doc.save(ignore_permissions=True)
        frappe.db.commit()
        return doc.as_dict()
    except frappe.ValidationError:
        raise
    except Exception as e:
        frappe.log_error(title="update_report_prompt Error", message=str(e))
        frappe.throw(_("Could not update prompt: {0}").format(str(e)))


@frappe.whitelist()
def delete_report_prompt(prompt_name):
    if not prompt_name:
        frappe.throw(_("Prompt name is required."))
    try:
        frappe.delete_doc("Hns AI Report Prompt", prompt_name, ignore_permissions=True)
        frappe.db.commit()
        return True
    except frappe.ValidationError:
        raise
    except Exception as e:
        frappe.log_error(title="delete_report_prompt Error", message=str(e))
        frappe.throw(_("Could not delete prompt: {0}").format(str(e)))


@frappe.whitelist()
def log_report_query(report_name, prompt, short_name=None, action="Ask Gemini"):
    if not report_name or not prompt:
        return {"status": "skipped", "message": "Report name and prompt are required."}

    try:
        short_val = (short_name or "").strip()
        if not short_val:
            short_val = prompt.strip()[:50]

        doc = frappe.get_doc({
            "doctype": "Hns AI Report Log",
            "user": frappe.session.user,
            "report": report_name,
            "short_name": short_val,
            "prompt": prompt.strip(),
            "action": (action or "Ask Gemini").strip(),
        })
        doc.insert(ignore_permissions=True)
        frappe.db.commit()
        return {"status": "success", "name": doc.name}
    except Exception as e:
        frappe.log_error(title="log_report_query Error", message=frappe.get_traceback())
        return {"status": "error", "message": str(e)}


@frappe.whitelist()
def download_chrome_extension():
    try:
        extension_dir = frappe.get_app_path("hns_common", "hns_ask_gemini_report", "chrome_extension")
        if not os.path.exists(extension_dir):
            frappe.throw(_("Chrome extension folder not found at {0}").format(extension_dir))

        folder_name = "ask_gemini_extension"
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
            for root, dirs, files in os.walk(extension_dir):
                dirs[:] = [d for d in dirs if d not in ("_metadata", ".git", "__pycache__")]
                for file in files:
                    if file.endswith((".pyc", ".DS_Store")) or "Zone.Identifier" in file:
                        continue
                    file_path = os.path.join(root, file)
                    rel_path = os.path.relpath(file_path, extension_dir)
                    arcname = os.path.join(folder_name, rel_path)
                    zip_file.write(file_path, arcname)

        frappe.response["filename"] = "ask_gemini_chrome_extension.zip"
        frappe.response["filecontent"] = zip_buffer.getvalue()
        frappe.response["type"] = "download"
    except frappe.ValidationError:
        raise
    except Exception as e:
        frappe.log_error(title="download_chrome_extension Error", message=str(e))
        frappe.throw(str(e))
