# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class HnsPrintFormatLog(Document):
    pass    
     

def gen_print_log(**args):
	if args.get("mode")  == "new" or not args.get("mode"):
		if not frappe.db.exists("Hns Print Format Log",{"ref_doctype":args.get("ref_voucher"),"ref_voucher":args.get("ref_voucher"),"status":"Queued"}):
			doc = frappe.new_doc("Hns Print Format Log")
			doc.print_format = args.get("print_format") 
			doc.ref_doctype = args.get("ref_doctype") 
			doc.ref_voucher = args.get("ref_voucher") 
			doc.status = "Queued"
			doc.save()
			return doc.name
	if args.get("mode")  == "upd":
		return frappe.db.set_value("Hns Print Format Log",args.get("log_id"),"status","Completed")
	if args.get("mode")  == "error":
		return frappe.db.set_value("Hns Print Format Log",args.get("log_id"),{"status":"Failed","error":args.get("error_msg")})  