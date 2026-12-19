import frappe
from frappe import get_list
# from frappe.model.document import Document
import json
import math
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter
from frappe.model.naming import has_custom_parser,determine_consecutive_week_number
# from datetime import datetime
from frappe.utils import now_datetime
# from frappe.boot import get_bootinfo
from erpnext.accounts.doctype.tax_withholding_category.tax_withholding_category import (
    get_tax_withholding_details,
    normal_round
)
from frappe.utils.data import evaluate_filters
from frappe.model.naming import parse_naming_series
from erpnext.stock.doctype.delivery_note.delivery_note import ( make_sales_invoice )
from frappe.contacts.doctype.address.address import get_address_display
from frappe.contacts.doctype.contact.contact import get_contact_details

from hns_common.bill_no_set import set_bill_no

from frappe.utils import flt
from frappe.model.mapper import get_mapped_doc

@frappe.whitelist()
def set_freight_gst_rate(company, item_code, tax_template):
    if company and tax_template:
        item_tax_temp_name, item_tax_temp_rate = frappe.db.get_value("Item Tax Template",{"name":tax_template, "company":company},["name","gst_rate"])
        if item_tax_temp_rate > item_tax_temp_rate:
            highest_rate = item_tax_temp_rate
            highest_tax_temp = item_tax_temp_name
            if highest_tax_temp:
                freight_temp_flag = frappe.db.exists("Item Tax",{"parent":item_code,"item_tax_template":highest_tax_temp})
                if freight_temp_flag:
                    return highest_tax_temp,True
                else:
                    return highest_rate,False
            
def on_submit(self, method):
    #### 26-05-2025 Hns Field Extension #####
    set_field_extention(self)
    #### 26-05-2025 Hns Field Extension #####
    
    if self.update_stock == 1:
        for i in self.items:
            if i.sales_order:
                sdoc = frappe.db.get_value("Sales Order Item",{"item_code":i.item_code,"parent":i.sales_order,"name":i.so_detail},["qty","delivered_qty","name"], as_dict=1)
                if sdoc and sdoc.qty and sdoc.delivered_qty:
                    if sdoc.qty == sdoc.delivered_qty:
                        frappe.db.set_value("Sales Order Item", sdoc.name, "custom_item_status", "Delivered", update_modified=False)

    
    TDS_JS_Post(self)    
    filters = {"voucher_no":self.name,"voucher_type":"Sales Invoice"}
    fields = ['name','account']
    doc = get_list("GL Entry", filters=filters, fields=fields)
    for row in doc:
        for i in self.items:
            if row.account == i.income_account:
                doc1 = frappe.get_doc("GL Entry", {"name": row.name,"account":i.income_account})
                # doc1.db_set("custom_hns_dim_account", i.custom_hns_dim_account)
                # doc1.db_set("custom_hns_dim_employee", i.custom_hns_dim_employee)
                # doc1.db_set("custom_hns_dim_department", i.custom_hns_dim_department)
                # doc1.db_set("custom_hns_dim_vehicle", i.custom_hns_dim_vehicle)
                # doc1.db_set("custom_hns_dim_premise", i.custom_hns_dim_premise)
                doc1.db_set("custom_hns_qty",self.total_qty)
                doc1.db_set("custom_hns_sub_transaction_mode",self.custom_hns_sub_transaction_mode)
                doc1.db_set("custom_hns_domain",self.custom_hns_domain)
                
def set_field_extention(doc):
    if doc.customer:
        hns_doc = frappe.new_doc("HNS Field Extension")
        hns_doc.customer = doc.customer
        cust = frappe.db.get_value('Customer',doc.customer,['custom_associate_customer_1','custom_associate_customer_2'], as_dict=1)
        if cust.custom_associate_customer_1:
            hns_doc.associate_customer_1 = cust.custom_associate_customer_1
        if cust.custom_associate_customer_2:
            hns_doc.associate_customer_2 = cust.custom_associate_customer_2
        hns_doc.voucher_no = doc.name
        hns_doc.hns_doctype = doc.doctype
        hns_doc.insert(ignore_permissions=True)
        hns_doc.submit()
        
