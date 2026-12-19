# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from erpnext.accounts.party import get_party_account


class HnsMultiJVAutomation(Document):
    def before_submit(self):
        # print("line 11",self.crdr_mode)
        for row in self.items:
            doc=frappe.new_doc("Journal Entry")
            doc.voucher_type=self.entry_type
            doc.naming_series=self.jv_series
            doc.company=self.company
            doc.company_gstin=self.company_gstin
            doc.posting_date=self.date 
            doc.apply_tds = self.apply_tax_withholding_amount
            doc.tax_withholding_category = self.tax_withholding_category
            doc.custom_hns_doc_remarks=self.remark
            doc.custom_auto_je_no = self.name
            doc.cheque_no = row.reference_number
            doc.cheque_date = row.reference_date
            doc.is_system_generated=1
            
            if(self.crdr_mode == 'CR'):
                doc.append("accounts",{
                    "account":row.account			
                    ,"party_type":row.party_type
                    ,"party":row.party
                    ,"credit_in_account_currency":row.amount
                })
                doc.append("accounts",{
                    "account":self.account			
                    ,"debit_in_account_currency":row.amount
                })
            else:
                doc.append("accounts",{
                    "account":row.account			
                    ,"party_type":row.party_type
                    ,"party":row.party
                    ,"debit_in_account_currency":row.amount
                })
                doc.append("accounts",{
                    "account":self.account			
                    ,"credit_in_account_currency":row.amount
                })
                
            doc.insert(ignore_permissions=True,ignore_mandatory=True)
            doc.submit()
            
    def on_cancel(self):
        if frappe.db.exists('Journal Entry', {"custom_auto_je_no":self.name,"docstatus":1}):		
            doc_list=frappe.get_list("Journal Entry",{"custom_auto_je_no":self.name,"docstatus":1})
            for i in doc_list:				
                frappe.get_doc("Journal Entry",i.name).cancel()
                
    def on_trash(self):
        if frappe.db.exists('Journal Entry', {"custom_auto_je_no":self.name}):
            journal_entries = frappe.get_list("Journal Entry", {"custom_auto_je_no": self.name})
            for je in journal_entries:
                frappe.delete_doc("Journal Entry", je.name, force=1)
        
@frappe.whitelist()
def get_naming_series_and_type():
    meta = frappe.get_meta("Journal Entry")

    naming_series_field = meta.get_field("naming_series")
    series = naming_series_field.options.split("\n") if naming_series_field else []

    voucher_type_field = meta.get_field("voucher_type")
    entry_type = voucher_type_field.options.split("\n") if voucher_type_field else []

    return {"series": series,"type": entry_type}

@frappe.whitelist()
def fetch_party_account(party_type, party, company):
    if party_type and party and company:
        return get_party_account(party_type, party, company)
    return None
