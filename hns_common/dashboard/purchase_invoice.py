import frappe
from frappe import _

def get_dashboard_data(data):
    sql = """SELECT a.source_doctype 
            FROM `tabHns Data Transfer Map` AS a
            INNER JOIN `tabHns Data Transfer Setting` AS b on a.export_to = b.name
            WHERE a.transfer_mode='Export' 
            AND a.target_doctype='Purchase Invoice' 
            AND b.is_intercompany_transfer = 1
            """
    res = frappe.db.sql(sql,pluck=True)
    # print("Line No 14 : ", res)
    if res:
        con_list = {}
        for i in res:
            con_list[i] = "custom_export_docname"
        # print("Line No 19 : ", con_list)
        data.setdefault("internal_and_external_links", {}).update(
            con_list
        )
        
        transactions = data.setdefault("transactions", [])
        transactions.insert(2, {"label": _("Hns Transactions"), "items": res})
    return data