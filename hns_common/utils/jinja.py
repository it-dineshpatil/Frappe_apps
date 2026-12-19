import pyqrcode
import barcode
from barcode import Code128
from barcode import EAN13_GUARD
from barcode.writer import ImageWriter
import base64
from datetime import date
from io import BytesIO
from erpnext.accounts.report.accounts_receivable_summary.accounts_receivable_summary import (
	execute as get_ageing,
)



from itertools import groupby
from operator import attrgetter

from erpnext.accounts.report.accounts_receivable.accounts_receivable import (
	execute as cust_get_ageing_details,
)

from erpnext.accounts.report.accounts_payable.accounts_payable import (
	execute as sup_get_ageing_details,
)

from hns_common.utils.utils import get_accounting_ledger_preview

import frappe.utils

from erpnext.accounts.report.accounts_receivable_summary.accounts_receivable_summary import (
	AccountsReceivableSummary,
)

def get_hns_qrcode(qr_text, scale=5):
    return pyqrcode.create(qr_text).png_as_base64_str(scale=scale, quiet_zone=1)


def get_hns_barcode(br_text,width=0.5,height=16.0,distance=6,size=12):
    stream = BytesIO()
    Code128(str(br_text), writer=ImageWriter()).write(
        stream,
        {
            "module_width": width,
            "module_height": height,
            "text_distance": distance,            
            "font_size": size,
        },
    )
    barcode_base64 = base64.b64encode(stream.getbuffer()).decode()
    stream.close()

    return barcode_base64

def get_hns_ean13_barcode(barcode_text, width=0.33, height=15,quiet_zone=10, font_size=10,text_distance=10,write_text=True):
    from barcode.ean import EuropeanArticleNumber13 as a_ean13
    def a_get_fullcode(a_ean13):
        if a_ean13.guardbar:
            return a_ean13.ean[0] + " " + a_ean13.ean[1:7] + " " + a_ean13.ean[7:] 
        return a_ean13.ean
    a_ean13.get_fullcode = a_get_fullcode

    stream = BytesIO()
    EAN13_GUARD(str(barcode_text), writer=ImageWriter()).write(
        stream,
        {
            "module_width": width,
            "module_height": height,
            "quiet_zone": quiet_zone,
            "font_size": font_size,
            "text_distance": text_distance,
            "write_text":write_text,
        },
    )
    barcode_base64 = base64.b64encode(stream.getbuffer()).decode()
    stream.close()


    # writer=ImageWriter()
    # writer.set_options({
    #     'module_width': width,     # Width of bars (modules)
    #     'quiet_zone': quiet_zone,        # Space around the barcode
    #     'module_height': height,     # Height of the barcode
    #     'font_size': font_size,          # Font size for human-readable text
    #     'text_distance':15
    # })
    # ean = barcode.get("ean13-guard",barcode_text, writer)   


    # with BytesIO() as barcode_stream:
    #     ean.write(barcode_stream)
    #     barcode_bytes = barcode_stream.getvalue()

    # barcode_base64 = base64.b64encode(barcode_bytes).decode()

    return barcode_base64

def get_hns_barcode_class(barcode_text,barcode_class="ean13"):
    ean = barcode.get_barcode_class(barcode_class,barcode_text,ImageWriter())
    # ean = EAN(barcode_text, writer=ImageWriter())

    # Generate barcode as BytesIO object
    with BytesIO() as barcode_stream:
        ean.write(barcode_stream)
        barcode_bytes = barcode_stream.getvalue()

    # Encode bytes to base64
    barcode_base64 = base64.b64encode(barcode_bytes).decode()

    return barcode_base64
    
def get_pty_ageing(comp,party,ageing_based_on = "Due Date",mrange = [30,60,90,120],party_type="Customer"):
    range1 = 30
    range2 = 60
    range3 = 90
    range4 = 120
    if len(mrange) == 4:
        range1 = mrange[0]
        range2 = mrange[1]
        range3 = mrange[2]
        range4 = mrange[3]

    ageing_filters = frappe._dict(
        {
			"company": comp,
			"report_date": frappe.utils.nowdate(),
			"ageing_based_on": ageing_based_on,
			"range1": range1,
			"range2": range2,
			"range3": range3,
			"range4": range4,
			"party_type": party_type ,
			"party": [party],
		}
	)
    
    if party_type == "Customer":
        col1, ageing = get_ageing(ageing_filters)
    else:
        args = {
            "account_type": "Payable",
            "naming_by": ["Buying Settings", "supp_master_name"],
	    }
        col1, ageing = AccountsReceivableSummary(ageing_filters).run(args)

    if ageing:
        ageing[0]["ageing_based_on"] = ageing_based_on

    return ageing

