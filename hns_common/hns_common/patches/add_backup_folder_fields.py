import frappe
from hns_common.utils.utils import add_doctype_field

def execute():
    add_doctype_field("Google Drive",{"fieldname": "weekly_backup_folder_id","fieldtype": "Data","label": "Weekly Backup Folder ID","read_only": 1,"insert_after":"backup_folder_id"})
    add_doctype_field("Google Drive",{"fieldname": "monthly_backup_folder_id","fieldtype": "Data","label": "Monthly Backup Folder ID","read_only": 1,"insert_after":"weekly_backup_folder_id"})
    add_doctype_field("Google Drive",{"fieldname": "weekly_backup_folder_name","fieldtype": "Data","label": "Weekly Backup Folder Name","read_only": 0,"insert_after":"backup_folder_name"})
    add_doctype_field("Google Drive",{"fieldname": "monthly_backup_folder_name","fieldtype": "Data","label": "Monthly Backup Folder Name","read_only": 0,"insert_after":"weekly_backup_folder_name"})

    # google_drive = frappe.get_single("Google Drive")
    frappe.db.set_single_value("Google Drive", "weekly_backup_folder_name", "Weekly")
    frappe.db.set_single_value("Google Drive", "monthly_backup_folder_name", "Monthly")