import io
import mimetypes
import os
import re
import frappe
from googleapiclient.http import MediaIoBaseUpload
from frappe.integrations.doctype.google_drive.google_drive import (
    get_google_drive_object,
)
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter
from hns_common.drive_access import drive_url as drive_access_url
from urllib.parse import urlparse, parse_qs


def validate(doc,method):
    isDriveUpload = read_parameter("Global", "Upload Local Attachments Through Google Drive")
    drive = frappe.get_single("Google Drive")

    if not (
        isDriveUpload
        and isDriveUpload.lower() == "true"
        and drive.enable
        and drive.refresh_token
        and doc.custom_file_id
    ):
        return False
    
    doc.file_url = drive_access_url(doc.name) or doc.file_url
    
def before_insert(doc, method):
    if getattr(doc, "uploaded_to_drive", 0):
        return

    process_file(doc)


def process_file(doc):
    isDriveUpload = read_parameter("Global", "Upload Local Attachments Through Google Drive")
    drive = frappe.get_single("Google Drive")

    bypass_doctype = read_parameter(
        "Global",
        "By Pass Doctype for File Transfer from Local to Google Drive"
    )
    
    bypass_doctypes = bypass_doctype.split(",") if bypass_doctype else ['Prepared Report', 'Repost Item Valuation', 'Website Settings', 'Data Import', 'Navbar Settings', 'GST Return Log']
    
    if not (
        isDriveUpload
        and isDriveUpload.lower() == "true"
        and drive.enable
        and drive.refresh_token
    ):
        return

    google_drive, _ = get_google_drive_object()
    
    # bypass_doctypes = {
    #     "Prepared Report",
    #     "Repost Item Valuation",
    #     "Website Settings",
    #     "'Data Import',"
    #     "Navbar Settings",
    #     "GST Return Log",
    # }
    
    if (
        not doc.file_url
        or doc.file_url.startswith("http")
        or doc.is_folder
        or doc.attached_to_doctype in bypass_doctypes
    ):
        return

    meta_cache = {}    
    if doc.attached_to_field and not doc.attached_to_name.startswith("new-"):
        try:
            if doc.attached_to_doctype not in meta_cache:
                meta_cache[doc.attached_to_doctype] = frappe.get_meta(doc.attached_to_doctype)
            meta = meta_cache[doc.attached_to_doctype]
            
            # parent_doc = frappe.get_cached_doc(
            #     doc.attached_to_doctype,
            #     doc.attached_to_name
            # )
            # meta = frappe.get_meta(parent_doc.doctype)
            
            if doc.attached_to_field == meta.image_field:
                return
        except Exception:
            pass

    file_path = doc.get_full_path()

    if not os.path.exists(file_path):
        frappe.delete_doc("File", doc.name, ignore_permissions=True)
        return

    naming_master = frappe.db.get_value(
        "Hns Attachment Naming Master",
        {
            "doc_type": doc.attached_to_doctype,
            "is_child": 1 if doc.attached_to_field else 0
        },
        ["folder_path", "file_name"],
        as_dict=True
    )

    folder_path = None
    file_name_pattern = None

    if naming_master:
        folder_path = resolve_dynamic_folder_path(
            naming_master.folder_path,
            doc
        )
        file_name_pattern = naming_master.file_name

    site_folder = get_current_site_subdomain()
    
    site_folder_id = get_or_create_drive_folder(
        google_drive,
        site_folder,
        parent="root"
    )
    
    if folder_path:
        parent_folder_id = get_or_create_nested_drive_folders(
            google_drive,
            folder_path,
            parent=site_folder_id
        )
    else:
        doctype_folder = doc.attached_to_doctype or "Unassigned"
        doctype_folder_id = get_or_create_drive_folder(
            google_drive,
            doctype_folder,
            parent=site_folder_id
        )

        parent_folder_id = get_or_create_drive_folder(
            google_drive,
            doc.attached_to_name or "Unlinked",
            parent=doctype_folder_id
        )

    new_file_name = resolve_dynamic_file_name(
        file_name_pattern,
        doc
    )
    
    drive_url, file_path, drive_file_id = upload_file_to_drive(
        doc,
        google_drive,
        parent_folder_id,
        new_file_name
    )

    if drive_url:
        file_url_lst = frappe.get_all("File",{"file_url":doc.file_url,"name":["!=", doc.name]},pluck="name")
        for i in file_url_lst:
            frappe.db.set_value("File", i, {"file_url": drive_url, "uploaded_to_google_drive": 1})
        doc.db_set({
            "file_url": drive_url,
            "uploaded_to_google_drive": 1,
            "custom_file_id": drive_file_id,
            "custom_google_file_url": drive_url
        })

        if os.path.exists(file_path):
            os.remove(file_path)


def upload_file_to_drive(doc, google_drive, parent_folder_id="root", file_name=None):
    file_path = doc.get_full_path()

    if not os.path.exists(file_path):
        frappe.log_error(f"File not found: {file_path}")
        return None, None

    with open(file_path, "rb") as f:
        mimetype, _ = mimetypes.guess_type(file_path)

        media = MediaIoBaseUpload(
            io.BytesIO(f.read()),
            mimetype=mimetype or "application/octet-stream",
            resumable=True,
        )

    file_metadata = {
        "name": file_name or doc.file_name,
        "parents": [parent_folder_id],
    }

    drive_file = google_drive.files().create(
        body=file_metadata,
        media_body=media,
        fields="id",
    ).execute()

    drive_file_id = drive_file.get("id")
    
    # if not doc.is_private:
    # google_drive.permissions().create(
    #     fileId=drive_file_id,
    #     body={"type": "anyone", "role": "reader"},
    # ).execute()

    drive_url = f"https://drive.google.com/file/d/{drive_file_id}/view"

    return drive_url, file_path, drive_file_id


