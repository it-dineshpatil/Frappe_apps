# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class HnsLayoutLog(Document):
	pass


def make_layout_log(**args):
    
    log_doc = frappe.new_doc("Hns Layout Log")
    log_doc.user = frappe.session.user  
    log_doc.reference_doctype = args.get("ref_doctype")
    # log_doc.voucher = args.get("ref_doctype") or None
    log_doc.layout_name = args.get("layout_name") 
    log_doc.output_name = args.get("output_name") or ""
    log_doc.output_type = args.get("output_type") or "PDF"
    log_doc.file_path = args.get("file_path") or ""

    log_doc.insert(ignore_permissions=True)
