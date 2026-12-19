import frappe
from hns_common.custom_default_entry import default_entry

@frappe.whitelist()
def add_default_entry():
    ##### Customer : 360 Info : Hns Info Display Default Entry Start #####
    ##### All Transaction Detail Start ######
    cust_history_json = r"""{
        "apply_onload": 1,
        "apply_to": "Form",
        "background_color": "#dcedfc",
        "child_doctype": "",
        "code": "Customer-Form-custom_history-custom_html_display_15",
        "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-15 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-15 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color:var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-15 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-15 table tr:hover {background-color: #fff;}\n\n.hns-info-15 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-15 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\n.showicon{\n    display:none;\n}\n\n.hns-info-15 :hover .showicon{\n    display:block;\n}\n\n.hns-info-15 table tbody .hcol-2,\n.hns-info-15 table tbody .hcol-3,\n.hns-info-15 table tbody .hcol-4,\n.hns-info-15 table tbody .hcol-5,\n.hns-info-15 table tbody .hcol-6, \n.hns-info-15 table tbody .hcol-7,\n.hns-info-15 table tbody .hcol-8 {\n    text-align: right;\n    font-weight: 600;\n}",
        "data_query": "SELECT \r\n    'Sales Order' as Transaction,\r\n    COUNT(t1.name) as `No's`,\r\n    SUM(t1.total) as 'Gross Amount',\r\n    SUM(t1.grand_total) as 'Final Amount',\r\n    SUM(t1.total_qty) as Quantity,\r\n    SUM(t3.pnd_ord) as `Pending No's`,\r\n    ROUND(IFNULL(SUM(t2.pnd_qty),0),2) as 'Pending Qty',\r\n    SUM(t2.pnd_amt) as 'Pending Amount'\r\nFROM `tabSales Order` t1\r\nLEFT JOIN \r\n(\r\n    SELECT \r\n        parent,\r\n        IFNULL(SUM(qty-delivered_qty),0)pnd_qty,\r\n        SUM((qty-delivered_qty)*rate)pnd_amt,\r\n        SUM(delivered_qty)delivered_qty \r\n    FROM `tabSales Order Item`\r\n    WHERE docstatus=1\r\n    GROUP BY parent\r\n    HAVING SUM(qty-delivered_qty)>0\r\n)t2 on t1.name=t2.parent\r\nLEFT JOIN \r\n(\r\n    SELECT \r\n        COUNT(distinct parent)pnd_ord,\r\n        parent \r\n    FROM `tabSales Order Item`\r\n    WHERE docstatus=1\r\n    GROUP BY parent\r\n    HAVING SUM(qty-delivered_qty)>0\r\n)t3 on t1.name=t3.parent\r\nWHERE t1.docstatus=1\r\nAND t1.customer = '{customer}'\r\n\r\nUNION ALL\r\n\r\nSELECT \r\n    'Delivery Note' as Transactiocn,\r\n    COUNT(t1.name) as `No's`,\r\n    SUM(t1.total ) as 'Gross Amount',\r\n    SUM(t1.grand_total) as 'Final Amount',\r\n    SUM(t1.total_qty) as Quantity,\r\n    SUM(pnd_dn) as `Pending No's`,\r\n    ROUND(SUM(t2.pnd_qty),2) as 'Pending Quantity',\r\n    ROUND(SUM(t2.pnd_amt),2) as 'Pending Amount'\r\nFROM `tabDelivery Note` t1\r\nLEFT JOIN \r\n(\r\n    SELECT \r\n        t1.parent,\r\n        SUM(IFNULL(qty,0)-IFNULL(dnqty,0))pnd_qty,\r\n        SUM((IFNULL(qty,0)-IFNULL(dnqty,0))*rate)pnd_amt\r\n    FROM `tabDelivery Note Item` t1\r\n    LEFT JOIN \r\n    (\r\n        SELECT \r\n            dn_detail,\r\n            SUM(qty)dnqty \r\n        FROM `tabSales Invoice Item`\r\n        WHERE docstatus=1\r\n        GROUP BY dn_detail\r\n    )t2 on t2.dn_detail=t1.name\r\n    WHERE IFNULL(qty,0)-IFNULL(dnqty,0)>0\r\n    GROUP BY t1.parent          \r\n)t2 on t1.name=t2.parent\r\nLEFT JOIN \r\n(\r\n    SELECT \r\n        t1.parent,\r\n        COUNT( distinct parent) pnd_dn\r\n    FROM `tabDelivery Note Item` t1\r\n    LEFT JOIN \r\n    (\r\n        SELECT \r\n            dn_detail,\r\n            SUM(qty)dnqty \r\n        FROM `tabSales Invoice Item`\r\n        WHERE docstatus=1\r\n        GROUP BY dn_detail\r\n    )t2 on t2.dn_detail=t1.name\r\n    WHERE IFNULL(qty,0)-IFNULL(dnqty,0)>0\r\n    GROUP BY t1.parent          \r\n)t3 on t1.name=t3.parent\r\nWHERE t1.docstatus=1\r\nAND t1.customer='{customer}'\r\n\r\nUNION ALL\r\n\r\nSELECT\r\n    'Sales Invoice' as Transaction ,\r\n    COUNT(si.name) as `No's` ,\r\n    SUM(si.total) as 'Gross Amount',\r\n    SUM(si.grand_total) as 'Final Amount' , \r\n    SUM(si.total_qty) as Quantity ,\r\n    IFNULL(pnd_sos.pnd_ord , 0.00) as `Pending No's`,\r\n    '0' as 'Pending Quantity',\r\n    SUM(si.outstanding_amount) as 'Pending Amount'\r\n FROM `tabSales Invoice` as si\r\n LEFT JOIN \r\n (\r\n    SELECT\r\n        customer,\r\n        COUNT(name) as pnd_ord,\r\n        SUM(total_qty) as tot_pnd_qty \r\n    FROM `tabSales Invoice`\r\n    WHERE docstatus = 1 \r\n    AND customer = '{customer}' \r\n    AND outstanding_amount != 0 \r\n    AND is_return = 0\r\n) as pnd_sos on pnd_sos.customer = si.customer\r\nWHERE si.docstatus = 1\r\nAND is_return = 0\r\nAND si.customer = '{customer}'",
        "disable_save": 0,
        "display_field": "custom_html_display_15",
        "docevent": "Validate",
        "docstatus": 0,
        "doctype": "HNS Info Display",
        "document_type": "Customer",
        "enabled": 1,
        "event_field": "custom_history",
        "font_size": 13,
        "insert_after": "custom_history",
        "is_child": 0,
        "is_standard": 0,
        "json_base_parameter": "{\n        'customer':doc.name\n}",
        "message_type": "Message",
        "mode": "Information Display",
        "name": "Customer-Form-custom_history-custom_html_display_15"
    }"""
    default_entry("HNS Info Display", cust_history_json, {"name":"Customer-Form-custom_history-custom_html_display_15"})
    ##### All Transaction Detail End ######

    ##### Sales Order Detail Start ######
    cust_sorder_history = r"""{
        "apply_onload": 1,
        "apply_to": "Form",
        "background_color": "#dcedfc",
        "child_doctype": "",
        "code": "Customer-Form-custom_top_sales_order-custom_html_display_19",
        "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-19 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-19 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color:var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-19 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-19 table tr:hover {background-color: #fff;}\n\n.hns-info-19 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-19 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\n.showicon{\n    display:none;\n}\n\n.hns-info-19 :hover .showicon{\n    display:block;\n}\n\n.hns-info-19 table tbody .hcol-3, \n.hns-info-19 table tbody .hcol-4, \n.hns-info-19 table tbody .hcol-5 {\n    text-align: right;\n    font-weight: 600;\n}",
        "data_query": "SELECT \n    CONCAT('<a href=\"/app/sales-order/',name,'\">',name,'</a>') as 'Sales Order',\n    DATE_FORMAT(transaction_date, '%d-%m-%Y') as Date,\n    total_qty as Quantity,\n    total as 'Gross Amount',\n    grand_total as 'Final Amount',\n    status as Status\nFROM `tabSales Order`\nWHERE customer = '{customer}'\nAND docstatus=1\nORDER BY transaction_date DESC\nLIMIT {top_ord}",
        "disable_save": 0,
        "display_field": "custom_html_display_19",
        "docevent": "Validate",
        "docstatus": 0,
        "doctype": "HNS Info Display",
        "document_type": "Customer",
        "enabled": 1,
        "event_field": "custom_top_sales_order",
        "font_size": 13,
        "insert_after": "custom_top_sales_order",
        "is_child": 0,
        "is_standard": 0,
        "json_base_parameter": "{\n\"customer\":doc.name,\n\"top_ord\":doc.custom_top_sales_order\n}",
        "message_type": "Message",
        "mode": "Information Display",
        "name": "Customer-Form-custom_top_sales_order-custom_html_display_19"
    }"""
    default_entry("HNS Info Display", cust_sorder_history, {"name":"Customer-Form-custom_top_sales_order-custom_html_display_19"})
    ##### Sales Order Detail End ######

    ##### Delivery Note Detail Start ######
    cust_dnote_history = r"""{
        "apply_onload": 1,
        "apply_to": "Form",
        "background_color": "#dcedfc",
        "child_doctype": "",
        "code": "Customer-Form-custom_top_delivery_note-custom_html_display_20",
        "creation": "2025-02-06 14:45:16.839083",
        "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-20 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-20 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color:var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-20 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-20 table tr:hover {background-color: #fff;}\n\n.hns-info-20 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-20 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\n.showicon{\n    display:none;\n}\n\n.hns-info-20 :hover .showicon{\n    display:block;\n}\n.hns-info-20 table tbody .hcol-3, \n.hns-info-20 table tbody .hcol-4, \n.hns-info-20 table tbody .hcol-5 {\n    text-align: right;\n    font-weight: 600;\n}",
        "data_query": "SELECT  \n    CONCAT('<a href=\"/app/delivery-note/',name,'\">',name,'</a>') as 'Delivery Note',\n    DATE_FORMAT(posting_date, '%d-%m-%Y') as Date,\n    total_qty as Quantity,\n    total as 'Gross Amount',\n    grand_total as 'Final Amount',\n    status as Status\nFROM `tabDelivery Note`\nWHERE customer = '{customer}'\nAND docstatus=1\nORDER BY posting_date DESC\nLIMIT {top_ord}",
        "disable_save": 0,
        "display_field": "custom_html_display_20",
        "docevent": "Validate",
        "docstatus": 0,
        "doctype": "HNS Info Display",
        "document_type": "Customer",
        "enabled": 1,
        "event_field": "custom_top_delivery_note",
        "font_size": 13,
        "insert_after": "custom_top_delivery_note",
        "is_child": 0,
        "is_standard": 0,
        "json_base_parameter": "{\n\"customer\":doc.name,\n\"top_ord\":doc.custom_top_delivery_note\n}",
        "message_type": "Message",
        "mode": "Information Display",
        "name": "Customer-Form-custom_top_delivery_note-custom_html_display_20"
    }"""
    default_entry("HNS Info Display", cust_dnote_history, {"name":"Customer-Form-custom_top_delivery_note-custom_html_display_20"})
    ##### Delivery Note Detail End ######

    ##### Sales Invoice Detail Start ######
    cust_sinvoice_history = r"""{
        "apply_onload": 1,
        "apply_to": "Form",
        "background_color": "#dcedfc",
        "child_doctype": "",
        "code": "Customer-Form-custom_top_sales_invoice-custom_html_display_18",
        "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-18 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-18 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color:var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-18 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-18 table tr:hover {background-color: #fff;}\n\n.hns-info-18 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-18 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\n.showicon{\n    display:none;\n}\n\n.hns-info-18 :hover .showicon{\n    display:block;\n}\n\n.hns-info-18 table tbody .hcol-3, \n.hns-info-18 table tbody .hcol-4, \n.hns-info-18 table tbody .hcol-5 {\n    text-align: right;\n    font-weight: 600;\n}",
        "data_query": "SELECT  \n    CONCAT('<a href=\"/app/sales-invoice/',name,'\">',name,'</a>') as 'Sales Invoice',\n    DATE_FORMAT(posting_date, '%d-%m-%Y') as Date,\n    total_qty as Quantity,\n    total as 'Gross Amount',\n    grand_total as 'Final Amount',\n    status as Status \nFROM `tabSales Invoice`\nWHERE customer = '{customer}'\nAND docstatus=1\nORDER BY posting_date DESC\nLIMIT {top_ord}",
        "disable_save": 0,
        "display_field": "custom_html_display_18",
        "docevent": "Validate",
        "docstatus": 0,
        "doctype": "HNS Info Display",
        "document_type": "Customer",
        "enabled": 1,
        "event_field": "custom_top_sales_invoice",
        "font_size": 13,
        "insert_after": "custom_top_sales_invoice",
        "is_child": 0,
        "is_standard": 0,
        "json_base_parameter": "{\n\"customer\":doc.name,\n\"top_ord\":doc.custom_top_sales_invoice\n}",
        "message_type": "Message",
        "mode": "Information Display",
        "name": "Customer-Form-custom_top_sales_invoice-custom_html_display_18"
    }"""
    default_entry("HNS Info Display", cust_sinvoice_history, {"name":"Customer-Form-custom_top_sales_invoice-custom_html_display_18"})
    ##### Sales Invoice Detail End ######

    ##### Payment Entry Detail Start ######
    cust_payment_history = r"""{
        "apply_onload": 1,
        "apply_to": "Form",
        "background_color": "#dcedfc",
        "child_doctype": "",
        "code": "Customer-Form-custom_top_payment_entry-custom_html_display_17",
        "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-17 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-17 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color:var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-17 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-17 table tr:hover {background-color: #fff;}\n\n.hns-info-17 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-17 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\n.showicon{\n    display:none;\n}\n\n.hns-info-17 :hover .showicon{\n    display:block;\n}",
        "data_query": "SELECT\n    CONCAT('<a href=\"/app/payment-entry/',name,'\">',name,'</a>') as 'Payment Entry',\n    payment_type as 'Payment Type',\n    DATE_FORMAT(posting_date, '%d-%m-%Y') as Date,\n    paid_amount as 'Paid Amount',\n    status as Status\nFROM `tabPayment Entry`\nWHERE party= '{customer}'\nAND docstatus=1\nORDER BY posting_date DESC\nLIMIT {top_ord}",
        "disable_save": 0,
        "display_field": "custom_html_display_17",
        "docevent": "Validate",
        "docstatus": 0,
        "doctype": "HNS Info Display",
        "document_type": "Customer",
        "enabled": 1,
        "event_field": "custom_top_payment_entry",
        "font_size": 13,
        "insert_after": "custom_top_payment_entry",
        "is_child": 0,
        "is_standard": 0,
        "json_base_parameter": "{\n\"customer\":doc.name,\n\"top_ord\":doc.custom_top_payment_entry\n}",
        "message_type": "Message",
        "mode": "Information Display",
        "name": "Customer-Form-custom_top_payment_entry-custom_html_display_17"
    }"""
    default_entry("HNS Info Display", cust_payment_history, {"name":"Customer-Form-custom_top_payment_entry-custom_html_display_17"})
    ##### Payment Entry Detail End ######

    ##### Journal Entry Detail Start ######
    cust_journal_history = r"""{
        "apply_onload": 1,
        "apply_to": "Form",
        "background_color": "#dcedfc",
        "child_doctype": "",
        "code": "Customer-Form-custom_top_journal_entry-custom_html_display_16",
        "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-16 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-16 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color:var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-16 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-16 table tr:hover {background-color: #fff;}\n\n.hns-info-16 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-16 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\n.showicon{\n    display:none;\n}\n\n.hns-info-16 :hover .showicon{\n    display:block;\n}\n\n.hns-info-16 table tbody .hcol-3, \n.hns-info-16 table tbody .hcol-4 {\n    text-align: right;\n    font-weight: 600;\n}",
        "data_query": "SELECT\n    CONCAT('<a href=\"/app/journal-entry/',name,'\">',name,'</a>') as 'Journal Entry',\n    DATE_FORMAT(posting_date, '%d-%m-%Y') as Date,\n    total_debit as 'Debit Amount',\n    total_credit as 'Credit Amount',\n    IFNULL(custom_linked_tds_invoice_type, ' ') as 'Invoice Type',\n    IFNULL(custom_linked_tds_invoice,' ') as Name,\n    voucher_type as Type\nFROM `tabJournal Entry`\nWHERE pay_to_recd_from = '{customer}'\nAND docstatus=1\nORDER BY posting_date DESC\nLIMIT {top_ord}",
        "disable_save": 0,
        "display_field": "custom_html_display_16",
        "docevent": "Validate",
        "docstatus": 0,
        "doctype": "HNS Info Display",
        "document_type": "Customer",
        "enabled": 1,
        "event_field": "custom_top_journal_entry",
        "font_size": 13,
        "insert_after": "custom_top_journal_entry",
        "is_child": 0,
        "is_standard": 0,
        "json_base_parameter": "{\n\"customer\":doc.name,\n\"top_ord\":doc.custom_top_journal_entry\n}",
        "message_type": "Message",
        "mode": "Information Display",
        "name": "Customer-Form-custom_top_journal_entry-custom_html_display_16"
    }"""
    default_entry("HNS Info Display", cust_journal_history, {"name":"Customer-Form-custom_top_journal_entry-custom_html_display_16"})
    ##### Journal Entry Detail End ######
    ##### Customer : 360 Info : Hns Info Display Default Entry End #####