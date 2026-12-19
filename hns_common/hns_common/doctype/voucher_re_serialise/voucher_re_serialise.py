# Copyright (c) 2026, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class VoucherReSerialise(Document):
    
	@frappe.whitelist()
	def get_naming_series_and_type(self):
		series = frappe.get_meta(self.doc_type).get_naming_series_options()
		return series

	@frappe.whitelist()
	def get_doc_entry(self):
		condition = ""
		if self.company:
			condition += f"AND company = '{self.company}'"
		if self.sub_transaction_mode and self.doc_type == "Purchase Invoice":
					condition += f"AND custom_hns_sub_transaction_mode = '{self.sub_transaction_mode}'"
		if self.entry_type and self.doc_type == "Journal Entry":
					condition += f"AND voucher_type = '{self.entry_type}'"
		# print("line 20",self.doc_type)
		if self.doc_type == "Journal Entry" :
			condition += f" AND is_system_generated = 0"
		
		data = f"""SELECT name, custom_vno
			FROM `tab{self.doc_type}`
			WHERE naming_series = %s
			AND posting_date BETWEEN %s AND %s
			AND docstatus in (0, 1)
			AND is_opening = 'NO'
			{condition}
			ORDER BY posting_date , name"""
		# print("line 29",data)
		doc_entry = frappe.db.sql(data, (self.series, self.from_date, self.to_date), as_dict=1)
		
		if doc_entry:
			# new_vno = int(self.from_vno)
			new_vno = int(doc_entry[0].custom_vno)
			# if int(new_vno) != int(doc_entry[0].custom_vno):
			# 	frappe.throw(f"From <b>Voucher No-{self.from_vno}</b> Not Found.")
			# 	return "False"

			if new_vno == 0:
				new_vno = 1

			for row in doc_entry:
				if int(row.custom_vno) != int(new_vno):
					frappe.db.sql(f"""
						UPDATE `tab{self.doc_type}` SET custom_vno = %s WHERE name = %s
					""", (new_vno, row.name))
				new_vno = int(new_vno) + 1

			return "True"
		else:
			frappe.throw(f"Voucher No. Not Found Between <b>{self.from_date}</b> and <b>{self.to_date}</b>. ")
			return "False"
