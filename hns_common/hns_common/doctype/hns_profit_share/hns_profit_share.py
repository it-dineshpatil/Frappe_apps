# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class HnsProfitShare(Document):
	def before_save(self):
		if self.share_details:
			total = sum(row.share for row in self.share_details if row.share)
			if total != 100.00:
				frappe.throw(f"Total Share must be exactly 100. Current total: {total:.2f}")

					
  