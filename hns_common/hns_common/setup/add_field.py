import frappe
from hns_common.utils.utils import add_doctype_field

def add_new_field():
    add_doctype_field("Buying Settings",{"fieldname": "default_email","fieldtype": "Link","label": "Default Email","insert_after":"project_update_frequency","options": "Email Account","link_filters":'[["Email Account","enable_outgoing","=",1]]'})
    add_doctype_field("Selling Settings",{"fieldname": "default_email","fieldtype": "Link","label": "Default Email","insert_after":"territory","options": "Email Account","link_filters":'[["Email Account","enable_outgoing","=",1]]'})
    add_doctype_field("Stock Settings",{"fieldname": "default_email","fieldtype": "Link","label": "Default Email","insert_after":"item_group","options": "Email Account","link_filters":'[["Email Account","enable_outgoing","=",1]]'})
    
    add_doctype_field("Bank Clearance",{"fieldname": "ledger_bal","fieldtype": "Currency","label": "Ledger Balance","insert_after":"include_pos_transactions", "read_only":1})
    add_doctype_field("Bank Clearance",{"fieldname": "hns_col_break","fieldtype": "Column Break","label": "","read_only": 1,"insert_after":"ledger_bal"})    
    add_doctype_field("Bank Clearance",{"fieldname": "hns_opening","fieldtype": "Currency","label": "Opening","insert_after":"hns_col_break"})    
    add_doctype_field("Bank Clearance",{"fieldname": "hns_debit","fieldtype": "Currency","label": "Debit","read_only": 1,"insert_after":"hns_opening"})
    add_doctype_field("Bank Clearance",{"fieldname": "hns_credit","fieldtype": "Currency","label": "Credit","read_only": 1,"insert_after":"hns_debit"})
    add_doctype_field("Bank Clearance",{"fieldname": "hns_balance","fieldtype": "Currency","label": "Balance","read_only": 1,"insert_after":"hns_credit"})

    add_doctype_field("Pricing Rule",{"no_copy":1,"fieldname": "hns_item_group","fieldtype": "Table","label": "Apply Rule On Hns Item Group","options": "Pricing Rule Hns Item Group","depends_on":"eval:doc.apply_on == 'Hns Item Group'","mandatory_depends_on":"eval:doc.apply_on == 'Hns Item Group'","insert_after":"brands"})
    add_doctype_field("Pricing Rule",{"no_copy":1,"fieldname": "hns_category","fieldtype": "Table","label": "Apply Rule On Hns Category","options": "Pricing Rule Hns Category","depends_on":"eval:doc.apply_on == 'Hns Category'","mandatory_depends_on":"eval:doc.apply_on == 'Hns Category'","insert_after":"brands"})
    add_doctype_field("Pricing Rule",{"no_copy":1,"fieldname": "other_hns_category","fieldtype": "Link","label": "Hns Category","options": "Hns Item Category","depends_on":"eval:doc.apply_rule_on_other == 'Hns Category'","insert_after":"other_brand"})
    add_doctype_field("Pricing Rule",{"no_copy":1,"fieldname": "other_hns_item_group","fieldtype": "Link","label": "Hns Item Group","options": "Hns Item Group","depends_on":"eval:doc.apply_rule_on_other == 'Hns Item Group'","insert_after":"other_brand"})

    add_doctype_field("Promotional Scheme",{"no_copy":1,"fieldname": "hns_item_group","fieldtype": "Table","label": "Apply Rule On Hns Item Group","options": "Pricing Rule Hns Item Group","depends_on":"eval:doc.apply_on == 'Hns Item Group'","mandatory_depends_on":"eval:doc.apply_on == 'Hns Item Group'","insert_after":"brands"})
    add_doctype_field("Promotional Scheme",{"no_copy":1,"fieldname": "hns_category","fieldtype": "Table","label": "Apply Rule On Hns Category","options": "Pricing Rule Hns Category","depends_on":"eval:doc.apply_on == 'Hns Category'","mandatory_depends_on":"eval:doc.apply_on == 'Hns Category'","insert_after":"brands"})
    add_doctype_field("Promotional Scheme",{"no_copy":1,"fieldname": "other_hns_category","fieldtype": "Link","label": "Hns Category","options": "Hns Item Category","depends_on":"eval:doc.apply_rule_on_other == 'Hns Category'","insert_after":"other_brand"})
    add_doctype_field("Promotional Scheme",{"no_copy":1,"fieldname": "other_hns_item_group","fieldtype": "Link","label": "Hns Item Group","options": "Hns Item Group","depends_on":"eval:doc.apply_rule_on_other == 'Hns Item Group'","insert_after":"other_brand"})

    add_doctype_field("Report",{"fieldname": "example","fieldtype": "HTML","label": "Example","options": "","depends_on":"","insert_after":"json"})
    
    
    add_doctype_field("Print Format",{"fieldname": "pdf_page_size","fieldtype": "Select","label": "PDF Page Size","insert_after":"pdf_generator","options": "A0\nA1\nA2\nA3\nA4\nA5\nA6\nA7\nA8\nA9\nB0\nB1\nB2\nB3\nB4\nB5\nB6\nB7\nB8\nB9\nB10\nC5E\nComm10E\nDLE\nExecutive\nFolio\nLedger\nLegal\nLetter\nTabloid\nCustom"})
    add_doctype_field("Print Format",{"fieldname": "pdf_page_height","fieldtype": "Float","label": "PDF Page Height (in mm)","insert_after":"pdf_page_size","depends_on": "eval:doc.pdf_page_size == \"Custom\""})
    add_doctype_field("Print Format",{"fieldname": "pdf_page_width","fieldtype": "Float","label": "PDF Page Width (in mm)","insert_after":"pdf_page_height","depends_on": "eval:doc.pdf_page_size == \"Custom\""})

    