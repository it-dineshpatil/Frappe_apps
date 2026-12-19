import os

import frappe
from frappe.integrations.doctype.google_drive.google_drive import get_absolute_path, get_google_drive_object, set_progress
from googleapiclient.errors import HttpError
from frappe.integrations.offsite_backup_utils import (
	get_latest_backup_file,
	send_email,
	validate_file_size,
)
from frappe.utils.backups import new_backup
from apiclient.http import MediaFileUpload
from frappe import _

@frappe.whitelist()
def trigger_google_drive_backup(backup_type):

    google_drive, account = get_google_drive_object()

    if backup_type == "monthly":
        backup_folder_name = account.monthly_backup_folder_name

    elif backup_type == "weekly":
        backup_folder_name = account.weekly_backup_folder_name

    else:
        backup_folder_name = account.backup_folder_name

    upload_system_backup_to_google_drive(backup_folder_name)
    

def upload_system_backup_to_google_drive(backup_folder_name):
    # frappe.log_error(f"Upload function start: {backup_folder_name}", "Google Drive Backup DEBUG")
    """
    Upload system backup to Google Drive
    """

    # Get Google Drive Object
    google_drive, account = get_google_drive_object()
    # frappe.log_error("Got Google Drive object", "Google Drive Backup DEBUG")
    # Check if folder exists in Google Drive
    check_for_folder_in_google_drive(backup_folder_name)
    # frappe.log_error("Checked/Created folder", "Google Drive Backup DEBUG")
    account.load_from_db()
    # frappe.log_error(f"Folder ID: {account.backup_folder_id}", "Google Drive Backup DEBUG")
    # if backup_folder_name == account.monthly_backup_folder_name:
    #     daily_folder_id = frappe.db.get_single_value("Google Drive", "backup_folder_id")

    #     if daily_folder_id:
    #         frappe.log_error("Monthly Cleanup", f"Deleting Daily backups from: {daily_folder_id}")
    #         clear_google_drive_folder(google_drive, daily_folder_id)
    validate_file_size()

    if frappe.flags.create_new_backup:
        set_progress(1, _("Backing up Data."))
        backup = new_backup()
        file_urls = []
        file_urls.append(backup.backup_path_db)
        file_urls.append(backup.backup_path_conf)

        if account.file_backup:
            file_urls.append(backup.backup_path_files)
            file_urls.append(backup.backup_path_private_files)
    else:
        file_urls = get_latest_backup_file(with_files=account.file_backup)
    # frappe.log_error("Folder ID Show", f"Folder Id: {file_urls}")
    for fileurl in file_urls:
        if not fileurl:
            continue
        
        if backup_folder_name == account.monthly_backup_folder_name:

            folder_id_field = "monthly_backup_folder_id"

        elif backup_folder_name == account.weekly_backup_folder_name:

            folder_id_field = "weekly_backup_folder_id"

        else:

            folder_id_field = "backup_folder_id"
        folder_id = getattr(account, folder_id_field)
        file_metadata = {"name": os.path.basename(fileurl), "parents": [folder_id]}

        try:
            media = MediaFileUpload(
                get_absolute_path(filename=fileurl), mimetype="application/gzip", resumable=True
            )
        except OSError as e:
            frappe.throw(_("Google Drive - Could not locate - {0}").format(e))

        try:
            set_progress(2, _("Uploading backup to Google Drive."))
            google_drive.files().create(body=file_metadata, media_body=media, fields="id").execute()
        except HttpError as e:
            send_email(False, "Google Drive", "Google Drive", "email", error_status=e)

    set_progress(3, _("Uploading successful."))
    frappe.db.set_single_value("Google Drive", "last_backup_on", frappe.utils.now_datetime())
    send_email(True, "Google Drive", "Google Drive", "email")
    return _("Google Drive Backup Successful.")

