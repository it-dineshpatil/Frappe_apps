import frappe

def make_pay_entry():
    if frappe.db.exists("Custom Field",{"dt":"Integration Request","fieldname":"custom_generate_payment_entry"}):
        ir_list = frappe.db.sql(""" select name,reference_doctype,reference_docname
            from `tabIntegration Request`				
            where status='Completed' 
            and reference_doctype = 'Payment Request'
            and custom_generate_payment_entry = 0
            """,as_dict=1)
        if ir_list:
            for i in ir_list:
                doc = frappe.get_doc(i.reference_doctype,i.reference_docname)
                if doc.payment_gateway_account:				
                    try:
                        doc.set_as_paid()
                    finally:
                        frappe.db.set_value("Integration Request",i.name,"custom_generate_payment_entry",1)