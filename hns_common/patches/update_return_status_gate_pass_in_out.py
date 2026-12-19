import frappe

def execute():
    
    rs_sql = """update `tabGate Pass InOut Item` as a
                join `tabGate Pass InOut` as b on a.parent=b.name
                SET a.return_status = b.return_status
                WHERE a.return_status IS NULL"""
    frappe.db.sql(rs_sql)