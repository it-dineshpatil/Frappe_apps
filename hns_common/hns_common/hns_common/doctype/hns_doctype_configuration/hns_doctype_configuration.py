# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.model.meta import get_meta

class HnsDoctypeConfiguration(Document):
	# pass

	@frappe.whitelist()
	def new_field_save(self):
		print("Line 13")
		if not frappe.get_meta(self.ref_doctype).has_field("custom_doctype_title") and self.title_formula:

			doc_type = frappe.get_doc('DocType', self.ref_doctype)

			if doc_type.custom:
				doc_type.append("fields", {
					"label":"doctype_title",
					"fieldname":"custom_doctype_title",
					"fieldtype":"Data",
					"no_copy":1
					})
				doc_type.save()
			else:			
				doc = frappe.new_doc("Custom Field")
				doc.dt = self.ref_doctype
				doc.label = "doctype_title"		
				doc.fieldtype="Data"
				doc.hidden = 1
				doc.no_copy =1
				doc.insert()
			

		if self.ref_doctype:
			doc_type = frappe.get_doc("DocType",self.ref_doctype)

			if self.title_formula:
				doc_type.db_set("title_field","custom_doctype_title")

			doc_type.db_set("default_view",self.default_view)
			doc_type.db_set("search_fields",self.search_fields)

			ref_name = frappe.db.get_value("Property Setter",{"doc_type":self.ref_doctype,"property":"title_field"},["name"])			
			if ref_name and self.title_formula:
				print("Line 33",ref_name)
				doc_upd = frappe.get_doc("Property Setter",ref_name)
				doc_upd.value = "custom_doctype_title"
				doc_upd.save()

			ref_name = frappe.db.get_value("Property Setter",{"doc_type":self.ref_doctype,"property":"search_fields"},["name"])
			if ref_name:
				print("Line 41",ref_name)
				doc_upd = frappe.get_doc("Property Setter",ref_name)
				doc_upd.value = self.search_fields
				doc_upd.save()

