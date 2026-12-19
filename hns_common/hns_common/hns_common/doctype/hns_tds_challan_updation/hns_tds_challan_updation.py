# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class HnsTDSChallanUpdation(Document):
	@frappe.whitelist()
	def set_challan_detail(self):
		sql=f"""
			select distinct custom_bsr_code,custom_tds_challan_date,custom_tds_challan_no
			from `tabPurchase Invoice` a
			inner join  `tabHns TDS Payment` b on a.custom_tds_pay_no=b.document_no
			where b.name='{self.tds_payment_no}'"""
		data=frappe.db.sql(sql,as_dict=1)		
		if data:
			self.bsr_code=data[0]['custom_bsr_code']
			self.tds_challan_no=data[0]['custom_tds_challan_no']
			self.tds_challan_date=data[0]['custom_tds_challan_date']
			frappe.msgprint("Challan Detail Already Updated", alert=True, indicator="yellow")
   
	@frappe.whitelist()
	def update_challan_detail(self):
		frappe.db.sql(f"""Update `tabPurchase Invoice` a 					
					inner join  `tabHns TDS Payment` b on a.custom_tds_pay_no=b.document_no
					set custom_bsr_code='{self.bsr_code}',custom_tds_challan_no='{self.tds_challan_no}',custom_tds_challan_date='{self.tds_challan_date}'
					where b.name='{self.tds_payment_no}'""")
  
		frappe.db.sql(f"""update `tabJournal Entry` a
					inner join `tabHns TDS Payment` b on a.custom_tds_pay_no=b.document_no
					set custom_bsr_code='{self.bsr_code}',custom_tds_challan_no='{self.tds_challan_no}',custom_tds_challan_date='{self.tds_challan_date}'
					where b.name='{self.tds_payment_no}'""")
				
		frappe.msgprint("Challan Detail Updated Successfully", alert=True, indicator="green")

