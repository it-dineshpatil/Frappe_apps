import frappe
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import add_parameter,read_parameter


@frappe.whitelist()
def add_para():   
    
    add_parameter("General Ledger - HnsReport","for all type of ledgers : Account,Supplier,Customer","ledg_sum","Yes","Yes/No to Show/Suppress Ledger Summary")
    add_parameter("ignore previous year transactions","","ignore previous year transactions","No","")
    add_parameter("Opening Date","Opening Date is used for specially  mid year start ERPNEXT companies","opening_date","2024-04-01","")
    add_parameter("include provisional transactions","include provisional transactions","include_provisional_transactions","no","")
    