def get_pty_ageing_detail(comp,party_type,party,voucher_type=None,voucher_no=None,ageing_based_on = "Due Date",mrange = [30,60,90,120]):    
    range1 = 30
    range2 = 60
    range3 = 90
    range4 = 120
    if len(mrange) == 4:
        range1 = mrange[0]
        range2 = mrange[1]
        range3 = mrange[2]
        range4 = mrange[3]

    ageing_filters = frappe._dict(
        {
			"company": comp,
			"report_date": frappe.utils.nowdate(),
			"ageing_based_on": ageing_based_on,
			"range1": range1,
			"range2": range2,
			"range3": range3,
			"range4": range4,
			"party_type": party_type,
			"party": [party]
		}
	)
    party_ageing = []

    if party_type == 'Customer':
        ageing = cust_get_ageing_details(ageing_filters)
    elif party_type in ('Supplier','Employee'):
        ageing = sup_get_ageing_details(ageing_filters)

    party_ageing = ageing[1]
    for party in ageing[1]:
        if party.get('voucher_no') == voucher_no:
            party_ageing = []
            party_ageing.append(party)
            break
    return party_ageing

def get_ledger_entry(comp,party_type,party,voucher_type,voucher_no):
    if voucher_no:
        base_amount = 0
        if voucher_type == 'Journal Entry':
            amount = frappe.db.get_value(voucher_type,voucher_no,"total_credit")
        else:
            amount,base_amount = frappe.db.get_value(voucher_type,voucher_no,["rounded_total","base_rounded_total"])
        ledger_data = {
            'voucher_type':voucher_type,
            'voucher_no':voucher_no,
            'amount' : amount,
            'base_amount' : base_amount,
            'return_amount' : 0,
            'outstanding_amount' : 0,
            'paid_amount' : 0
        }
        return_amount = 0
        return_data = get_ledger_return_entry(comp,party_type,party,voucher_type,voucher_no)
        if return_data:
            for r in return_data:
                return_amount += r.get('amount')

        ledger_data['return_amount'] = return_amount

        ageing_data = get_pty_ageing_detail(comp,party_type,party,voucher_type,voucher_no)
        if ageing_data:
            for age in ageing_data:
                if age.get('voucher_no') == voucher_no:
                    # print("Line 151:",return_amount)
                    ledger_data['outstanding_amount'] = ageing_data[0].get('outstanding')
                    ledger_data['paid_amount'] = amount - return_amount - ledger_data['outstanding_amount']
                else:
                    ledger_data['outstanding_amount'] = 0
                    ledger_data['paid_amount'] = amount - return_amount - ledger_data['outstanding_amount']

        if "order" in voucher_type.lower():
            paid_amount = 0
            ledger_entries = frappe.get_all(
                "Payment Ledger Entry",{
                    "voucher_type":"Payment Entry",
                    "against_voucher_type":voucher_type,
                    "against_voucher_no":voucher_no,
                    "delinked":0
                }
            )
            if ledger_entries:
                for entry in ledger_entries:
                    
                    paid_amt = frappe.db.get_value("Payment Ledger Entry",entry.name,"amount")
                    paid_amount += abs(paid_amt)
            ledger_data['outstanding_amount'] = amount - paid_amount
            ledger_data['paid_amount'] = paid_amount
        return ledger_data

