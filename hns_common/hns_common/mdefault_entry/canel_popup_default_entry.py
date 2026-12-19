import frappe
from hns_common.custom_default_entry import default_entry

@frappe.whitelist()
def add_default_entry():
    ##### Analytics Master : Default Entry #####
    # Sales Invoice - Popup Start #
    si_popup = r"""{
        "allow_user": [],
        "description": "",
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Sales Invoice",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "posting_date",
        "is_child": 0,
        "short_name": "Data Entry Mistake"
        }"""
    default_entry("Hns Analytics Master", si_popup, {"doc_type":"Sales Invoice", "display_mode":"Popup", "short_name":"Data Entry Mistake", "event_field":"Cancel"})
    
    sid_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Sales Invoice",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "remarks",
        "is_child": 0,
        "short_name": "Duplicate Entry"
        }"""
    default_entry("Hns Analytics Master", sid_popup, {"doc_type":"Sales Invoice", "display_mode":"Popup", "short_name":"Duplicate Entry", "event_field":"Cancel"})
    
    sir_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Sales Invoice",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "posting_date",
        "is_child": 0,
        "short_name": "Rate Issue"
        }"""
    default_entry("Hns Analytics Master", sir_popup, {"doc_type":"Sales Invoice", "display_mode":"Popup", "short_name":"Rate Issue", "event_field":"Cancel"})
    # Sales Invoice - Popup End #
    
    # Delivery Note - Popup Start #
    dn_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Delivery Note",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "return_against",
        "is_child": 0,
        "short_name": "Data Entry Mistake"
        }"""
    default_entry("Hns Analytics Master", dn_popup, {"doc_type":"Delivery Note", "display_mode":"Popup", "short_name":"Data Entry Mistake", "event_field":"Cancel"})
    
    dnd_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Delivery Note",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "return_against",
        "is_child": 0,
        "short_name": "Duplicate Entry"
        }"""
    default_entry("Hns Analytics Master", dnd_popup, {"doc_type":"Delivery Note", "display_mode":"Popup", "short_name":"Duplicate Entry", "event_field":"Cancel"})
    
    dnr_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Delivery Note",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "return_against",
        "is_child": 0,
        "short_name": "Rate Issue"
        }"""
    default_entry("Hns Analytics Master", dnr_popup, {"doc_type":"Delivery Note", "display_mode":"Popup", "short_name":"Rate Issue", "event_field":"Cancel"})
    # Delivery Note - Popup End #
    
    # Sales Order - Popup Start #
    so_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Sales Order",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "custom_hns_doc_remarks",
        "is_child": 0,
        "short_name": "Data Entry Mistake"
        }"""
    default_entry("Hns Analytics Master", so_popup, {"doc_type":"Sales Order", "display_mode":"Popup", "short_name":"Data Entry Mistake", "event_field":"Cancel"})
    
    sod_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Sales Order",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "custom_hns_doc_remarks",
        "is_child": 0,
        "short_name": "Duplicate Entry"
        }"""
    default_entry("Hns Analytics Master", sod_popup, {"doc_type":"Sales Order", "display_mode":"Popup", "short_name":"Duplicate Entry", "event_field":"Cancel"})
    
    soc_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Sales Order",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "custom_hns_doc_remarks",
        "is_child": 0,
        "short_name": "Order Cancelled"
        }"""
    default_entry("Hns Analytics Master", soc_popup, {"doc_type":"Sales Order", "display_mode":"Popup", "short_name":"Order Cancelled", "event_field":"Cancel"})
    
    sor_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Sales Order",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "custom_hns_doc_remarks",
        "is_child": 0,
        "short_name": "Rate Issue"
        }"""
    default_entry("Hns Analytics Master", sor_popup, {"doc_type":"Sales Order", "display_mode":"Popup", "short_name":"Rate Issue", "event_field":"Cancel"})
    # Sales Order - Popup End #
    
    # Purchase Invoice - Popup Start #
    pi_popup = r"""{
        "allow_user": [],
        "description": "",
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Purchase Invoice",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "custom_hns_doc_remarks",
        "is_child": 0,
        "short_name": "Data Entry Mistake"
        }"""
    default_entry("Hns Analytics Master", pi_popup, {"doc_type":"Purchase Invoice", "display_mode":"Popup", "short_name":"Data Entry Mistake", "event_field":"Cancel"})
    
    pid_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Purchase Invoice",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "custom_hns_doc_remarks",
        "is_child": 0,
        "short_name": "Duplicate Entry"
        }"""
    default_entry("Hns Analytics Master", pid_popup, {"doc_type":"Purchase Invoice", "display_mode":"Popup", "short_name":"Duplicate Entry", "event_field":"Cancel"})
    
    pir_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Purchase Invoice",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "custom_hns_doc_remarks",
        "is_child": 0,
        "short_name": "Rate Issue"
        }"""
    default_entry("Hns Analytics Master", pir_popup, {"doc_type":"Purchase Invoice", "display_mode":"Popup", "short_name":"Rate Issue", "event_field":"Cancel"})
    # Purchase Invoice - Popup End #
    
    # Purchase Receipt - Popup Start #
    pr_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Purchase Receipt",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "custom_hns_doc_remarks",
        "is_child": 0,
        "short_name": "Data Entry Mistake"
        }"""
    default_entry("Hns Analytics Master", pr_popup, {"doc_type":"Purchase Receipt", "display_mode":"Popup", "short_name":"Data Entry Mistake", "event_field":"Cancel"})
    
    prd_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Purchase Receipt",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "custom_hns_doc_remarks",
        "is_child": 0,
        "short_name": "Duplicate Entry"
        }"""
    default_entry("Hns Analytics Master", prd_popup, {"doc_type":"Purchase Receipt", "display_mode":"Popup", "short_name":"Duplicate Entry", "event_field":"Cancel"})
    
    prr_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Purchase Receipt",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "custom_hns_doc_remarks",
        "is_child": 0,
        "short_name": "Rate Issue"
        }"""
    default_entry("Hns Analytics Master", prr_popup, {"doc_type":"Purchase Receipt", "display_mode":"Popup", "short_name":"Rate Issue", "event_field":"Cancel"})
    # Purchase Receipt - Popup End #
    
    # Purchase Order - Popup Start #
    po_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Purchase Order",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "custom_hns_doc_remarks",
        "is_child": 0,
        "short_name": "Data Entry Mistake"
        }"""
    default_entry("Hns Analytics Master", po_popup, {"doc_type":"Purchase Order", "display_mode":"Popup", "short_name":"Data Entry Mistake", "event_field":"Cancel"})
    
    pod_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Purchase Order",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "custom_hns_doc_remarks",
        "is_child": 0,
        "short_name": "Duplicate Entry"
        }"""
    default_entry("Hns Analytics Master", pod_popup, {"doc_type":"Purchase Order", "display_mode":"Popup", "short_name":"Duplicate Entry", "event_field":"Cancel"})
    
    poc_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Purchase Order",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "custom_hns_doc_remarks",
        "is_child": 0,
        "short_name": "Order Cancelled"
        }"""
    default_entry("Hns Analytics Master", poc_popup, {"doc_type":"Purchase Order", "display_mode":"Popup", "short_name":"Order Cancelled", "event_field":"Cancel"})
    
    por_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Purchase Order",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "custom_hns_doc_remarks",
        "is_child": 0,
        "short_name": "Rate Issue"
        }"""
    default_entry("Hns Analytics Master", por_popup, {"doc_type":"Purchase Order", "display_mode":"Popup", "short_name":"Rate Issue", "event_field":"Cancel"})
    # Purchase Order - Popup End #
    
    # Journal Entry - Popup Start #
    je_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Journal Entry",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "custom_hns_notes",
        "is_child": 0,
        "short_name": "Data Entry Mistake"
        }"""
    default_entry("Hns Analytics Master", je_popup, {"doc_type":"Journal Entry", "display_mode":"Popup", "short_name":"Data Entry Mistake", "event_field":"Cancel"})
    
    jed_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Journal Entry",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "custom_hns_notes",
        "is_child": 0,
        "short_name": "Duplicate Entry"
        }"""
    default_entry("Hns Analytics Master", jed_popup, {"doc_type":"Journal Entry", "display_mode":"Popup", "short_name":"Duplicate Entry", "event_field":"Cancel"})
    # Journal Entry - Popup End #
    
    # Stock Entry - Popup Start #
    se_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Stock Entry",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "apply_putaway_rule",
        "is_child": 0,
        "short_name": "Data Entry Mistake"
        }"""
    default_entry("Hns Analytics Master", se_popup, {"doc_type":"Stock Entry", "display_mode":"Popup", "short_name":"Data Entry Mistake", "event_field":"Cancel"})
    
    sed_popup = r"""{
        "allow_user": [],
        "disable": 0,
        "display_mode": "Popup",
        "doc_type": "Stock Entry",
        "docstatus": 0,
        "doctype": "Hns Analytics Master",
        "event_field": "Cancel",
        "idx": 0,
        "insert_after": "apply_putaway_rule",
        "is_child": 0,
        "short_name": "Duplicate Entry"
        } """
    default_entry("Hns Analytics Master", sed_popup, {"doc_type":"Stock Entry", "display_mode":"Popup", "short_name":"Duplicate Entry", "event_field":"Cancel"})
    # Stock Entry - Popup End #