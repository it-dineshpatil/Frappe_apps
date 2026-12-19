# Copyright (c) 2026, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
import json

class HnsInfoPopup(Document):
    # pass
	def validate(self):
		if self.query and "{extra_conditions}" not in self.query:
			frappe.throw("The Query must contain {extra_conditions}. Please add it before saving.")
   
	@frappe.whitelist()
	def get_doctype_without_company(self):
		doctypes = frappe.get_all("DocType",filters={"istable": 0,"issingle": 0},pluck="name")
		result = []
		for dt in doctypes:
			meta = frappe.get_meta(dt)
			
			if not meta.get_field("company"):
				result.append(dt)
    
		return result

	def on_trash(self):
		if frappe.session.user != "Administrator":
			frappe.throw("Only Administrator can delete this document")


@frappe.whitelist()
def customer_search(doctype,txt="", filters=None):	
	# frappe.log_error("HnsInfoPopup",f"Filters received: {filters}")  # Debug log
	filters = frappe.parse_json(filters) if isinstance(filters, str) else filters
	conditions = []
	values = {
		"txt": f"%{txt}%"
	}

	idx = 0
	# print("line 40",json.loads(filters))
	# if isinstance(filters, str):
	# 	try:
	# 		filters = json.loads(filters)
	# 	except json.JSONDecodeError:
	# 		frappe.throw("Invalid filters format. Must be a JSON string.")
	# print("line 45",filters)
	
	if filters:
		print("line 47",filters)    
		for field, rule in filters.items():
			# print("line 48",field)
			# print("line 49",rule)
			if rule in (None, ""):
				continue

			# normalize
			if not isinstance(rule, (list, tuple)):
				rule = ["=", rule]

			operator = rule[0].lower()
			value = rule[1] if len(rule) > 1 else None
			key = f"f_{idx}"
			idx += 1
			# print("line 59",operator)
			# print("line 60",value)
			# =, !=, >, >=, <, <=
			if operator in ("=", "!=", ">", ">=", "<", "<="):
				conditions.append(f"`{field}` {operator} %({key})s")
				values[key] = value

			# between
			elif operator == "between" and isinstance(value, (list, tuple)):
				conditions.append(
					f"`{field}` BETWEEN %({key}_1)s AND %({key}_2)s"
				)
				values[f"{key}_1"] = value[0]
				values[f"{key}_2"] = value[1]

			# in / not in
			elif operator in ("in", "not in") and isinstance(value, (list, tuple)):
				placeholders = []
				for i, v in enumerate(value):
					p = f"{key}_{i}"
					placeholders.append(f"%({p})s")
					values[p] = v
				conditions.append(
					f"`{field}` {operator.upper()} ({','.join(placeholders)})"
				)

			# like / not like
			elif operator in ("like", "not like"):
				conditions.append(f"`{field}` {operator.upper()} %({key})s")
				values[key] = value

			# is / is not
			elif operator == "is":
				if value in ("set", "not null"):
					conditions.append(f"`{field}` IS NOT NULL")
				elif value in ("not set", "null"):
					conditions.append(f"`{field}` IS NULL")

			elif operator == "is not":
				if value in ("set", "not null"):
					conditions.append(f"`{field}` IS NULL")
				elif value in ("not set", "null"):
					conditions.append(f"`{field}` IS NOT NULL")

			# set (MultiSelect / comma-separated)
			elif operator == "set":
				conditions.append(f"FIND_IN_SET(%({key})s, `{field}`)")
				values[key] = value

			else:
				frappe.throw(f"Unsupported filter operator: {operator}")

	extra_conditions = ""
	if conditions:
		extra_conditions = " AND " + " AND ".join(conditions)
  
	master_query = frappe.db.get_value("Hns Info Popup", {"name": doctype}, "query")
	master_query = master_query.replace("{extra_conditions}", extra_conditions)
 
	print("line 117",master_query)
	print("line 118",extra_conditions)
 
	return frappe.db.sql(f"{master_query}", values, as_dict=True)
	