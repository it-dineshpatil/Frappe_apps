import frappe

def execute():
    query = """
        SELECT
            parent,parenttype,parentfield,
            docname,doc_type,document,description,mandatory
        FROM `tabHns Attachment Master Details` 
    """
    master_rows = frappe.db.sql(query, as_dict=True)

    if master_rows:
        for row in master_rows:
            exists = frappe.db.exists(
                "Hns Doc Attachment",
                {
                    "parent": row["parent"],
                    "document": row["document"]
                }
            )

            if exists:
                continue

            child = frappe.get_doc({
                "doctype": "Hns Doc Attachment",
                "parent": row["parent"],
                "parenttype": row["parenttype"],
                "parentfield": row["parentfield"],
                "docname": row.get("docname"),
                "doc_type": row.get("doc_type"),
                "document": row.get("document"),
                "description": row.get("description"),
                "mandatory": row.get("mandatory"),
            })

            child.insert(ignore_permissions=True,ignore_mandatory=True)
            
        frappe.db.commit()
        
        