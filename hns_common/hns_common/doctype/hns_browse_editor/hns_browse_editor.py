# Copyright (c) 2026, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import json
import frappe
from frappe.model.document import Document


class HnsBrowseEditor(Document):

	@frappe.whitelist()
	def get_all_detail(doc):
		if doc.browse_view:
			limit = ""
			if int(doc.limit) > 0:
				limit = f"LIMIT {int(doc.limit)}"

			res = frappe.db.sql(f"""SELECT * FROM `{doc.browse_view}` {limit}""", as_dict=1)
			return res

	@frappe.whitelist()
	def save_detail(doc, changes):
		changes = json.loads(changes)

		bdoc = frappe.get_cached_doc("Hns Browse View Setting", doc.browse_view)
		bdoctype = frappe.get_cached_value("Hns Alter View and SP", doc.browse_view, "doctypes")
		allowed = {d.field_name for d in bdoc.detail if d.allow_edit}

		for c in changes:
			if c["fieldname"] not in allowed:
				frappe.throw(f"{c['fieldname']} editable nahi hai")
			frappe.db.sql(
				f"""UPDATE `tab{bdoctype}`
					SET `{c['fieldname']}` = %s
					WHERE `{bdoc.primary_field}` = %s""",
				(c["value"], c["name"]),
			)
		frappe.db.commit()
				
