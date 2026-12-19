# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class HnsGatePassScan(Document):
	@frappe.whitelist()
	def check_gate_pass(self,ref_doctype, ref_name):
		exists = frappe.db.exists(
			"Hns Gate Pass Out Log",
			{
				"ref_doctype": ref_doctype,
				"ref_name": ref_name,
				"status": "Out"
			}
		)
		return True if exists else False

