# Copyright (c) 2026, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class HnsAttachmentNamingMaster(Document):
	def before_validate(self):
		if self.is_new():
			if self.doc_type:
				filters = {
					"doc_type": self.doc_type,
					"is_child": self.is_child or 0,
					"name": ["!=", self.name]
				}
    
				if self.is_child:
					if self.child_doctype:
						filters["child_doctype"] = self.child_doctype
			
				exists = frappe.db.exists(
					"Hns Attachment Naming Master",
					filters
				)
			
				if exists:
					if self.is_child:
						frappe.throw(
							f"Entry already exists for Parent <b>{self.doc_type}</b> and Child <b>{self.child_doctype}</b>."
						)
					else:
						frappe.throw(
							f"Entry already exists for Parent Doctype <b>{self.doc_type}</b>."
						)