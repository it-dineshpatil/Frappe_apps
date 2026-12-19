import frappe
from frappe import get_list
# from frappe.boot import get_bootinfo
# from frappe.model.document import Document
import math
# from frappe.utils import cint
from frappe.model.workflow import defaultdict
import frappe.utils
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter
from erpnext.accounts.doctype.tax_withholding_category.tax_withholding_category import (
    get_tax_withholding_details,
    normal_round
) 

def on_change(self, method):
    filters = {"voucher_no":self.name,"voucher_type":"Purchase Invoice"}
    fields = ['name','account']
    doc = get_list("GL Entry", filters=filters, fields=fields)
    for row in doc:
        for i in self.items:
            if row.account == i.expense_account:
                doc1 = frappe.get_doc("GL Entry", {"name": row.name,"account":i.expense_account})
                # doc1.db_set("custom_hns_dim_account", i.custom_hns_dim_account)
                # doc1.db_set("custom_hns_dim_employee", i.custom_hns_dim_employee)
                # doc1.db_set("custom_hns_dim_department", i.custom_hns_dim_department)
                # doc1.db_set("custom_hns_dim_vehicle", i.custom_hns_dim_vehicle)
                # doc1.db_set("custom_hns_dim_premise", i.custom_hns_dim_premise)
                doc1.db_set("custom_hns_qty",self.total_qty)

def before_save(self, method):
    if read_parameter("Global","hns_tds_system"):
        tds_system = read_parameter("Global","hns_tds_system")
        withholding_para = read_parameter("Global","upper_roundoff_for_taxwithholding")
        if tds_system.lower() == 'true' and self.tax_withholding_category and not self.is_return:
            tax_withholding_net_total = 0
            rounded_tax_amount = 0
            add_or_deduct = frappe.db.get_value("Tax Withholding Category",self.tax_withholding_category,"custom_add_deduct_tax")
            
            if add_or_deduct == "Deduct":
                tax_details = get_tax_withholding_details(self.tax_withholding_category, self.posting_date, self.company)
                cumulative_threshold = tax_details.get("cumulative_threshold", 0)
                tds_rate = tax_details.get("rate", 0)
                tds_account = tax_details.get("account_head", 0)
                tds_section = frappe.db.get_value("Tax Withholding Category",self.tax_withholding_category,"tds_section")
                tds_base = frappe.db.get_value("Tax Withholding Category",self.tax_withholding_category,"custom_base")

                invoice_filters = {
                    "supplier": ("in", self.supplier),
                    "docstatus": 1,
                    "is_return":0,
                    "posting_date": ["between", (tax_details.from_date, tax_details.to_date)],
                    "company":self.company,
                    "tax_withholding_category":self.tax_withholding_category
                }
                
                tds_calculate_on = read_parameter("Global","TDS Apply On Gross Amount")
                if tds_calculate_on and tds_calculate_on.lower() == 'true':
                    field = "sum(total)"
                else:
                    field = "sum(net_total)"

                if self.taxes:
                    to_remove = [
                        d
                        for d in self.taxes
                        if d.account_head == tax_details.get("account_head")
                    ]

                    for d in to_remove:
                        self.remove(d)
                    
                    self.calculate_taxes_and_totals()

                if self.custom_tds_calculation_mode=="Auto":
                    non_tds_items = 0
                    if self.custom_tds_base != tds_base:
                        self.custom_tds_base = tds_base
                    
                    supp_credit_amt = frappe.db.get_value("Purchase Invoice", invoice_filters, field) or 0.0
                    pre_withholding_entry = frappe.db.get_value("Purchase Invoice", invoice_filters, "sum(custom_tds_amount)") or 0.0
                    
                    # print("Line no 77 : ", supp_credit_amt)
                    # print("Line no 78 : ", pre_withholding_entry)
                    if self.custom_tds_base == "Taxable(Total)":
                        base_amount = self.total
                    elif self.custom_tds_base == "Gross(Total + Tax Total)":
                        if self.total == self.net_total:
                            base_amount = self.total + self.taxes_and_charges_added
                        else:
                            base_amount = self.net_total + self.taxes_and_charges_added
                    else:
                        base_amount = self.net_total
                    
                    for item in self.items:
                        if not item.apply_tds:
                            if self.custom_tds_base == "Taxable(Total)":
                                non_tds_items += item.base_amount
                            elif self.custom_tds_base == "Gross(Total + Tax Total)":
                                non_tds_items += item.cgst_amount
                                non_tds_items += item.sgst_amount
                                non_tds_items += item.igst_amount
                            else:
                                non_tds_items += item.taxable_value

                    if non_tds_items != 0 and base_amount >= non_tds_items:
                        base_amount = base_amount - non_tds_items
                    
                    if pre_withholding_entry > 0:
                        tax_withholding_net_total = base_amount
                    elif tax_details.get("threshold", 0) != 0 and base_amount >= tax_details.get("threshold", 0):
                        tax_withholding_net_total = base_amount
                    elif cumulative_threshold and supp_credit_amt > cumulative_threshold:
                        # print("Line no 108 : ", base_amount)
                        tax_withholding_net_total = base_amount
                    elif cumulative_threshold and (supp_credit_amt + base_amount) > cumulative_threshold:               
                        if tax_details.get("tax_on_excess_amount", 0):
                            tax_withholding_net_total = (supp_credit_amt + base_amount) - cumulative_threshold
                        else:
                            tax_withholding_net_total = supp_credit_amt + base_amount                    
                        # print("Line no 115 : ", tax_withholding_net_total)
                    rounded_tax_amount = (tax_withholding_net_total*tds_rate)/100
                    # print("Line no 118 : ", rounded_tax_amount)
                else:
                    tax_withholding_net_total = self.custom_tds_base_amount
                    rounded_tax_amount = (self.custom_tds_base_amount*tds_rate)/100 if self.custom_tds_base_amount else 0

                if withholding_para.lower() == 'true':
                    rounded_tax_amount = math.ceil(rounded_tax_amount)
                elif tax_details.get("round_off_tax_amount", 0):
                    rounded_tax_amount = normal_round(rounded_tax_amount)
            else:
                tds_account = ""
                tds_section = ""
                tax_withholding_net_total = 0
                tds_rate = 0
                rounded_tax_amount = 0

            self.custom_tds_account = tds_account
            self.custom_tds_section = tds_section
            self.custom_tds_base_amount = tax_withholding_net_total
            self.custom_tds_rate = tds_rate
            self.custom_tds_amount = rounded_tax_amount

        else:
            self.custom_tds_account = ""
            self.custom_tds_section = ""
            self.custom_tds_base_amount = 0
            self.custom_tds_rate = 0
            self.custom_tds_amount = 0

