# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document
import frappe


class HnsUrlSubGroupMaster(Document):
	# def before_save(self):
	# 	# count = frappe.db.count("Hns Url Sub Group Master")
	# 	if self.is_new():
	# 		max_sequence = frappe.db.sql("SELECT MAX(sequence) FROM `tabHns Url Sub Group Master`", as_list=True)[0][0]
	# 		print("Line 14",max_sequence)
	# 		self.sequence = max_sequence + 1


	@frappe.whitelist()
	def get_max_sequence(self):
		max_sequence = frappe.db.sql("SELECT MAX(sequence) FROM `tabHns Url Sub Group Master`", as_list=True)[0][0]
		# return max_sequence
		return (max_sequence or 0) + 1