def get_ledger_return_entry(comp,party_type,party,voucher_type,voucher_no):
    if voucher_no:
        ledger_entries = []
        ledger_data = []

        ledger_filters = {
            'company':comp,'party_type':party_type,'party':party,
            'against_voucher_type':voucher_type,'against_voucher_no':voucher_no,'delinked':0,
            'voucher_no':['!=',voucher_no],
            'voucher_type':['!=','Payment Entry']
        }
        
        ledger_entries = frappe.get_all("Payment Ledger Entry",filters=ledger_filters,order_by="posting_date ASC")
        if ledger_entries:
            for entry in ledger_entries:
                ledger_fields = ['voucher_type','voucher_no','posting_date','account','amount','amount_in_account_currency']
                pay_ledger_details = frappe.db.get_value(
                    "Payment Ledger Entry",entry.name,ledger_fields, as_dict=1
                )

                if pay_ledger_details.voucher_type=="Journal Entry" and frappe.db.get_value("Journal Entry",{
                    "name":pay_ledger_details.voucher_no,
                    "custom_linked_tds_invoice":['is',"not set"]
                    # "custom_linked_tds_invoice":['!=',voucher_no]
                },"is_system_generated") == 1:
                    jv_filters={
                        "parent":pay_ledger_details.voucher_no,
                        "reference_name":['!=',voucher_no]
                    }
                    jv_fields=[
                        "reference_type","reference_name", "parent",
                        "credit","credit_in_account_currency",
                        "debit","debit_in_account_currency"
                    ]
                    jv_child_details = frappe.get_value("Journal Entry Account",jv_filters,jv_fields, as_dict=1)
                    ledger_data.append({
                        'voucher_type':pay_ledger_details.voucher_type,
                        'voucher_no':jv_child_details.parent,
                        'posting_date':pay_ledger_details.posting_date,
                        'account':pay_ledger_details.account,
                        'amount':abs(jv_child_details.debit) if party_type=="Customer" else abs(jv_child_details.credit),
                        'amt_in_account_cur':abs(jv_child_details.debit_in_account_currency) if party_type=="Customer" else abs(jv_child_details.credit_in_account_currency),
                        'is_system_generated': 1
                    })
                elif pay_ledger_details.voucher_type=="Journal Entry" and frappe.db.get_value("Journal Entry",{
                    "name":pay_ledger_details.voucher_no,
                    "custom_linked_tds_invoice":voucher_no,
                },"is_system_generated") == 1:
                    ledger_data.append({
                        'voucher_type':pay_ledger_details.voucher_type,
                        'voucher_no':pay_ledger_details.voucher_no,
                        'posting_date':pay_ledger_details.posting_date,
                        'account':pay_ledger_details.account,
                        'amount':abs(pay_ledger_details.amount),
                        'amt_in_account_cur':abs(pay_ledger_details.amount_in_account_currency),
                        'is_system_generated': 1
                    })
                elif pay_ledger_details.voucher_type=="Journal Entry" and frappe.db.get_value("Journal Entry",{
                    "name":pay_ledger_details.voucher_no,
                },"is_system_generated") == 0:
                    ledger_data.append({
                        'voucher_type':pay_ledger_details.voucher_type,
                        'voucher_no':pay_ledger_details.voucher_no,
                        'posting_date':pay_ledger_details.posting_date,
                        'account':pay_ledger_details.account,
                        'amount':abs(pay_ledger_details.amount),
                        'amt_in_account_cur':abs(pay_ledger_details.amount_in_account_currency),
                        'is_system_generated': 0
                    })
                elif pay_ledger_details.voucher_type=="Purchase Invoice" and frappe.db.get_value("Purchase Invoice",{
                    "name":pay_ledger_details.voucher_no,"custom_hns_sub_transaction_mode":"Debit Note"
                },"update_outstanding_for_self") == 0:
                    ledger_data.append({
                        'voucher_type':pay_ledger_details.voucher_type,
                        'voucher_no':pay_ledger_details.voucher_no,
                        'posting_date':pay_ledger_details.posting_date,
                        'account':pay_ledger_details.account,
                        'amount':abs(pay_ledger_details.amount),
                        'amt_in_account_cur':abs(pay_ledger_details.amount_in_account_currency),
                        'is_system_generated': 0,
                        'custom_hns_sub_transaction_mode': "Debit Note"
                    }) 
                elif pay_ledger_details.voucher_type=="Sales Invoice" and frappe.db.get_value("Sales Invoice",{
                    "name":pay_ledger_details.voucher_no,"custom_hns_sub_transaction_mode":"Credit Note"
                },"update_outstanding_for_self") == 0:
                    ledger_data.append({
                        'voucher_type':pay_ledger_details.voucher_type,
                        'voucher_no':pay_ledger_details.voucher_no,
                        'posting_date':pay_ledger_details.posting_date,
                        'account':pay_ledger_details.account,
                        'amount':abs(pay_ledger_details.amount),
                        'amt_in_account_cur':abs(pay_ledger_details.amount_in_account_currency),
                        'is_system_generated': 0,
                        'custom_hns_sub_transaction_mode': "Credit Note"
                    })                                        

        return ledger_data

