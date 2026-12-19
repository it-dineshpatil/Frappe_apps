import frappe

def execute():
    jv_doctype = "Journal Entry"
    jv_filter = {"custom_linked_tds_invoice":['is',"set"]}

    if frappe.db.exists(jv_doctype, jv_filter):
        jv_list = frappe.get_all(jv_doctype, jv_filter)
        for doc in jv_list:
            frappe.db.set_value(jv_doctype, doc.name, 'custom_linked_tds_invoice_type', 'Purchase Invoice', update_modified=False)
            frappe.db.commit()