def get_or_create_drive_folder(google_drive, folder_name, parent="root"):
    query = (
        f"name='{folder_name}' and "
        f"mimeType='application/vnd.google-apps.folder' and "
        f"'{parent}' in parents and trashed=false"
    )

    result = google_drive.files().list(
        q=query,
        fields="files(id, name)",
    ).execute()

    folders = result.get("files", [])

    if folders:
        return folders[0]["id"]

    folder = google_drive.files().create(
        body={
            "name": folder_name,
            "mimeType": "application/vnd.google-apps.folder",
            "parents": [parent],
        },
        fields="id",
    ).execute()

    return folder.get("id")


def get_or_create_nested_drive_folders(google_drive, folder_path, parent="root"):
    current_parent = parent

    folders = [f.strip() for f in folder_path.split("/") if f.strip()]

    for folder in folders:
        current_parent = get_or_create_drive_folder(
            google_drive,
            folder,
            parent=current_parent
        )

    return current_parent


def resolve_dynamic_folder_path(folder_path, file_doc):
    if not folder_path or "{" not in folder_path:
        return folder_path

    if not file_doc.attached_to_doctype or not file_doc.attached_to_name:
        return folder_path

    try:
        parent_doc = frappe.get_cached_doc(
            file_doc.attached_to_doctype,
            file_doc.attached_to_name
        )
    except frappe.DoesNotExistError:
        return folder_path

    def replace_match(match):
        expr = match.group(1)

        if expr.startswith("doc."):
            field = expr.replace("doc.", "")
            return str(getattr(parent_doc, field, "Unknown") or "Unknown")

        return "Unknown"

    return re.sub(r"\{([^}]+)\}", replace_match, folder_path)


def resolve_dynamic_file_name(pattern, file_doc):
    original_name = sanitize_drive_file_name(file_doc.file_name)
    original_base, ext = os.path.splitext(original_name)

    if not pattern or "{" not in pattern:
        return original_name

    try:
        target_doc = frappe.get_cached_doc(
            file_doc.attached_to_doctype,
            file_doc.attached_to_name
        )
    except frappe.DoesNotExistError:
        target_doc = None

    def replace_match(match):
        expr = match.group(1)

        if expr == "file_name":
            return original_base

        if expr.startswith("doc.") and target_doc:
            field = expr.replace("doc.", "")
            return str(getattr(target_doc, field, ""))

        return ""

    prefix = re.sub(r"\{([^}]+)\}", replace_match, pattern)
    prefix = sanitize_drive_file_name(prefix)
    prefix = re.sub(r"[.\s_-]+", "-", prefix).strip("-")

    if "{file_name}" in pattern:
        return f"{prefix}{ext}"

    return f"{prefix}-{original_base}{ext}" if prefix else original_name


def sanitize_drive_file_name(name):
    return re.sub(r'[<>:"/\\|?*]', "_", str(name)).strip()


@frappe.whitelist()
def get_google_drive_storage():
    drive = frappe.get_single("Google Drive")

    if not (
        drive.enable
        and drive.refresh_token
    ):
        return
    
    try:
        google_drive, account = get_google_drive_object()
    except Exception as e:
        frappe.log_error(f"Error getting Google Drive object: {str(e)}")
        return
    

    quota = google_drive.about().get(
        fields="storageQuota"
    ).execute()["storageQuota"]

    used = int(quota.get("usage", 0))
    limit = int(quota.get("limit", 0))
    
    return {
        "used_gb": round(used / (1024**3), 2),
        "remaining_gb": round((limit - used) / (1024**3), 2),
        "total_gb": round(limit / (1024**3), 2),
    }
    
    
    
@frappe.whitelist()
def get_all_drive_items():
    google_drive, account = get_google_drive_object()
    drive = frappe.get_single("Google Drive")
    if not (
        drive.enable
        and drive.refresh_token
    ):
        return
    
    items = []
    page_token = None

    while True:
        response = google_drive.files().list(
            pageSize=1000,
            q="trashed = false",
            fields="nextPageToken, files(id, name, mimeType, parents, size, modifiedTime)",
            orderBy="modifiedTime desc",
            pageToken=page_token
        ).execute()

        items.extend(response.get("files", []))

        page_token = response.get("nextPageToken")
        if not page_token:
            break

    return items


@frappe.whitelist()
def get_drive_file_link(file_id):
    google_drive, account = get_google_drive_object()

    file = google_drive.files().get(
        fileId=file_id,
        fields="webViewLink"
    ).execute()

    return file.get("webViewLink")


@frappe.whitelist()
def delete_drive_file(file_id):
    google_drive, account = get_google_drive_object()

    google_drive.files().delete(
        fileId=file_id
    ).execute()

    return True


def get_current_site_subdomain():
    site_name = frappe.local.site or ""

    return site_name.split(".")[0] if site_name else "default"
    
    
@frappe.whitelist()
def make_google_drive_file_private(file_no=10):
    try:
        drive = frappe.get_single("Google Drive")
        if not (
                drive.enable
                and drive.refresh_token
            ):
                return
        file_no = int(file_no)
        
        files = frappe.get_all(
            "File",
            filters={
                "file_url": ["like", "%//drive.google.com%"]
            },
            fields=["name", "file_name", "file_url"],
            limit_page_length=file_no,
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
                        "file_url": drive_access_url(file.name)
                    },
                    update_modified=False
                )

                success_count += 1

            except Exception as e:
                frappe.db.set_value(
                    "File",
                    file.name,{
                        "custom_file_id":file_id,
                        "file_url": drive_access_url(file.name)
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