def on_change(self, method):
    filters = {"voucher_no":self.name,"voucher_type":"Sales Invoice"}
    fields = ['name','account']
    doc = get_list("GL Entry", filters=filters, fields=fields)
    for row in doc:
        for i in self.items:
            if row.account == i.income_account:
                doc1 = frappe.get_doc("GL Entry", {"name": row.name,"account":i.income_account})
                # doc1.db_set("custom_hns_dim_account", i.custom_hns_dim_account)
                # doc1.db_set("custom_hns_dim_employee", i.custom_hns_dim_employee)
                # doc1.db_set("custom_hns_dim_department", i.custom_hns_dim_department)
                # doc1.db_set("custom_hns_dim_vehicle", i.custom_hns_dim_vehicle)
                # doc1.db_set("custom_hns_dim_premise", i.custom_hns_dim_premise)
                doc1.db_set("custom_hns_qty",self.total_qty)

def before_save(self, method):
    # print("Line No 69 : ", self.name, self.naming_series)
    bill_no = set_bill_no(self)
    if bill_no and bill_no.isdigit():
        self.custom_bill_no = int(bill_no)
    
    TDS_System_Calculation(self)
            
    mEnable_e_waybill = read_parameter("Sale Challan","Enable_E_Waybill")
    if mEnable_e_waybill.lower() == "true":
        for i in self.items:
            hsn_code = frappe.db.get_value("Item",{"name":i.item_code},["gst_hsn_code"])
            if i.gst_hsn_code != hsn_code:
                i.db_set("gst_hsn_code",hsn_code)

def TDS_System_Calculation(self):
    tax_withholding_category = frappe.db.get_value("Customer",self.customer,"tax_withholding_category")
    if tax_withholding_category:        
        mSales_Tds_System = read_parameter("Global","hns_sales_tds_system")
        # print("Line no 114 : ", mSales_Tds_System)     
        if mSales_Tds_System.lower() == "true":
            withholding_para = read_parameter("Global","upper_roundoff_for_taxwithholding")
            if mSales_Tds_System.lower() == 'true' and tax_withholding_category and not self.is_return:
                tax_withholding_net_total = 0
                rounded_tax_amount = 0
                add_or_deduct = frappe.db.get_value("Tax Withholding Category",tax_withholding_category,"custom_add_deduct_tax")
                if add_or_deduct == "Deduct":
                    tax_details = get_tax_withholding_details(tax_withholding_category, self.posting_date, self.company)
                    cumulative_threshold = tax_details.get("cumulative_threshold", 0)
                    tds_rate = tax_details.get("rate", 0)
                    tds_account = tax_details.get("account_head", 0)
                    tds_section = frappe.db.get_value("Tax Withholding Category",tax_withholding_category,"tds_section")
                    tds_base = frappe.db.get_value("Tax Withholding Category",tax_withholding_category,"custom_base")
                    
                    invoice_filters = {
                        "customer": ("in", self.customer),
                        "docstatus": 1,
                        "is_return":0,
                        "posting_date": ["between", (tax_details.from_date, tax_details.to_date)],
                    }
                    field = "sum(rounded_total)"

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
                        if self.custom_tds_base != tds_base:
                            self.custom_tds_base = tds_base

                        supp_credit_amt = frappe.db.get_value("Sales Invoice", invoice_filters, field) or 0.0

                        if self.custom_tds_base == "Taxable(Total)":
                            base_amount = self.total
                        elif self.custom_tds_base == "Gross(Total + Tax Total)":
                            if self.total == self.net_total:
                                base_amount = self.total + self.total_taxes_and_charges
                            else:
                                base_amount = self.net_total + self.total_taxes_and_charges
                        else:
                            base_amount = self.net_total


                        if tax_details.get("threshold", 0) != 0 and base_amount > tax_details.get("threshold", 0):
                            tax_withholding_net_total = base_amount
                        elif supp_credit_amt > cumulative_threshold:
                            tax_withholding_net_total = base_amount
                        elif (supp_credit_amt + base_amount) > cumulative_threshold:                        
                            if tax_details.get("tax_on_excess_amount", 0):
                                tax_withholding_net_total = (supp_credit_amt + base_amount) - cumulative_threshold
                            else:
                                tax_withholding_net_total = supp_credit_amt + base_amount                    

                        rounded_tax_amount = (tax_withholding_net_total*tds_rate)/100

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

                ##### TDS bypass in cr dr return in Sales Invoice #####
                tds_bypass = read_parameter("Global","TDS bypass in cr dr return in Sales Invoice")
                # print("Line no 193 : ", tds_bypass)        
                if tds_bypass.lower() == "false":
                    self.custom_tds_account = tds_account
                    self.custom_tds_section = tds_section
                    self.custom_tds_base_amount = tax_withholding_net_total
                    self.custom_tds_rate = tds_rate
                    self.custom_tds_amount = rounded_tax_amount
                elif tds_bypass.lower() == "true":
                    if self.custom_hns_sub_transaction_mode == "Invoice":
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
                ##### TDS bypass in cr dr return in Sales Invoice End #####
            else:
                self.custom_tds_account = ""
                self.custom_tds_section = ""
                self.custom_tds_base_amount = 0
                self.custom_tds_rate = 0
                self.custom_tds_amount = 0                

