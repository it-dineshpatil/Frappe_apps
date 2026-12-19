# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import get_url_to_form


class MicroDimensionUpdationToolHnsTool(Document):

	@frappe.whitelist()
	def update_detail(self):
		if self.company and self.document_type:
			if self.voucher_no or self.party:
				conditions = ""
				join = ""
				child_join = ""
				docfield = "a.name,ext.custom_hns_dim_account,ext.custom_hns_dim_employee,ext.custom_hns_dim_department,ext.custom_hns_dim_vehicle,ext.custom_hns_dim_premise"
				
				if self.document_type == "Sales Invoice":
					docfield += ",a.customer as customer"
					join += "INNER JOIN `tabCustomer` AS c ON a.customer = c.name"
					child_join += "INNER JOIN `tabSales Invoice Item` As si ON a.name=si.parent"
					child_join += "left JOIN `tabHns Sales Invoice Ext` As ext ON a.name=ext.ref_voucher"
				elif self.document_type == "Purchase Invoice":
					docfield += ",a.supplier as customer"
					join += "INNER JOIN `tabSupplier` AS c ON a.supplier = c.name"
					child_join += "INNER JOIN `tabPurchase Invoice Item` As si ON a.name=si.parent"
					child_join += "left JOIN `tabHns Purchase Invoice Ext` As ext ON a.name=ext.ref_voucher"

				if self.voucher_no:
					conditions += f" AND a.name = '{self.voucher_no}'"

				if self.company:
					conditions += f" AND a.company = '{self.company}'"

				if self.party:
					if self.document_type == "Sales Invoice":
						conditions += f" AND a.customer = '{self.party}'"
					elif self.document_type == "Purchase Invoice":
						conditions += f" AND a.supplier = '{self.party}'"
				
				sql_query = f"""SELECT
								{docfield}
								FROM `tab{self.document_type}` as a
								WHERE 1=1
								{conditions}
							""".format(docfield = docfield, join = join, conditions = conditions)
				# print("Line no 35 : ", sql_query)
				result = frappe.db.sql(sql_query, as_dict=1)
				# print("Line no 37 : ", result)
				if result:
					
					final_data = """<table class="table table-bordered table-condensed" style="width:auto;">
										<thead style="background-color:#f3f3f3;">
											<tr>
												<td><b>Document No</b></td>
											</tr>
										</thead>
										<tbody>
										"""
					for j in result:
						flink = get_url_to_form(self.document_type, j.name)
						final_data += "<tr><td><a href='"+flink+"' target='_blank'>"+j.name+"</a></td></tr>"
					final_data += "</tbody></table>"
									
					upcon = ""
					gl_field = "g.voucher_no,"
					gl_con = ""
					item_condition = ""
					if self.voucher_no:
						upcon += f" AND d.name = '{self.voucher_no}'"
						gl_con += f" AND x.voucher_no = '{self.voucher_no}'"
						item_condition += f" AND d.parent = '{self.voucher_no}'"
					if self.party:
						item_condition += f" AND x.customer = '{self.party}'"
						if self.document_type == "Sales Invoice":
							n_doctype = "Hns Sales Invoice Ext"
							gl_field += "a.customer,"
							upcon += f" AND d.customer = '{self.party}'"
							gl_con += f" AND x.customer = '{self.party}'"
						elif self.document_type == "Purchase Invoice":
							n_doctype = "Hns Purchase Invoice Ext"
							gl_field += "a.supplier,"
							upcon += f" AND d.supplier = '{self.party}'"
							gl_con += f" AND x.supplier = '{self.party}'"

					sql = f"""UPDATE `tab{n_doctype}` as d
									JOIN (
										SELECT a.name,
										{generate_case(self, 'custom_hns_dim_account', 'a', 'c', 'acc_dim')},
										{generate_case(self, 'custom_hns_dim_employee', 'a', 'c', 'emp_dim')},
										{generate_case(self, 'custom_hns_dim_department', 'a', 'c', 'dept_dim')},
										{generate_case(self, 'custom_hns_dim_vehicle', 'a', 'c', 'vehi_dim')},
										{generate_case(self, 'custom_hns_dim_premise', 'a', 'c', 'prem_dim')}
										FROM `tab{n_doctype}` as a
										{join}
										WHERE 1=1
										{conditions}
									)x ON d.name = x.name
									SET d.custom_hns_dim_account = x.acc_dim,
									d.custom_hns_dim_employee = x.emp_dim,
									d.custom_hns_dim_department = x.dept_dim,
									d.custom_hns_dim_vehicle = x.vehi_dim,
									d.custom_hns_dim_premise = x.prem_dim
									WHERE 1=1
									{upcon}
								"""
					# print("Line No 59 : ", sql)
					frappe.db.sql(sql)
					frappe.db.commit()

					sql_item = f"""UPDATE `tab{self.document_type} Item` as d
									JOIN (
										SELECT {docfield},
										{generate_case(self, 'custom_hns_dim_account', 'si', 'a', 'acc_dim')},
										{generate_case(self, 'custom_hns_dim_employee', 'si', 'a', 'emp_dim')},
										{generate_case(self, 'custom_hns_dim_department', 'si', 'a', 'dept_dim')},
										{generate_case(self, 'custom_hns_dim_vehicle', 'si', 'a', 'vehi_dim')},
										{generate_case(self, 'custom_hns_dim_premise', 'si', 'a', 'prem_dim')}
										FROM `tab{self.document_type}` as a
										{join}
										{child_join}
										WHERE 1=1
										{conditions}
									)x ON d.parent = x.name
									SET d.custom_hns_dim_account = x.acc_dim,
									d.custom_hns_dim_employee = x.emp_dim,
									d.custom_hns_dim_department = x.dept_dim,
									d.custom_hns_dim_vehicle = x.vehi_dim,
									d.custom_hns_dim_premise = x.prem_dim
									WHERE 1=1
									{item_condition}
								"""
					# print("Line No 111 : ", sql_item)
					frappe.db.sql(sql_item)
					frappe.db.commit()

					gl_sql = f"""UPDATE `tabGL Entry` as d
									JOIN (
										SELECT g.name,{gl_field}
											{generate_case(self, 'custom_hns_dim_account', 'g', 'a', 'acc_dim')},
											{generate_case(self, 'custom_hns_dim_employee', 'g', 'a', 'emp_dim')},
											{generate_case(self, 'custom_hns_dim_department', 'g', 'a', 'dept_dim')},
											{generate_case(self, 'custom_hns_dim_vehicle', 'g', 'a', 'vehi_dim')},
											{generate_case(self, 'custom_hns_dim_premise', 'g', 'a', 'prem_dim')}
										FROM `tabGL Entry` as g
										INNER JOIN `tab{self.document_type}` AS a ON g.voucher_no = a.name
										WHERE 1=1
										{conditions}
									)x ON d.name = x.name
									SET d.custom_hns_dim_account = x.acc_dim,
									d.custom_hns_dim_employee = x.emp_dim,
									d.custom_hns_dim_department = x.dept_dim,
									d.custom_hns_dim_vehicle = x.vehi_dim,
									d.custom_hns_dim_premise = x.prem_dim
									WHERE 1=1
									{gl_con}
								"""
					# print("Line No 92 : ", gl_sql)
					frappe.db.sql(gl_sql)
					frappe.db.commit()
					return final_data
				else:
					frappe.throw("Record Not Found.")
			else:
				frappe.throw("Please select Party or Voucher No.")
		else:
			frappe.throw("Please Select Doctype.")

def generate_case(self, field, alias1, alias2, override_field):
	if self.override_existing == 1:
		return f"""CASE 
					WHEN {alias1}.{field} IS NULL or {alias1}.{field} = '' THEN {alias2}.{field} 
					ELSE CASE 
							WHEN {alias1}.{field} IS NOT NULL THEN {alias2}.{field} 
							ELSE {alias1}.{field} 
						END 
				END AS {override_field}"""
	else:
		return f"CASE WHEN {alias1}.{field} IS NULL or {alias1}.{field} = '' THEN {alias2}.{field} ELSE {alias1}.{field} END AS {override_field}"

