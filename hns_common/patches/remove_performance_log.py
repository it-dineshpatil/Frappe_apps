import frappe

def execute():
    frappe.db.sql("""DELETE FROM `tabHns System Performance Log` WHERE CHAR_LENGTH(report_name)>140""")