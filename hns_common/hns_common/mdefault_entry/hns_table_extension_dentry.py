import frappe
from hns_common.custom_default_entry import default_entry

@frappe.whitelist()
def add_default_entry():
    #### Sales Invoice : Hns Table Extension Master ####
    te_si = r"""{
        "doc_type": "Sales Invoice",
        "docstatus": 0,
        "doctype": "Hns Table Extension Master",
        "fields": [
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_vehicle",
        "field_name": "custom_hns_dim_vehicle",
        "idx": 1,
        "name": "deopamqqti",
        "owner": "Administrator",
        "parent": "Sales Invoice",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        },
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_premise",
        "field_name": "custom_hns_dim_premise",
        "idx": 2,
        "name": "depmqjui98",
        "owner": "Administrator",
        "parent": "Sales Invoice",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        },
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_account",
        "field_name": "custom_hns_dim_account",
        "idx": 3,
        "name": "hm7tpsl9g0",
        "owner": "Administrator",
        "parent": "Sales Invoice",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        },
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_department",
        "field_name": "custom_hns_dim_department",
        "idx": 4,
        "name": "hm7sudoarl",
        "owner": "Administrator",
        "parent": "Sales Invoice",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        },
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_employee",
        "field_name": "custom_hns_dim_employee",
        "idx": 6,
        "name": "hm736u0aoq",
        "parent": "Sales Invoice",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        }
        ],
        "idx": 0,
        "name": "Sales Invoice",
        "owner": "Administrator"
        }"""
    default_entry("Hns Table Extension Master", te_si, {"name":"Sales Invoice"})
    
    te_pi = r"""{
        "doc_type": "Purchase Invoice",
        "docstatus": 0,
        "doctype": "Hns Table Extension Master",
        "fields": [
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_account",
        "field_name": "custom_hns_dim_account",
        "idx": 1,
        "name": "dq88tm3qfu",
        "owner": "Administrator",
        "parent": "Purchase Invoice",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        },
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_employee",
        "field_name": "custom_hns_dim_employee",
        "idx": 2,
        "name": "glhk7q9jr4",
        "owner": "Administrator",
        "parent": "Purchase Invoice",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        },
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_department",
        "field_name": "custom_hns_dim_department",
        "idx": 3,
        "name": "glhmo4aorh",
        "owner": "Administrator",
        "parent": "Purchase Invoice",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        },
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_vehicle",
        "field_name": "custom_hns_dim_vehicle",
        "idx": 5,
        "name": "glhp2k7c4s",
        "owner": "Administrator",
        "parent": "Purchase Invoice",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        },
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_premise",
        "field_name": "custom_hns_dim_premise",
        "idx": 6,
        "name": "glhutanhu9",
        "owner": "Administrator",
        "parent": "Purchase Invoice",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        }
        ],
        "idx": 0,
        "name": "Purchase Invoice",
        "owner": "Administrator"
        }"""
    default_entry("Hns Table Extension Master", te_pi, {"name":"Purchase Invoice"})
    
    te_je = r"""{
        "doc_type": "Journal Entry",
        "docstatus": 0,
        "doctype": "Hns Table Extension Master",
        "fields": [
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_account",
        "field_name": "custom_hns_dim_account",
        "idx": 1,
        "name": "k924je6ok0",
        "owner": "Administrator",
        "parent": "Journal Entry",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        },
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_employee",
        "field_name": "custom_hns_dim_employee",
        "idx": 2,
        "name": "k92p11r660",
        "owner": "Administrator",
        "parent": "Journal Entry",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        },
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_department",
        "field_name": "custom_hns_dim_department",
        "idx": 3,
        "name": "k92hqahvkf",
        "owner": "Administrator",
        "parent": "Journal Entry",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        },
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_vehicle",
        "field_name": "custom_hns_dim_vehicle",
        "idx": 5,
        "name": "k924f587iu",
        "owner": "Administrator",
        "parent": "Journal Entry",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        },
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_premise",
        "field_name": "custom_hns_dim_premise",
        "idx": 6,
        "name": "k92hqhd29t",
        "owner": "Administrator",
        "parent": "Journal Entry",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        }
        ],
        "idx": 0,
        "name": "Journal Entry",
        "owner": "Administrator"
        }
    """
    default_entry("Hns Table Extension Master", te_je, {"name":"Journal Entry"})
    
    te_gl = r"""{
        "doc_type": "GL Entry",
        "docstatus": 0,
        "doctype": "Hns Table Extension Master",
        "fields": [
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_account",
        "field_name": "custom_hns_dim_account",
        "idx": 1,
        "name": "lqre3cbv6v",
        "owner": "Administrator",
        "parent": "GL Entry",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        },
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_employee",
        "field_name": "custom_hns_dim_employee",
        "idx": 2,
        "name": "lqr4na2peu",
        "owner": "Administrator",
        "parent": "GL Entry",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        },
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_department",
        "field_name": "custom_hns_dim_department",
        "idx": 3,
        "name": "lqr56e4fvm",
        "owner": "Administrator",
        "parent": "GL Entry",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        },
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_vehicle",
        "field_name": "custom_hns_dim_vehicle",
        "idx": 5,
        "name": "lqrk50dmge",
        "owner": "Administrator",
        "parent": "GL Entry",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        },
        {
        "docstatus": 0,
        "doctype": "Hns Table Extension Master Item",
        "extend_field_name": "custom_hns_dim_premise",
        "field_name": "custom_hns_dim_premise",
        "idx": 6,
        "name": "lqrnp6s37o",
        "owner": "Administrator",
        "parent": "GL Entry",
        "parentfield": "fields",
        "parenttype": "Hns Table Extension Master"
        }
        ],
        "idx": 0,
        "name": "GL Entry",
        "owner": "Administrator"
        }"""
    default_entry("Hns Table Extension Master", te_gl, {"name":"GL Entry"})