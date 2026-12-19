import frappe
from frappe import _

def get_dashboard_data(data):
    master_name = frappe.form_dict.get("name")
    if not master_name:
        return data

    templates = frappe.db.sql(
        """
        SELECT DISTINCT t.name
        FROM `tabHns UI Template` t
        INNER JOIN `tabUI Template Rule` r
            ON r.parent = t.name
        WHERE r.ui_template = %s
        """,
        (master_name,),
        pluck=True
    )
    print("line 20",templates)
    if not templates:
        return data

    # Internal dashboard links
    internal_links = data.setdefault("internal_and_external_links", {})
    for template in templates:
        internal_links[template] = "ui_template"

    # Dashboard transaction section
    transactions = data.setdefault("transactions", [])
    transactions.insert(2,{
        "label": _("Hns Transactions"),
        "items": templates
    })

    return data
