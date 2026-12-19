import frappe

def execute():
    if frappe.get_meta("Hns Add Less Detail").has_field("item_code"):
        frappe.db.sql("UPDATE `tabHns Add Less Detail` SET item_code=item_id WHERE item_id IS NOT NULL")