# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class HnsDataTransferSetting(Document):
	def validate(self):
		# if self.is_intercompany_transfer: 
		# 	if self.from_company == self.to_company:
		# 		frappe.throw("From Company and To Company same not allowed")
			
		if frappe.db.exists("Hns Data Transfer Setting",{"from_company":self.from_company,"is_intercompany_transfer":1,"to_company":self.to_company,"name":["!=",self.name]}):
			frappe.throw("Record Already Exists !!!")

		if frappe.db.exists("Hns Data Transfer Setting",{"website":self.website,"is_intercompany_transfer":0,"name":["!=",self.name]}):
			frappe.msgprint("Website Setting Already Exists !!!")


	def before_save(self):
		self.title = self.to_company if self.is_intercompany_transfer else self.website

	def get_token(self):
		return  f"token {self.api_key}:{self.api_secret}"

	def web_url(self):
		return self.website if self.website[-1] == "/" else self.website + '/'
