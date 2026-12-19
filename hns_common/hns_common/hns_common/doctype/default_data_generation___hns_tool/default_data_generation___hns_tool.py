# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class DefaultDataGenerationHnsTool(Document):
	pass

	@frappe.whitelist()
	def get_detail(self):
		if self.doctype:
			condition = ""
			limit = 20
			if self.limit:
				limit = self.limit
			if self.conditions:
				condition = " AND " + str(self.conditions)
			sql_query = f"""SELECT name
							FROM `tab{self.doc_type}`
							WHERE 1=1 
							{condition}
							limit {limit}
						"""
			result = frappe.db.sql(sql_query, as_dict=1)
			if result:
				final_data = []
				for i in result:
					output = frappe.as_json(frappe.get_doc(self.doc_type, i.name))
					final_data.append(output)
				return final_data
