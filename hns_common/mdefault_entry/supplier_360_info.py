import frappe
from hns_common.custom_default_entry import default_entry

@frappe.whitelist()
def add_default_entry():
    ##### Supplier : 360 Info : Hns Info Display Default Entry Start #####
    ##### All Transaction Detail Start ######
    sup_history_json = r"""{
            "apply_onload": 1,
            "apply_to": "Form",
            "background_color": "#dcedfc",
            "child_doctype": "",
            "child_field": "supplier_name",
            "code": "Supplier-Form-custom_history-custom_html_display_14",
            "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-14 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-14 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color:var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-14 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-14 table tr:hover {background-color: #fff;}\n\n.hns-info-14 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-14 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\n.showicon{\n    display:none;\n}\n\n.hns-info-14 :hover .showicon{\n    display:block;\n}\n\n.hns-info-14 table tbody .hcol-2,\n.hns-info-14 table tbody .hcol-3,\n.hns-info-14 table tbody .hcol-4,\n.hns-info-14 table tbody .hcol-5,\n.hns-info-14 table tbody .hcol-6, \n.hns-info-14 table tbody .hcol-7,\n.hns-info-14 table tbody .hcol-8 {\n    text-align: right;\n    font-weight: 600;\n}",
            "data_query": "SELECT \r\n    'Purchase Order' as Transaction,\r\n    COUNT(t1.name) as `No's`,\r\n    SUM(t1.total) as 'Gross Amount',\r\n    SUM(t1.grand_total) as 'Final Amount',\r\n    SUM(t1.total_qty) as Quantity,\r\n    SUM(t3.pnd_ord) as `Pending No's`,\r\n    ROUND(IFNULL(SUM(t2.pnd_qty),0),2) as 'Pending Qty',\r\n    SUM(t2.pnd_amt) as 'Pending Amount'\r\nFROM `tabPurchase Order` t1\r\nLEFT JOIN \r\n(\r\n    SELECT \r\n        parent,\r\n        IFNULL(SUM(qty-received_qty),0)pnd_qty,\r\n        SUM((qty-received_qty)*rate)pnd_amt,\r\n        SUM(received_qty)received_qty \r\n    FROM `tabPurchase Order Item`\r\n    WHERE docstatus=1\r\n    GROUP BY parent\r\n    HAVING SUM(qty-received_qty)>0\r\n)t2 on t1.name=t2.parent\r\nLEFT JOIN \r\n(\r\n    SELECT \r\n        COUNT(distinct parent)pnd_ord,\r\n        parent \r\n    FROM `tabPurchase Order Item`\r\n    WHERE docstatus=1\r\n    GROUP BY parent\r\n    HAVING SUM(qty-received_qty)>0\r\n)t3 on t1.name=t3.parent\r\nWHERE t1.docstatus=1\r\nAND t1.supplier = '{supplier}'\r\n\r\nUNION ALL\r\n\r\nSELECT \r\n    'Purchase Receipt' as Transactiocn,\r\n    COUNT(t1.name) as `No's`,\r\n    SUM(t1.total ) as 'Gross Amount',\r\n    SUM(t1.grand_total) as 'Final Amount',\r\n    SUM(t1.total_qty) as Quantity,\r\n    SUM(pnd_dn) as `Pending No's`,\r\n    ROUND(SUM(t2.pnd_qty),2) as 'Pending Quantity',\r\n    ROUND(SUM(t2.pnd_amt),2) as 'Pending Amount'\r\nFROM `tabPurchase Receipt` t1\r\nLEFT JOIN \r\n(\r\n    SELECT \r\n        t1.parent,\r\n        SUM(IFNULL(qty,0)-IFNULL(dnqty,0))pnd_qty,\r\n        SUM((IFNULL(qty,0)-IFNULL(dnqty,0))*rate)pnd_amt\r\n    FROM `tabPurchase Receipt Item` t1\r\n    LEFT JOIN \r\n    (\r\n        SELECT \r\n            pr_detail,\r\n            SUM(qty)dnqty \r\n        FROM `tabPurchase Invoice Item`\r\n        WHERE docstatus=1\r\n        GROUP BY pr_detail\r\n    )t2 on t2.pr_detail=t1.name\r\n    WHERE IFNULL(qty,0)-IFNULL(dnqty,0)>0\r\n    GROUP BY t1.parent          \r\n)t2 on t1.name=t2.parent\r\nLEFT JOIN \r\n(\r\n    SELECT \r\n        t1.parent,\r\n        COUNT( distinct parent) pnd_dn\r\n    FROM `tabPurchase Receipt Item` t1\r\n    LEFT JOIN \r\n    (\r\n        SELECT \r\n            pr_detail,\r\n            SUM(qty)dnqty \r\n        FROM `tabPurchase Invoice Item`\r\n        WHERE docstatus=1\r\n        GROUP BY pr_detail\r\n    )t2 on t2.pr_detail=t1.name\r\n    WHERE IFNULL(qty,0)-IFNULL(dnqty,0)>0\r\n    GROUP BY t1.parent          \r\n)t3 on t1.name=t3.parent\r\nWHERE t1.docstatus=1\r\nAND t1.supplier='{supplier}' \r\n\r\nUNION ALL\r\n\r\nSELECT\r\n    'Purchase Invoice' as Transaction ,\r\n    COUNT(si.name) as `No's` ,\r\n    SUM(si.total) as 'Gross Amount',\r\n    SUM(si.grand_total) as 'Final Amount' , \r\n    SUM(si.total_qty) as Quantity ,\r\n    IFNULL(pnd_sos.pnd_ord , 0.00) as `Pending No's`,\r\n    '0' as 'Pending Quantity',\r\n    SUM(si.outstanding_amount) as 'Pending Amount'\r\n FROM `tabPurchase Invoice` as si\r\n LEFT JOIN \r\n (\r\n    SELECT\r\n        supplier,\r\n        COUNT(name) as pnd_ord,\r\n        SUM(total_qty) as tot_pnd_qty \r\n    FROM `tabPurchase Invoice`\r\n    WHERE docstatus = 1 \r\n    AND supplier = '{supplier}' \r\n    AND outstanding_amount != 0 \r\n    AND is_return = 0\r\n) as pnd_sos on pnd_sos.supplier = si.supplier\r\nWHERE si.docstatus = 1\r\nAND is_return = 0\r\nAND si.supplier = '{supplier}'",
            "disable_save": 0,
            "display_field": "custom_html_display_14",
            "docevent": "Validate",
            "docstatus": 0,
            "doctype": "HNS Info Display",
            "document_type": "Supplier",
            "enabled": 1,
            "event_field": "custom_history",
            "font_size": 13,
            "idx": 0,
            "insert_after": "custom_history",
            "is_child": 0,
            "is_standard": 0,
            "json_base_parameter": "{\n        'supplier':doc.name\n}",
            "message_type": "Message",
            "mode": "Information Display",
            "name": "Supplier-Form-custom_history-custom_html_display_14"
            }"""
    default_entry("HNS Info Display", sup_history_json, {"name":"Supplier-Form-custom_history-custom_html_display_14"})
    ##### All Transaction Detail End ######
    
    ##### Purchase Order Detail Start ######
    sup_po_history_json = r"""{
            "apply_onload": 1,
            "apply_to": "Form",
            "background_color": "#dcedfc",
            "child_doctype": "",
            "code": "Supplier-Form-custom_purchase_order_history-custom_html_display_13",
            "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-13 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-13 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color:var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-13 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-13 table tr:hover {background-color: #fff;}\n\n.hns-info-13 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-13 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\n.showicon{\n    display:none;\n}\n\n.hns-info-13 :hover .showicon{\n    display:block;\n}\n\n.hns-info-13 table tbody .hcol-3, \n.hns-info-13 table tbody .hcol-4, \n.hns-info-13 table tbody .hcol-5 {\n    text-align: right;\n    font-weight: 600;\n}",
            "data_query": "SELECT \n    CONCAT('<a href=\"/app/purchase-order/',name,'\">',name,'</a>') as 'Purchase Order',\n    DATE_FORMAT(transaction_date, '%d-%m-%Y') as Date,\n    total_qty as Quantity,\n    total as 'Gross Amount',\n    grand_total as 'Final Amount',\n    status as Status\nFROM `tabPurchase Order`\nWHERE supplier = '{supplier}'\nAND docstatus=1\nORDER BY transaction_date DESC\nLIMIT {top_ord}",
            "disable_save": 0,
            "display_field": "custom_html_display_13",
            "docevent": "Validate",
            "docstatus": 0,
            "doctype": "HNS Info Display",
            "document_type": "Supplier",
            "enabled": 1,
            "event_field": "custom_purchase_order_history",
            "font_size": 13,
            "idx": 0,
            "insert_after": "custom_purchase_order_history",
            "is_child": 0,
            "is_standard": 0,
            "json_base_parameter": "{\n\"supplier\":doc.name,\n\"top_ord\":doc.custom_purchase_order_history\n}",
            "message_type": "Message",
            "mode": "Information Display",
            "name": "Supplier-Form-custom_purchase_order_history-custom_html_display_13"
            }"""
    default_entry("HNS Info Display", sup_po_history_json, {"name":"Supplier-Form-custom_purchase_order_history-custom_html_display_13"})
    ##### Purchase Order Detail End ######
        
    ##### Purchase Receipt Detail Start ######
    sup_pr_history_json = r"""{
            "apply_onload": 1,
            "apply_to": "Form",
            "background_color": "#dcedfc",
            "child_doctype": "",
            "child_field": "supplier_name",
            "code": "Supplier-Form-custom_purchase_receipt_history-custom_html_display_12",
            "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-12 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-12 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color: var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-12 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-12 table tr:hover {background-color: #fff;}\n\n.hns-info-12 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-12 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\t\n.showicon{\n    display:none;\n}\n\n.hns-info-12 :hover .showicon{\n    display:block;\n}",
            "data_query": "SELECT  \n    CONCAT('<a href=\"/app/purchase-receipt/',name,'\">',name,'</a>') as 'Purchase Receipt',\n    DATE_FORMAT(posting_date, '%d-%m-%Y') as Date,\n    total_qty as Quantity,\n    total as 'Gross Amount',\n    grand_total as 'Final Amount',\n    status as Status\nFROM `tabPurchase Receipt`\nWHERE supplier = '{supplier}'\nAND docstatus=1\nORDER BY posting_date DESC\nLIMIT {top_ord}",
            "disable_save": 0,
            "display_field": "custom_html_display_12",
            "docevent": "Validate",
            "docstatus": 0,
            "doctype": "HNS Info Display",
            "document_type": "Supplier",
            "enabled": 1,
            "event_field": "custom_purchase_receipt_history",
            "font_size": 13,
            "idx": 0,
            "insert_after": "custom_purchase_receipt_history",
            "is_child": 0,
            "is_standard": 0,
            "json_base_parameter": "{\n\"supplier\":doc.name,\n\"top_ord\":doc.custom_purchase_receipt_history\n}",
            "message_type": "Message",
            "mode": "Information Display",
            "name": "Supplier-Form-custom_purchase_receipt_history-custom_html_display_12"
            }"""
    default_entry("HNS Info Display", sup_pr_history_json, {"name":"Supplier-Form-custom_purchase_receipt_history-custom_html_display_12"})
    ##### Purchase Receipt Detail End ######
    
    ##### Purchase Invoice Detail Start ######
    sup_pi_history_json = r"""{
            "apply_onload": 1,
            "apply_to": "Form",
            "background_color": "#dcedfc",
            "child_doctype": "",
            "child_field": "supplier_name",
            "code": "Supplier-Form-custom_purchase_invoice_history-custom_html_display_12",
            "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-11 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-11 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color: var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-11 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-11 table tr:hover {background-color: #fff;}\n\n.hns-info-11 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-11 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\t\n.showicon{\n    display:none;\n}\n\n.hns-info-11 :hover .showicon{\n    display:block;\n}",
            "data_query": "SELECT  \n    CONCAT('<a href=\"/app/purchase-invoice/',name,'\">',name,'</a>') as 'Purchase Invoice',\n    DATE_FORMAT(posting_date, '%d-%m-%Y') as Date,\n    total_qty as Quantity,\n    total as 'Gross Amount',\n    grand_total as 'Final Amount',\n    status as Status \nFROM `tabPurchase Invoice`\nWHERE supplier = '{supplier}'\nAND docstatus=1\nORDER BY posting_date DESC\nLIMIT {top_ord}",
            "disable_save": 0,
            "display_field": "custom_html_display_11",
            "docevent": "Validate",
            "docstatus": 0,
            "doctype": "HNS Info Display",
            "document_type": "Supplier",
            "enabled": 1,
            "event_field": "custom_purchase_invoice_history",
            "font_size": 13,
            "idx": 0,
            "insert_after": "custom_purchase_invoice_history",
            "is_child": 0,
            "is_standard": 0,
            "json_base_parameter": "{\n\"supplier\":doc.name,\n\"top_ord\":doc.custom_purchase_invoice_history\n}",
            "message_type": "Message",
            "mode": "Information Display",
            "name": "Supplier-Form-custom_purchase_invoice_history-custom_html_display_12"

            }"""
    default_entry("HNS Info Display", sup_pi_history_json, {"name":"Supplier-Form-custom_purchase_invoice_history-custom_html_display_12"})
    ##### Purchase Invoice Detail End ######
    
    ##### Payment Entry Detail Start ######
    sup_payment_history_json = r"""{
            "apply_onload": 1,
            "apply_to": "Form",
            "background_color": "#dcedfc",
            "child_doctype": "",
            "child_field": "supplier_name",
            "code": "Supplier-Form-custom_payment_entry_history-custom_html_display_10",
            "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-10 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-10 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color: var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-10 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-10 table tr:hover {background-color: #fff;}\n\n.hns-info-10 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-10 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\t\n.showicon{\n    display:none;\n}\n\n.hns-info-10 :hover .showicon{\n    display:block;\n}",
            "data_query": "SELECT\n    CONCAT('<a href=\"/app/payment-entry/',name,'\">',name,'</a>') as 'Payment Entry',\n    payment_type as 'Payment Type',\n    DATE_FORMAT(posting_date, '%d-%m-%Y') as Date,\n    paid_amount as 'Paid Amount',\n    status as Status\nFROM `tabPayment Entry`\nWHERE party= '{supplier}'\nAND docstatus=1\nORDER BY posting_date DESC\nLIMIT {top_ord}",
            "disable_save": 0,
            "display_field": "custom_html_display_10",
            "docevent": "Validate",
            "docstatus": 0,
            "doctype": "HNS Info Display",
            "document_type": "Supplier",
            "enabled": 1,
            "event_field": "custom_payment_entry_history",
            "font_size": 13,
            "idx": 0,
            "insert_after": "custom_payment_entry_history",
            "is_child": 0,
            "is_standard": 0,
            "json_base_parameter": "{\n\"supplier\":doc.name,\n\"top_ord\":doc.custom_payment_entry_history\n}",
            "message_type": "Message",
            "mode": "Information Display",
            "name": "Supplier-Form-custom_payment_entry_history-custom_html_display_10"
            }"""
    default_entry("HNS Info Display", sup_payment_history_json, {"name":"Supplier-Form-custom_payment_entry_history-custom_html_display_10"})
    ##### Payment Entry Detail End ######
    
    ##### Journal Entry Detail Start ######
    sup_journal_history_json = r"""{
            "apply_onload": 1,
            "apply_to": "Form",
            "background_color": "#dcedfc",
            "child_doctype": "",
            "child_field": "supplier_name",
            "code": "Supplier-Form-custom_journal_entry_history-custom_html_display_10",
            "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-9 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-9 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color: var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-9 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-9 table tr:hover {background-color: #fff;}\n\n.hns-info-9 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-9 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\t\n.showicon{\n    display:none;\n}\n\n.hns-info-9 :hover .showicon{\n    display:block;\n}",
            "data_query": "SELECT\n    CONCAT('<a href=\"/app/journal-entry/',name,'\">',name,'</a>') as 'Journal Entry',\n    DATE_FORMAT(posting_date, '%d-%m-%Y') as Date,\n    total_debit as 'Debit Amount',\n    total_credit as 'Credit Amount',\n    IFNULL(custom_linked_tds_invoice_type, ' ') as 'Invoice Type',\n    IFNULL(custom_linked_tds_invoice,' ') as Name,\n    voucher_type as Type\nFROM `tabJournal Entry`\nWHERE pay_to_recd_from = '{supplier}'\nAND docstatus=1\nORDER BY posting_date DESC\nLIMIT {top_ord}",
            "disable_save": 0,
            "display_field": "custom_html_display_9",
            "docevent": "Validate",
            "docstatus": 0,
            "doctype": "HNS Info Display",
            "document_type": "Supplier",
            "enabled": 1,
            "event_field": "custom_journal_entry_history",
            "font_size": 13,
            "idx": 0,
            "insert_after": "custom_journal_entry_history",
            "is_child": 0,
            "is_standard": 0,
            "json_base_parameter": "{\n\"supplier\":doc.name,\n\"top_ord\":doc.custom_journal_entry_history\n}",
            "message_type": "Message",
            "mode": "Information Display",
            "name": "Supplier-Form-custom_journal_entry_history-custom_html_display_10"
            }"""
    default_entry("HNS Info Display", sup_journal_history_json, {"name":"Supplier-Form-custom_journal_entry_history-custom_html_display_10"})
    ##### Journal Entry Detail End ######
    ##### Supplier : 360 Info : Hns Info Display Default Entry End #####