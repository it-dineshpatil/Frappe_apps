# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

from erpnext.accounts.utils import get_fiscal_year
import frappe
from frappe.model.document import Document
from frappe import _

installed_app = frappe.get_installed_apps()

class HnsLrUpdation(Document):	
	@frappe.whitelist()
	def get_data(self):		

		field_list = "name, customer,customer_name, posting_date, transporter, transporter_name,rounded_total,custom_hns_doc_remarks,total_qty"
		conditions = "1=1"

		if self.customer:
			conditions += f" AND customer='{self.customer}'" 
		#condition add for nalanda
		if self.ewaybill_only:
			conditions += " AND ifnull(ewaybill,'') != '' "
		# start -- komal -- 13-04-2026 -- for krupali -- vikram sir
  
		if self.transaction_date and self.bulk_print == 1 and self.lr_updated == 1:
			conditions += f" AND custom_lrupd_date = '{self.transaction_date}'"
		else :
			conditions += f" and posting_date between '{self.from_date}' and '{self.to_date}' "

		# end -- komal -- 13-04-2026 -- for krupali -- vikram sir
		if 'textile_trade' in installed_app:
			# conditions += " AND custom_hns_sub_transaction_mode='Invoice'"
			field_list += """, custom_lr_no as lr_no, custom_lr_date as lr_date,\
								custom_freight as freight, custom_weight as freight, custom_no_of_parcel as no_of_parcel, \
								custom_actual_weight as actual_weight
							"""
			if self.lr_pending:
				conditions += " AND (custom_lr_no Is NULL or custom_lr_no='' )"
			if self.lr_updated:
				conditions += " AND length(custom_lr_no)>0"
		else:
			# conditions += " AND custom_hns_sub_transaction_mode in ('Invoice','Credit Note')"
			field_list += ", lr_no, lr_date, 0 as freight, 0 as weight, 0 as no_of_parcel, '' as actual_weight "

			if self.lr_pending:
				conditions += " AND (lr_no Is NULL or lr_no='')"
			if self.lr_updated:
				conditions += " AND length(lr_no)>0"
		if self.add_cr_dr_invoice ==  1:
			conditions += " AND custom_hns_sub_transaction_mode IN ('Invoice','Credit Note','Debit Note')"
		else :
			conditions += " AND custom_hns_sub_transaction_mode ='Invoice'"

		sql=f"""SELECT {field_list}
				FROM `tabSales Invoice` 
				WHERE {conditions}
				AND docstatus=1 
				# AND custom_hns_sub_transaction_mode ='Invoice'   
    			AND company='{self.company}'
			"""
		print("line 61",sql)
		data=frappe.db.sql(sql,as_dict=1)
		if data:
			for i in data:
				self.append("items",{
					"bill_no":i.name,
					"bill_date":i.posting_date,
					"customer":i.customer,
					"customer_name":i.customer_name,
					"transporter":i.transporter,
					"transporter_name":i.transporter_name,
					"hns_doc_remarks":i.custom_hns_doc_remarks,
					"bill_amt":i.rounded_total,
					"lr_no":i.lr_no,
					"lr_date":i.lr_date,
					"no_of_parcel":i.no_of_parcel,
					"freight":i.freight,
					"weight":i.weight,
					"actual_weight":i.actual_weight,
					"total_qty":i.total_qty
				})
		else:
			frappe.msgprint("Data Not Found")

	def before_save(self):
		if self.lr_pending or self.lr_updated:
			print_filter = {
				"company" : self.company
			}
			for i in self.items:
				if i.is_edit:
					lrdate = None if i.lr_date is None else i.lr_date

					update_data = {
						"lr_date":lrdate,
						"lr_no":i.lr_no
					}
					if 'textile_trade' in installed_app:
						update_data.update({
							"custom_lr_no":i.lr_no,
							"custom_lr_date":lrdate,
							"custom_weight":i.weight,
							"custom_freight":i.freight,
							"custom_lrupd_bunch":self.bunch,
							"custom_lrupd_date":self.transaction_date,
							"custom_actual_weight":i.actual_weight
						})
      
					if 'distributor' in installed_app:
						update_data.update({
							"lr_no":i.lr_no,
							"lr_date":lrdate,
							"custom_weight":i.weight,
							"custom_freight":i.freight
						})
					
					frappe.db.set_value("Sales Invoice", i.bill_no, update_data)
				
			# frappe.msgprint(
			# 	_("Do You Want to Print ?").format(frappe.bold(self.name)),
			# 	indicator="orange",
			# 	primary_action={
			# 		"label": _("Print"),
			# 		"client_action": "frappe.set_route",				
			# 		"args": ["List", "Sales Invoice", print_filter]
			# 	},
			# )

		elif self.update_transport:		
			# for i in self.items:
			# 	if i.is_edit and i.transporter:
			# 		transporter_name, gst_transporter_id = frappe.db.get_value(
			# 			"Supplier", i.transporter, ["supplier_name", "gst_transporter_id"]
			# 		)
			# 		doc = frappe.get_doc("Sales Invoice", i.bill_no)  # Fetch document
			# 		doc.transporter=i.transporter
			# 		doc.transporter_name=transporter_name
			# 		doc.gst_transporter_id=gst_transporter_id

			# 		if "textile_trade" in installed_app:
			# 			doc.custom_lrupd_bunch=self.bunch
			# 			doc.custom_lrupd_date=self.transaction_date
			# 			doc.custom_no_of_parcel=i.no_of_parcel
			# 			doc.custom_transporter=i.transporter
			# 		doc.save(ignore_permissions=True)  # Save the document to update logs						

			for i in self.items:				
				if i.is_edit and i.transporter:					
					transporter_name, gst_transporter_id = frappe.db.get_value("Supplier", i.transporter, ["supplier_name", "gst_transporter_id"])
					update_data = {
						"transporter": i.transporter,
						"transporter_name": transporter_name,
						"gst_transporter_id": gst_transporter_id,
					}

					if "textile_trade" in installed_app:
						update_data.update({
							"custom_lrupd_bunch": self.bunch,
							"custom_lrupd_date": self.transaction_date,
							"custom_no_of_parcel": i.no_of_parcel,
							"custom_transporter": i.transporter
						})
      
					if 'distributor' in installed_app:
						update_data.update({
							"custom_weight":i.weight,
							"custom_freight":i.freight
						})
					frappe.db.set_value("Sales Invoice", i.bill_no, update_data)	
     			
	def before_validate(self):
		if self.lr_pending or self.lr_updated:
			duplicate_entries = []
			for i in self.items:
				if i.lr_no and i.lr_date:
					fiscal_year = get_fiscal_year(i.lr_date,as_dict=True)

					si = frappe.db.exists("Sales Invoice", 
                        {	"custom_transporter":i.transporter,
							"custom_lr_no":i.lr_no,
                          	"custom_lrupd_date": ["between", [fiscal_year.year_start_date, fiscal_year.year_end_date]]
                        })   
					# print("line 178",si)
					if si:
						link = frappe.utils.get_link_to_form("Sales Invoice",si)
						duplicate_entries.append(
							f"""
							<li>
								<b>LR No:</b> {i.lr_no} |
								<b>Transporter:</b> {i.transporter} |
								<b>Invoice:</b> {link}
							</li>
							"""
						)
			if duplicate_entries:
				frappe.throw(f"""
					<b>Duplicate LR Number Found:-</b><br><br>
					Same <b>LR No</b> with <b>Transporter</b> already exists within the same Fiscal Year.<br><br>
					<b>Refrence Details:</b>
					<ul>
						{''.join(duplicate_entries)}
					</ul>
				""")