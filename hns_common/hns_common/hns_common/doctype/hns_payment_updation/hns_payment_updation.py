# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.model.meta import get_meta


class HnsPaymentUpdation(Document):	

	@frappe.whitelist()
	def add_items(self):
		self.items.clear()
		# paymnent_details = frappe.db.get_all(
		# 	"Payment Entry",
		# 	filters=[['posting_date', 'between', [self.from_date,self.to_date]],['mode_of_payment', 'in', ['NEFT','RTGS','IMPS']],{'payment_type':'Pay'},{'paid_to':self.account}],	
		# 	fields=['name','party','reference_no','posting_date','reference_date','mode_of_payment']
		# )

		sql=f"""
			select * 
			from `tabPayment Entry`
			where posting_date between '{self.from_date}' and '{self.to_date}' and docstatus=1	 
			"""
		
		if self.mode_of_payment:
			sql += f""" and mode_of_payment ='{self.mode_of_payment}'"""
		if self.payment_type:
			if self.payment_type == "Receive":
				if self.account:
					sql += f""" and paid_to='{self.account}'"""
			elif self.payment_type == "Pay":
				if self.account:
					sql += f""" and paid_from='{self.account}'"""
			sql += f""" and payment_type ='{self.payment_type}'"""
		if self.reference_no_less_then_three:
			sql += f""" and length(reference_no) = 3"""
		# print(sql)
		paymnent_details=frappe.db.sql(sql,as_dict=1)

		# ,{'paid_to':self.account}
		if paymnent_details:
			for i in paymnent_details:
				self.append("items",{
					'payment_entry_no':i.name,
					'payment_entry_date':i.posting_date,
					'party':i.party,
					'party_name':i.party_name,
					'reference_no':i.reference_no,
					'reference_date':i.reference_date,
					'payment_mode':i.mode_of_payment,
					'amount':i.paid_amount
				})
		else:
			frappe.throw("Data Not Found")

	@frappe.whitelist()
	def save_detail(self):
		for i in self.items:	
			frappe.db.set_value("Payment Entry",i.payment_entry_no,"reference_no",i.reference_no)
			frappe.db.set_value("Payment Entry",i.payment_entry_no,"reference_date",i.reference_date)
		return True
		