def on_submit(self, method):
    #### 26-05-2025 Hns Field Extension #####
    set_field_extention(self)
    #### 26-05-2025 Hns Field Extension #####
    
    for i in self.items:
        if i.purchase_order:
            # print("Line no 141 : ", i.purchase_order)
            pidoc = frappe.db.get_value("Purchase Order Item",{"item_code":i.item_code,"parent":i.purchase_order,"name":i.po_detail},["qty","received_qty","name"], as_dict=1)
            # print("Line no 143 : ", nitem_qty)
            # print("Line no 144 : ", ndeliver_qty)
            # print("Line no 145 : ", nsi_name)
            if pidoc and pidoc.qty and i.qty == pidoc.qty:
                frappe.db.set_value("Purchase Order Item", pidoc.name, "custom_item_status", "Received", update_modified=False)

    # print("hii")
    filters = {"voucher_no":self.name,"voucher_type":"Purchase Invoice"}
    fields = ['name','account']
    doc = get_list("GL Entry", filters=filters, fields=fields)
    for row in doc:
        for i in self.items:
            if row.account == i.expense_account:
                doc1 = frappe.get_doc("GL Entry", {"name": row.name,"account":i.expense_account})
                # print("GL Entry",doc1)
                # doc1.db_set("custom_hns_dim_account", i.custom_hns_dim_account)
                # doc1.db_set("custom_hns_dim_employee", i.custom_hns_dim_employee)
                # doc1.db_set("custom_hns_dim_department", i.custom_hns_dim_department)
                # doc1.db_set("custom_hns_dim_vehicle", i.custom_hns_dim_vehicle)
                # doc1.db_set("custom_hns_dim_premise", i.custom_hns_dim_premise)
                doc1.db_set("custom_hns_qty",self.total_qty)
                doc1.db_set("custom_hns_sub_transaction_mode",self.custom_hns_sub_transaction_mode)
                doc1.db_set("custom_hns_domain",self.custom_hns_domain)

    if self.custom_tds_amount:        
        jv = frappe.new_doc("Journal Entry")
        jv.is_system_generated = 1
        jv.company = self.company
        jv.pay_to_recd_from = self.supplier
        jv.posting_date=self.posting_date
        jv.voucher_type = 'Journal Entry'
        jv.multi_currency = 1
        jv.custom_linked_tds_invoice_type = self.doctype
        jv.custom_linked_tds_invoice = self.name
        # print("Line 176:", (abs(self.custom_tds_amount)))

        jv.append("accounts",{
            "party_type": "Supplier",
            "party":self.supplier,
            "account": self.credit_to,
            "credit": 0,
            "credit_in_account_currency": 0,
            "debit": (abs(self.custom_tds_amount)),
            "debit_in_account_currency": (abs(self.custom_tds_amount)),
            "exchange_rate":1,
            "is_advance":'No',
            "reference_type":self.doctype,
            "reference_name":self.name
        })
        jv.append("accounts",{
            "party_type": "",
            "party":"",
            "account": self.custom_tds_account,
            "credit": (abs(self.custom_tds_amount)),
            "credit_in_account_currency": (abs(self.custom_tds_amount)),
            "debit": 0,
            "debit_in_account_currency": 0,
            "exchange_rate":1,
            "is_advance":'No'
        })
        jv.naming_series = "TDS-.{custom_hns_fiscal}.-"
        if len(jv.accounts) > 1:
            jv_id = f"TDS-{self.custom_hns_fiscal}-"
            jv_digit = 5
            if frappe.db.exists('Journal Entry', {"name":["Like",f"{jv_id}%"], "amended_from":["is",'not set']}):
                jv_lst = frappe.get_last_doc('Journal Entry', filters={"name":["Like",f"{jv_id}%"], "amended_from":["is",'not set']},order_by="creation desc")
                last_js = jv_lst.name
                last_element = last_js[9:]
                last_element_plus_one = (int(last_element) + 1)
                jv_num = str(last_element_plus_one).zfill(jv_digit)
                jv_id = str(jv_id) + str(jv_num)
            else:
                jv_id = str(jv_id) + "00001"
            jv.insert(set_name=jv_id)
            jv.submit()
            # frappe.db.commit()
            self.db_set("custom_tds_jv_name",jv.name)

