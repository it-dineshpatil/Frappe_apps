import frappe
from frappe.utils import getdate
from erpnext.accounts.utils import get_fiscal_year    
@frappe.whitelist()
def docs_before_naming(self, method):    
    # print("docs_before_naming call")    
    date = self.get("transaction_date") or self.get("posting_date") or self.get("receive_date") or self.get("from_date") or getdate()
    
    fy = get_fiscal_year(date)[0]
    
    fiscal = fy

    if frappe.db.has_column("Fiscal Year", "custom_hns_fiscal"):
        if frappe.db.get_value("Fiscal Year", fy, 'custom_hns_fiscal'):
            fiscal = frappe.db.get_value("Fiscal Year", fy, 'custom_hns_fiscal')

    create_fiscl_field(self)
    self.custom_hns_fiscal = fiscal
    if frappe.db.has_column(self.doctype, "company"):
        # print("Has Company")
        create_company_abbr_field(self)        
        comp_value = frappe.get_cached_value("Company",self.company,['abbr','custom_short_abbr'],as_dict =1)        
        self.custom_hns_company_abbr = comp_value.custom_short_abbr if comp_value.custom_short_abbr else comp_value.abbr 

def create_fiscl_field(self):
    if not frappe.db.has_column(self.doctype, "custom_hns_fiscal"):
        doc = frappe.new_doc("Custom Field")
        doc.dt = self.doctype
        doc.label = "Hns Fiscal"
        doc.fieldtype="Data"
        doc.read_only = 1
        doc.hidden = 1
        doc.length = 5
        doc.insert(ignore_permissions=True)

        return doc.fieldname
    else:
        return ""
    
def create_company_abbr_field(self):
    # print("line 40",self.doctype)
    if not frappe.db.has_column(self.doctype, "custom_hns_company_abbr"):
        doc = frappe.new_doc("Custom Field")
        doc.dt = self.doctype
        doc.label = "Hns Company Abbr"
        doc.fieldtype="Data"
        doc.read_only = 1
        doc.hidden = 1
        doc.length = 10
        doc.insert(ignore_permissions=True)

        return doc.fieldname
    else:
        return ""