import frappe
from hns_common.custom_default_entry import default_entry

@frappe.whitelist()
def add_default_entry():
    ##### Item : Hns Info Display Default Entry Start #####
    item_json = r"""{
        "apply_onload": 0,
        "apply_to": "Form",
        "background_color": "#dcedfc",
        "child_doctype": "",
        "code": "Item-Form-item_code-custom_html_display_1",
        "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-1 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-1 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color:var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-1 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-1 table tr:hover {background-color: #fff;}\n\n.hns-info-1 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-1 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\n.showicon{\n    display:none;\n}\n\n.hns-info-1 :hover .showicon{\n    display:block;\n}",
        "data_query": "SELECT \n    item_code as 'Item Code',\n    item_name as 'Item Name',\n    item_group as 'Item Group' \nFROM `tabItem` \nWHERE item_code LIKE %s \nORDER BY item_code DESC \nLIMIT 10",
        "disable_save": 0,
        "display_field": "custom_html_display_1",
        "docevent": "Validate",
        "docstatus": 0,
        "doctype": "HNS Info Display",
        "document_type": "Item",
        "enabled": 1,
        "event_field": "item_code",
        "font_size": 13,
        "insert_after": "item_name",
        "is_child": 0,
        "is_standard": 1,
        "message_type": "Message",
        "mode": "Information Display",
        "name": "Item-Form-item_code-custom_html_display_1"
    }"""
    default_entry("HNS Info Display", item_json, {"apply_to":"Form", "enabled": 1, "name":"Item-Form-item_code-custom_html_display_1"})
    ##### Item : Hns Info Display Default Entry End #####

    ##### Employee : Hns Info Display Default Entry Start #####
    emp_json = r"""{
        "apply_onload": 0,
        "apply_to": "Form",
        "background_color": "#dcedfc",
        "child_doctype": "",
        "code": "Employee-Form-first_name-custom_html_display_1",
        "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-1 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-1 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color:var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-1 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-1 table tr:hover {background-color: #fff;}\n\n.hns-info-1 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-1 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\n.showicon{\n    display:none;\n}\n\n.hns-info-1 :hover .showicon{\n    display:block;\n}",
        "data_query": "SELECT \n    first_name as 'First Name',\n    employee_name as 'Full Name',\n    gender as 'Gender',\n    date_of_birth as 'Birth Date'\nFROM `tabEmployee`\nWHERE first_name LIKE %s\nORDER BY first_name DESC\nLIMIT 10",
        "disable_save": 0,
        "display_field": "custom_html_display_1",
        "docevent": "Validate",
        "docstatus": 0,
        "doctype": "HNS Info Display",
        "document_type": "Employee",
        "enabled": 1,
        "event_field": "first_name",
        "font_size": 13,
        "insert_after": "first_name",
        "is_child": 0,
        "is_standard": 1,
        "message_type": "Message",
        "mode": "Information Display",
        "name": "Employee-Form-first_name-custom_html_display_1"
    }"""
    default_entry("HNS Info Display", emp_json, {"name":"Employee-Form-first_name-custom_html_display_1"})
    ##### Employee : Hns Info Display Default Entry End #####

    ##### Supplier : Hns Info Display Default Entry Start #####
    supp_json = r"""{
        "apply_onload": 0,
        "apply_to": "Form",
        "background_color": "#dcedfc",
        "child_doctype": "",
        "code": "Supplier-Form-supplier_name-custom_html_display_1",
        "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-1 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-1 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color:var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-1 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-1 table tr:hover {background-color: #fff;}\n\n.hns-info-1 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-1 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\n.showicon{\n    display:none;\n}\n\n.hns-info-1 :hover .showicon{\n    display:block;\n}",
        "data_query": "SELECT \n    supplier_name AS 'Supplier Name',\n    supplier_group AS 'Supplier Group' \nFROM `tabSupplier` \nWHERE SOUNDEX(supplier_name) LIKE CONCAT(TRIM(TRAILING '0' FROM SOUNDEX(%s)), '%%') \nORDER BY name DESC\nLIMIT 10",
        "disable_save": 0,
        "display_field": "custom_html_display_1",
        "docevent": "Validate",
        "docstatus": 0,
        "doctype": "HNS Info Display",
        "document_type": "Supplier",
        "enabled": 1,
        "event_field": "supplier_name",
        "font_size": 13,
        "insert_after": "supplier_name",
        "is_child": 0,
        "is_standard": 1,
        "message_type": "Message",
        "mode": "Information Display",
        "name": "Supplier-Form-supplier_name-custom_html_display_1"
    }"""
    default_entry("HNS Info Display", supp_json, {"name":"Supplier-Form-supplier_name-custom_html_display_1"})
    ##### Supplier : Hns Info Display Default Entry End #####

    ##### Customer : Hns Info Display Default Entry Start #####
    cust_json = r"""{
        "apply_onload": 0,
        "apply_to": "Form",
        "background_color": "#dcedfc",
        "child_doctype": "",
        "code": "Customer-Form-customer_name-custom_html_display_1",
        "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-1 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-1 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color:var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-1 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-1 table tr:hover {background-color: #fff;}\n\n.hns-info-1 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-1 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\n.showicon{\n    display:none;\n}\n\n.hns-info-1 :hover .showicon{\n    display:block;\n}",
        "data_query": "SELECT \n    customer_name as 'Customer Name',\n    customer_group as 'Customer Group',\n    gst_category as 'Gst Category'\nFROM `tabCustomer`\nWHERE customer_name LIKE %s\nORDER BY customer_name DESC\nLIMIT 10",
        "disable_save": 0,
        "display_field": "custom_html_display_1",
        "docevent": "Validate",
        "docstatus": 0,
        "doctype": "HNS Info Display",
        "document_type": "Customer",
        "enabled": 1,
        "event_field": "customer_name",
        "font_size": 13,
        "insert_after": "custom_list_display_1",
        "is_child": 0,
        "is_standard": 1,
        "message_type": "Message",
        "mode": "Information Display",
        "name": "Customer-Form-customer_name-custom_html_display_1"
    }"""
    default_entry("HNS Info Display", cust_json, {"name":"Customer-Form-customer_name-custom_html_display_1"})
    ##### Customer : Hns Info Display Default Entry End #####

    ##### Purchase Order : Hns Info Display Default Entry Start #####
    pur_json = r"""{
        "apply_onload": 0,
        "apply_to": "Form",
        "background_color": "#dcedfc",
        "child_doctype": "Purchase Order Item",
        "child_field": "items",
        "code": "Purchase Order-Form-item_code-custom_html_display_1",
        "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-1 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-1 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color:var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-1 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-1 table tr:hover {background-color: #fff;}\n\n.hns-info-1 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-1 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\n.showicon{\n    display:none;\n}\n\n.hns-info-1 :hover .showicon{\n    display:block;\n}",
        "data_query": "SELECT\n    r.transaction_date as Date,\n    r.base_rate Rate,\n    r.supplier as Code,\n    r.supplier_name as 'Party Name',\n    r.item_code 'Item Code',\n    r.item_name as 'Item Name'\nFROM \n(\n    SELECT a.* \n    FROM\n    (\n        SELECT\n            row_number() over(partition by t.supplier_name,d.item_name order by t.supplier_name,d.item_name,t.transaction_date desc) as Xsrno,\n            d.base_rate,\n            t.supplier,\n            t.supplier_name,\n            d.item_code,\n            d.item_name,\n            t.transaction_date\n        FROM `tabPurchase Order Item` d\n        LEFT JOIN `tabPurchase Order` t ON t.name=d.parent\n        WHERE d.item_code like %s\n    )a\n    WHERE a.xsrno = 1\n) r\nWHERE r.base_rate>0\nORDER BY r.base_rate \nLIMIT 5",
        "disable_save": 0,
        "display_field": "custom_html_display_1",
        "docevent": "Validate",
        "docstatus": 0,
        "doctype": "HNS Info Display",
        "document_type": "Purchase Order",
        "enabled": 1,
        "event_field": "item_code",
        "font_size": 13,
        "insert_after": "items",
        "is_child": 1,
        "is_standard": 1,
        "message_type": "Message",
        "mode": "Information Display",
        "name": "Purchase Order-Form-item_code-custom_html_display_1"
    }"""
    default_entry("HNS Info Display", pur_json, {"name":"Purchase Order-Form-item_code-custom_html_display_1"})
    ##### Purchase Order : Hns Info Display Default Entry End #####

    ##### Sales Order : Hns Info Display Default Entry Start #####
    sale_json = r"""{
        "apply_onload": 0,
        "apply_to": "Form",
        "background_color": "#dcedfc",
        "child_doctype": "Sales Order Item",
        "child_field": "items",
        "code": "Sales Order-Form-item_code-custom_html_display_1",
        "css": ":root {\n  --info-color: #fff;\n}\n\n.hns-info-1 table{\n    padding:5px;\n    border-radius: 8px; \n    border-style: hidden; \n    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; \n    margin-bottom: 15px;\n}\n\n.hns-info-1 table thead tr th{\n    padding:5px; \n    border:1px solid #cfcfcf;\n    background-color: #007dfd;\n    color:var(--info-color);\n    text-align: center;\n    font-weight: bold;\n}\n\n.ficon{\n    padding-left:5px;\n    color:var(--info-color);\n}\n\n.hns-info-1 table tbody tr td{\n    padding:5px; \n    border:1px solid #cfcfcf;\n}\n\n.hns-info-1 table tr:hover {background-color: #fff;}\n\n.hns-info-1 table thead th:first-child{\n    border-top-left-radius: 8px;\n}\n\n.hns-info-1 table thead th:last-child{\n    border-top-right-radius: 8px;\n}\n\n.showicon{\n    display:none;\n}\n\n.hns-info-1 :hover .showicon{\n    display:block;\n}",
        "data_query": "SELECT \n    warehouse as 'Warehouse',\n    actual_qty as 'Qty'\nFROM `tabBin` \nWHERE item_code like %s",
        "disable_save": 0,
        "display_field": "custom_html_display_1",
        "docevent": "Validate",
        "docstatus": 0,
        "doctype": "HNS Info Display",
        "document_type": "Sales Order",
        "enabled": 1,
        "event_field": "item_code",
        "font_size": 13,
        "insert_after": "items",
        "is_child": 1,
        "is_standard": 1,
        "message_type": "Message",
        "mode": "Information Display",
        "name": "Sales Order-Form-item_code-custom_html_display_1"
    }"""
    default_entry("HNS Info Display", sale_json, {"name":"Sales Order-Form-item_code-custom_html_display_1"})
    ##### Sales Order : Hns Info Display Default Entry End #####

    ##### Custom HTML Block : Hns URL Dashboard Default Entry Start #####
    url_dashboard = r"""{
        "docstatus": 0,
        "doctype": "Custom HTML Block",
        "html": "<!DOCTYPE html>\r\n<html lang=\"en\">     \r\n<head>\r\n    <meta charset=\"UTF-8\">\r\n    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\r\n    <title>Document</title>\r\n    <link rel=\"stylesheet\" href=\"https://maxcdn.bootstrapcdn.com/bootstrap/4.5.2/css/bootstrap.min.css\">\r\n</head>\r\n\r\n<body> \r\n    <!--<div class=\"container\">-->\r\n        <div class=\"row\" id = \"url_set_id\">\r\n        </div>\r\n    <!--</div>-->\r\n\r\n</body>\r\n</html> ",
        "idx": 0,
        "name": "Hns URL Dashboard",
        "private": 0,
        "roles": [],
        "script": "frappe.call({\r\n    method: \"hns_common.hns_common.doctype.hns_url_master.hns_url_master.get_url_master\",\r\n    args: {user_name:frappe.user.name},\r\n    callback(r) {\r\n        if(r.message) {\r\n            var url_set = root_element.querySelector(\"#url_set_id\");\r\n            url_set.innerHTML = r.message\r\n        }\r\n    }\r\n});",
        "style": ".default {\r\n    background: linear-gradient(45deg, #dcedfc, #a0c4ff) !important;\r\n}\r\n\r\n.custom-pink-bg {\r\n    background: linear-gradient(45deg, #ffb6c1, #ff758f) !important\r\n}\r\n\r\n.pink-default{\r\n    background: #e91e63!important;\r\n}\r\n\r\n.custom-green-bg {\r\n    background: linear-gradient(45deg, #90ee90, #28a745) !important;\r\n}\r\n.green-default{\r\n    background: #228b22!important;\r\n}\r\n\r\n.custom-yellow-bg {\r\n    background: linear-gradient(45deg, #fff8b5, #ffdd57) !important;\r\n}\r\n.yellow-default{\r\n    background: #ffb347!important;\r\n}\r\n\r\n.custom-purple-bg {\r\n    background: linear-gradient(45deg, #d8b4fc, #a855f7) !important;\r\n}\r\n.purple-default{\r\n    background: #6a0dad !important;\r\n}\r\n\r\n.custom-default-bg {\r\n    background:  #007dfd!important;\r\n}\r\n\r\n.text-white {\r\n    color: white;\r\n}\r\n.default .link-content :hover {\r\n    color: #007dfd!important;\r\n}\r\n\r\n.custom-pink-bg .link-content :hover, \r\n.custom-green-bg .link-content :hover, \r\n.custom-purple-bg .link-content :hover {\r\n    color: white !important;\r\n}\r\n\r\n.custom-yellow-bg .link-content :hover {\r\n    color: #d35400!important;\r\n}\r\n\r\n.ce-block__content1:hover {\r\n    padding: 0;\r\n    transform: scale(1.05);\r\n    /*transition: transform 1.1s;*/\r\n}\r\n.box{\r\n    box-shadow: 0 4px 8px 0 rgba(0, 0, 0, 0.2), 0 6px 20px 0 rgba(0, 0, 0, 0.19);\r\n    border-radius: 12px;\r\n}\r\n.default1{\r\n    margin-left:-10px;\r\n    top: 0px;\r\n    position: absolute;\r\n    width: 97%;\r\n    border-top-left-radius: 12px;\r\n    border-top-right-radius: 12px;\r\n    text-align: center;\r\n}"
    }"""
    default_entry("Custom HTML Block", url_dashboard, {"name":"Hns URL Dashboard"})
    ##### Custom HTML Block : Hns URL Dashboard Default Entry Start #####

    ##### Hns Query Template Master Default Entry Start #####
    ##### Employee Bulk Mail Query Start #####
    emp_qmail = r"""{
        "category": "Info Robot",
        "disable": 0,
        "docstatus": 0,
        "doctype": "Hns Query Template Master",
        "idx": 0,
        "name": "Employee Bulk Mail Query",
        "query": "mfilt_fdat = filters.from_date\r\nmfilt_tdat = filters.to_date\r\n\r\nw_filt_fdat =  f\" and  s.posting_date  >= '{mfilt_fdat}'\" if mfilt_fdat else \"\"\r\nw_filt_tdat =  f\" and  s.posting_date  <= '{mfilt_tdat}'\" if mfilt_tdat else \"\"\r\n\r\nsql_report = 'select s.employee,e.personal_email \\\r\n    from `tabSalary Slip` s \\\r\n    left join `tabEmployee` e on s.employee = e.name \\\r\n    where IFNULL(e.personal_email,\"\") <> \"\" ' + w_filt_fdat + w_filt_tdat + 'group by s.employee,e.personal_email'\r\nbulk = \"customer\",dict(frappe.db.sql(sql_report,as_list=True)) ",
        "query_name": "Employee Bulk Mail Query"
    }"""
    default_entry("Hns Query Template Master", emp_qmail, {"name":"Employee Bulk Mail Query"})
    ##### Employee Bulk Mail Query End #####

    ##### Supplier Bulk Mail Query Start #####
    supp_qmail = r"""{
        "category": "Info Robot",
        "disable": 0,
        "docstatus": 0,
        "doctype": "Hns Query Template Master",
        "idx": 0,
        "name": "Supplier Bulk Mail Query",
        "query": "mfilt_fdat = filters.from_date\r\nmfilt_tdat = filters.to_date\r\n\r\nw_filt_fdat =  f\" and  g.posting_date  >= '{mfilt_fdat}'\" if mfilt_fdat else \"\"\r\nw_filt_tdat =  f\" and  g.posting_date  <= '{mfilt_tdat}'\" if mfilt_tdat else \"\"\r\n\r\nsql_report = 'select g.supplier,c.custom_hns_email \\\r\n    from `tabPurchase Invoice` g \\\r\n    left join `tabSupplier` c on g.supplier = c.name \\\r\n    where IFNULL(c.custom_hns_email,\"\") <> \"\" ' + w_filt_fdat + w_filt_tdat + 'group by g.supplier,c.custom_hns_email'\r\nbulk = \"customer\",dict(frappe.db.sql(sql_report,as_list=True)) ",
        "query_name": "Supplier Bulk Mail Query"
    }"""
    default_entry("Hns Query Template Master", supp_qmail, {"name":"Supplier Bulk Mail Query"})
    ##### Supplier Bulk Mail Query End #####

    ##### Customer Bulk Mail Query Start #####
    cust_qmail = r"""{
        "category": "Info Robot",
        "disable": 0,
        "docstatus": 0,
        "doctype": "Hns Query Template Master",
        "idx": 0,
        "name": "Customer Bulk Mail Query",
        "query": "mfilt_fdat = filters.from_date\r\nmfilt_tdat = filters.to_date\r\n\r\nw_filt_fdat =  f\" and  s.posting_date  >= '{mfilt_fdat}'\" if mfilt_fdat else \"\"\r\nw_filt_tdat =  f\" and  s.posting_date  <= '{mfilt_tdat}'\" if mfilt_tdat else \"\"\r\n\r\nsql_report = 'select s.customer,c.custom_hns_email \\\r\n    from `tabSales Invoice` s \\\r\n    left join `tabCustomer` c on s.customer = c.name \\\r\n    where IFNULL(c.custom_hns_email,\"\") <> \"\" ' + w_filt_fdat + w_filt_tdat + 'group by s.customer,c.custom_hns_email'\r\nbulk = \"customer\",dict(frappe.db.sql(sql_report,as_list=True)) ",
        "query_name": "Customer Bulk Mail Query"
    }"""
    default_entry("Hns Query Template Master", cust_qmail, {"name":"Customer Bulk Mail Query"})
    ##### Customer Bulk Mail Query End #####
    ##### Hns Query Template Master Default Entry End #####

    ##### Hns Global Web Search Default Entry Start #####
    global_entry = r"""{
        "base_doctype": "Item",
        "base_field": "item_name",
        "details": [
            {
                "description": "<small>For searching information about Almost Everything</small>",
                "docstatus": 0,
                "doctype": "Hns Global Web Search Item",
                "favicon": "Google",
                "idx": 1,
                "name": "sj883koe0r",
                "parent": "GWS-Item-item_name",
                "parentfield": "details",
                "parenttype": "Hns Global Web Search",
                "shortname": "Google",
                "url": "https://www.google.com/search?q="
            },
            {
                "description": "<small>Electronic Gadgets, Fashion &amp; Lifestyle Products,Home &amp; Furniture<small></small></small>",
                "docstatus": 0,
                "doctype": "Hns Global Web Search Item",
                "favicon": "Flipkart",
                "idx": 2,
                "name": "d6rkhj2f4j",
                "parent": "GWS-Item-item_name",
                "parentfield": "details",
                "parenttype": "Hns Global Web Search",
                "shortname": "Flipkart",
                "url": "https://www.flipkart.com/search?q="
            },
            {
                "description": "<small>Amazon Link<small></small></small>",
                "docstatus": 0,
                "doctype": "Hns Global Web Search Item",
                "favicon": "Amazon",
                "idx": 3,
                "name": "lvarspgoe1",
                "parent": "GWS-Item-item_name",
                "parentfield": "details",
                "parenttype": "Hns Global Web Search",
                "shortname": "Amazon",
                "url": "https://www.amazon.com/s?k="
            },
            {
                "description": "",
                "docstatus": 0,
                "doctype": "Hns Global Web Search Item",
                "favicon": "JustDial",
                "idx": 4,
                "name": "jddgeq7ooa",
                "parent": "GWS-Item-item_name",
                "parentfield": "details",
                "parenttype": "Hns Global Web Search",
                "shortname": "Just Dial",
                "url": "https://www.justdial.com/india/"
            },
            {
                "docstatus": 0,
                "doctype": "Hns Global Web Search Item",
                "favicon": "IndiaMart",
                "idx": 5,
                "name": "n5vonhvpnf",
                "parent": "GWS-Item-item_name",
                "parentfield": "details",
                "parenttype": "Hns Global Web Search",
                "shortname": "India Mart",
                "url": "https://dir.indiamart.com/search.mp?ss="
            }
        ],
        "docstatus": 0,
        "doctype": "Hns Global Web Search",
        "doctypes": [
            {
                "apply_doctype": "Sales Order Item",
                "docstatus": 0,
                "doctype": "Hns Global Web Search DocType",
                "idx": 1,
                "insert_after_field": "item_code",
                "name": "j3l1tua5v4",
                "parent": "GWS-Item-item_name",
                "parentfield": "doctypes",
                "parenttype": "Hns Global Web Search"
            },
            {
                "apply_doctype": "Purchase Order Item",
                "docstatus": 0,
                "doctype": "Hns Global Web Search DocType",
                "idx": 2,
                "insert_after_field": "item_code",
                "name": "9beeihk86q",
                "parent": "GWS-Item-item_name",
                "parentfield": "doctypes",
                "parenttype": "Hns Global Web Search"
            }
        ],
        "idx": 0,
        "name": "GWS-Item-item_name"
        }"""
    default_entry("Hns Global Web Search", global_entry, {"name":"GWS-Item-item_name"})
    ##### Hns Global Web Search Default Entry End #####
    
    #### Stock Entry : Add Filter : Client Script Default Entry Start #####
    stk_entry_add_filter_bin = r"""{
        "docstatus": 0,
        "doctype": "Client Script",
        "dt": "Stock Entry",
        "enabled": 0,
        "idx": 0,
        "module": "",
        "name": "Filter Bin Location",
        "script": "frappe.ui.form.on('Stock Entry', {\r\n    from_warehouse: function(frm, cdt, cdn) {\r\n        frm.fields_dict['items'].grid.get_field('bin').get_query = function(doc, cdt, cdn) {\r\n            let child = locals[cdt][cdn];\r\n            return {\r\n                filters: {\r\n                    warehouse: child.s_warehouse\r\n                }\r\n            };\r\n        };\r\n    },\r\n\r\n    to_warehouse: function(frm, cdt, cdn) {\r\n        frm.fields_dict['items'].grid.get_field('to_bin').get_query = function(doc, cdt, cdn) {\r\n            let child = locals[cdt][cdn];\r\n            return {\r\n                filters: {\r\n                    warehouse: child.t_warehouse\r\n                }\r\n            };\r\n        };\r\n    },\r\n\r\n    onload_post_render: function(frm) {\r\n        frm.fields_dict['items'].grid.get_field('bin').get_query = function(doc, cdt, cdn) {\r\n            let child = locals[cdt][cdn];\r\n            return {\r\n                filters: {\r\n                    warehouse: child.s_warehouse\r\n                }\r\n            };\r\n        };\r\n        frm.fields_dict['items'].grid.get_field('to_bin').get_query = function(doc, cdt, cdn) {\r\n            let child = locals[cdt][cdn];\r\n            return {\r\n                filters: {\r\n                    warehouse: child.t_warehouse\r\n                }\r\n            };\r\n        };\r\n    }\r\n});\r\n\r\nfrappe.ui.form.on('Stock Entry Detail', {\r\n    items_add(frm, cdt, cdn) {\r\n        setTimeout(() => {\r\n            set_default_bin(cdt, cdn, 's_warehouse', 'bin');\r\n            set_default_bin(cdt, cdn, 't_warehouse', 'to_bin');\r\n        }, 300); \r\n    },\r\n    s_warehouse(frm, cdt, cdn) {\r\n        set_default_bin(cdt, cdn, 's_warehouse', 'bin');\r\n    },\r\n    t_warehouse(frm, cdt, cdn) {\r\n        set_default_bin(cdt, cdn, 't_warehouse', 'to_bin');\r\n    }\r\n});\r\n\r\nfunction set_default_bin(cdt, cdn, warehouse_field, bin_field) {\r\n    let row = locals[cdt][cdn];\r\n    if (row[warehouse_field]) {\r\n        frappe.db.get_value(\"Warehouse\", row[warehouse_field], \"custom_default_bin\")\r\n            .then(r => {\r\n                if (r.message?.custom_default_bin) {\r\n                    frappe.model.set_value(cdt, cdn, bin_field, r.message.custom_default_bin);\r\n                }\r\n            });\r\n    }\r\n}\r\n",
        "view": "Form"
            }"""
    default_entry("Client Script", stk_entry_add_filter_bin, {"name":"Filter Bin Location"})
    #### Stock Entry : Add Filter : Client Script Default Entry End #####
    
    #### Purchase Receipt : Add Filter : Client Script Default Entry Start #####
    pr_add_filter_bin = r"""{
        "docstatus": 0,
        "doctype": "Client Script",
        "dt": "Purchase Receipt",
        "enabled": 0,
        "idx": 0,
        "module": "",
        "name": "Filter Bin Location -PR",
        "script": "frappe.ui.form.on('Purchase Receipt', {\r\n    from_warehouse: function(frm, cdt, cdn) {\r\n        frm.fields_dict['items'].grid.get_field('from_bin').get_query = function(doc, cdt, cdn) {\r\n            let child = locals[cdt][cdn];\r\n            return {\r\n                filters: {\r\n                    warehouse: child.warehouse\r\n                }\r\n            };\r\n        };\r\n    },\r\n\r\n    rejected_warehouse: function(frm, cdt, cdn) {\r\n        frm.fields_dict['items'].grid.get_field('bin').get_query = function(doc, cdt, cdn) {\r\n            let child = locals[cdt][cdn];\r\n            return {\r\n                filters: {\r\n                    warehouse: child.rejected_warehouse\r\n                }\r\n            };\r\n        };\r\n    },\r\n\r\n    onload_post_render: function(frm) {\r\n        frm.fields_dict['items'].grid.get_field('from_bin').get_query = function(doc, cdt, cdn) {\r\n            let child = locals[cdt][cdn];\r\n            return {\r\n                filters: {\r\n                    warehouse: child.warehouse\r\n                }\r\n            };\r\n        };\r\n        frm.fields_dict['items'].grid.get_field('bin').get_query = function(doc, cdt, cdn) {\r\n            let child = locals[cdt][cdn];\r\n            return {\r\n                filters: {\r\n                    warehouse: child.rejected_warehouse\r\n                }\r\n            };\r\n        };\r\n    }\r\n});\r\n\r\nfrappe.ui.form.on('Purchase Receipt Item', {\r\n    items_add(frm, cdt, cdn) {\r\n        setTimeout(() => {\r\n            set_default_bin(cdt, cdn, 'warehouse', 'from_bin');\r\n            set_default_bin(cdt, cdn, 'rejected_warehouse', 'bin');\r\n        }, 300); \r\n    },\r\n    warehouse(frm, cdt, cdn) {\r\n        set_default_bin(cdt, cdn, 'warehouse', 'from_bin');\r\n    },\r\n    rejected_warehouse(frm, cdt, cdn) {\r\n        set_default_bin(cdt, cdn, 'rejected_warehouse', 'bin');\r\n    }\r\n});\r\n\r\nfunction set_default_bin(cdt, cdn, warehouse_field, bin_field) {\r\n    let row = locals[cdt][cdn];\r\n    if (row[warehouse_field]) {\r\n        frappe.db.get_value(\"Warehouse\", row[warehouse_field], \"custom_default_bin\")\r\n            .then(r => {\r\n                if (r.message?.custom_default_bin) {\r\n                    frappe.model.set_value(cdt, cdn, bin_field, r.message.custom_default_bin);\r\n                }\r\n            });\r\n    }\r\n}\r\n",
        "view": "Form"
            }"""
    default_entry("Client Script", pr_add_filter_bin, {"name":"Filter Bin Location -PR"})
    #### Purchase Receipt : Add Filter : Client Script Default Entry End #####
    
    # Extended Child Grid Default entry --- start -- 05-02-2026
    dn_extended_json = r"""{
            "docstatus": 0,
            "doctype": "Client Script",
            "dt": "Delivery Note",
            "enabled": 1,
            "idx": 0,
            "name": "Extended Child Grid - DN",
            "script": "frappe.ui.form.on(\"Delivery Note\", {\r\n  refresh(frm) {\r\n    hns.gen_hns_item_table(frm,'items');\r\n  }\r\n});\r\n\r\nfrappe.model.on(\"Delivery Note Item\", \"*\", function (fieldname, value, doc) {\r\n  if (cur_frm && cur_frm.docname === doc.parent) {\r\n    hns.gen_hns_item_table(cur_frm,'items');\r\n  }\r\n});",
            "view": "Form"
            }"""
    default_entry("Client Script", dn_extended_json, {"name":"Extended Child Grid - DN"})
    
    so_extended_json = r"""{
            "docstatus": 0,
            "doctype": "Client Script",
            "dt": "Sales Order",
            "enabled": 1,
            "idx": 0,
            "name": "Extended Child Grid - SO",
            "script": "frappe.ui.form.on(\"Sales Order\", {\r\n  refresh(frm) {\r\n    hns.gen_hns_item_table(frm,'items');\r\n  }\r\n});\r\n\r\nfrappe.model.on(\"Sales Order Item\", \"*\", function (fieldname, value, doc) {\r\n  if (cur_frm && cur_frm.docname === doc.parent) {\r\n    hns.gen_hns_item_table(cur_frm,'items');\r\n  }\r\n});",
            "view": "Form"
            }"""
    default_entry("Client Script", so_extended_json, {"name":"Extended Child Grid - SO"})
    
    si_extended_json = r"""{
            "docstatus": 0,
            "doctype": "Client Script",
            "dt": "Sales Invoice",
            "enabled": 1,
            "idx": 0,
            "name": "Extended Child Grid - SI",
            "script": "frappe.ui.form.on(\"Sales Invoice\", {\r\n  refresh(frm) {\r\n    hns.gen_hns_item_table(frm,'items');\r\n  }\r\n});\r\n\r\nfrappe.model.on(\"Sales Invoice Item\", \"*\", function (fieldname, value, doc) {\r\n  if (cur_frm && cur_frm.docname === doc.parent) {\r\n    hns.gen_hns_item_table(cur_frm,'items');\r\n  }\r\n});",
            "view": "Form"
            }"""
    default_entry("Client Script", si_extended_json, {"name":"Extended Child Grid - SI"})
    
    pi_extended_json = r"""{
            "docstatus": 0,
            "doctype": "Client Script",
            "dt": "Purchase Invoice",
            "enabled": 1,
            "idx": 0,
            "name": "Extended Child Grid - PI",
            "script": "frappe.ui.form.on(\"Purchase Invoice\", {\r\n  refresh(frm) {\r\n    hns.gen_hns_item_table(frm,'items');\r\n  }\r\n});\r\n\r\nfrappe.model.on(\"Purchase Invoice Item\", \"*\", function (fieldname, value, doc) {\r\n  if (cur_frm && cur_frm.docname === doc.parent) {\r\n    hns.gen_hns_item_table(cur_frm,'items');\r\n  }\r\n});",
            "view": "Form"
            }"""
    default_entry("Client Script", pi_extended_json, {"name":"Extended Child Grid - PI"})
    
    pr_extended_json = r"""{
            "docstatus": 0,
            "doctype": "Client Script",
            "dt": "Purchase Receipt",
            "enabled": 1,
            "idx": 0,
            "name": "Extended Child Grid - PR",
            "script": "frappe.ui.form.on(\"Purchase Receipt\", {\r\n  refresh(frm) {\r\n    hns.gen_hns_item_table(frm,'items');\r\n  }\r\n});\r\n\r\nfrappe.model.on(\"Purchase Receipt Item\", \"*\", function (fieldname, value, doc) {\r\n  if (cur_frm && cur_frm.docname === doc.parent) {\r\n    hns.gen_hns_item_table(cur_frm,'items');\r\n  }\r\n});",
            "view": "Form"
            }"""
    default_entry("Client Script", pr_extended_json, {"name":"Extended Child Grid - PR"})
    
    po_extended_json = r"""{
            "docstatus": 0,
            "doctype": "Client Script",
            "dt": "Purchase Order",
            "enabled": 1,
            "idx": 0,
            "name": "Extended Child Grid - PO",
            "script": "frappe.ui.form.on(\"Purchase Order\", {\r\n  refresh(frm) {\r\n    hns.gen_hns_item_table(frm,'items');\r\n  }\r\n});\r\n\r\nfrappe.model.on(\"Purchase Order Item\", \"*\", function (fieldname, value, doc) {\r\n  if (cur_frm && cur_frm.docname === doc.parent) {\r\n    hns.gen_hns_item_table(cur_frm,'items');\r\n  }\r\n});",
            "view": "Form"
            }"""
    default_entry("Client Script", po_extended_json, {"name":"Extended Child Grid - PO"})
    # Extended Child Grid Default entry --- end -- 05-02-2026 
    
    ##### Hns Info Popup - Default Entry - Start - 30-04-2026 #####
    # Item Info Popup Start #
    item_info_popup = r"""{
        "doc_type": "Item",
        "docstatus": 0,
        "doctype": "Hns Info Popup",
        "enable": 0,
        "idx": 0,
        "name": "Item",
        "query": "SELECT\r\n    name,\r\n    item_name\r\nFROM `tabItem`\r\nWHERE\r\n    disabled = 0\r\n    AND (\r\n        name LIKE %(txt)s\r\n        OR item_name LIKE %(txt)s\r\n    )\r\n{extra_conditions}\r\nORDER BY item_name\r\nLIMIT 50"
        }"""
    default_entry("Hns Info Popup", item_info_popup, {"name":"Item"})
    # Item Info Popup End #
    
    # Supplier Info Popup Start #
    supplier_info_popup = r"""{
        "doc_type": "Supplier",
        "docstatus": 0,
        "doctype": "Hns Info Popup",
        "enable": 0,
        "idx": 0,
        "name": "Supplier",
        "query": "SELECT\r\n    name,\r\n    supplier_name,\r\n    gstin,\r\n    gst_category,\r\n    custom_supplier_category\r\nFROM `tabSupplier`\r\nWHERE\r\n    disabled = 0\r\n    AND (\r\n        name LIKE %(txt)s\r\n        OR supplier_name LIKE %(txt)s\r\n        OR gstin LIKE %(txt)s\r\n    )\r\n{extra_conditions}\r\nORDER BY supplier_name\r\nLIMIT 50"
        }"""
    default_entry("Hns Info Popup", supplier_info_popup, {"name":"Supplier"})
    # Supplier Info Popup End #
    
    # Address Info Popup Start #
    address_info_popup = r"""{
        "doc_type": "Address",
        "docstatus": 0,
        "doctype": "Hns Info Popup",
        "enable": 0,
        "idx": 0,
        "name": "Address",
        "query": "SELECT\n    addr.name,\n    addr.address_title,\n    addr.address_type,\n    addr.address_line1,\n    addr.gstin\nFROM `tabAddress` addr\nLEFT JOIN `tabDynamic Link` dl\n    ON dl.parent = addr.name  AND dl.parenttype = 'Address'\nWHERE\n    addr.disabled = 0\n    AND (\n        addr.name LIKE %(txt)s\n        OR addr.gstin LIKE %(txt)s\n   )\n{extra_conditions}\nORDER BY addr.name\nLIMIT 50"
        }"""
    default_entry("Hns Info Popup", address_info_popup, {"name":"Address"})
    # Address Info Popup End #
    
    # Customer Info Popup Start #
    customer_info_popup = r"""{
        "doc_type": "Customer",
        "docstatus": 0,
        "doctype": "Hns Info Popup",
        "enable": 0,
        "idx": 0,
        "name": "Customer",
        "query": "SELECT\r\n    c.name,\r\n    c.customer_name,\r\n    CONCAT_WS(', ',\r\n        bill.address_line1,\r\n        bill.address_line2,\r\n        bill.city,\r\n        bill.state,\r\n        bill.country\r\n    ) AS billing_address,\r\n    c.gstin,\r\n    c.gst_category,\r\n    c.customer_group,\r\n    c.custom_party_group as Party_group_Code,\r\n    pg.group_name as Party_group_name,\r\n    sup.custom_brokerage as brokerage,\r\n    c.custom_broker\r\n            \r\nFROM `tabCustomer` c\r\nleft join `tabHns Party Group Master` pg on pg.name = c.custom_party_group\r\nleft join `tabSupplier` sup on sup.name = c.custom_broker\r\nLEFT JOIN (\r\n    SELECT \r\n        dl.link_name,\r\n        MAX(a.name) AS address_name\r\n    FROM `tabDynamic Link` dl\r\n    JOIN `tabAddress` a ON a.name = dl.parent AND a.address_type = 'Billing'\r\n    WHERE dl.link_doctype = 'Customer'\r\n    GROUP BY dl.link_name\r\n) bill_link ON bill_link.link_name = c.name\r\nLEFT JOIN `tabAddress` bill ON bill.name = bill_link.address_name\r\nWHERE\r\n    c.disabled = 0\r\n    AND (\r\n        c.name LIKE %(txt)s\r\n        OR c.customer_name LIKE %(txt)s\r\n        OR c.gstin LIKE %(txt)s\r\n    )\r\n{extra_conditions}\r\nORDER BY c.customer_name\r\nLIMIT 50"
        }"""
    default_entry("Hns Info Popup", customer_info_popup, {"name":"Customer"})
    # Customer Info Popup End #
    
    # Employee Info Popup Start #
    employee_info_popup = r"""{
        "doc_type": "Employee",
        "docstatus": 0,
        "doctype": "Hns Info Popup",
        "enable": 0,
        "idx": 0,
        "name": "Employee",
        "query": "SELECT\r\n    name,\r\n    employee_name,\r\n    gender\r\nFROM `tabEmployee`\r\nWHERE\r\n    status = 'Active'\r\n    AND (\r\n        name LIKE %(txt)s\r\n        OR employee_name LIKE %(txt)s\r\n    )\r\n{extra_conditions}\r\nORDER BY employee_name\r\nLIMIT 50"
        }"""
    default_entry("Hns Info Popup", employee_info_popup, {"name":"Employee"})
    # Employee Info Popup End #
    ##### Hns Info Popup - Default Entry - End - 30-04-2026 #####
    
    ##### Custom HTML Block - Default Entry - 23-05-2026 - 6 Records - Start #####
    html_block = r"""[{
        "custom_is_standard": 0,
        "docstatus": 0,
        "doctype": "Custom HTML Block",
        "html": "<!DOCTYPE html>\r\n<html lang=\"en\">     \r\n<head>\r\n    <meta charset=\"UTF-8\">\r\n    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\r\n    <title>Document</title>\r\n    <link rel=\"stylesheet\" href=\"https://maxcdn.bootstrapcdn.com/bootstrap/4.5.2/css/bootstrap.min.css\">\r\n</head>\r\n\r\n<body> \r\n    <!--<div class=\"container\">-->\r\n        <div class=\"row\" id = \"url_set_id\">\r\n        </div>\r\n    <!--</div>-->\r\n\r\n</body>\r\n</html> ",
        "idx": 0,
        "name": "DynaReps",
        "private": 0,
        "roles": [],
        "script": "frappe.call({\r\n    method: \"hns_common.hns_common.doctype.hns_url_master.hns_url_master.get_url_master\",\r\n    args: {\r\n        user_name:frappe.user.name,\r\n        group:\"Hns Url Master-group-DynaReps\"\r\n    },\r\n    callback(r) {\r\n        if(r.message) {\r\n            var url_set = root_element.querySelector(\"#url_set_id\");\r\n            url_set.innerHTML = r.message\r\n        }\r\n    }\r\n});",
        "style": ".default {\r\n    background: linear-gradient(45deg, #dcedfc, #a0c4ff) !important;\r\n}\r\n\r\n.custom-pink-bg {\r\n    background: linear-gradient(45deg, #ffb6c1, #ff758f) !important\r\n}\r\n\r\n.pink-default{\r\n    background: #e91e63!important;\r\n}\r\n\r\n.custom-green-bg {\r\n    background: linear-gradient(45deg, #90ee90, #28a745) !important;\r\n}\r\n.green-default{\r\n    background: #228b22!important;\r\n}\r\n\r\n.custom-yellow-bg {\r\n    background: linear-gradient(45deg, #fff8b5, #ffdd57) !important;\r\n}\r\n.yellow-default{\r\n    background: #ffb347!important;\r\n}\r\n\r\n.custom-purple-bg {\r\n    background: linear-gradient(45deg, #d8b4fc, #a855f7) !important;\r\n}\r\n.purple-default{\r\n    background: #6a0dad !important;\r\n}\r\n\r\n.custom-default-bg {\r\n    background:  #007dfd!important;\r\n}\r\n\r\n.text-white {\r\n    color: white;\r\n}\r\n.default .link-content :hover {\r\n    color: #007dfd!important;\r\n}\r\n\r\n.custom-pink-bg .link-content :hover, \r\n.custom-green-bg .link-content :hover, \r\n.custom-purple-bg .link-content :hover {\r\n    color: white !important;\r\n}\r\n\r\n.custom-yellow-bg .link-content :hover {\r\n    color: #d35400!important;\r\n}\r\n\r\n.ce-block__content1:hover {\r\n    padding: 0;\r\n    transform: scale(1.05);\r\n    /*transition: transform 1.1s;*/\r\n}\r\n.box{\r\n    box-shadow: 0 4px 8px 0 rgba(0, 0, 0, 0.2), 0 6px 20px 0 rgba(0, 0, 0, 0.19);\r\n    border-radius: 12px;\r\n}\r\n.default1{\r\n    margin-left:-10px;\r\n    top: 0px;\r\n    position: absolute;\r\n    width: 97%;\r\n    border-top-left-radius: 12px;\r\n    border-top-right-radius: 12px;\r\n    text-align: center;\r\n}"
        },{
        "custom_is_standard": 0,
        "docstatus": 0,
        "doctype": "Custom HTML Block",
        "html": "<!DOCTYPE html>\r\n<html lang=\"en\">     \r\n<head>\r\n    <meta charset=\"UTF-8\">\r\n    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\r\n    <title>Document</title>\r\n    <link rel=\"stylesheet\" href=\"https://maxcdn.bootstrapcdn.com/bootstrap/4.5.2/css/bootstrap.min.css\">\r\n</head>\r\n\r\n<body> \r\n    <!--<div class=\"container\">-->\r\n        <div class=\"row\" id = \"url_set_id\">\r\n        </div>\r\n    <!--</div>-->\r\n\r\n</body>\r\n</html> ",
        "idx": 0,
        "name": "gDashboards",
        "private": 0,
        "roles": [],
        "script": "frappe.call({\r\n    method: \"hns_common.hns_common.doctype.hns_url_master.hns_url_master.get_url_master\",\r\n    args: {\r\n        user_name:frappe.user.name,\r\n        group:\"Hns Url Master-group-gDashboards\"\r\n    },\r\n    callback(r) {\r\n        if(r.message) {\r\n            var url_set = root_element.querySelector(\"#url_set_id\");\r\n            url_set.innerHTML = r.message\r\n        }\r\n    }\r\n});",
        "style": ".default {\r\n    background: linear-gradient(45deg, #dcedfc, #a0c4ff) !important;\r\n}\r\n\r\n.custom-pink-bg {\r\n    background: linear-gradient(45deg, #ffb6c1, #ff758f) !important\r\n}\r\n\r\n.pink-default{\r\n    background: #e91e63!important;\r\n}\r\n\r\n.custom-green-bg {\r\n    background: linear-gradient(45deg, #90ee90, #28a745) !important;\r\n}\r\n.green-default{\r\n    background: #228b22!important;\r\n}\r\n\r\n.custom-yellow-bg {\r\n    background: linear-gradient(45deg, #fff8b5, #ffdd57) !important;\r\n}\r\n.yellow-default{\r\n    background: #ffb347!important;\r\n}\r\n\r\n.custom-purple-bg {\r\n    background: linear-gradient(45deg, #d8b4fc, #a855f7) !important;\r\n}\r\n.purple-default{\r\n    background: #6a0dad !important;\r\n}\r\n\r\n.custom-default-bg {\r\n    background:  #007dfd!important;\r\n}\r\n\r\n.text-white {\r\n    color: white;\r\n}\r\n.default .link-content :hover {\r\n    color: #007dfd!important;\r\n}\r\n\r\n.custom-pink-bg .link-content :hover, \r\n.custom-green-bg .link-content :hover, \r\n.custom-purple-bg .link-content :hover {\r\n    color: white !important;\r\n}\r\n\r\n.custom-yellow-bg .link-content :hover {\r\n    color: #d35400!important;\r\n}\r\n\r\n.ce-block__content1:hover {\r\n    padding: 0;\r\n    transform: scale(1.05);\r\n    /*transition: transform 1.1s;*/\r\n}\r\n.box{\r\n    box-shadow: 0 4px 8px 0 rgba(0, 0, 0, 0.2), 0 6px 20px 0 rgba(0, 0, 0, 0.19);\r\n    border-radius: 12px;\r\n}\r\n.default1{\r\n    margin-left:-10px;\r\n    top: 0px;\r\n    position: absolute;\r\n    width: 97%;\r\n    border-top-left-radius: 12px;\r\n    border-top-right-radius: 12px;\r\n    text-align: center;\r\n}"
        },{
        "custom_is_standard": 0,
        "docstatus": 0,
        "doctype": "Custom HTML Block",
        "html": "<!DOCTYPE html>\r\n<html lang=\"en\">     \r\n<head>\r\n    <meta charset=\"UTF-8\">\r\n    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\r\n    <title>Document</title>\r\n    <link rel=\"stylesheet\" href=\"https://maxcdn.bootstrapcdn.com/bootstrap/4.5.2/css/bootstrap.min.css\">\r\n</head>\r\n\r\n<body> \r\n    <!--<div class=\"container\">-->\r\n        <div class=\"row\" id = \"url_set_id\">\r\n        </div>\r\n    <!--</div>-->\r\n\r\n</body>\r\n</html> ",
        "idx": 0,
        "name": "HnsTools",
        "private": 0,
        "roles": [],
        "script": "frappe.call({\r\n    method: \"hns_common.hns_common.doctype.hns_url_master.hns_url_master.get_url_master\",\r\n    args: {\r\n        user_name:frappe.user.name,\r\n        group:\"Hns Url Master-group-HnsTools\"\r\n    },\r\n    callback(r) {\r\n        if(r.message) {\r\n            var url_set = root_element.querySelector(\"#url_set_id\");\r\n            url_set.innerHTML = r.message\r\n        }\r\n    }\r\n});",
        "style": ".default {\r\n    background: linear-gradient(45deg, #dcedfc, #a0c4ff) !important;\r\n}\r\n\r\n.custom-pink-bg {\r\n    background: linear-gradient(45deg, #ffb6c1, #ff758f) !important\r\n}\r\n\r\n.pink-default{\r\n    background: #e91e63!important;\r\n}\r\n\r\n.custom-green-bg {\r\n    background: linear-gradient(45deg, #90ee90, #28a745) !important;\r\n}\r\n.green-default{\r\n    background: #228b22!important;\r\n}\r\n\r\n.custom-yellow-bg {\r\n    background: linear-gradient(45deg, #fff8b5, #ffdd57) !important;\r\n}\r\n.yellow-default{\r\n    background: #ffb347!important;\r\n}\r\n\r\n.custom-purple-bg {\r\n    background: linear-gradient(45deg, #d8b4fc, #a855f7) !important;\r\n}\r\n.purple-default{\r\n    background: #6a0dad !important;\r\n}\r\n\r\n.custom-default-bg {\r\n    background:  #007dfd!important;\r\n}\r\n\r\n.text-white {\r\n    color: white;\r\n}\r\n.default .link-content :hover {\r\n    color: #007dfd!important;\r\n}\r\n\r\n.custom-pink-bg .link-content :hover, \r\n.custom-green-bg .link-content :hover, \r\n.custom-purple-bg .link-content :hover {\r\n    color: white !important;\r\n}\r\n\r\n.custom-yellow-bg .link-content :hover {\r\n    color: #d35400!important;\r\n}\r\n\r\n.ce-block__content1:hover {\r\n    padding: 0;\r\n    transform: scale(1.05);\r\n    /*transition: transform 1.1s;*/\r\n}\r\n.box{\r\n    box-shadow: 0 4px 8px 0 rgba(0, 0, 0, 0.2), 0 6px 20px 0 rgba(0, 0, 0, 0.19);\r\n    border-radius: 12px;\r\n}\r\n.default1{\r\n    margin-left:-10px;\r\n    top: 0px;\r\n    position: absolute;\r\n    width: 97%;\r\n    border-top-left-radius: 12px;\r\n    border-top-right-radius: 12px;\r\n    text-align: center;\r\n}"
        },{
        "custom_is_standard": 0,
        "docstatus": 0,
        "doctype": "Custom HTML Block",
        "html": "<!DOCTYPE html>\r\n<html lang=\"en\">     \r\n<head>\r\n    <meta charset=\"UTF-8\">\r\n    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\r\n    <title>Document</title>\r\n    <link rel=\"stylesheet\" href=\"https://maxcdn.bootstrapcdn.com/bootstrap/4.5.2/css/bootstrap.min.css\">\r\n</head>\r\n\r\n<body> \r\n    <!--<div class=\"container\">-->\r\n        <div class=\"row\" id = \"url_set_id\">\r\n        </div>\r\n    <!--</div>-->\r\n\r\n</body>\r\n</html> ",
        "idx": 0,
        "name": "Financials",
        "private": 0,
        "roles": [],
        "script": "frappe.call({\r\n    method: \"hns_common.hns_common.doctype.hns_url_master.hns_url_master.get_url_master\",\r\n    args: {\r\n        user_name:frappe.user.name,\r\n        group:\"Hns Url Master-group-Financials\"\r\n    },\r\n    callback(r) {\r\n        if(r.message) {\r\n            var url_set = root_element.querySelector(\"#url_set_id\");\r\n            url_set.innerHTML = r.message\r\n        }\r\n    }\r\n});",
        "style": ".default {\r\n    background: linear-gradient(45deg, #dcedfc, #a0c4ff) !important;\r\n}\r\n\r\n.custom-pink-bg {\r\n    background: linear-gradient(45deg, #ffb6c1, #ff758f) !important\r\n}\r\n\r\n.pink-default{\r\n    background: #e91e63!important;\r\n}\r\n\r\n.custom-green-bg {\r\n    background: linear-gradient(45deg, #90ee90, #28a745) !important;\r\n}\r\n.green-default{\r\n    background: #228b22!important;\r\n}\r\n\r\n.custom-yellow-bg {\r\n    background: linear-gradient(45deg, #fff8b5, #ffdd57) !important;\r\n}\r\n.yellow-default{\r\n    background: #ffb347!important;\r\n}\r\n\r\n.custom-purple-bg {\r\n    background: linear-gradient(45deg, #d8b4fc, #a855f7) !important;\r\n}\r\n.purple-default{\r\n    background: #6a0dad !important;\r\n}\r\n\r\n.custom-default-bg {\r\n    background:  #007dfd!important;\r\n}\r\n\r\n.text-white {\r\n    color: white;\r\n}\r\n.default .link-content :hover {\r\n    color: #007dfd!important;\r\n}\r\n\r\n.custom-pink-bg .link-content :hover, \r\n.custom-green-bg .link-content :hover, \r\n.custom-purple-bg .link-content :hover {\r\n    color: white !important;\r\n}\r\n\r\n.custom-yellow-bg .link-content :hover {\r\n    color: #d35400!important;\r\n}\r\n\r\n.ce-block__content1:hover {\r\n    padding: 0;\r\n    transform: scale(1.05);\r\n    /*transition: transform 1.1s;*/\r\n}\r\n.box{\r\n    box-shadow: 0 4px 8px 0 rgba(0, 0, 0, 0.2), 0 6px 20px 0 rgba(0, 0, 0, 0.19);\r\n    border-radius: 12px;\r\n}\r\n.default1{\r\n    margin-left:-10px;\r\n    top: 0px;\r\n    position: absolute;\r\n    width: 97%;\r\n    border-top-left-radius: 12px;\r\n    border-top-right-radius: 12px;\r\n    text-align: center;\r\n}"
        },{
        "custom_is_standard": 0,
        "docstatus": 0,
        "doctype": "Custom HTML Block",
        "html": "<!DOCTYPE html>\r\n<html lang=\"en\">     \r\n<head>\r\n    <meta charset=\"UTF-8\">\r\n    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\r\n    <title>Document</title>\r\n    <link rel=\"stylesheet\" href=\"https://maxcdn.bootstrapcdn.com/bootstrap/4.5.2/css/bootstrap.min.css\">\r\n</head>\r\n\r\n<body> \r\n    <!--<div class=\"container\">-->\r\n        <div class=\"row\" id = \"url_set_id\">\r\n        </div>\r\n    <!--</div>-->\r\n\r\n</body>\r\n</html> ",
        "idx": 0,
        "name": "Masters",
        "private": 0,
        "roles": [],
        "script": "frappe.call({\r\n    method: \"hns_common.hns_common.doctype.hns_url_master.hns_url_master.get_url_master\",\r\n    args: {\r\n        user_name:frappe.user.name,\r\n        group:\"Hns Url Master-group-Masters\"\r\n    },\r\n    callback(r) {\r\n        if(r.message) {\r\n            var url_set = root_element.querySelector(\"#url_set_id\");\r\n            url_set.innerHTML = r.message\r\n        }\r\n    }\r\n});",
        "style": ".default {\r\n    background: linear-gradient(45deg, #dcedfc, #a0c4ff) !important;\r\n}\r\n\r\n.custom-pink-bg {\r\n    background: linear-gradient(45deg, #ffb6c1, #ff758f) !important\r\n}\r\n\r\n.pink-default{\r\n    background: #e91e63!important;\r\n}\r\n\r\n.custom-green-bg {\r\n    background: linear-gradient(45deg, #90ee90, #28a745) !important;\r\n}\r\n.green-default{\r\n    background: #228b22!important;\r\n}\r\n\r\n.custom-yellow-bg {\r\n    background: linear-gradient(45deg, #fff8b5, #ffdd57) !important;\r\n}\r\n.yellow-default{\r\n    background: #ffb347!important;\r\n}\r\n\r\n.custom-purple-bg {\r\n    background: linear-gradient(45deg, #d8b4fc, #a855f7) !important;\r\n}\r\n.purple-default{\r\n    background: #6a0dad !important;\r\n}\r\n\r\n.custom-default-bg {\r\n    background:  #007dfd!important;\r\n}\r\n\r\n.text-white {\r\n    color: white;\r\n}\r\n.default .link-content :hover {\r\n    color: #007dfd!important;\r\n}\r\n\r\n.custom-pink-bg .link-content :hover, \r\n.custom-green-bg .link-content :hover, \r\n.custom-purple-bg .link-content :hover {\r\n    color: white !important;\r\n}\r\n\r\n.custom-yellow-bg .link-content :hover {\r\n    color: #d35400!important;\r\n}\r\n\r\n.ce-block__content1:hover {\r\n    padding: 0;\r\n    transform: scale(1.05);\r\n    /*transition: transform 1.1s;*/\r\n}\r\n.box{\r\n    box-shadow: 0 4px 8px 0 rgba(0, 0, 0, 0.2), 0 6px 20px 0 rgba(0, 0, 0, 0.19);\r\n    border-radius: 12px;\r\n}\r\n.default1{\r\n    margin-left:-10px;\r\n    top: 0px;\r\n    position: absolute;\r\n    width: 97%;\r\n    border-top-left-radius: 12px;\r\n    border-top-right-radius: 12px;\r\n    text-align: center;\r\n}"
        },{
        "custom_is_standard": 0,
        "docstatus": 0,
        "doctype": "Custom HTML Block",
        "html": "<!DOCTYPE html>\r\n<html lang=\"en\">     \r\n<head>\r\n    <meta charset=\"UTF-8\">\r\n    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\r\n    <title>Document</title>\r\n    <link rel=\"stylesheet\" href=\"https://maxcdn.bootstrapcdn.com/bootstrap/4.5.2/css/bootstrap.min.css\">\r\n</head>\r\n\r\n<body> \r\n    <!--<div class=\"container\">-->\r\n        <div class=\"row\" id = \"url_set_id\">\r\n        </div>\r\n    <!--</div>-->\r\n\r\n</body>\r\n</html> ",
        "idx": 0,
        "name": "Transactions",
        "private": 0,
        "roles": [],
        "script": "frappe.call({\r\n    method: \"hns_common.hns_common.doctype.hns_url_master.hns_url_master.get_url_master\",\r\n    args: {\r\n        user_name:frappe.user.name,\r\n        group:\"Hns Url Master-group-Transactions\"\r\n    },\r\n    callback(r) {\r\n        if(r.message) {\r\n            var url_set = root_element.querySelector(\"#url_set_id\");\r\n            url_set.innerHTML = r.message\r\n        }\r\n    }\r\n});",
        "style": ".default {\r\n    background: linear-gradient(45deg, #dcedfc, #a0c4ff) !important;\r\n}\r\n\r\n.custom-pink-bg {\r\n    background: linear-gradient(45deg, #ffb6c1, #ff758f) !important\r\n}\r\n\r\n.pink-default{\r\n    background: #e91e63!important;\r\n}\r\n\r\n.custom-green-bg {\r\n    background: linear-gradient(45deg, #90ee90, #28a745) !important;\r\n}\r\n.green-default{\r\n    background: #228b22!important;\r\n}\r\n\r\n.custom-yellow-bg {\r\n    background: linear-gradient(45deg, #fff8b5, #ffdd57) !important;\r\n}\r\n.yellow-default{\r\n    background: #ffb347!important;\r\n}\r\n\r\n.custom-purple-bg {\r\n    background: linear-gradient(45deg, #d8b4fc, #a855f7) !important;\r\n}\r\n.purple-default{\r\n    background: #6a0dad !important;\r\n}\r\n\r\n.custom-default-bg {\r\n    background:  #007dfd!important;\r\n}\r\n\r\n.text-white {\r\n    color: white;\r\n}\r\n.default .link-content :hover {\r\n    color: #007dfd!important;\r\n}\r\n\r\n.custom-pink-bg .link-content :hover, \r\n.custom-green-bg .link-content :hover, \r\n.custom-purple-bg .link-content :hover {\r\n    color: white !important;\r\n}\r\n\r\n.custom-yellow-bg .link-content :hover {\r\n    color: #d35400!important;\r\n}\r\n\r\n.ce-block__content1:hover {\r\n    padding: 0;\r\n    transform: scale(1.05);\r\n    /*transition: transform 1.1s;*/\r\n}\r\n.box{\r\n    box-shadow: 0 4px 8px 0 rgba(0, 0, 0, 0.2), 0 6px 20px 0 rgba(0, 0, 0, 0.19);\r\n    border-radius: 12px;\r\n}\r\n.default1{\r\n    margin-left:-10px;\r\n    top: 0px;\r\n    position: absolute;\r\n    width: 97%;\r\n    border-top-left-radius: 12px;\r\n    border-top-right-radius: 12px;\r\n    text-align: center;\r\n}"
        }]"""
    default_entry("Custom HTML Block", html_block)
    ##### Custom HTML Block - Default Entry - 23-05-2026 - 6 Records - End #####
    
    ##### Workspace - Default Entry - 23-05-2026 - 6 Records - Start #####
    workspace = r"""[{
        "charts": [],
        "content": "[{\"id\":\"lOkgqjPRIo\",\"type\":\"custom_block\",\"data\":{\"custom_block_name\":\"Hns URL Dashboard\",\"col\":12}},{\"id\":\"wwTIfi5kx8\",\"type\":\"custom_block\",\"data\":{\"custom_block_name\":\"DynaReps\",\"col\":12}}]",
        "custom_blocks": [
        {
        "custom_block_name": "DynaReps",
        "docstatus": 0,
        "doctype": "Workspace Custom Block",
        "idx": 1,
        "label": "DynaReps",
        "name": "dl31pkatse",
        "parent": "DynaReps (Hns)",
        "parentfield": "custom_blocks",
        "parenttype": "Workspace"
        }
        ],
        "docstatus": 0,
        "doctype": "Workspace",
        "for_user": "",
        "hide_custom": 0,
        "icon": "folder-normal",
        "idx": 0,
        "indicator_color": "",
        "is_hidden": 0,
        "label": "DynaReps (Hns)",
        "links": [],
        "name": "DynaReps (Hns)",
        "number_cards": [],
        "parent_page": "",
        "public": 1,
        "quick_lists": [],
        "roles": [],
        "sequence_id": 5.0,
        "shortcuts": [],
        "title": "DynaReps (Hns)"
        },{
        "charts": [],
        "content": "[{\"id\":\"TL6gZHq6Uq\",\"type\":\"custom_block\",\"data\":{\"custom_block_name\":\"Financials\",\"col\":12}}]",
        "custom_blocks": [
        {
        "custom_block_name": "Financials",
        "docstatus": 0,
        "doctype": "Workspace Custom Block",
        "idx": 1,
        "label": "Financials",
        "name": "03hr0qd4qr",
        "parent": "Financials (Hns)",
        "parentfield": "custom_blocks",
        "parenttype": "Workspace"
        }
        ],
        "docstatus": 0,
        "doctype": "Workspace",
        "for_user": "",
        "hide_custom": 0,
        "idx": 0,
        "indicator_color": "green",
        "is_hidden": 0,
        "label": "Financials (Hns)",
        "links": [],
        "name": "Financials (Hns)",
        "number_cards": [],
        "parent_page": "",
        "public": 1,
        "quick_lists": [],
        "roles": [],
        "sequence_id": 3.0,
        "shortcuts": [],
        "title": "Financials (Hns)"
        },{
        "charts": [],
        "content": "[{\"id\":\"_Elj7dgeKj\",\"type\":\"custom_block\",\"data\":{\"custom_block_name\":\"gDashboards\",\"col\":12}}]",
        "custom_blocks": [
        {
        "custom_block_name": "gDashboards",
        "docstatus": 0,
        "doctype": "Workspace Custom Block",
        "idx": 1,
        "label": "gDashboards",
        "name": "1kjjrpn65u",
        "parent": "gDashboards (Hns)",
        "parentfield": "custom_blocks",
        "parenttype": "Workspace"
        }
        ],
        "docstatus": 0,
        "doctype": "Workspace",
        "for_user": "",
        "hide_custom": 0,
        "icon": "",
        "idx": 0,
        "indicator_color": "",
        "is_hidden": 0,
        "label": "gDashboards (Hns)",
        "links": [],
        "name": "gDashboards (Hns)",
        "number_cards": [],
        "parent_page": "",
        "public": 1,
        "quick_lists": [],
        "roles": [],
        "sequence_id": 6.0,
        "shortcuts": [],
        "title": "gDashboards (Hns)"
        },{
        "charts": [],
        "content": "[{\"id\":\"n3njgLcUqh\",\"type\":\"custom_block\",\"data\":{\"custom_block_name\":\"Masters\",\"col\":12}}]",
        "custom_blocks": [
        {
        "custom_block_name": "Masters",
        "docstatus": 0,
        "doctype": "Workspace Custom Block",
        "idx": 1,
        "label": "Masters",
        "name": "s962965ksv",
        "parent": "Masters (Hns)",
        "parentfield": "custom_blocks",
        "parenttype": "Workspace"
        }
        ],
        "docstatus": 0,
        "doctype": "Workspace",
        "for_user": "",
        "hide_custom": 0,
        "icon": "",
        "idx": 0,
        "indicator_color": "",
        "is_hidden": 0,
        "label": "Masters (Hns)",
        "links": [],
        "name": "Masters (Hns)",
        "number_cards": [],
        "parent_page": "",
        "public": 1,
        "quick_lists": [],
        "roles": [],
        "sequence_id": 1.0,
        "shortcuts": [],
        "title": "Masters (Hns)"
        },{
        "charts": [],
        "content": "[{\"id\":\"L7JnWJG6go\",\"type\":\"custom_block\",\"data\":{\"custom_block_name\":\"HnsTools\",\"col\":12}}]",
        "custom_blocks": [
        {
        "custom_block_name": "HnsTools",
        "docstatus": 0,
        "doctype": "Workspace Custom Block",
        "idx": 1,
        "label": "HnsTools",
        "name": "tqthaau7nd",
        "parent": "Tools (Hns)",
        "parentfield": "custom_blocks",
        "parenttype": "Workspace"
        }
        ],
        "docstatus": 0,
        "doctype": "Workspace",
        "for_user": "",
        "hide_custom": 0,
        "idx": 0,
        "indicator_color": "green",
        "is_hidden": 0,
        "label": "Tools (Hns)",
        "links": [],
        "name": "Tools (Hns)",
        "number_cards": [],
        "parent_page": "",
        "public": 1,
        "quick_lists": [],
        "roles": [],
        "sequence_id": 4.0,
        "shortcuts": [],
        "title": "Tools (Hns)"
        },{
        "charts": [],
        "content": "[{\"id\":\"jKSDxt_2te\",\"type\":\"custom_block\",\"data\":{\"custom_block_name\":\"Transactions\",\"col\":12}}]",
        "custom_blocks": [
        {
        "custom_block_name": "Transactions",
        "docstatus": 0,
        "doctype": "Workspace Custom Block",
        "idx": 1,
        "label": "Transactions",
        "name": "59obhcbtoa",
        "parent": "Transactions (Hns)",
        "parentfield": "custom_blocks",
        "parenttype": "Workspace"
        }
        ],
        "docstatus": 0,
        "doctype": "Workspace",
        "for_user": "",
        "hide_custom": 0,
        "icon": "",
        "idx": 0,
        "indicator_color": "",
        "is_hidden": 0,
        "label": "Transactions (Hns)",
        "links": [],
        "name": "Transactions (Hns)",
        "number_cards": [],
        "parent_page": "",
        "public": 1,
        "quick_lists": [],
        "roles": [],
        "sequence_id": 2.0,
        "shortcuts": [],
        "title": "Transactions (Hns)"
        }]"""
    default_entry("Workspace", workspace)
    ##### Workspace - Default Entry - 23-05-2026 - 6 Records - End #####
    
    ##### User wise Report Access Analysis - DynaRep : Hns Report Choice Details : 2 records - Start - 23-05-2026 #####
    rep_choice = r"""[{
        "additional_fields": "",
        "allow_all_users": 1,
        "allowed_role_list": "System Manager",
        "allowed_user_list": "",
        "custom_column_fotmatting": [],
        "docstatus": 0,
        "doctype": "Hns Report Choice Details",
        "enabled": 1,
        "formatting_parameters": "",
        "group_page_eject": 0,
        "idx": 0,
        "items": [
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "dat",
        "fieldtype": "Data",
        "group": "",
        "group_show_on": "",
        "idx": 1,
        "is_unique_pivot_col": 0,
        "label": "Gen.Date",
        "link_field": "",
        "name": "ju0h7g7u42",
        "parent": "hmi32v1d3l",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 100.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "tim",
        "fieldtype": "Data",
        "group": "",
        "group_show_on": "",
        "idx": 2,
        "is_unique_pivot_col": 0,
        "label": "Gen.Time",
        "link_field": "",
        "name": "ju0pb3viml",
        "parent": "hmi32v1d3l",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 100.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "user_name",
        "fieldtype": "Data",
        "group": "",
        "group_show_on": "",
        "idx": 3,
        "is_unique_pivot_col": 0,
        "label": "Gen.By",
        "link_field": "",
        "name": "ju07v65aoe",
        "parent": "hmi32v1d3l",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 150.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "user_master_name",
        "fieldtype": "Data",
        "group": "1",
        "idx": 4,
        "is_unique_pivot_col": 0,
        "label": "User Name",
        "link_field": "",
        "name": "ju0fhe3vsj",
        "parent": "hmi32v1d3l",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 1,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 1,
        "width": 200.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "report_name",
        "fieldtype": "Data",
        "group": "2",
        "idx": 5,
        "is_unique_pivot_col": 0,
        "label": "Report Name.",
        "link_field": "",
        "name": "ju02n3e3m5",
        "parent": "hmi32v1d3l",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 1,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 1,
        "width": 400.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "report_selected",
        "fieldtype": "Data",
        "group": "",
        "group_show_on": "",
        "idx": 6,
        "is_unique_pivot_col": 0,
        "label": "Report Choice",
        "link_field": "",
        "name": "ju0klci8rt",
        "parent": "hmi32v1d3l",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 150.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 2,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "total_row",
        "fieldtype": "Int",
        "group": "",
        "group_show_on": "",
        "idx": 7,
        "is_unique_pivot_col": 0,
        "label": "Total Rows",
        "link_field": "",
        "name": "ju06g6ud6k",
        "parent": "hmi32v1d3l",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 1,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "count",
        "total": 1,
        "width": 100.0
        },
        {
        "align": "right",
        "date_format": "",
        "decimal": 2,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "time_in_secs",
        "fieldtype": "Float",
        "group": "",
        "group_show_on": "",
        "idx": 8,
        "is_unique_pivot_col": 0,
        "label": "Tot Sconds",
        "link_field": "",
        "name": "ju011j8lqg",
        "parent": "hmi32v1d3l",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 100.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "from_date",
        "fieldtype": "Data",
        "group": "",
        "group_show_on": "",
        "idx": 9,
        "is_unique_pivot_col": 0,
        "label": "From Dt.",
        "link_field": "",
        "name": "ju09q734ea",
        "parent": "hmi32v1d3l",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 100.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "to_date",
        "fieldtype": "Data",
        "group": "",
        "group_show_on": "",
        "idx": 10,
        "is_unique_pivot_col": 0,
        "label": "To Dt.",
        "link_field": "",
        "name": "ju00ueaivc",
        "parent": "hmi32v1d3l",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 100.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "session_milestone",
        "fieldtype": "Data",
        "group": "",
        "group_show_on": "",
        "idx": 11,
        "is_unique_pivot_col": 0,
        "label": "Milestone",
        "link_field": "",
        "name": "ju01mpqii4",
        "parent": "hmi32v1d3l",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 100.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "filter_condition",
        "fieldtype": "Data",
        "group": "",
        "group_show_on": "",
        "idx": 12,
        "is_unique_pivot_col": 0,
        "label": "Filters",
        "link_field": "",
        "name": "ju0n80s23a",
        "parent": "hmi32v1d3l",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 200.0
        }
        ],
        "join_table": "",
        "name": "hmi32v1d3l",
        "preset_filters": "",
        "remove_zero_col_total": 0,
        "remove_zero_row_total": 0,
        "report_choice": "User and Report wise",
        "report_id": "User wise Report Access Analysis - DynaRep - User and Report wise - User and Report wise",
        "report_list_separator": 0,
        "report_mode": "Only Summary",
        "report_name": "User wise Report Access Analysis - DynaRep",
        "report_parameters": "",
        "select_allowed_role": [
        {
        "docstatus": 0,
        "doctype": "User Role",
        "idx": 1,
        "name": "ju0d76ii79",
        "parent": "hmi32v1d3l",
        "parentfield": "select_allowed_role",
        "parenttype": "Hns Report Choice Details",
        "role": "System Manager"
        }
        ],
        "select_allowed_user": [],
        "show_columns": 0,
        "sort_order": "",
        "variant": "User and Report wise"
        },{
        "additional_fields": "",
        "allow_all_users": 1,
        "allowed_role_list": "System Manager",
        "allowed_user_list": "",
        "custom_column_fotmatting": [],
        "docstatus": 0,
        "doctype": "Hns Report Choice Details",
        "enabled": 1,
        "formatting_parameters": "",
        "group_page_eject": 0,
        "idx": 0,
        "items": [
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "dat",
        "fieldtype": "Data",
        "group": "",
        "group_show_on": "",
        "idx": 1,
        "is_unique_pivot_col": 0,
        "label": "Gen.Date",
        "link_field": "",
        "name": "ksp35n4h9l",
        "parent": "kbc4a7d39r",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 100.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "tim",
        "fieldtype": "Data",
        "group": "",
        "group_show_on": "",
        "idx": 2,
        "is_unique_pivot_col": 0,
        "label": "Gen.Time",
        "link_field": "",
        "name": "kspcn221pv",
        "parent": "kbc4a7d39r",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 100.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "user_name",
        "fieldtype": "Data",
        "group": "",
        "group_show_on": "",
        "idx": 3,
        "is_unique_pivot_col": 0,
        "label": "Gen.By",
        "link_field": "",
        "name": "ksp7acpvrc",
        "parent": "kbc4a7d39r",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 150.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "user_master_name",
        "fieldtype": "Data",
        "group": "",
        "group_show_on": "",
        "idx": 4,
        "is_unique_pivot_col": 0,
        "label": "User Name",
        "link_field": "",
        "name": "kspfg5i62q",
        "parent": "kbc4a7d39r",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 200.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "report_name",
        "fieldtype": "Data",
        "group": "2",
        "idx": 5,
        "is_unique_pivot_col": 0,
        "label": "Report Name.",
        "link_field": "",
        "name": "kspi6ka88v",
        "parent": "kbc4a7d39r",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 1,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 1,
        "width": 400.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "report_selected",
        "fieldtype": "Data",
        "group": "",
        "group_show_on": "",
        "idx": 6,
        "is_unique_pivot_col": 0,
        "label": "Report Choice",
        "link_field": "",
        "name": "ksp2p8kb24",
        "parent": "kbc4a7d39r",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 150.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 2,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "total_row",
        "fieldtype": "Int",
        "group": "",
        "group_show_on": "",
        "idx": 7,
        "is_unique_pivot_col": 0,
        "label": "Total Rows",
        "link_field": "",
        "name": "ksp44r166m",
        "parent": "kbc4a7d39r",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 1,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "count",
        "total": 1,
        "width": 100.0
        },
        {
        "align": "right",
        "date_format": "",
        "decimal": 2,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "time_in_secs",
        "fieldtype": "Float",
        "group": "",
        "group_show_on": "",
        "idx": 8,
        "is_unique_pivot_col": 0,
        "label": "Tot Sconds",
        "link_field": "",
        "name": "kspomn127q",
        "parent": "kbc4a7d39r",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 100.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "from_date",
        "fieldtype": "Data",
        "group": "",
        "group_show_on": "",
        "idx": 9,
        "is_unique_pivot_col": 0,
        "label": "From Dt.",
        "link_field": "",
        "name": "kspret3ohd",
        "parent": "kbc4a7d39r",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 100.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "to_date",
        "fieldtype": "Data",
        "group": "",
        "group_show_on": "",
        "idx": 10,
        "is_unique_pivot_col": 0,
        "label": "To Dt.",
        "link_field": "",
        "name": "kspaq78ik8",
        "parent": "kbc4a7d39r",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 100.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "session_milestone",
        "fieldtype": "Data",
        "group": "",
        "group_show_on": "",
        "idx": 11,
        "is_unique_pivot_col": 0,
        "label": "Milestone",
        "link_field": "",
        "name": "ksp7g3kf30",
        "parent": "kbc4a7d39r",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 100.0
        },
        {
        "align": "left",
        "date_format": "",
        "decimal": 0,
        "docstatus": 0,
        "doctype": "Hns Report Choice Details Items",
        "fieldname": "filter_condition",
        "fieldtype": "Data",
        "group": "",
        "group_show_on": "",
        "idx": 12,
        "is_unique_pivot_col": 0,
        "label": "Filters",
        "link_field": "",
        "name": "ksp1r0hvgp",
        "parent": "kbc4a7d39r",
        "parentfield": "items",
        "parenttype": "Hns Report Choice Details",
        "pivot_area": "",
        "ref_doctype": "",
        "show_column": 0,
        "sort": "",
        "sort_by": "ascending",
        "summary_type": "",
        "total": 0,
        "width": 200.0
        }
        ],
        "join_table": "",
        "name": "kbc4a7d39r",
        "preset_filters": "",
        "remove_zero_col_total": 0,
        "remove_zero_row_total": 0,
        "report_choice": "Report Wise",
        "report_id": "User wise Report Access Analysis - DynaRep - Report Wise - Report Wise",
        "report_list_separator": 0,
        "report_mode": "Only Summary",
        "report_name": "User wise Report Access Analysis - DynaRep",
        "report_parameters": "",
        "select_allowed_role": [
        {
        "docstatus": 0,
        "doctype": "User Role",
        "idx": 1,
        "name": "kspeqm0sl0",
        "parent": "kbc4a7d39r",
        "parentfield": "select_allowed_role",
        "parenttype": "Hns Report Choice Details",
        "role": "System Manager"
        }
        ],
        "select_allowed_user": [],
        "show_columns": 0,
        "sort_order": "",
        "variant": "Report Wise"
        }]"""
    default_entry("Hns Report Choice Details", rep_choice)
    ##### User wise Report Access Analysis - DynaRep : Hns Report Choice Details : 2 records - End - 23-05-2026 #####
    
    # Default Hns Draft Controller Entry -- start
    DC_PO = r"""{
        "approve_limit": 0,
        "disabled": 0,
        "docstatus": 0,
        "doctype": "Hns Draft Controller",
        "document_limit": 10,
        "idx": 0,
        "name": "Purchase Order",
        "ref_doctype": "Purchase Order",
        "user_limit": 5
    }"""
    default_entry("Hns Draft Controller", DC_PO, {"name":"Purchase Order"})
    
    DC_PR = r"""{
        "approve_limit": 0,
        "disabled": 0,
        "docstatus": 0,
        "doctype": "Hns Draft Controller",
        "document_limit": 10,
        "idx": 0,
        "name": "Purchase Receipt",
        "ref_doctype": "Purchase Receipt",
        "user_limit": 5
    }"""
    default_entry("Hns Draft Controller", DC_PR, {"name": "Purchase Receipt"})
    
    DC_PI = r"""{
        "approve_limit": 0,
        "disabled": 0,
        "docstatus": 0,
        "doctype": "Hns Draft Controller",
        "document_limit": 10,
        "idx": 0,
        "name": "Purchase Invoice",
        "ref_doctype": "Purchase Invoice",
        "user_limit": 5
    }"""
    default_entry("Hns Draft Controller", DC_PI, {"name":"Purchase Invoice"})
    
    DC_SO = r"""{
        "approve_limit": 0,
        "disabled": 0,
        "docstatus": 0,
        "doctype": "Hns Draft Controller",
        "document_limit": 10,
        "idx": 0,
        "name": "Sales Order",
        "ref_doctype": "Sales Order",
        "user_limit": 5
    }"""
    default_entry("Hns Draft Controller", DC_SO, {"name": "Sales Order"})
    
    DC_DN = r"""{
        "approve_limit": 0,
        "disabled": 0,
        "docstatus": 0,
        "doctype": "Hns Draft Controller",
        "document_limit": 10,
        "idx": 0,
        "name": "Delivery Note",
        "ref_doctype": "Delivery Note",
        "user_limit": 5
    }"""
    default_entry("Hns Draft Controller", DC_DN, {"name": "Delivery Note"})
    
    DC_SI = r"""{
        "approve_limit": 0,
        "disabled": 0,
        "docstatus": 0,
        "doctype": "Hns Draft Controller",
        "document_limit": 10,
        "idx": 0,
        "name": "Sales Invoice",
        "ref_doctype": "Sales Invoice",
        "user_limit": 5
    }"""
    default_entry("Hns Draft Controller", DC_SI, {"name": "Sales Invoice"})
    # Default Hns Draft Controller Entry -- end