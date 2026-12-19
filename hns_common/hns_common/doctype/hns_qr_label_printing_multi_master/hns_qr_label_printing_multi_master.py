# Copyright (c) 2026, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class HnsQRLabelPrintingMultiMaster(Document):
	def before_save(self):
		if self.value:
			self.qr_value = self.value
		if self.mode:
			self.qr_suffix = f"^^{self.qr_mode}"
