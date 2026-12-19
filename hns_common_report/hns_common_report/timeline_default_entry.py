import frappe
from hns_common.custom_default_entry import default_entry

@frappe.whitelist()
def add_default_entry():
    alt_timeline1 = r"""{
        "doctype": "Hns Timeline Master",
        "doc_type": "Sales Order Item",
        "select_fields": "'Sales Order' act_doc,'A-Sales Order' typ,'Sales Order' Transaction,b.name document_id,b.transaction_date tr_date, date_format(b.transaction_date,'%d-%b-%y') fmt_date, (case when c.variant_of is null then a.item_name else c.variant_of end) item_name,  a.qty,a.amount,b.creation ,d.customer_name ,a.parent as so_no",
        "where_condition": "and b.docstatus=1 and c.is_stock_item = 1 and b.company in ({mfilt_company}) and (b.customer  = '{mfilt_cust}'  or d.custom_hns_party_group = '{mfilt_hns_party_grp}' ) and b.transaction_date>= '{mfilt_fdat}' and b.transaction_date<= '{mfilt_tdat}'"
    }"""
    default_entry("Hns Timeline Master", alt_timeline1, {"doc_type":"Sales Order Item"})
    
    alt_timeline2 = r"""{
        "doctype": "Hns Timeline Master",
        "doc_type": "Delivery Note Item",
        "select_fields": "'Delivery Note' act_doc,'B-Delivery Note' typ,'Delivery' Transaction,b.name document_id,b.posting_date tr_date, date_format(b.posting_date,'%d-%b-%y') fmt_date, (case when c.variant_of is null then a.item_name else c.variant_of end) item_name, a.qty,a.amount,b.creation,d.customer_name ,a.against_sales_order as so_no",
        "where_condition": "and b.docstatus=1 and c.is_stock_item = 1 and b.company in ({mfilt_company}) and (b.customer  = '{mfilt_cust}'  or d.custom_hns_party_group = '{mfilt_hns_party_grp}' ) and b.posting_date>= '{mfilt_fdat}' and b.posting_date<= '{mfilt_tdat}'"
    }"""
    default_entry("Hns Timeline Master", alt_timeline2, {"doc_type":"Delivery Note Item"})    

    alt_timeline3 = r"""{
        "doctype": "Hns Timeline Master",
        "doc_type": "Sales Invoice Item",
        "select_fields": "'Sales Invoice' act_doc,'C-Sales Invoice' typ,custom_hns_sub_transaction_mode Transaction,b.name document_id,b.posting_date tr_date,date_format(b.posting_date,'%d-%b-%y') fmt_date,(case when c.variant_of is null then a.item_name else c.variant_of end) item_name, a.qty,a.amount,b.creation ,d.customer_name,a.sales_order as so_no",
        "where_condition": "and b.docstatus=1 and c.is_stock_item = 1 and b.company in ({mfilt_company}) and (b.customer  = '{mfilt_cust}'  or d.custom_hns_party_group = '{mfilt_hns_party_grp}' ) and b.posting_date>= '{mfilt_fdat}' and b.posting_date<= '{mfilt_tdat}'"
    }"""
    default_entry("Hns Timeline Master", alt_timeline3, {"doc_type":"Sales Invoice Item"})
    
    alt_timeline4 = r"""{
        "doctype": "Hns Timeline Master",
        "doc_type": "Stock Entry Detail",
        "select_fields": "'Stock Entry' act_doc,'D-Stock Entry' typ,stock_entry_type Transaction,b.name document_id,b.posting_date po_date, date_format(b.posting_date,'%d-%b-%y') fmt_date,  (case when c.variant_of is null then a.item_name else c.variant_of end) item_name,a.qty,a.amount,b.creation,d.customer_name ,'' as so_no",
        "where_condition": "and b.docstatus=1 and c.is_stock_item = 1 and b.company in ({mfilt_company}) and (b.custom_party = '{mfilt_cust}'  or  d.custom_hns_party_group = '{mfilt_hns_party_grp}' ) and b.posting_date>= '{mfilt_fdat}' and b.posting_date<= '{mfilt_tdat}'"
    }"""
    default_entry("Hns Timeline Master", alt_timeline4, {"doc_type":"Stock Entry Detail"})
    
    alt_timeline5 = r"""{
        "doctype": "Hns Timeline Master",
        "doc_type": "Payment Entry",
        "select_fields": "'Payment' act_doc, 'E-Payment' typ, payment_type Transaction, b.name document_id, b.posting_date po_date,date_format(b.posting_date, '%d-%b-%y') fmt_date,'' item_name,0 qty, b.paid_amount,b.creation, d.customer_name, '' as so_no",
        "where_condition": "and b.docstatus=1 and b.company in ({mfilt_company}) and (b.party = '{mfilt_cust}'  or  d.custom_hns_party_group = '{mfilt_hns_party_grp}' ) and b.posting_date>= '{mfilt_fdat}' and b.posting_date<= '{mfilt_tdat}'"
    }"""
    default_entry("Hns Timeline Master", alt_timeline5, {"doc_type":"Payment Entry"})    