def set_field_extention(doc):
    if doc.supplier:
        hns_doc = frappe.new_doc("HNS Field Extension")
        hns_doc.supplier = doc.supplier
        sup = frappe.db.get_value('Supplier',doc.supplier,['custom_associate_supplier_1','custom_associate_supplier_2'], as_dict=1)
        if sup.custom_associate_supplier_1:
            hns_doc.associate_supplier_1 = sup.custom_associate_supplier_1
        if sup.custom_associate_supplier_2:
            hns_doc.associate_supplier_2 = sup.custom_associate_supplier_2
        hns_doc.voucher_no = doc.name
        hns_doc.hns_doctype = doc.doctype
        hns_doc.insert(ignore_permissions=True)
        hns_doc.submit()    
    
def validate(self,method):
    ##### 05-07-2025 Isha :  Purchase Invoice Amount Check
    # print("Line No : 244 : ", self.rounded_total)
    # print("Line No : 245 : ", self.custom_invoice_amount)
    mAmountCheck = read_parameter("Purchase Invoice","Purchase Invoice Amount Check")
    if mAmountCheck.lower() == "true":
        if frappe.utils.flt(self.rounded_total) != frappe.utils.flt(self.custom_invoice_amount):
            frappe.throw("Rounded Total and Invoice Amount must be equal.")
    ##### 05-07-2025 Isha :  Purchase Invoice Amount Check
    
    for i in self.items:
        if i.purchase_order and not i.purchase_receipt:
            pdoc = frappe.db.get_value("Purchase Order Item",{"item_code":i.item_code,"parent":i.purchase_order,"name":i.po_detail},["custom_item_status","custom_item_status_remark","custom_reason_for_closing"], as_dict=1)
            if pdoc and pdoc.custom_item_status and (pdoc.custom_item_status == "Close" or pdoc.custom_item_status == "Hold"):
                frappe.throw("""Row : {0} This Item {1} Not Allow For Receive. <br>
                    Item Status : {2} <br>
                    Item Status Remark : {3} <br>
                    Item Closing Reason : {4} """.format(i.idx,i.item_code,pdoc.custom_item_status,pdoc.custom_item_status_remark,pdoc.custom_reason_for_closing))
                break

    if self.is_return and self.custom_hns_sub_transaction_mode not in ("Debit Note","Return"):        
        frappe.throw(f"Sub Transaction Mode {frappe.bold(self.custom_hns_sub_transaction_mode)} is not allow if <b>Is Return (Debit Note)</b> is Active<br> Please Select <b>Debit Note or Return</b>")

    
    