def TDS_JS_Post(self):
    if self.custom_tds_amount:        
        jv = frappe.new_doc("Journal Entry")
        jv.is_system_generated = 1
        jv.pay_to_recd_from = self.customer
        jv.posting_date=self.posting_date
        jv.voucher_type = 'Journal Entry'
        jv.naming_series = f"STDS-{self.custom_hns_fiscal}-"
        jv.multi_currency = 1
        jv.custom_linked_tds_invoice_type = self.doctype
        jv.custom_linked_tds_invoice = self.name

        jv.append("accounts",{
            "party_type": "Customer",
            "party":self.customer,
            "account": self.debit_to,
            "credit": (abs(self.custom_tds_amount)),
            "credit_in_account_currency": (abs(self.custom_tds_amount)),
            "debit": 0,
            "debit_in_account_currency": 0,
            "exchange_rate":1,
            "is_advance":'No',
            "reference_type":self.doctype,
            "reference_name":self.name
        })
        jv.append("accounts",{
            "party_type": "",
            "party":"",
            "account": self.custom_tds_account,
            "credit": 0,
            "credit_in_account_currency": 0,
            "debit": (abs(self.custom_tds_amount)),
            "debit_in_account_currency": (abs(self.custom_tds_amount)),
            "exchange_rate":1,
            "is_advance":'No'
        })
        if len(jv.accounts) > 1:
            jv_id = f"STDS-{self.custom_hns_fiscal}-"
            jv_digit = 5
            if frappe.db.exists('Journal Entry', {"name":["like",f"{jv_id}%"], "amended_from":["is",'not set']}):
                jv_lst = frappe.get_last_doc('Journal Entry', filters={"name":["like",f"{jv_id}%"], "amended_from":["is",'not set']},order_by="creation desc")
                last_js = jv_lst.name
                last_element = last_js[10:]
                last_element_plus_one = (int(last_element) + 1)
                jv_num = str(last_element_plus_one).zfill(jv_digit)
                jv_id = str(jv_id) + str(jv_num)
            else:
                jv_id = str(jv_id) + "00001"
            jv.insert(set_name=jv_id)
            jv.submit()
            # frappe.db.commit()
            self.db_set("custom_tds_jv_name",jv.name)

# def before_naming(self, method):
#     if self.naming_series is not None or self.naming_series != "":
#         if self.custom_bill_no == 0 or self.custom_bill_no is None:
#             get_number(self)

def hns_getseries(key, digits):
    query = f"SELECT current FROM `tabSeries` WHERE name = '{key}'"
    result = frappe.db.sql(query, as_dict=True)
    if result:
        current = (result[0]["current"])+1
        return current
    else:
        return 1   

