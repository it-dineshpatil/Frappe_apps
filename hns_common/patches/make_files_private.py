import frappe
import re
from urllib.parse import urlparse, parse_qs

from frappe.integrations.doctype.google_drive.google_drive import (
    get_google_drive_object,
)
from hns_common.drive_access import drive_url

def execute(): 
    try:
        drive = frappe.get_single("Google Drive")
        if not (
                drive.enable
                and drive.refresh_token
            ):
                return
            
        files = frappe.get_all(
            "File",
            filters={
                "file_url": ["like", "%//drive.google.com%"],
                "is_private": 1,
                "custom_file_id": ["is", "not set"]
            },
            fields=["name", "file_name", "file_url"],
            limit_page_length=1000,
            order_by="creation desc"
        )

        if not files:
            return {
                "success": True,
                "message": "No files found in File doctype."
            }

        google_drive, _ = get_google_drive_object()

        success_count = 0
        already_private = 0
        skipped = 0
        failed = []

        for file in files:

            try:
                url = file.get("file_url") or ""
                match = re.search(r'/file/d/([^/?]+)', url)

                if match:
                    file_id = match.group(1)
                else:
                    parsed_url = urlparse(url)
                    file_id = parse_qs(parsed_url.query).get("id", [None])[0]
                    
                if not file_id:
                    skipped += 1
                    continue
                
                permissions = google_drive.permissions().list(
                    fileId=file_id,
                    fields="permissions(id,type,role)",
                    supportsAllDrives=True
                ).execute()
                
                anyone_permissions = [
                    p for p in permissions.get("permissions", [])
                    if p.get("type") == "anyone"
                ]
                
                if not anyone_permissions:
                    already_private += 1
                    
                    frappe.db.set_value(
                        "File",
                        file.name,
                        "custom_file_id",
                        file_id,
                        update_modified=False
                    )
                    continue

                for permission in anyone_permissions:
                    google_drive.permissions().delete(
                        fileId=file_id,
                        permissionId=permission["id"],
                        supportsAllDrives=True
                    ).execute()

                frappe.db.set_value(
                    "File",
                    file.name,{
                        "custom_file_id":file_id,
                        "file_url": drive_url(file.name)
                    },
                    update_modified=False
                )

                success_count += 1

            except Exception as e:
                frappe.db.set_value(
                    "File",
                    file.name,{
                        "custom_file_id":file_id,
                        "file_url": drive_url(file.name)
                    },
                    update_modified=False
                )

                failed.append({
                    "file": file.get("file_name"),
                    "error": str(e)
                })

        frappe.db.commit()

    except Exception:
        frappe.log_error(
            frappe.get_traceback(),
            "Google Drive Make File Private Error"
        )
        frappe.throw(
            "Unable to update Google Drive permissions. Check Error Log."
        )