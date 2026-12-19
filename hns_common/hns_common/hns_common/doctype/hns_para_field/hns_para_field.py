# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils.data import flt
import math


from frappe.model.document import Document

class HnsParaField(Document):	

	@frappe.whitelist()
	def Add_Doc_Details(self):

		if not self.doc_type:
			frappe.throw("Doc Type Not Found !!!")
			return False
		
		to_remove = []
		for item in self.get("field_item"):
			to_remove.append(item)
		[self.remove(d) for d in to_remove]			

		# doc = frappe.get_doc("DocType",self.doc_type)				
		# values = {'dt': self.doc_type}	
		doc = frappe.db.sql("""
		select label,fieldtype,fieldname from `tabCustom Field`
		WHERE 1=1 and dt = '{dt}'
		union all 
		select label,fieldtype,fieldname from `tabDocField`
		where 1=1 and parent = '{dt}'
		""".format(
				dt=self.doc_type
			),as_dict=1,
		)

		
		# print(dt)
		# print("""
		# select label,fieldtype,fieldname from `tabCustom Field`
		# WHERE dt = %(dt)s
		# union all 
		# select label,fieldtype,fieldname from `tabDocField`
		# where parent = %(dt)s
		# """)

		# 		doc_order=frappe.db.sql("""
		# 	select name from `tabHns Integration Website Ecomp` 
		# 	where 1=1 and order_no='{conditions}'
		# 	order by order_no
		# 	"""	.format(
		# 		conditions=i.order_no
		# 		),				
		# 		as_dict=1,	
		# 	)
		

		if doc:
			for i in doc:
				self.append("field_item",{
				"change_column_name":i.label,
				"original_column_name":i.label,
				"data_type":i.fieldtype,
				"fieldname":i.fieldname
				})

			return True

	@frappe.whitelist()
	def Update_Doc_Details(self):
		
		values = {'dt': self.doc_type}	
		doc = frappe.db.sql("""
			select label,fieldtype,fieldname from `tabCustom Field`
			WHERE dt = %(dt)s
			""", values=values,as_dict=1)

		# doc = frappe.get_doc("DocType",self.doc_type)				

		if doc:
			for i in doc:
				Flag = False				
				for item in self.get("field_item"):
					if item.fieldname == i.fieldname:
						Flag = True

				if not Flag:
					self.append("field_item",{
					"change_column_name":i.label,
					"original_column_name":i.label,
					"data_type":i.fieldtype,		
					"fieldname":i.fieldname
					})

		if self.get("field_item"):
			to_remove= []
			for item in self.get("field_item"):
					DelFlag = True
					for i in doc:
						if item.fieldname == i.fieldname:			
							DelFlag = False
					if DelFlag:
						to_remove.append(item)
			[self.remove(d) for d in to_remove]		
		return True
	