def get_accounting_ledger(company, doctype, docname):
    filters = frappe._dict(company=company, include_dimensions=1)
    doc = frappe.get_doc(doctype, docname)
    doc.run_method("before_gl_preview")

    gl_columns, gl_data = get_accounting_ledger_preview(doc, filters)

    frappe.db.rollback()

    # data = {"gl_columns": gl_columns, "gl_data": gl_data}
    column_names = [col["name"] for col in gl_columns]
    records = [
        dict(
            zip(
                column_names, 
                [value.strftime("%d-%m-%Y") if isinstance(value, date) else value for value in row]
            )
        )
        for row in gl_data
    ]

    return records


# 12-02-2025: code transfer from textile_trade to hns_commom
@frappe.whitelist()
def get_apd(fdate,tdate,party):
    sql=f"""
        select round(sum(prod)/sum(billamt)) apd from(
            select X0.*,(billamt*days) prod from(
                select T0.name,T0.posting_date,T0.rounded_total billamt,T1.*
                ,datediff(T1.rec_date,T0.posting_date) days
                from `tabSales Invoice` T0
                inner join (
                    select against_voucher_no,max(posting_date) rec_date
                    from `tabPayment Ledger Entry`
                    where 1=1
                    and against_voucher_type='Sales Invoice'
                    and against_voucher_no<>voucher_no
                    group by against_voucher_no
                ) T1 on T1.against_voucher_no=T0.name
                where customer='{party}'
                and T0.is_return=0
                and T0.docstatus=1
                and T0.posting_date between '{fdate}' and  '{tdate}'
            ) X0
        ) Y0
        """
    
    result=frappe.db.sql(sql)    

    return result[0][0] if result and result[0] else None

@frappe.whitelist()
def get_apd_purchase(fdate,tdate,party):
    sql=f"""
        select round(sum(prod)/sum(billamt)) apd from(
            select X0.*,(billamt*days) prod from(
                select T0.name,T0.posting_date,T0.rounded_total billamt,T1.*
                ,datediff(T1.rec_date,T0.posting_date) days
                from `tabPurchase Invoice` T0
                inner join (
                    select against_voucher_no,max(posting_date) rec_date
                    from `tabPayment Ledger Entry`
                    where 1=1
                    and against_voucher_type='Purchase Invoice'
                    and against_voucher_no<>voucher_no
                    group by against_voucher_no
                ) T1 on T1.against_voucher_no=T0.name
                where supplier='{party}'
                and T0.is_return=0
                and T0.docstatus=1
                and T0.posting_date between '{fdate}' and  '{tdate}'
            ) X0
        ) Y0
        """
    
    result=frappe.db.sql(sql)    

    return result[0][0] if result and result[0] else None

@frappe.whitelist()
def get_debit_note_amount(invoice_no,payment_type):
    sql=""
    if payment_type=="Pay":
        sql=f"""
            select sum(a.debit) Amount from `tabJournal Entry Account` a
            left join `tabJournal Entry` b on b.name=a.parent
            where  a.reference_name='{invoice_no}' and a.reference_type='Purchase Invoice' and b.voucher_type='Debit Note' and b.docstatus=1
            """
    else:
        sql=f"""
            select sum(a.credit) Amount from `tabJournal Entry Account` a
            left join `tabJournal Entry` b on b.name=a.parent
            where  a.reference_name='{invoice_no}' and a.reference_type='Sales Invoice' and b.voucher_type='Credit Note' and b.docstatus=1
            """
    # print("line 74",sql)
    result=frappe.db.sql(sql)    
    return result[0][0] if result and result[0] else None

