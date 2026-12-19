import frappe

def execute():
    info_data = frappe.db.get_all("HNS Info Display")
    for i in info_data:
        idoc = frappe.db.get_value("HNS Info Display", i.name, ['mode', 'apply_to', 'insert_after', 'document_type', 'display_field', 'message'], as_dict=1)
        if idoc.message is None:
            frappe.db.set_value("HNS Info Display", i.name, 'mode', 'Information Display', update_modified=False)
        else:
            frappe.db.set_value("HNS Info Display", i.name, 'mode', 'Block/Show with Message', update_modified=False)
        if idoc.apply_to is None:
            frappe.db.set_value("HNS Info Display", i.name, 'apply_to', 'Form', update_modified=False)
        if idoc.insert_after:
            minsert_after = frappe.db.get_value("Custom Field", {"dt":idoc.document_type, "fieldname":idoc.display_field, "fieldtype":"HTML"}, "insert_after")
            frappe.db.set_value("HNS Info Display", i.name, 'insert_after', minsert_after, update_modified=False)
        frappe.db.set_value("HNS Info Display", i.name, 'background_color', "#dcedfc", update_modified=False)
        