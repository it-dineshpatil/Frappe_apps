# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class HnsParameters(Document):	
	pass

@frappe.whitelist()
def get_parameter(para_name):		
	values = frappe.db.get_values("Hns Parameters Item",{"parameter_name": para_name},["parameter_value"],as_dict=True,)
	if values:
		value = values[0]
		return value.parameter_value
	else:
		return ""

@frappe.whitelist()
def add_parameter(docname,description,para_name,para_value,para_desc,set_auto_name=True):
	"""
		docname: Document Name,
		description: Document Description,
		para_name: Parameter Name,
		para_value: Parameter Value,
		para_desc: Parameter Description,
		set_auto_name: If Set True : Set Automatically Document Name Parameter as Name for e.g: Sales Order Parameter
	"""
	name = docname
	if set_auto_name:
		name = name + ' Parameter'		
	
	if not frappe.db.exists("Hns Parameters",{"parameter_name":name}):
		doc = frappe.new_doc("Hns Parameters")
		doc.parameter_name = name
		if frappe.db.exists("Report",docname):
			doc.report_name = docname
			doc.mode = "Report"
		elif frappe.db.exists("DocType",docname):
			doc.doctype_name = docname
			doc.mode = "Doctype"
		else:
			doc.global_system_name = name
			doc.mode = "Global"

		doc.description	= description		
		
		doc.append("parameters",{
			"parameter_name":para_name,
			"parameter_value":para_value,
			"description":para_desc
		})
		doc.insert(ignore_permissions=True)		
		return para_value
	else:		
		doc = frappe.get_doc("Hns Parameters",name)
		flag = True
		for i in doc.parameters:
			if i.parameter_name == para_name:
				flag = False
				break
		if flag:
			doc.append("parameters",{
				"parameter_name":para_name,
				"parameter_value":para_value,
				"description":para_desc
			})
		doc.save(ignore_permissions=True)			
		return para_value

@frappe.whitelist()
def read_parameter(docname,para_name,company=None):
	# print("Line No 66 :", docname)
	wr = ""
	if frappe.db.exists("DocType",docname):
		wr = f"""and t.doctype_name = '{docname}'"""
	elif frappe.db.exists("Report",docname):
		wr = f"""and t.report_name = '{docname}'"""
	else:
		wr = """and t.mode = 'Global'"""

	if company:		
		wr += f"""and (d.allow_company LIKE '%{company}%' OR d.allow_company = '' OR d.allow_company IS NULL)"""
	parameter = frappe.db.sql(f"""		
		select d.parameter_value from `tabHns Parameters` t
		left join `tabHns Parameters Item` d on t.name=d.parent
		where d.parameter_name = '{para_name}'
		{wr}
		limit 1
	""",
	as_dict=1)


	if parameter:
		for i in parameter:			
			return i.parameter_value
	else:
		return ""