@frappe.whitelist()
def get_cn_dn_amount(invoice_no,payment_type):
    sql=""
    tran_type=""
    if payment_type=="Pay":   
        tran_type="Purchase Invoice"
    else:
        tran_type="Sales Invoice"     
    #select sum(grand_total)
    sql=f"""
        select sum(debit+credit) amount,b.custom_hns_sub_transaction_mode mode
        from `tabJournal Entry Account` a
        left join `tab{tran_type}` b on a.reference_name=b.name
        where parent in(
                    select a.parent from `tabJournal Entry Account` a
                    left join `tabJournal Entry` b on b.name=a.parent
                    where  a.reference_name='{invoice_no}' and a.reference_type='{tran_type}'  and b.docstatus=1
                    )
        and b.custom_hns_sub_transaction_mode != 'invoice'
        group by b.custom_hns_sub_transaction_mode"""    

    #print("line 99",sql)
    result=frappe.db.sql(sql)    
    return result

@frappe.whitelist()
def get_total_paid_amount(invoice_no,date):
    sql=f"""
        select sum(allocated_amount) paid_amt
        from `tabPayment Entry Reference` a
        left join `tabPayment Entry` b on a.parent=b.name
        where reference_name='{invoice_no}' and b.docstatus=1 and b.posting_date<'{date}'
        """
    print("line 111: ",sql)
    
    result=frappe.db.sql(sql)    
    print("data ",result)
    return result[0][0] if result and result[0] else 0

@frappe.whitelist()
def unique_item_wise_field_Total(data: list,grplist: list,sumlist: list=None,minlist: list=None,maxlist: list=None):
    # {% set grplist = ['item_code','rate'] %}
    # {% set sumlist = ['amount'] %}
    # {% set minlist = ['hsn_code'] %}
    # {% set maxlist = ['gst_rate'] %}
    # {% set unique_item_data = unique_item_wise_field_Total(doc.items,grplist,sumlist,minlist,maxlist) %}    
    data.sort(key=attrgetter(*grplist))
    grouped_result = []
    for key,group in groupby(data, key=attrgetter(*grplist)):
        group_list = list(group)
        aggregated_entry = {field: getattr(group_list[0], field) for field in grplist}
        
        if sumlist:
            for field in sumlist:
                aggregated_entry[field] = sum(getattr(item, field) for item in group_list)

        if minlist:
            for field in minlist:
                aggregated_entry[field] = min(getattr(item, field) for item in group_list)

        if maxlist:
            for field in maxlist:
                aggregated_entry[field] = max(getattr(item, field) for item in group_list)              

        grouped_result.append(aggregated_entry)    
    return grouped_result

def gen_upi_link_qrcode(comp,amount,note,ref_id,payee_name=""):
    """ Get Upi Link QR Code    Add By Ashish Rathod Dt. 01-04-2025

    :param comp: Company Link Name
    :param amount: Pay Amount
    :param note: Pay Note
    :param ref_id: Pay Reference Number
    :param payee_name: payee_name(Optional)    
    """
    upi_id = frappe.db.get_value("Bank Account",{"is_company_account":1,"company":comp,"custom_upi_id":("is", "set")},"custom_upi_id")
    if upi_id:
        upi_link = f"upi://pay?pa={upi_id}&pn={payee_name}&am={amount}&cu=INR&tn={note}&tr={ref_id}"
    else:
        return ""
    return get_hns_qrcode(upi_link)

def textwrap_fill(text,width=50,break_long_words=False,break_on_hyphens=False):
    import textwrap
    
    wrapped = textwrap.fill(text, width=width, break_long_words=break_long_words, break_on_hyphens=break_on_hyphens)    
    
    return wrapped

@frappe.whitelist()
def hns_account_balance(
        account=None,
        date=None,
        party_type=None,
        party=None,
        company=None,
        in_account_currency=True,
        cost_center=None,
        ignore_account_permission=False,
        account_type=None,
        start_date=None,
    ):
    
    import erpnext.accounts.utils as util
    
    account_balance = util.get_balance_on(
        account=account,
        date=date,
        party_type=party_type,
        party=party,
        company=company,
        in_account_currency=in_account_currency,
        cost_center=cost_center,
        ignore_account_permission=ignore_account_permission,
        account_type=account_type,
        start_date=start_date,
    )
    return account_balance
    
    