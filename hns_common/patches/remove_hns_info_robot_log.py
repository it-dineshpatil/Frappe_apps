import frappe

def execute():
	frappe.get_single("Log Settings").register_doctype("Hns Info Robot Log", 30)