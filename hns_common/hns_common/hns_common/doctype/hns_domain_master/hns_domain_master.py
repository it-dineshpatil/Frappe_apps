# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class HnsDomainMaster(Document):
	def before_save(self):
		user_string = ''
		for i in self.user:
			user_string += i.user + ', '
		self.db_set("user_string",user_string)
