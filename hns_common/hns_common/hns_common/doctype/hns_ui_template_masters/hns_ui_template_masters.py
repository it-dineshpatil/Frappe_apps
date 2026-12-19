# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import json

import frappe
from frappe.model.document import Document


class HnsUITemplateMasters(Document):
	def before_save(self):
		doc_type = frappe.get_doc('DocType', self.reference_doctype)
		ui_field = ""
		if doc_type.custom:
			ui_field = "ui_template"
		else:
			ui_field = "custom_ui_template"

		if not frappe.get_meta(self.reference_doctype).has_field(ui_field):
			if doc_type.custom:
				doc_type.append("fields", {
					"label": "UI Template",
					"fieldname": "ui_template",
					"fieldtype": "Link",
					"options": "Hns UI Template Masters",
					# "link_filters": [
					# 	["Hns UI Template Masters", "reference_doctype", "=", self.reference_doctype]
					# 	# ["Hns UI Template Masters", "allow_user_list", "like", f"%{frappe.session.user}%"]
					# ]
				})
				doc_type.save()
			else:
				if frappe.get_meta(self.reference_doctype).has_field(self.insert_after):

					custom_field = frappe.new_doc("Custom Field")
					custom_field.dt = self.reference_doctype
					custom_field.label = "UI Template"
					custom_field.fieldtype = "Link"
					custom_field.options = "Hns UI Template Masters"
					custom_field.insert_after = self.insert_after	
					# custom_field.link_filters = json.dumps([
					# 	["Hns UI Template Masters", "reference_doctype", "=", self.reference_doctype ]
					# ])
					custom_field.insert()

				else:
					fields = doc_type.fields
					for row in fields:
						if row.fieldname == self.insert_after:
							custom_field = frappe.new_doc("Custom Field")
							custom_field.dt = self.reference_doctype
							custom_field.label = "UI Template"
							custom_field.fieldtype = "Link"
							custom_field.options = "Hns UI Template Masters"
							custom_field.insert_after = row.fieldname
							custom_field.insert()
							break

		else:
			doc_type = frappe.get_doc('DocType', self.reference_doctype)

			if not doc_type.custom and not doc_type.issingle == 0:
				existing_field = frappe.get_doc("Custom Field", {"dt": self.reference_doctype,"fieldname": ui_field,"fieldtype": "Link","options": "Hns UI Template Masters"})

				fields = doc_type.fields
				for row in fields:
					if not doc_type.custom:	
						if row.fieldname != self.insert_after:
							if self.insert_after == row.fieldname:
								existing_field.db_set("insert_after", row.fieldname)
								
		if not self.custom_field_reference:
			exist_field = frappe.db.exists("Custom Field", {"dt": self.reference_doctype,"insert_after": self.insert_after})
			if exist_field:
				custom_field_doc = frappe.get_doc("Custom Field", exist_field)
				self.db_set("custom_field_reference",custom_field_doc.name)
   	
	def on_trash(self):
		cf = frappe.db.exists("Custom Field", {"name": self.custom_field_reference})
		if cf:
			cfdoc = frappe.get_doc("Custom Field", cf)
			cfdoc.delete()



@frappe.whitelist()
def get_ui_template_filter(doctype, txt, searchfield, start, page_len, filters):

	user = frappe.session.user
	roles = frappe.get_roles()

	# print("Line no 92 : ", filters.get("reference_doctype"))
	reference_doctype = filters.get("reference_doctype")
	if isinstance(reference_doctype, (list, tuple)):
			reference_doctype = reference_doctype[-1]

	role_condition = " OR ".join([f"FIND_IN_SET('{role}', t.allow_role_list)" for role in roles])

	return frappe.db.sql(f"""
		SELECT name
		FROM `tabHns UI Template Masters` t
		WHERE t.reference_doctype = %(doctype)s
		AND (
			t.allow_user_list LIKE %(user)s
			OR {role_condition}
		)
		AND t.name LIKE %(txt)s
		LIMIT %(start)s, %(page_len)s
	""", {
		"doctype": reference_doctype,
		"user": f"%{user}%",
		"txt": f"%{txt}%",
		"start": start,
		"page_len": page_len
	})