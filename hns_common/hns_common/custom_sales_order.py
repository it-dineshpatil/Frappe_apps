import frappe
import requests

def get_login_api(login_manager):
    # user = login_manager.user  
    # print("line 28",user)

    # # Log for debugging
    # frappe.logger().info(f" line 30 {user}")
    frappe.msgprint("Login Successfully..")

def on_update(doc, method):
    if len(doc.packed_items) > 0:
        for i in doc.packed_items:
            i.set("custom_so_item_id", i.parent_detail_docname)
            # i.custom_so_item_id = i.parent_detail_docname

@frappe.whitelist()
def user_string(doctype, txt, searchfield, start, page_len, filters):
    # using this user string in Purchase ORDER, RECEIPT, INVOICE, Sales ORDER, Invoice, Delivery note -> JS File

    sql_query = f""" select name from `tabHns Domain Master` where user_string like '%{frappe.session.user}%' or user_string = ''
    """
    print("Line 9 ",sql_query)
    results = frappe.db.sql(sql_query, as_dict=0)
    if results:
        return results
    else:
        sql_query = """ select name from `tabHns Domain Master` where user_string = '' """
        results = frappe.db.sql(sql_query, as_dict=0)
        return results

