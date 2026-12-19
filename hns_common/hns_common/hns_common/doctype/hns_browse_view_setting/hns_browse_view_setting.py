# Copyright (c) 2026, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class HnsBrowseViewSetting(Document):
	
	@frappe.whitelist()
	def get_view_detail(doc):
		if doc.view:
			res = frappe.db.sql(f"""DESCRIBE {doc.view}""", as_dict=1)
			return res