def get_number(self):
    doc = self
    # print("Line no 241 : ", doc.name)
    series_name=""
    _sentinel = object()    
    naming_series = self.naming_series
    parts=naming_series.split('.')      
    today = now_datetime()    
    
    digits = 0
    for e in parts:
        if not e:
            continue
        
        if e == "YY":
            series_name += today.strftime("%y")
        elif e == "MM":
            series_name += today.strftime("%m")
        elif e == "DD":
            series_name += today.strftime("%d")
        elif e == "YYYY":
            series_name += today.strftime("%Y")
        elif e == "WW":
            series_name += determine_consecutive_week_number(today)
        elif e == "timestamp":
            series_name += str(today)
        elif doc and (e.startswith("{") or doc.get(e, _sentinel) is not _sentinel):
            e = e.replace("{", "").replace("}", "")
            # print("Line No 110 :",e)
            # print("Line No 111 : ",doc.get(e))
            series_name += doc.get(e)
        elif method := has_custom_parser(e):
            series_name += frappe.get_attr(method[0])(doc, e)
        elif not e.startswith("#"):
            series_name += e


        if e.startswith("#"):
            digits = len(e)
            break
    
    if series_name:
        a_num = hns_getseries(series_name, digits)
        doc.custom_bill_no = a_num
        return a_num

# def set_bill_no(self):
#     if self.name and self.naming_series:
#         name = self.name
#         series = get_series_number(self)
#         print("Line no 293 : ", series)
#         print("Line no 294 : ", name)

#         mismatch_value = find_mismatch(series, name)
#         print("Line No 298 : ", mismatch_value)
#         return mismatch_value

# def set_bill_no(self):
#     if self.name and self.naming_series:
#         name = self.name
#         series = get_series_number(self)

#         print(series)
#         print(name)

#         if "{SEQ}" in series:
#             prefix, suffix = series.split("{SEQ}", 1)

#             value = name

#             if prefix and value.startswith(prefix):
#                 value = value[len(prefix):]

#             if suffix and value.endswith(suffix):
#                 value = value[:-len(suffix)]

#             return value

#         return find_mismatch(series, name)
    
# def find_mismatch(series, name):
#     mismatch = ""
#     # print("line 349",series)
#     # print("line 350",name)
#     for i in range(len(series)):
#         # print("line 352",i)
#         # print("line 354",len(name))
#         # print("line 355",series[i])
#         # print("line 356",name[i])
#         if i < len(name) and series[i] != name[i]:
#             # print("line 357")
#             mismatch = name[i:]
#             # print("line 358",mismatch)
#             break
#     else:
#         # print("line 361",name[len(series):])
#         mismatch = name[len(series):]

#     if '-' in mismatch:
#         mismatch = mismatch.split('-')[0]
#         # print("line 366",mismatch)
#     return mismatch
    
# def get_series_number(self):
#     doc = self
#     series_name=""
#     _sentinel = object()    
#     naming_series = self.naming_series
#     parts=naming_series.split('.')     
#     today = now_datetime()    
    
#     for e in parts:
#         if not e:
#             continue
        
#         if e == "YY":
#             series_name += today.strftime("%y")
#         elif e == "MM":
#             series_name += today.strftime("%m")
#         elif e == "DD":
#             series_name += today.strftime("%d")
#         elif e == "YYYY":
#             series_name += today.strftime("%Y")
#         elif e == "WW":
#             series_name += determine_consecutive_week_number(today)
#         elif e == "timestamp":
#             series_name += str(today)
#         elif doc and (e.startswith("{") or doc.get(e, _sentinel) is not _sentinel):
#             e = e.replace("{", "").replace("}", "")
#             # print("Line No 110 :",e)
#             # print("Line No 111 : ",doc.get(e))
#             if doc.get(e):
#                 series_name += doc.get(e)
#         elif method := has_custom_parser(e):
#             series_name += frappe.get_attr(method[0])(doc, e)
#         elif e.startswith("#"):
#             series_name += "{SEQ}"
#         else:
#             series_name += e

#     # print("Line no 333 : ", series_name)
#     return series_name

# def get_document_rule_bill_no(self):
#     if not self.name:
#         return None

#     rules = frappe.get_all(
#         "Document Naming Rule",
#         filters={
#             "document_type": self.doctype,
#             "disabled": 0
#         },
#         fields=["name", "prefix", "prefix_digits"],
#         order_by="priority desc"
#     )

