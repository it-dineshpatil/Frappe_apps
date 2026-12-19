# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils.data import flt
import math

class HnsIntegrationParameter(Document):
	# @frappe.whitelist()
	# def Add_Doc_Details(self):
		
	# 	if not self.para_doctype:
	# 		frappe.throw("Doc Type Not Found !!!")
	# 		return False
		
	# 	to_remove = []
	# 	for item in self.get("para_items"):
	# 		to_remove.append(item)
	# 	[self.remove(d) for d in to_remove]			
		
	# 	doctype_name = "Pre Order"		
	# 	fields = frappe.get_all("DocField", filters={"parent": doctype_name}, fields=["fieldname", "fieldtype"])		
	# 	for field in fields:
	# 		print(f"Field Name: {field.fieldname}, Field Type: {field.fieldtype}")

	# 	if field:
	# 		for i in fields:
	# 			self.append("para_items",{				
	# 			"para_label":i.label,
	# 			"para_datatype":i.fieldtype,
	# 			"para_feildname":i.fieldname
	# 			})

	# 	return True


	@frappe.whitelist()
	def Add_Doc_Details(self):
		doctype_name = "Pre Order"		
		fields = frappe.get_all("DocField", filters={"parent": doctype_name}, fields=["fieldname", "fieldtype"])		
		for field in fields:
			print(f"Field Name: {field.fieldname}, Field Type: {field.fieldtype}")
		
		if not self.para_doctype:
			frappe.throw("Doc Type Not Found !!!")
			return False
		
		to_remove = []
		for item in self.get("para_items"):
			to_remove.append(item)
		[self.remove(d) for d in to_remove]			

		# doc = frappe.get_doc("DocType",self.doc_type)				
		values = {'dt': self.para_doctype}	
		doc = frappe.db.sql("""
			select label,fieldtype,fieldname from `tabCustom Field`
			WHERE dt = %(dt)s
			and fieldtype <> 'Column Break'
			""", values=values,as_dict=1)
		
		if doc:
			for i in doc:
				self.append("para_items",{				
				"para_label":i.label,
				"para_datatype":i.fieldtype,
				"para_feildname":i.fieldname
				})

		return True

