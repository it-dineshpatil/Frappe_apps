import frappe

def execute():
    exist_item = frappe.db.sql("""
        select name,attachment_header,docname from `tabHns Doc Attachment`
        where parenttype != "Hns Attachment Master Items"
    """,as_dict=1)


    for row in exist_item:
        if row.docname:
            frappe.db.set_value("Hns Doc Attachment",
                row.name,{"attachment_header": row.docname})