import frappe
from frappe.email.queue import flush
from frappe.email.doctype.email_account.email_account import pull

@frappe.whitelist()
def cron_custom_scheduler_job():
    flush()


@frappe.whitelist()    
def cron_custom_scheduler_pull_job():
    pull()

@frappe.whitelist()
def cron_hns_custom_hns_clear_log():
    
    # "Activity Log", Discuss with Appex Meeting (Permission:Sk) sir Dt. 01-06-2024
    LOG_DOCTYPES = [
        "Console Log",
        "Data Import Log",
        "Scheduled Job Log",
        "Route History",
        "Error Snapshot",
        "Error Log"
    ]

    for i in LOG_DOCTYPES:
        frappe.db.truncate(i)
        
@frappe.whitelist()
def weekly_backup_scheduler():
    if frappe.db.field_exists("Google Drive", "weekly_backup_folder_name"):
        weekly_backup_folder = frappe.db.get_single_value("Google Drive", "weekly_backup_folder_name")
        if weekly_backup_folder :
            frappe.call(
                "hns_common.backup_utils.trigger_google_drive_backup",
                backup_type="weekly"
            )

@frappe.whitelist()
def monthly_backup_scheduler():
    if frappe.db.field_exists("Google Drive", "monthly_backup_folder_name"):    
        monthly_backup_folder = frappe.db.get_single_value("Google Drive", "monthly_backup_folder_name")
        if monthly_backup_folder :
            frappe.call(
                "hns_common.backup_utils.trigger_google_drive_backup",
                backup_type="monthly"
            )