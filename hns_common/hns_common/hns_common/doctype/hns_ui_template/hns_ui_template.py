# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.rate_limiter import _


class HnsUITemplate(Document):
	def on_trash(self):
		ps = frappe.db.exists("Property Setter", {"name": self.ref_doctype})
		if ps:
			psdoc = frappe.get_doc("Property Setter", ps)
			psdoc.delete()

	def set_property_setter(self):     
		if not (self.field and self.reference_doctype and self.show_when_list):
			frappe.throw(_("Missing required parameters: Field, DocType, UI Templates"))
	
		templates = [t.strip() for t in self.show_when_list.split(",") if t.strip()]
		Set_value = "eval:" + " || ".join([f'doc.custom_ui_template == \"{t}\"' for t in templates])
		property = 'depends_on'
		if self.apply_on == 'Hide':
			property = 'depends_on'
		elif self.apply_on == 'Mandatory':
			property = 'mandatory_depends_on'
		elif self.apply_on == 'Read Only':
			property = 'read_only_depends_on'
		if self.ref_doctype:
			psdoc = frappe.get_doc("Property Setter", self.ref_doctype)
			psdoc.doc_type = self.reference_doctype
			psdoc.field_name = self.field
			psdoc.property = property
			psdoc.value = Set_value
			psdoc.doctype_or_field = "DocField"
			psdoc.save()
			return	{"status": "updated"}
		else:
			ps = frappe.new_doc("Property Setter")
			ps.doc_type = self.reference_doctype
			ps.doctype_or_field = "DocField"
			ps.field_name = self.field
			ps.property = property
			ps.value = Set_value
			ps.insert()
			self.ref_doctype = ps.name
			return {"status": "created", "name": ps.name}

	def before_save(self):
		self.set_property_setter()
     
     
	# @frappe.whitelist()      
	# def set_property_setter(self,ref_doctype,show_when_list,ref_doc,field):
	# 	if not (field and ref_doc and show_when_list):
	# 		frappe.throw(_("Missing required parameters: Field, DocType, UI Templates"))
	
	# 	templates = [t.strip() for t in show_when_list.split(",") if t.strip()]
	# 	Set_value = "eval:" + " || ".join([f'doc.custom_ui_template == \"{t}\"' for t in templates])
	
	# 	if ref_doctype:
	# 		psdoc = frappe.get_doc("Property Setter", ref_doctype)
	# 		psdoc.doc_type = ref_doc
	# 		psdoc.field_name = field
	# 		psdoc.property = "depends_on"
	# 		psdoc.value = Set_value
	# 		psdoc.doctype_or_field = "DocField"
	# 		psdoc.save()
	# 		return	{"status": "updated"}
	# 	else:
	# 		ps = frappe.new_doc("Property Setter")
	# 		ps.doc_type = ref_doc
	# 		ps.doctype_or_field = "DocField"
	# 		ps.field_name = field
	# 		ps.property = "depends_on"
	# 		ps.value = Set_value
	# 		ps.insert()
	# 		return {"status": "created", "name": ps.name}



