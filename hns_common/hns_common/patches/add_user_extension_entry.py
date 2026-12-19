import frappe

def execute():
    users = frappe.db.sql("""
        SELECT name
        FROM `tabUser`
        WHERE enabled = 1
    """, as_dict=True)

    for row in users:

        if frappe.db.exists(
            "Hns User Extension",
            {"user": row.name}
        ):
            continue
    
        user_ext = frappe.new_doc("Hns User Extension")
        user_ext.user = row.name
        if row.name.lower().startswith(("hns", "hardnsoft")):
            user_ext.is_hns_user = 1
        user_ext.insert(ignore_permissions=True)

    frappe.db.commit() 