def before_submit(self, method):
# Rinkita - 26-07-25 ---------  For Create Jv Entry Parameter Based Start--------------- Vikram Sir
    if read_parameter("Purchase Invoice","Auto GST Expense Entry"):
        jv_entry = read_parameter("Purchase Invoice","Auto GST Expense Entry")
        if jv_entry.lower() == 'true' :
            grouped_expenses = defaultdict(float)

            if self.items:
                for i in self.items:
                    if i.is_ineligible_for_itc == 1:
                        is_fixed_asset = frappe.db.get_value("Item", i.item_code, "is_fixed_asset")
                        if is_fixed_asset == 1:
                            total_tax = (i.igst_amount or 0) + (i.cgst_amount or 0) + (i.sgst_amount or 0)
                            grouped_expenses[i.expense_account] += total_tax

                if grouped_expenses:
                    # print("line 285",grouped_expenses)
                    doc = frappe.new_doc("Journal Entry")
                    doc.voucher_type = "Journal Entry"
                    doc.posting_date = self.posting_date
                    doc.company = self.company
                    doc.custom_auto_je_no = self.name
                    doc.is_system_generated = 1

                    total_debit = 0
                    for account, amount in grouped_expenses.items():
                        doc.append("accounts", {
                            "account": account,
                            "debit_in_account_currency": amount,
                            "credit_in_account_currency": 0,
                            "cost_center":self.cost_center
                        })
                        total_debit += amount

        
                    credit_account = frappe.db.get_value("Company", self.company, "default_gst_expense_account")
                    doc.append("accounts", {
                        "account": credit_account,
                        "debit_in_account_currency": 0,
                        "credit_in_account_currency": total_debit,
                        "cost_center":self.cost_center
                    })
                    
                    if total_debit > 0:
                        doc.insert()
                        doc.submit()
# Rinkita - 26-07-25 ---------  For Create Jv Entry Parameter Based End--------------- Vikram Sir
    update_drcr_qty_amt(self)
    
def before_cancel(self, method):
    #### 26-05-2025 cancel field extesion entry #####
    if frappe.db.exists("HNS Field Extension", {"voucher_no": self.name, "hns_doctype": self.doctype, "docstatus":1}):
        hns_doc = frappe.get_doc("HNS Field Extension", {"voucher_no": self.name, "hns_doctype": self.doctype, "docstatus":1})
        hns_doc.cancel()
     #### 26-05-2025 cancel field extesion entry #####
     
    # Rinkita - 28-07-25 ---------  For Cancel Jv Entry Parameter Based End--------------- Vikram Sir
    if read_parameter("Purchase Invoice","Auto GST Expense Entry"):
        jv_entry = read_parameter("Purchase Invoice","Auto GST Expense Entry")
        if jv_entry.lower() == 'true' :
            if frappe.db.exists('Journal Entry', {"custom_auto_je_no":self.name,"docstatus":1}):		
                doc_list=frappe.get_doc("Journal Entry",{"custom_auto_je_no":self.name,"docstatus":1})
                doc_list.cancel()
    # Rinkita - 28-07-25 ---------  For Cancel Jv Entry Parameter Based End--------------- Vikram Sir
    
    update_drcr_qty_amt(self,True)   

    #Not Allow to Cancel Journal Entry if TDS Payment Done
    if self.custom_tds_pay_no:
        tds_payment_no=frappe.db.get_value("Hns TDS Payment",{"document_no":self.custom_tds_pay_no},"name")
        reference_link = f'<a href="/app/Form/Hns TDS Payment/{tds_payment_no}">{tds_payment_no}</a>'
        frappe.throw(f"Cannot delete or cancel Purchase Invoice because it is linked with Hns TDS Payment {reference_link}")

    if frappe.db.exists('Journal Entry', {"custom_linked_tds_invoice":self.name,"docstatus":1}):		
        doc_list=frappe.get_doc("Journal Entry",{"custom_linked_tds_invoice":self.name,"docstatus":1})
        doc_list.cancel()
