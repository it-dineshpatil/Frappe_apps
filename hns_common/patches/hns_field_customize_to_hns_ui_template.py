import frappe

def execute():
    source_doctype = "Hns Field Customize"
    target_doctype = "Hns UI Template"

    #  Check source exists
    if not frappe.db.exists("DocType", source_doctype):
        return

    # Fetch source documents
    source_docs = frappe.db.sql(
        f"SELECT name FROM `tabHns Field Customize`",
        as_dict=True
    )

    for row in source_docs:
        source_doc = frappe.get_doc(source_doctype, row.name)
        target_doc = frappe.new_doc(target_doctype)

        #  Copy matching fields
        for field in source_doc.meta.fields:
            fieldname = field.fieldname

            if fieldname in (
                "name",
                "owner",
                "creation",
                "modified",
                "modified_by",
                "docstatus",
            ):
                continue

            if target_doc.meta.has_field(fieldname):
                target_doc.set(fieldname, source_doc.get(fieldname))

        target_doc.insert(ignore_permissions=True)

    frappe.db.commit()

    #  Delete UI Template Rules linked to old DocType
    frappe.db.sql("""
        DELETE FROM `tabUI Template Rule`
        WHERE parenttype = %s
    """, source_doctype)

    #  Delete all source records
    frappe.db.sql(f"DELETE FROM `tab{source_doctype}`")

    frappe.db.commit()

    # Delete old DocType
    frappe.flags.ignore_links = True
    frappe.delete_doc(
        "DocType",
        source_doctype,
        force=1
    )

    frappe.db.commit()
