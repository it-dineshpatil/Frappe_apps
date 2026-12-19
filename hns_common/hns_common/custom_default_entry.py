import frappe
import json

from hns_common.bill_no_set import set_bill_no
from hns_common.bill_no_set import get_document_rule_bill_no
# import re

@frappe.whitelist()
def default_entry(doctype, json_data, filters=None):
    if doctype and json_data:
        if frappe.db.exists("DocType", doctype):
            if isinstance(filters, dict):
                if not frappe.db.exists(doctype, filters):
                    set_default_entry(json_data, doctype)
            else:
                set_default_entry(json_data, doctype)

def set_default_entry(json_data, doctype):
    # print("Line no 18 : ", json_data)
    data = json.loads(json_data)
    if isinstance(data, dict):
        data = [data]
    # print("Line no 35 : ", data)
    for item in data:
        if doctype == item.get("doctype"):            
            json_doctype = item.get("doctype")
            json_docname = item.get("name")
            
            if "company" in item:
                item["company"] = frappe.defaults.get_user_default("company")
            
            if not frappe.db.exists(json_doctype, json_docname):
                new_doc = frappe.new_doc(json_doctype)
                new_doc.update(item)
                if json_docname:
                    new_set_name = json_docname
                else:
                    new_set_name = new_doc.name
                new_doc.insert(set_name = new_set_name, ignore_permissions=True, ignore_links=True, ignore_mandatory=True)
    
@frappe.whitelist()
def generate_default_entry(chk_list):
    array = eval(chk_list)
    try:
        # insert_flag = False
        insert_data = ""
        for i in array:
            doc = frappe.get_doc("Hns Default Data",i)
            if doc.doc_type and doc.json:
                if isinstance(doc.json, str):
                    data = json.loads(doc.json)
                    for item in data:
                        doctype = item["doctype"]
                        docname = item["name"]
                        # print("Line No 22 : ", doctype)
                        # print("Line No 23 : ", docname)
                        if not frappe.db.exists(doctype, docname):
                            # print("Line no 27",item)
                            new_doc = frappe.new_doc(doctype)
                            new_doc.update(item)
                            new_doc.insert(set_name=docname, ignore_permissions=True)
                            # insert_flag = True
                            insert_data += f"{doctype} <b>{new_doc.name}</b> Inserted.<br />"
                        else:
                            insert_data += f"{doctype} <b>{docname}</b> Already Exists!!!<br />"
        return insert_data  
    except Exception as e:
        error_message = str(e)
        return error_message

        
def before_save(self, method):
    bill_no = set_bill_no(self)
    if not bill_no.isdigit():
        bill_no = get_document_rule_bill_no(self)
        
    if bill_no and bill_no.isdigit():
        self.custom_vno = int(bill_no)
 
    