import frappe
from hns_common.custom_default_entry import default_entry

@frappe.whitelist()
def add_default_entry():
    ##### Item : 360 Info : Hns Info Display Default Entry Start #####
    ##### All Transaction Entry Detail Start ######
    itm_all_history_json = r"""{
            "apply_onload": 1,
            "apply_to": "Form",
            "background_color": "#dcedfc",
            "child_doctype": "",
            "code": "Item-Form-item_code-custom_html_display_4",
            "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-4 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-4 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color: var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-4 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-4 table tr:hover {background-color: #fff;}\n\n.hns-info-4 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-4 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\t\n.showicon{\n    display:none;\n}\n\n.hns-info-4 :hover .showicon{\n    display:block;\n}\n.hns-info-4 table tbody .hcol-2,\n.hns-info-4 table tbody .hcol-3,\n.hns-info-4 table tbody .hcol-4,\n.hns-info-4 table tbody .hcol-5,\n.hns-info-4 table tbody .hcol-6, \n.hns-info-4 table tbody .hcol-7,\n.hns-info-4 table tbody .hcol-8 {\n    text-align: right;\n    font-weight: 600;\n}",
            "data_query": "select  \r\n'Sales Order' as Transaction,\r\nIFNULL(count(name), 0) as `No's`, \r\nIFNULL(sum(base_net_rate), 0) as Rate, \r\nIFNULL(sum(qty), 0) as Quantity,          \r\nIFNULL(sum(base_amount), 0) as Gross_Amount,        \r\nIFNULL(sum(base_net_amount), 0) as Net_Amount\r\nfrom `tabSales Order Item`\r\nwhere item_code = '{item_name}'\r\n\r\nUNION ALL\r\n\r\nselect\r\n'Delivery Note' AS Transaction,\r\nIFNULL(COUNT(name), 0) AS `No's`,\r\nIFNULL(sum(base_net_rate), 0) as Rate,\r\nIFNULL(sum(qty), 0) as Quantity,\r\nIFNULL(sum(base_amount), 0) as Gross_Amount,\r\nIFNULL(sum(base_net_amount), 0) as Net_Amount\r\nfrom `tabDelivery Note Item`\r\nwhere item_code = '{item_name}'\r\n\r\nUNION ALL\r\n\r\nselect\r\n'Sales Invoice' AS Transaction,\r\nIFNULL(COUNT(name), 0) AS `No's`,\r\nIFNULL(sum(base_net_rate), 0) as Rate,\r\nIFNULL(sum(qty), 0) as Quantity,\r\nIFNULL(sum(base_amount), 0) as Gross_Amount,\r\nIFNULL(sum(base_net_amount), 0) as Net_Amount\r\nfrom `tabSales Invoice Item`\r\nwhere item_code = '{item_name}'\r\n\r\nUNION ALL\r\n\r\nselect  \r\n'Purchase Order' as Transaction,\r\nIFNULL(count(name), 0) as `No's`, \r\nIFNULL(sum(base_net_rate), 0) as Rate, \r\nIFNULL(sum(qty), 0) as Quantity,          \r\nIFNULL(sum(base_amount), 0) as Gross_Amount,        \r\nIFNULL(sum(base_net_amount), 0) as Net_Amount\r\nfrom `tabPurchase Order Item`\r\nwhere item_code = '{item_name}'\r\n\r\nUNION ALL\r\n\r\nselect\r\n'Purchase Receipt' AS Transaction,\r\nIFNULL(COUNT(name), 0) AS `No's`,\r\nIFNULL(sum(base_net_rate), 0) as Rate,\r\nIFNULL(sum(qty), 0) as Quantity,\r\nIFNULL(sum(base_amount), 0) as Gross_Amount,\r\nIFNULL(sum(base_net_amount), 0) as Net_Amount\r\nfrom `tabPurchase Receipt Item`\r\nwhere item_code = '{item_name}'\r\n\r\nUNION ALL\r\n\r\nselect\r\n'Purchase Invoice' AS Transaction,\r\nIFNULL(COUNT(name), 0) AS `No's`,\r\nIFNULL(sum(base_net_rate), 0) as Rate,\r\nIFNULL(sum(qty), 0) as Quantity,\r\nIFNULL(sum(base_amount), 0) as Gross_Amount,\r\nIFNULL(sum(base_net_amount), 0) as Net_Amount\r\nfrom `tabPurchase Invoice Item`\r\nwhere item_code = '{item_name}'",
            "disable_save": 0,
            "display_field": "custom_html_display_4",
            "docevent": "Validate",
            "docstatus": 0,
            "doctype": "HNS Info Display",
            "document_type": "Item",
            "enabled": 1,
            "event_field": "item_code",
            "font_size": 13,
            "idx": 0,
            "insert_after": "custom_history",
            "is_child": 0,
            "is_standard": 0,
            "json_base_parameter": "{\n\t\t\"item_name\":doc.name\n\t\t}",
            "message_type": "Message",
            "mode": "Information Display",
            "name": "Item-Form-item_code-custom_html_display_4"
            }"""
    default_entry("HNS Info Display", itm_all_history_json, {"name":"Item-Form-item_code-custom_html_display_4"})
    ##### All Transaction Entry Detail End ######
    
    ##### Sales Order History Detail Start ######
    itm_so_history_json = r"""{
            "apply_onload": 1,
            "apply_to": "Form",
            "background_color": "#dcedfc",
            "child_doctype": "",
            "code": "Item-Form-custom_top_sales_order-custom_html_display_6",
            "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-6 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-6 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color: var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-6 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-6 table tr:hover {background-color: #fff;}\n\n.hns-info-6 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-6 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\t\n.showicon{\n    display:none;\n}\n\n.hns-info-6 :hover .showicon{\n    display:block;\n}\n.hns-info-6 table tbody .hcol-3, \n.hns-info-6 table tbody .hcol-4, \n.hns-info-6 table tbody .hcol-5 {\n    text-align: right;\n    font-weight: 600;\n}",
            "data_query": "select \r\n    CONCAT('<a href=\"/app/sales-order/',t1.parent,'\">',t1.parent,'</a>') as `Sales Order`, \r\n    DATE_FORMAT(t2.transaction_date,'%d-%m-%Y') as Date,\r\n    t1.qty as Quantity,\r\n    t1.base_amount as Gross_Amount,\r\n    t1.base_net_amount as Final_Amount\r\n   from `tabSales Order Item`as t1\r\n   left join `tabSales Order` as t2 on t1.parent = t2.name\r\nwhere t1.item_code='{item_name}'\r\nAND t2.docstatus=1\r\nLIMIT {top_ord}",
            "disable_save": 0,
            "display_field": "custom_html_display_6",
            "docevent": "Validate",
            "docstatus": 0,
            "doctype": "HNS Info Display",
            "document_type": "Item",
            "enabled": 1,
            "event_field": "custom_top_sales_order",
            "font_size": 13,
            "idx": 0,
            "insert_after": "custom_top_sales_order",
            "is_child": 0,
            "is_standard": 0,
            "json_base_parameter": "{\n\"item_name\":doc.name,\n\"top_ord\":doc.custom_top_sales_order\n}",
            "message_type": "Message",
            "mode": "Information Display",
            "name": "Item-Form-custom_top_sales_order-custom_html_display_6"
            }"""
    default_entry("HNS Info Display", itm_so_history_json, {"name":"Item-Form-custom_top_sales_order-custom_html_display_6"})
    ##### Sales Order History Detail End ######
    
    ##### Delivery Note History Detail Start ######
    itm_dn_history_json = r"""{
            "apply_onload": 1,
            "apply_to": "Form",
            "background_color": "#dcedfc",
            "child_doctype": "",
            "code": "Item-Form-custom_top_delivery_note-custom_html_display_20",
            "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-20 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-20 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color: var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-20 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-20 table tr:hover {background-color: #fff;}\n\n.hns-info-20 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-20 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\t\n.showicon{\n    display:none;\n}\n\n.hns-info-20 :hover .showicon{\n    display:block;\n}\n.hns-info-20 table tbody .hcol-3, \n.hns-info-20 table tbody .hcol-4, \n.hns-info-20 table tbody .hcol-5 {\n    text-align: right;\n    font-weight: 600;\n}",
            "data_query": "select \r\n    CONCAT('<a href=\"/app/delivery-note/',parent,'\">',parent,'</a>') as `Delivery Note`,\r\n    DATE_FORMAT(t2.posting_date,'%d-%m-%Y') as Date,\r\n    t1.qty as Quantity,\r\n    t1.base_amount as Gross_Amount,\r\n    t1.base_net_amount as Final_Amount\r\nfrom `tabDelivery Note Item`as t1\r\nleft join `tabDelivery Note` as t2 ON t1.parent = t2.name\r\nwhere t1.item_code='{item_name}'\r\nAND t2.docstatus=1\r\nLIMIT {top_ord}\r\n\r\n",
            "disable_save": 0,
            "display_field": "custom_html_display_20",
            "docevent": "Validate",
            "docstatus": 0,
            "doctype": "HNS Info Display",
            "document_type": "Item",
            "enabled": 1,
            "event_field": "custom_top_delivery_note",
            "font_size": 13,
            "idx": 0,
            "insert_after": "custom_top_delivery_note",
            "is_child": 0,
            "is_standard": 0,
            "json_base_parameter": "{\n\"item_name\":doc.name,\n\"top_ord\":doc.custom_top_delivery_note\n}",
            "message_type": "Message",
            "mode": "Information Display",
            "name": "Item-Form-custom_top_delivery_note-custom_html_display_20"
            }"""
    default_entry("HNS Info Display", itm_dn_history_json, {"name":"Item-Form-custom_top_delivery_note-custom_html_display_20"})
    ##### Delivery Note History Detail End ######
    
    ##### Sales Invoice History Detail Start ######
    itm_si_history_json = r"""{
            "apply_onload": 1,
            "apply_to": "Form",
            "background_color": "#dcedfc",
            "child_doctype": "",
            "code": "Item-Form-custom_top_sales_invoice-custom_html_display_3",
            "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-3 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-3 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color: var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-3 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-3 table tr:hover {background-color: #fff;}\n\n.hns-info-3 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-3 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\t\n.showicon{\n    display:none;\n}\n\n.hns-info-3 :hover .showicon{\n    display:block;\n}\n.hns-info-3 table tbody .hcol-3, \n.hns-info-3 table tbody .hcol-4, \n.hns-info-3 table tbody .hcol-5 {\n    text-align: right;\n    font-weight: 600;\n}",
            "data_query": "select \r\n    CONCAT('<a href=\"/app/sales-invoice/',parent,'\">',parent,'</a>') as `Sales Invoice`,\r\n    DATE_FORMAT(t2.posting_date,'%d-%m-%Y') as Date,\r\n    t1.qty as Quantity,\r\n    t1.base_amount as Gross_Amount,\r\n    t1.base_net_amount as Final_Amount\r\nfrom `tabSales Invoice Item`as t1\r\nleft join `tabSales Invoice` as t2 ON t1.parent = t2.name\r\nwhere t1.item_code='{item_name}'\r\nAND t2.docstatus=1\r\nLIMIT {top_ord}",
            "disable_save": 0,
            "display_field": "custom_html_display_3",
            "docevent": "Validate",
            "docstatus": 0,
            "doctype": "HNS Info Display",
            "document_type": "Item",
            "enabled": 1,
            "event_field": "custom_top_sales_invoice",
            "font_size": 13,
            "idx": 0,
            "insert_after": "custom_top_sales_invoice",
            "is_child": 0,
            "is_standard": 0,
            "json_base_parameter": "{\n\"item_name\":doc.name,\n\"top_ord\":doc.custom_top_sales_invoice\n}",
            "message_type": "Message",
            "mode": "Information Display",
            "name": "Item-Form-custom_top_sales_invoice-custom_html_display_3"
            }"""
    default_entry("HNS Info Display", itm_si_history_json, {"name":"Item-Form-custom_top_sales_invoice-custom_html_display_3"})
    ##### Sales Invoice History Detail End ######
    
    ##### Purchase Order History Detail Start ######
    itm_po_history_json = r"""{
            "apply_onload": 1,
            "apply_to": "Form",
            "background_color": "#dcedfc",
            "child_doctype": "",
            "code": "Item-Form-custom_top_purchase_order-custom_html_display_8",
            "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-8 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-8 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color: var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-8 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-8 table tr:hover {background-color: #fff;}\n\n.hns-info-8 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-8 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\t\n.showicon{\n    display:none;\n}\n\n.hns-info-8 :hover .showicon{\n    display:block;\n}\n.hns-info-8 table tbody .hcol-3, \n.hns-info-8 table tbody .hcol-4, \n.hns-info-8 table tbody .hcol-5 {\n    text-align: right;\n    font-weight: 600;\n}",
            "data_query": "select \r\n    CONCAT('<a href=\"/app/purchase-order/',parent,'\">',parent,'</a>') as `Purchase Order`,\r\n    DATE_FORMAT(t2.transaction_date,'%d-%m-%Y') as Date,\r\n    t1.qty as Quantity,\r\n    t1.base_amount as Gross_Amount,\r\n    t1.base_net_amount as Final_Amount\r\n   from `tabPurchase Order Item`as t1\r\n   left join `tabPurchase Order` as t2 ON t1.parent = t2.name\r\nwhere t1.item_code='{item_name}'\r\nAND t2.docstatus=1\r\nLIMIT {top_ord}\r\n",
            "disable_save": 0,
            "display_field": "custom_html_display_8",
            "docevent": "Validate",
            "docstatus": 0,
            "doctype": "HNS Info Display",
            "document_type": "Item",
            "enabled": 1,
            "event_field": "custom_top_purchase_order",
            "font_size": 13,
            "idx": 1,
            "insert_after": "custom_top_purchase_order",
            "is_child": 0,
            "is_standard": 0,
            "json_base_parameter": "{\n\"item_name\":doc.name,\n\"top_ord\":doc.custom_top_purchase_order\n}",
            "message_type": "Message",
            "mode": "Information Display",
            "name": "Item-Form-custom_top_purchase_order-custom_html_display_8"
            }"""
    default_entry("HNS Info Display", itm_po_history_json, {"name":"Item-Form-custom_top_purchase_order-custom_html_display_8"})
    ##### Purchase Order History Detail End ######
    
    ##### Purchase Receipt History Detail Start ######
    itm_pr_history_json = r"""{
            "apply_onload": 1,
            "apply_to": "Form",
            "background_color": "#dcedfc",
            "child_doctype": "",
            "code": "Item-Form-custom_top_purchase_receipt_-custom_html_display_11",
            "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-11 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-11 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color: var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-11 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-11 table tr:hover {background-color: #fff;}\n\n.hns-info-11 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-11 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\t\n.showicon{\n    display:none;\n}\n\n.hns-info-11 :hover .showicon{\n    display:block;\n}\n.hns-info-11 table tbody .hcol-3, \n.hns-info-11 table tbody .hcol-4, \n.hns-info-11 table tbody .hcol-5 {\n    text-align: right;\n    font-weight: 600;\n}",
            "data_query": "select \r\n    CONCAT('<a href=\"/app/purchase-receipt/',parent,'\">',parent,'</a>') as `Purchase Receipt`,\r\n    DATE_FORMAT(t2.posting_date,'%d-%m-%Y') as Date,\r\n    t1.qty as Quantity,\r\n    t1.base_amount as Gross_Amount,\r\n    t1.base_net_amount as Final_Amount\r\n   from `tabPurchase Receipt Item`as t1\r\n   left join `tabPurchase Receipt` as t2 ON t1.parent = t2.name\r\nwhere t1.item_code='{item_name}'\r\nAND t2.docstatus=1\r\nLIMIT {top_ord}\r\n",
            "disable_save": 0,
            "display_field": "custom_html_display_11",
            "docevent": "Validate",
            "docstatus": 0,
            "doctype": "HNS Info Display",
            "document_type": "Item",
            "enabled": 1,
            "event_field": "custom_top_purchase_receipt_",
            "font_size": 13,
            "idx": 0,
            "insert_after": "custom_top_purchase_receipt_",
            "is_child": 0,
            "is_standard": 0,
            "json_base_parameter": "{\n\"item_name\":doc.name,\n\"top_ord\":doc.custom_top_purchase_receipt_\n}",
            "message_type": "Message",
            "mode": "Information Display",
            "name": "Item-Form-custom_top_purchase_receipt_-custom_html_display_11"
            }"""
    default_entry("HNS Info Display", itm_pr_history_json, {"name":"Item-Form-custom_top_purchase_receipt_-custom_html_display_11"})
    ##### Purchase Receipt History Detail End ######
    
    ##### Purchase Invoice History Detail Start ######
    itm_pi_history_json = r"""{
            "apply_onload": 1,
            "apply_to": "Form",
            "background_color": "#dcedfc",
            "child_doctype": "",
            "code": "Item-Form-custom_top_purchase_invoice-custom_html_display_16",
            "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-16 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-16 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color: var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-16 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-16 table tr:hover {background-color: #fff;}\n\n.hns-info-16 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-16 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\t\n.showicon{\n    display:none;\n}\n\n.hns-info-16 :hover .showicon{\n    display:block;\n}\n.hns-info-16 table tbody .hcol-3, \n.hns-info-16 table tbody .hcol-4, \n.hns-info-16 table tbody .hcol-5 {\n    text-align: right;\n    font-weight: 600;\n}",
            "data_query": "select \r\n     CONCAT('<a href=\"/app/purchase-invoice/',parent,'\">',parent,'</a>') as `Purchase Invoice`,\r\n    DATE_FORMAT(t2.posting_date,'%d-%m-%Y') as Date,\r\n    t1.qty as Quantity,\r\n    t1.base_amount as Gross_Amount,\r\n    t1.base_net_amount as Final_Amount\r\n   from `tabPurchase Invoice Item`as t1\r\n   left join `tabPurchase Invoice` as t2 ON t1.parent = t2.name\r\nwhere t1.item_code='{item_name}'\r\nAND t2.docstatus=1\r\nLIMIT {top_ord}\r\n",
            "disable_save": 0,
            "display_field": "custom_html_display_16",
            "docevent": "Validate",
            "docstatus": 0,
            "doctype": "HNS Info Display",
            "document_type": "Item",
            "enabled": 1,
            "event_field": "custom_top_purchase_invoice",
            "font_size": 13,
            "idx": 0,
            "insert_after": "custom_top_purchase_invoice",
            "is_child": 0,
            "is_standard": 0,
            "json_base_parameter": "{\n\"item_name\":doc.name,\n\"top_ord\":doc.custom_top_purchase_invoice\n}",
            "message_type": "Message",
            "mode": "Information Display",
            "name": "Item-Form-custom_top_purchase_invoice-custom_html_display_16"
            }"""
    default_entry("HNS Info Display", itm_pi_history_json, {"name":"Item-Form-custom_top_purchase_invoice-custom_html_display_16"})
    ##### Purchase Invoice History Detail End ######
    
    ##### Stock Entry History Detail Start ######
    itm_se_history_json = r"""{
            "apply_onload": 0,
            "apply_to": "Form",
            "background_color": "#dcedfc",
            "child_doctype": "",
            "code": "Item-Form-custom_top_stock_entry-custom_html_display_15",
            "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-15 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-15 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color: var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-15 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-15 table tr:hover {background-color: #fff;}\n\n.hns-info-15 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-15 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\t\n.showicon{\n    display:none;\n}\n\n.hns-info-15 :hover .showicon{\n    display:block;\n}\n.hns-info-15 table tbody .hcol-3, \n.hns-info-15 table tbody .hcol-4, \n.hns-info-15 table tbody .hcol-5 {\n    text-align: right;\n    font-weight: 600;\n}",
            "data_query": "select \r\n    CONCAT('<a href=\"/app/stock-entry/',parent,'\">',parent,'</a>') as `Stock Entry`,\r\n    DATE_FORMAT(t2.posting_date,'%d-%m-%Y') as Date,\r\n    t1.qty as Quantity,\r\n    t1.basic_rate as Rate,\r\n    t1.basic_amount as Final_Amount\r\n   from `tabStock Entry Detail`as t1\r\n   left join `tabStock Entry` as t2 ON t1.parent = t2.name\r\nwhere t1.item_code='{item_name}'\r\nAND t2.docstatus=1\r\nLIMIT {top_ord}\r\n\r\n\r\n\r\n",
            "disable_save": 0,
            "display_field": "custom_html_display_15",
            "docevent": "Validate",
            "docstatus": 0,
            "doctype": "HNS Info Display",
            "document_type": "Item",
            "enabled": 1,
            "event_field": "custom_top_stock_entry",
            "font_size": 13,
            "idx": 1,
            "insert_after": "custom_top_stock_entry",
            "is_child": 0,
            "is_standard": 0,
            "json_base_parameter": "{\n\"item_name\":doc.name,\n\"top_ord\":doc.custom_top_stock_entry\n}",
            "message_type": "Message",
            "mode": "Information Display",
            "name": "Item-Form-custom_top_stock_entry-custom_html_display_15"
            }"""
    default_entry("HNS Info Display", itm_se_history_json, {"name":"Item-Form-custom_top_stock_entry-custom_html_display_15"})
    ##### Stock Entry History Detail End ######
    ##### Item : 360 Info : Hns Info Display Default Entry End #####