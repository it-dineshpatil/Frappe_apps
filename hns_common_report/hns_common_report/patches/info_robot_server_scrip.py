from hns_common_report.hns_common_reports.doctype.hns_info_robot.hns_info_robot import setup_scheduler_events
import frappe

def execute():
    info_dt = frappe.get_all("Hns Info Robot",fields=["name"])
    for i in info_dt:
        doc = frappe.get_doc("Hns Info Robot",i.name)
        cron_format = doc.cron_format if doc.frequency == "Cron" else None
        setup_scheduler_events(
            script_name=doc.scrip_name, frequency=doc.frequency, cron_format=cron_format
        )
        doc.sync_scheduled_jobs()