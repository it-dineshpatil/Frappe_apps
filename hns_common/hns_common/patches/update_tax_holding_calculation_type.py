import frappe

def execute():
    if frappe.get_meta("Tax Withholding Category").has_field("custom_calculation_type"):
        frappe.db.sql("UPDATE `tabTax Withholding Category` SET custom_calculation_type='Actual'")