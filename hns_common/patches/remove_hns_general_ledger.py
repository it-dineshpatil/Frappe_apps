import frappe

def execute():
    if frappe.db.exists("Report","Hns General Ledger"):
        frappe.delete_doc("Report","Hns General Ledger")