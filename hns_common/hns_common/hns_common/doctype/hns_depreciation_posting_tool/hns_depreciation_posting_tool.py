# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from erpnext.assets.doctype.asset.depreciation import post_depreciation_entries


class HnsDepreciationpostingTool(Document):
	pass
	@frappe.whitelist()
	def hns_post_depreciation_entries(self):
		date = self.date
		post_depreciation_entries(date)