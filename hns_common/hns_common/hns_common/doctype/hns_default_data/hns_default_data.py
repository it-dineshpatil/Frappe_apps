# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
import json
from frappe.model.document import Document


class HnsDefaultData(Document):
	pass

	def validate(self):
		if self.doc_type and self.json:
			if isinstance(self.json, str):
				data = json.loads(self.json)
			for item in data:
				if "doctype" in item:
					doctype = item["doctype"]
					if self.doc_type != doctype:
						frappe.throw("Doctype Mismatch")