#     for row in rules:
#         rule = frappe.get_cached_doc(
#             "Document Naming Rule", row.name
#         )

#         digits = int(rule.prefix_digits or 0)

#         if not digits:
#             continue
#         prefix = parse_naming_series(
#             rule.prefix, doc=self
#         )
#         if not self.name.startswith(prefix):
#             continue

#         sequence = self.name[
#             len(prefix):len(prefix) + digits
#         ]

#         if not sequence.isdigit():
#             continue

#         if rule.conditions:
#             filters = [
#                 (
#                     rule.document_type,
#                     d.field,
#                     d.condition,
#                     d.value
#                 )
#                 for d in rule.conditions
#             ]

#             if not evaluate_filters(self, filters):
#                 continue

#         return sequence

#     return None


def validate(self,method):
    for i in self.items:
        if i.sales_order and not i.delivery_note:
            sidoc = frappe.db.get_value("Sales Order Item",{"item_code":i.item_code,"parent":i.sales_order,"name":i.so_detail},["custom_item_status","custom_item_status_remark","custom_reason_for_closing"], as_dict=1)
            if sidoc and sidoc.custom_item_status and (sidoc.custom_item_status == "Close" or sidoc.custom_item_status == "Hold"):
                frappe.throw("""Row : {0} This Item {1} Not Allow For Delivery. <br>
                    Item Status : {2} <br>
                    Item Status Remark : {3} <br>
                    Item Closing Reason : {4} """.format(i.idx,i.item_code,sidoc.custom_item_status,sidoc.custom_item_status_remark,sidoc.custom_reason_for_closing))
                break

    if self.is_return and self.custom_hns_sub_transaction_mode not in ("Credit Note","Return"):        
        frappe.throw(f"Sub Transaction Mode {frappe.bold(self.custom_hns_sub_transaction_mode)} is not allow if <b>Is Return (Credit Note)</b> is Active<br> Please Select <b>Credit Note or Return</b>")

    
def before_submit(self, method):
    TDS_System_Calculation(self)
    update_drcr_qty_amt(self)
    
def before_cancel(self, method):
    #### 26-05-2025 cancel field extesion entry #####
    if frappe.db.exists("HNS Field Extension", {"voucher_no": self.name, "hns_doctype": self.doctype, "docstatus": 1}):
        hns_doc = frappe.get_doc("HNS Field Extension", {"voucher_no": self.name, "hns_doctype": self.doctype, "docstatus": 1})
        hns_doc.cancel()
    #### 26-05-2025 cancel field extesion entry #####
            
    update_drcr_qty_amt(self,True)    

def update_drcr_qty_amt(self,is_cancel=False):

    def update(self,doctype,docname,field,row,is_cancel,is_child=False):

        d = frappe.db.get_value(doctype,docname,field,as_dict=1)        
        # print("Line 141 ",d)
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
        update(self,"Sales Invoice",self.return_against,hdr,{},is_cancel)

        for i in self.items:
            if i.sales_invoice_item:
                update(self,"Sales Invoice Item",i.sales_invoice_item,field,i,is_cancel,True)

# @frappe.whitelist()
# def hns_audit_system_update(reference_doctype,audit_type,audit_remark,reference_voucher,category,details=""):
#     hns_audit_system = frappe.new_doc("Hns Audit System")
#     hns_audit_system.reference_doctype = reference_doctype
#     hns_audit_system.reference_voucher = reference_voucher
#     hns_audit_system.audit_type = audit_type
#     hns_audit_system.category = category
#     hns_audit_system.audit_remark = audit_remark
#     hns_audit_system.details = details

#     s_name = frappe.db.get_value("Hns Analytics Master",{"name": category},"short_name")
#     hns_audit_system.status = "Close" if s_name == "All Ok" else "Pending"
#     hns_audit_system.insert()

# @frappe.whitelist()
# def get_hns_audit_data_and_show(reference_voucher):
#     all_audit_record = frappe.get_all(
#             "Hns Audit System",
#             filters={"reference_voucher": reference_voucher},
#             fields=["name", "audit_type","category", "reference_voucher", "status","action_remark","audit_remark","details",]
#         )
#     return all_audit_record