def check_for_folder_in_google_drive(backup_folder_name):
    # frappe.log_error(f"Checking folder: {backup_folder_name}", "Google Drive Folder DEBUG")

    """Checks if folder exists in Google Drive else create it."""
    
    def _create_folder_in_google_drive(google_drive, account):
        # frappe.log_error("Creating new folder...", "Google Drive Folder DEBUG")
        file_metadata = {
            "name": backup_folder_name,
            "mimeType": "application/vnd.google-apps.folder",
        }

        try:
            folder = google_drive.files().create(body=file_metadata, fields="id").execute()
            # frappe.log_error(f"Folder Created ID: {folder.get('id')}", "Google Drive Folder DEBUG")
            
            if backup_folder_name == account.monthly_backup_folder_name:
                frappe.db.set_single_value("Google Drive", "monthly_backup_folder_id", folder.get("id"))
            elif backup_folder_name == account.weekly_backup_folder_name:
                frappe.db.set_single_value("Google Drive", "weekly_backup_folder_id", folder.get("id"))
            else:
                frappe.db.set_single_value("Google Drive", "backup_folder_id", folder.get("id"))
                
            # frappe.db.set_single_value("Google Drive", "backup_folder_id", folder.get("id"))
            frappe.db.commit()
        except HttpError as e:
            frappe.log_error(
                title="Google Drive Folder ERROR",
                message=str(e)
            )
            frappe.throw(
                _("Google Drive - Could not create folder in Google Drive - Error Code {0}").format(e)
            )

    google_drive, account = get_google_drive_object()

    # if account.backup_folder_id:
    #     frappe.log_error(f"Folder already set: {account.backup_folder_id}", "Google Drive Folder DEBUG")
    #     return
    if backup_folder_name == account.monthly_backup_folder_name:
        folder_id_field = "monthly_backup_folder_id"
    elif backup_folder_name == account.weekly_backup_folder_name:
        folder_id_field = "weekly_backup_folder_id"
    else:
        folder_id_field = "backup_folder_id"
        
    current_folder_id = getattr(account, folder_id_field, None)
    if current_folder_id:
        try:
            folder = google_drive.files().get(fileId=current_folder_id).execute()

            # frappe.log_error(f"Existing folder name: {folder.get('name')}", "Google Drive Folder DEBUG")

            # If same folder → OK
            if folder.get("name") == backup_folder_name:
                return

            # If different → RESET and create new
            else:
                # frappe.log_error("Different folder detected → resetting", "Google Drive Folder DEBUG")
                frappe.db.set_single_value("Google Drive", folder_id_field, None)
                # frappe.db.set_single_value("Google Drive", "backup_folder_id", None)
                frappe.db.commit()

        except Exception as e:
            frappe.log_error(
                title="Google Drive Folder ERROR",
                message=str(e)
            )
    backup_folder_exists = False

    try:
        google_drive_folders = (
            google_drive.files().list(q="mimeType='application/vnd.google-apps.folder'").execute()
        )
        # frappe.log_error(title="Google Drive Folder DEBUG",message=f"Folders fetched: {google_drive_folders}")
    except HttpError as e:
        frappe.log_error(
                title="Google Drive Folder ERROR",
                message=str(e)
            )
        frappe.throw(_("Google Drive - Could not find folder in Google Drive - Error Code {0}").format(e))

    for f in google_drive_folders.get("files"):
        # frappe.log_error(f"Checking folder: {f.get('name')}", "Google Drive Folder DEBUG")
        if f.get("name") == backup_folder_name:
            # frappe.log_error("Folder FOUND", "Google Drive Folder DEBUG")
            frappe.db.set_single_value("Google Drive", folder_id_field, f.get("id"))
            frappe.db.commit()
            backup_folder_exists = True
            break

    if not backup_folder_exists:
        # frappe.log_error("Folder NOT FOUND → Creating", "Google Drive Folder DEBUG")
        _create_folder_in_google_drive(google_drive, account)
        
def clear_google_drive_folder(google_drive, folder_id):
    """Delete all files inside a Google Drive folder"""

    try:
        results = google_drive.files().list(
            q=f"'{folder_id}' in parents and trashed=false",
            fields="files(id, name)"
        ).execute()
    except HttpError as e:
        frappe.throw(_("Google Drive - Could not list files - {0}").format(e))

    files = results.get("files", [])

    for file in files:
        try:
            google_drive.files().delete(fileId=file.get("id")).execute()
        except HttpError as e:
            frappe.log_error(f"Failed to delete file {file.get('name')}: {e}")
        