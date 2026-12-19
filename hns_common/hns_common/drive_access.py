from importlib.resources import path
import re
from urllib.parse import quote, unquote

import frappe
import requests
from frappe.integrations.doctype.google_drive.google_drive import get_google_drive_object
from werkzeug.wrappers import Response
from werkzeug.exceptions import Forbidden, NotFound


ENDPOINT_PATH = "/api/method/hns_common.drive_access.file"


INLINE_PREFIXES = ("image/", "video/", "audio/")
INLINE_EXACT = ("application/pdf", "text/plain")


EXPORT_MAP = {
    "application/vnd.google-apps.document": ("application/pdf", ".pdf"),
    "application/vnd.google-apps.spreadsheet": (
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        ".xlsx",
    ),
    "application/vnd.google-apps.presentation": ("application/pdf", ".pdf"),
}

def drive_url(fid):
    """Save this in file_doc.file_url during upload."""
    return f"{frappe.utils.get_url()}{ENDPOINT_PATH}?fid={fid}"


def extract_drive_id(url):
    """/d/ID, ?id=ID, ?fid=ID teeno se ID nikalta hai."""
    m = re.search(r"/d/([\w-]+)|[?&](?:id|fid)=([\w-]+)", url or "")
    return (m.group(1) or m.group(2)) if m else None


def get_drive_service():
    drive, _account = get_google_drive_object()
    return drive


def _fetch_via_api(fid):
    """Fetches both private and public files using the Google Drive Settings login."""
    drive = get_drive_service()
    meta = drive.files().get(
        fileId=fid, fields="name,mimeType", supportsAllDrives=True
    ).execute()
    name, mime = meta["name"], meta["mimeType"]

    if mime.startswith("application/vnd.google-apps."):
        export_mime, ext = EXPORT_MAP.get(mime, ("application/pdf", ".pdf"))
        content = drive.files().export_media(fileId=fid, mimeType=export_mime).execute()
        return name + ext, export_mime, content

    content = drive.files().get_media(fileId=fid, supportsAllDrives=True).execute()
    return name, mime, content


def _fetch_public(fid):
    """Fallback method: only for public files."""
    url = f"https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t"
    r = requests.get(url, timeout=60)
    r.raise_for_status()

    mime = r.headers.get("Content-Type", "application/octet-stream").split(";")[0].strip()
    if mime == "text/html":
        raise frappe.ValidationError("Drive file public nahi hai")

    name = None
    cd = r.headers.get("Content-Disposition", "")
    m = re.search(r"filename\*=UTF-8''([^;]+)", cd) or re.search(r'filename="([^"]+)"', cd)
    if m:
        name = unquote(m.group(1))
    name = (
        name
        or frappe.db.get_value("File", {"file_url": ["like", f"%fid={fid}%"]}, "file_name")
        or fid
    )
    return name, mime, r.content


def fetch_drive_file(fid):
    """Returns (name, mime, bytes). Can be used anywhere in Python.
    Tries the API first (private files are supported), then falls back to the public link."""
    try:
        return _fetch_via_api(fid)
    except Exception:
        frappe.log_error(frappe.get_traceback(), "Drive API fetch failed, public try")
        try:
            return _fetch_public(fid)
        except Exception:
            frappe.throw("Unable to find the Drive file. Check the Google Drive Settings login.")


def get_file_content(file_path):
    """Pass a Drive link or your endpoint URL to get the file bytes."""
    if "drive.google.com" in file_path or ENDPOINT_PATH in file_path:
        fid = extract_drive_id(file_path)
        drive_id = frappe.db.get_value("File", {"name": fid}, "custom_file_id")
        if fid and drive_id:
            return fetch_drive_file(drive_id)[2]
    return None



def can_read_drive_file(fid, user=None):
    """Checks permissions based on the document attached to the File record."""
    user = user or frappe.session.user

    filters = {"name": str(fid)}    
    rows = frappe.get_all("File", filters=filters, fields="*")    
    for r in rows:
        if r.is_private == 0:
            return r.custom_file_id
        
        if frappe.session.user == "Guest":
            raise Forbidden("You don't have permission to access this file")
        
        # if user == "Administrator" or r.owner == user:
        #     return True
        if (
            r.attached_to_doctype
            and r.attached_to_name
            and frappe.has_permission(r.attached_to_doctype, "read", r.attached_to_name, user=user)
        ):
            return r.custom_file_id
        
        if (
            not r.attached_to_doctype            
            and frappe.has_permission("File", "read", fid, user=user)
        ):
            return r.custom_file_id     
                
    return None


def drive_response(fid, download=False):
    """Returns a Werkzeug Response (works with attachment clicks, <img src>, iframes, print formats, etc.)."""
    name, mime, content = fetch_drive_file(fid)

    inline = (mime.startswith(INLINE_PREFIXES) or mime in INLINE_EXACT) and not download
    if mime == "image/svg+xml":
        inline = False

    resp = Response(content, mimetype=mime)
    resp.headers["Content-Disposition"] = (
        f"{'inline' if inline else 'attachment'}; filename*=UTF-8''{quote(name)}"
    )
    resp.headers["Cache-Control"] = "private, max-age=3600"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    return resp


@frappe.whitelist(allow_guest=True)
def file(fid, download=0):

    drive_file_id = can_read_drive_file(fid)
    if not drive_file_id:
        raise NotFound("File not found or you don't have permission to access it")
    
    return drive_response(drive_file_id, download=str(download) in ("1", "true", "True"))

def patch_old_files():
    for f in frappe.get_all(
        "File", {"file_url": ["like", "%drive.google.com%"]}, ["name", "file_url"]
    ):
        # fid = extract_drive_id(f.file_url)
        if f.name:
            frappe.db.set_value(
                "File",
                f.name,
                {"file_url": drive_url(f.name), "is_private": 1},
                update_modified=False,
            )
    frappe.db.commit()