# @frappe.whitelist()
# def get_hns_audit_data(reference_voucher):
#     audit_records = frappe.get_all(
#             "Hns Audit System",
#             filters={"reference_voucher": reference_voucher, "status": ["in", ["Pending"]]},
#             fields=["name", "audit_type","category", "reference_voucher", "status","audit_remark","details",]
#         )
#     return audit_records


# @frappe.whitelist()
# def save_hns_audit_system(child_tb):
#     child_tb = json.loads(child_tb)
#     for row in child_tb:
#         if row.get("name"):
            
#             existing_remark = frappe.db.get_value("Hns Audit System", row["name"], "action_remark") or ""
            
#             new_remark = f"{existing_remark}\n{row.get('action_remark')}".strip()
            
#             frappe.db.set_value("Hns Audit System", row["name"], {
#                 "status": row.get("status"),
#                 "action_remark": new_remark,
#             })

#     return True



@frappe.whitelist()
def fetch_dn_is_return(source_name, target_doc=None, args=None):
    # print("Line No 8 : ", args)
    # print("Line No 9 : ", source_name)
    if args is None:
        args = {}
    if isinstance(args, str):
        args = json.loads(args)

    def set_missing_values(source, target):
        target.taxes_and_charges = None
        target.run_method("set_missing_values")
        target.run_method("set_po_nos")
        target.run_method("calculate_taxes_and_totals")

    def update_item(source, target, source_parent):
        s_qty = source.qty or 0
        # print("Line no 518: ", s_qty)
        sdetail = frappe.db.get_all("Sales Invoice Item", filters={"delivery_note": source.parent, "item_code": source.item_code, "dn_detail":source.name, "docstatus":1 }, fields=['sum(qty) as qty_total'])
        t_qty = sdetail[0].qty_total or 0
        # print("Line no 520 : ", t_qty)
        final_qty = s_qty - t_qty
        # # print("line 524:",final_qty)
        target.qty = final_qty
    
        
        
    doc = get_mapped_doc(
        "Delivery Note",
        source_name,
        {
            "Delivery Note": {
                "doctype": "Sales Invoice",
                "field_map": {
                    "customer": "customer",
                    "posting_date": "posting_date",
                },
                "validation": { 
                    "docstatus": ["=", 1],
                },
            },
            "Delivery Note Item": {
                "doctype": "Sales Invoice Item",
                "field_map": [
                    ["name", "dn_detail"],
                    ["parent", "delivery_note"],
                    ["uom", "stock_uom"],
                    ["uom", "uom"],
                ],
                "postprocess": update_item,
                "condition": lambda doc: frappe.db.get_value("Sales Invoice Item", {"delivery_note": doc.parent, "item_code": doc.item_code, "dn_detail": doc.name, "docstatus":1},"sum(qty)") != doc.qty
            },
            "Sales Taxes and Charges": {
				"doctype": "Sales Taxes and Charges",
				"reset_value": True,
			},
        },
        target_doc,
        set_missing_values,
    )
    return doc

    