# Rinkita - 28-07-25 ---------  For Delete Jv Entry Parameter Based Start--------------- Vikram Sir

def on_trash(self):
    if read_parameter("Purchase Invoice","Auto GST Expense Entry"):
        jv_entry = read_parameter("Purchase Invoice","Auto GST Expense Entry")
        if jv_entry.lower() == 'true' :
            if frappe.db.exists('Journal Entry', {"custom_auto_je_no":self.name}):
                journal_entries = frappe.get_doc("Journal Entry", {"custom_auto_je_no": self.name})
                frappe.delete_doc("Journal Entry", journal_entries, force=1)
# Rinkita - 28-07-25 ---------  For Delete Jv Entry Parameter Based End--------------- Vikram Sir
            
def update_drcr_qty_amt(self,is_cancel=False):

    def update(self,doctype,docname,field,row,is_cancel,is_child=False):

        d = frappe.db.get_value(doctype,docname,field,as_dict=1)        
        print("Line 141 ",d)
        doc_item_billamt = 0
        if is_child:
            doc_item_billamt = row.taxable_value+row.igst_amount+row.cgst_amount+row.sgst_amount+row.cess_amount+row.cess_non_advol_amount
            qty = row.qty
        else:
            doc_item_billamt = self.rounded_total
            qty = self.total_qty

        mdr_qty = 0
        mdr_amt = 0
        mcr_qty = 0
        mcr_amt = 0
        mret_qty = 0
        mret_amt = 0
        mul = 1
        if is_cancel:
            mul = -1
        doc_item_billamt = doc_item_billamt * mul

        if d:
            mdr_qty = d.custom_debit_qty * mul
            mdr_amt = d.custom_debit_amount * mul
            mcr_qty = d.custom_credit_qty * mul
            mcr_amt = d.custom_credit_amount * mul
            mret_qty = d.custom_return_qty * mul
            mret_amt = d.custom_return_amount * mul    
            
        if self.custom_hns_sub_transaction_mode == "Debit Note":
            frappe.db.set_value(doctype,docname,"custom_debit_qty",(abs(qty)+mdr_qty))
            frappe.db.set_value(doctype,docname,"custom_debit_amount",(abs(doc_item_billamt)+mdr_amt))

        if self.custom_hns_sub_transaction_mode == "Credit Note":
            frappe.db.set_value(doctype,docname,"custom_credit_qty",(abs(qty)+mcr_qty))
            frappe.db.set_value(doctype,docname,"custom_credit_amount",(abs(doc_item_billamt)+mcr_amt))

        if self.custom_hns_sub_transaction_mode == "Return":
            frappe.db.set_value(doctype,docname,"custom_return_qty",(abs(qty)+mret_qty))
            frappe.db.set_value(doctype,docname,"custom_return_amount",(abs(doc_item_billamt)+mret_amt))

    field = ["custom_debit_qty","custom_debit_amount","custom_credit_qty","custom_credit_amount","custom_return_qty","custom_return_amount",
        "taxable_value","igst_amount","cgst_amount","sgst_amount","cess_amount","cess_non_advol_amount"]
    
    hdr = ["custom_debit_qty","custom_debit_amount","custom_credit_qty","custom_credit_amount","custom_return_qty","custom_return_amount","rounded_total"]

    if self.return_against:
        update(self,"Purchase Invoice",self.return_against,hdr,{},is_cancel)

        for i in self.items:
            if i.purchase_invoice_item:
                update(self,"Purchase Invoice Item",i.purchase_invoice_item,field,i,is_cancel,True)

def before_validate(self, method=None):
    from erpnext.accounts.doctype.tax_withholding_category import tax_withholding_category
    from hns_common.monkey_patches.tcs_in_purchase_Invoice import hns_get_tds_amount
    tax_withholding_category.get_tds_amount = hns_get_tds_amount