import frappe

def execute():
    rep_doc = frappe.get_all("Biometric Master")
    if rep_doc:
        for j in rep_doc:
            fdoc = frappe.get_doc("Biometric Master",j.name)
            if fdoc.last_sync_of_checkin:
                for i in fdoc.items:
                    frappe.db.set_value("Biometric Master Item",dict(parenttype="Biometric Master",device_id=i.device_id),"last_sync_of_checkin",fdoc.last_sync_of_checkin)

    if "last_sync_of_checkin" in frappe.db.get_table_columns("Biometric Master"):
        frappe.db.sql_ddl("alter table `tab{0}` drop column {1}".format("Biometric Master", "last_sync_of_checkin"))
            
        