@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_dn_items(doctype, txt, searchfield, start, page_len, filters):
	# print("Line no 75 : ", doctype)
    if isinstance(filters, str):
            filters = json.loads(filters)

    print("Line no 76 : ", filters)
    condition = ""
    if filters.get("customer"):
        customer = filters.get("customer")
        condition += f" AND a.customer = '{customer}'"
        
    if txt:
        condition += f" AND a.name LIKE '%{txt}%'"
        
    pos = filters.get("place_of_supply")
    if pos:
        if isinstance(pos, list) and len(pos) == 2:
            operator, value = pos
            condition += f" AND a.place_of_supply {operator} '{value}'"
        else:
            condition += f" AND a.place_of_supply = '{pos}'"

    posting_date = filters.get("posting_date")

    if posting_date:
        if isinstance(posting_date, list) and len(posting_date) == 2:
            operator = posting_date[0]
            value = posting_date[1]

            if operator.lower() == "between" and isinstance(value, list) and len(value) == 2:
                from_date, to_date = value
                condition += f" AND a.posting_date BETWEEN '{from_date}' AND '{to_date}'"
	# if filters.get("custom_customer_party_name"):
	# 	customer = filters.get("custom_customer_party_name")
	# 	condition += f" AND a.custom_customer_party_name = '{customer}'"

    preceipt = frappe.db.sql(f"""SELECT a.name, a.posting_date, a.customer, a.place_of_supply,
                                b.item_code,
                                b.qty AS dn_qty,
                                IFNULL((
                                    SELECT SUM(sii.qty)
                                    FROM `tabSales Invoice Item` AS sii
                                    WHERE 
                                        sii.delivery_note = a.name
                                        AND sii.item_code = b.item_code
                                        AND sii.dn_detail = b.name
                                        AND sii.docstatus = 1
                                ), 0) AS qty_invoiced,
                                (b.qty - IFNULL((
                                    SELECT SUM(sii.qty)
                                    FROM `tabSales Invoice Item` AS sii
                                    WHERE 
                                        sii.delivery_note = a.name
                                        AND sii.item_code = b.item_code
                                        AND sii.dn_detail = b.name
                                        AND sii.docstatus = 1
                                ), 0)) AS final_qty
                                FROM `tabDelivery Note` AS a
                                LEFT JOIN `tabDelivery Note Item` AS b ON a.name = b.parent
                                WHERE a.docstatus = 1
                                AND a.company = '{filters.get("company")}'
                                AND a.is_return = 1
                                AND a.status NOT IN ('Cancelled', 'Draft')
                                AND b.qty != IFNULL((
                                    SELECT SUM(sii.qty)
                                    FROM `tabSales Invoice Item` sii
                                    WHERE 
                                        sii.delivery_note = b.parent 
                                        AND sii.dn_detail = b.name 
                                        AND sii.item_code = b.item_code
                                        AND sii.docstatus = 1
                                ), 0)
                                {condition}
                                GROUP BY a.name
                            """, as_dict=1)
    return preceipt 

##### Trial Basis : Fetch Items From Delivery Note Item #####
@frappe.whitelist()
def fetch_items_from_dn(source_doc, target_doc=None):
    tdoc = frappe.get_doc(frappe.parse_json(target_doc)) if target_doc else None
    sales_invoice = None
    if isinstance(source_doc, str):
        data = json.loads(source_doc)
        for idx, row in enumerate(data):
            if idx == 0:
                sales_invoice = make_sales_invoice(row.get("name"), target_doc=None)
            else:
                temp_invoice = make_sales_invoice(row.get("name"), target_doc=None)
                
                for item in temp_invoice.items:
                    sales_invoice.append("items", item.as_dict())
    
    if sales_invoice.items:
        for i in sales_invoice.items:
            if i.sales_order:
                i.sales_order = None
    if tdoc.customer:
        customer_name = frappe.get_cached_value("Customer", tdoc.customer, "customer_name")
        sales_invoice.customer = tdoc.customer
        sales_invoice.customer_name = customer_name

        customer_address = frappe.db.get_value("Dynamic Link", {
            "link_doctype": "Customer",
            "link_name": tdoc.customer,
            "parenttype": "Address"
        }, "parent")

        contact_person = frappe.db.get_value("Dynamic Link", {
            "link_doctype": "Customer",
            "link_name": tdoc.customer,
            "parenttype": "Contact"
        }, "parent")

        if customer_address:
            sales_invoice.customer_address = sales_invoice.shipping_address_name = customer_address
            sales_invoice.address_display = sales_invoice.shipping_address = get_address_display(customer_address)
        
        if contact_person:
            contact = get_contact_details(contact_person)
            sales_invoice.contact_person = contact_person
            sales_invoice.contact_display = contact.get("contact_display") or ""
            sales_invoice.contact_email = contact.get("contact_email")
            sales_invoice.contact_mobile = contact.get("contact_mobile")
        else:
            sales_invoice.contact_person = ""
            sales_invoice.contact_display = ""
            sales_invoice.contact_email = ""
            sales_invoice.contact_mobile = ""

    return sales_invoice
##### Trial Basis : Fetch Items on Delivery Note Item End #####











