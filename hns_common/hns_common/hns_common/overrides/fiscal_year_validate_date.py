import frappe
from frappe.utils import getdate
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter
from frappe.utils import cstr
import json
# from frappe.boot import get_bootinfo

def fy_date_validate(self,method):
    # bootinfo = get_bootinfo()
    # return    
    flag = False
    msg = ""
    mfy_check = read_parameter("Fiscal Year","from_to_date_validate_check").lower()
    # mfy_check = bootinfo["Doctype~Fiscal Year~from_to_date_validate_check"]
    if mfy_check == "true":
        # print("Line no 10 : ", self.doctype)
        if self.get("doctype") in ["Sales Invoice","Purchase Invoice","Payment Entry","Journal Entry","Stock Entry"]:
            if self.get("is_opening") == "Yes":
                return
        if not (frappe.defaults.get_user_default("Fiscal Year") == '' or frappe.defaults.get_user_default("Fiscal Year") is None):
            mfy_year = frappe.defaults.get_user_default("Fiscal Year")
            # print("Line no 16 : ", mfy_year)
            mfrom_date,mto_date = frappe.db.get_value("Fiscal Year", mfy_year, ["year_start_date","year_end_date"])
            # print("Line no 18 : ", mfrom_date)
            # print("Line no 19 : ", mto_date)

            date = self.get("transaction_date") or self.get("posting_date") or self.get("receive_date")
            # print("Line no 22 : ", date)              
            if date:
                date = getdate(date)
                # print("Line 12 ",date,'-',getdate(mfrom_date),'-',getdate(mto_date))
                if not (date >= getdate(mfrom_date)  and  date <= getdate(mto_date)):
                    msg = f""" Fiscal Year :{frappe.bold(mfy_year)} <br> Date {frappe.bold(date.strftime("%d-%m-%Y"))} is not between {frappe.bold(mfrom_date.strftime("%d-%m-%Y"))} to {frappe.bold(mto_date.strftime("%d-%m-%Y"))}"""
                    if not method == "js":                    
                        frappe.throw(msg)
                    flag = True
    return flag,msg
                    
@frappe.whitelist()
def fiscal_year_date_validate(doc_data):
    return fy_date_validate(json.loads(doc_data),method="js")
    
def before_insert(self,method):
    start_date = getdate(self.year_start_date)
    end_date = getdate(self.year_end_date)
    self.custom_hns_fiscal =  cstr(start_date.strftime("%Y"))[2:] + cstr(end_date.strftime("%Y"))[2:]
    
    fiscal_label = f"FY {start_date.strftime('%y')}-{end_date.strftime('%y')}"
    if not frappe.db.exists("Hns Period Master", {"period": fiscal_label}):
        doc = frappe.new_doc("Hns Period Master")
        doc.period = fiscal_label
        doc.from_date = start_date
        doc.upto_date = end_date
        doc.insert(ignore_permissions=True)