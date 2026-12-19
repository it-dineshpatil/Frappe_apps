import frappe

def execute():
    sql = """SELECT b.name FROM `tabBill of Entry` AS a
        JOIN `tabGL Entry` AS b ON a.name = b.voucher_no
        WHERE b.docstatus = 0
        GROUP BY b.name"""
    res = frappe.db.sql(sql, as_dict=True)
    if res:
        for i in res:
            gdoc = frappe.get_doc("GL Entry", i.name)
            gdoc.submit()
            frappe.db.commit()