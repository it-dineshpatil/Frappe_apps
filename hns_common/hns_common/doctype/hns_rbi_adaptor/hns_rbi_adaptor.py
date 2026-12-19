# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class HnsRBIAdaptor(Document):
	@frappe.whitelist()
	def add_items(self):
		sql=f"""
			Select a.name as name
			,a.paid_amount as amount 
			#,LEFT(REPLACE(a.party, ' ', ''), 13) party
   			,a.party
			,a.posting_date as date,'Payment Entry' as "type"
			,a.party_name 
			From `tabPayment Entry` as a
			Left Join `tabBank Account` as b On a.party = b.party
			Left Join `tabAddress` as c On a.party = c.address_title			
			Where a.docstatus = 1 and ifnull(custom_rbi_id,'')=""
			and a.posting_date between '{self.from_date}' and '{self.to_date}'
			and a.company ='{self.company}'
			and a.paid_from ='{self.bank}'
			Group By a.name 

			union all 

			select T1.name as name
			,T0.credit_in_account_currency as amount
			, T0.against_account as party,T1.posting_date as date,'Journal Entry' as "type"
   			,case when ifnull(T4.account_name,'')='' then (case when ifnull(T5.supplier_name,'')='' then T6.first_name else T5.supplier_name end)else T4.account_name end	party_name
			from `tabJournal Entry Account` T0 
			inner join `tabJournal Entry` T1 on T1.name=T0.parent 
			Left Join `tabBank Account` as T2 On T0.against_account = T2.party 
			Left Join `tabAddress` as T3 On T0.against_account = T3.address_title
			left join `tabAccount` T4 on T4.name=T0.against_account
			Left Join `tabSupplier` T5 on T5.name=T0.against_account
			Left Join `tabEmployee` T6 on T6.name=T0.against_account
			Where T1.voucher_type='Bank Entry'
			and T1.docstatus=1 and ifnull(custom_rbi_id,'')=""
			and T0.credit_in_account_currency != 0 
			and T1.posting_date between '{self.from_date}' and '{self.to_date}'
			and T1.company ='{self.company}'
			and T0.account ='{self.bank}'
			"""
		data=frappe.db.sql(sql,as_dict=1)
		self.items.clear()
		total_amount=0
		if data:
			for i in data:
				total_amount += i.amount
				self.append("items",{
					"document_no":i.name
					,"date":i.date
					,"party_code":i.party
					,"party_name":i.party_name
					,"instrument_amt":i.amount
					,"type":i.type
				})
		else:
			frappe.msgprint("Data Not Found")
			
		self.total_amount=total_amount
		return True

	def on_submit(self):
		for i in self.items:
			frappe.db.set_value(i.type,i.document_no,"custom_rbi_id",self.name)
	
	def on_cancel(self):
		for i in self.items:
			frappe.db.set_value(i.type,i.document_no,"custom_rbi_id","")