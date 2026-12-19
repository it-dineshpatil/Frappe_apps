import frappe
from frappe import get_list
from frappe.model.document import Document

def on_submit(self, method):
    # print("hii")
    filters = {"voucher_no":self.name,"voucher_type":"Journal Entry"}
    fields = ['name']
    doc = get_list("GL Entry", filters=filters, fields=fields)
    if self.custom_hns_cheque_no and self.mode_of_payment == 'Cheque':
        cdoc = frappe.get_doc("Hns Cheque Book Register",{"name":self.custom_hns_cheque_no})
        cdoc.db_set('amount',self.total_debit)
        cdoc.db_set('party',self.pay_to_recd_from)
        # cdoc.db_set('party_name',self.party_name)
        cdoc.db_set('status','Completed')

    # for row in doc:
    #     # print("GL Entry",row.name)
    #     if row.name:
    #         doc1 = frappe.get_doc("GL Entry", {"name": row.name})
    #         doc1.db_set("custom_hns_dim_account", self.custom_hns_dim_account)
    #         doc1.db_set("custom_hns_dim_employee", self.custom_hns_dim_employee)
    #         doc1.db_set("custom_hns_dim_department", self.custom_hns_dim_department)
    #         doc1.db_set("custom_hns_dim_vehicle", self.custom_hns_dim_vehicle)
    #         doc1.db_set("custom_hns_dim_premise", self.custom_hns_dim_premise)

def on_change(self, method):
    pass
    # filters = {"voucher_no":self.name,"voucher_type":"Journal Entry"}
    # fields = ['name']
    # doc = get_list("GL Entry", filters=filters, fields=fields)
    # for row in doc:
    #     if row.name:
    #         doc1 = frappe.get_doc("GL Entry", {"name": row.name})
    #         doc1.db_set("custom_hns_dim_account", self.custom_hns_dim_account)
    #         doc1.db_set("custom_hns_dim_employee", self.custom_hns_dim_employee)
    #         doc1.db_set("custom_hns_dim_department", self.custom_hns_dim_department)
    #         doc1.db_set("custom_hns_dim_vehicle", self.custom_hns_dim_vehicle)
    #         doc1.db_set("custom_hns_dim_premise", self.custom_hns_dim_premise)

def on_cancel(self,method):
    if self.custom_hns_cheque_no and self.mode_of_payment == 'Cheque':
        cdoc = frappe.get_doc("Hns Cheque Book Register",{"name":self.custom_hns_cheque_no})
        cdoc.db_set('amount',0)
        cdoc.db_set('party','')
        cdoc.db_set('party_name','')
        cdoc.db_set('status','Pending')

    #Not Allow to Cancel Journal Entry if TDS Payment Done    
    if self.custom_tds_pay_no:
        tds_payment_no=frappe.db.get_value("Hns TDS Payment",{"document_no":self.custom_tds_pay_no},"name")        
        reference_link = f'<a href="/app/Form/Hns TDS Payment/{tds_payment_no}">{tds_payment_no}</a>'
        frappe.throw(f"Cannot delete or cancel Jornal Entry because it is linked with Hns TDS Payment {reference_link}")