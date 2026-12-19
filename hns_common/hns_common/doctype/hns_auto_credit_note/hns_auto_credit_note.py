# Copyright (c) 2026, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import math

import frappe
from frappe.model.document import Document
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter

class HnsAutoCreditNote(Document):
	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		self.auto_post = read_parameter("Hns Auto Credit Note","Auto Credit Note Post")

	@frappe.whitelist()
	def add_items(self):
		condition = ""
		base_on = ""
		if self.from_date:
			condition += f" AND posting_date >= '{self.from_date}'"
		if self.upto_date:
			condition += f" AND posting_date <= '{self.upto_date}'"
		if self.customer:
			condition += f" AND customer = '{self.customer}'"
		if self.sub_transaction_mode:
			condition += f" AND custom_hns_sub_transaction_mode = '{self.sub_transaction_mode}'"
		if self.only_pending == 1:
			condition += f" AND outstanding_amount != 0"

		if self.base_on:
			if self.base_on == "Taxable":
				base_on = f"round((taxable_value * {self.percentage} * 0.01), 2) cn_amount,"
			elif self.base_on == "Bill":
				base_on = f"round((rounded_total * {self.percentage} * 0.01), 2) cn_amount,"
			elif self.base_on == "Amount":
				base_on = f"round((n_amount * {self.percentage} * 0.01), 2) cn_amount,"
		else:
			base_on = f"round((taxable_value * {self.percentage} * 0.01), 2) cn_amount,"
   
		sql=f"""SELECT
					name,
     				posting_date,
					custom_bill_no,
					rounded_total,
					gst_amount,
					taxable_value,
					n_amount,
					{base_on}
					DATEDIFF(CURRENT_DATE,posting_date) AS days
				FROM `tabSales Invoice` t0
				INNER JOIN (SELECT
								parent,
								sum(price_list_rate*qty) n_amount,
								sum(taxable_value) taxable_value,
								sum(igst_amount + cgst_amount + sgst_amount) gst_amount
							From `tabSales Invoice Item`  
							GROUP BY parent) t1 ON t1.parent = t0.name
				WHERE t0.company = '{self.company}' 
				AND docstatus = 1 
				{condition}
				AND IFNULL(custom_hns_auto_credit_note_no, '') = ''
				AND t0.name not in(SELECT 
										IFNULL(a.invoice_no, '') 
									FROM `tabHns Auto Credit Note Item` a
									INNER JOIN `tabHns Auto Credit Note` b ON a.parent=b.name
									WHERE a.docstatus != 2 
									AND b.company = '{self.company}')"""
		# print("Line no 65 : ", sql)
		data = frappe.db.sql(sql, as_dict=1)
		self.total = 0
		self.items.clear()

		if data:
			total = 0		
			for i in data:				
				self.append("items",{
					"invoice_no" : i.name,
					"invoice_date" : i.posting_date,
					"bill_no" : i.custom_bill_no,
					"bill_date" : i.posting_date,
					"rounded_total" : i.rounded_total,
					"gst_amount" : i.gst_amount,
					"taxable_value" : i.taxable_value,
					"creditnote_amount" : i.cn_amount,
					"days" : i.days
				})
				total += math.floor(i.cn_amount + 0.5)
			self.total = math.floor(total + 0.5)
		else:
			frappe.msgprint("Data Not Found")

	def on_submit(self):
		if self.invoice_wise_credit_note == 1:
			for item in self.items:
				generate_credit_note(sdoc=self, rate=item.creditnote_amount, sales_invoice=item.invoice_no)
		else:
			generate_credit_note(sdoc=self, rate=self.total)
  
	def before_cancel(self):
		if frappe.db.exists("Sales Invoice", {"custom_hns_auto_credit_note_no" : self.name, "docstatus" : 1}):
			all_so = frappe.get_all("Sales Invoice", {"custom_hns_auto_credit_note_no" : self.name, "docstatus" : 1})
			for i in all_so:
				so = frappe.get_doc("Sales Invoice", i.name)
				if frappe.db.exists("HNS Field Extension", {"voucher_no" : i.name, "docstatus" : 1}):
					field = frappe.get_doc("HNS Field Extension", {"voucher_no" : i.name, "docstatus" : 1})
					field.cancel()
				so.db_set("custom_hns_auto_credit_note_no", "")
				so.cancel()
   
@frappe.whitelist()
def generate_credit_note(sdoc, rate, sales_invoice=None):
	doc = frappe.new_doc("Sales Invoice")
	doc.naming_series = sdoc.posting_series
	doc.customer = sdoc.customer
	doc.custom_hns_sub_transaction_mode = "Credit Note"
	doc.set_posting_time = 1
	doc.posting_date = sdoc.posting_date
	doc.is_return = 1
	# doc.custom_account = sdoc.account
	if sales_invoice and sdoc.invoice_wise_credit_note == 1:
		doc.return_against = sales_invoice
	doc.company = sdoc.company

	doc.append("items", {
		"item_code":sdoc.posting_item,
		"qty": -1,
		"rate": rate,
		"income_account": sdoc.account				
	})
		
	doc.custom_hns_auto_credit_note_no = sdoc.name

	company_gstin = frappe.get_value("Company", sdoc.company, "gstin")
	vtax_category = ""
	party_gstin = ""

	vtax_category = frappe.db.get_value("Customer", sdoc.customer, "tax_category")
	party_gstin = frappe.get_value("Customer", sdoc.customer, "gstin")
	vtemplate = frappe.db.get_value("Sales Taxes and Charges Template", {"tax_category" : vtax_category, "company" : sdoc.company}, "name")
	tb_taxes = frappe.get_doc("Sales Taxes and Charges Template", vtemplate)

	gst_calc_flag = True
	if company_gstin == party_gstin:
		gst_calc_flag = False

	if vtax_category and gst_calc_flag and tb_taxes:

		for charge in tb_taxes.get("taxes"):
			doc.append("taxes", {
				"charge_type" : charge.charge_type,
				"account_head" : charge.account_head,
				"description" : charge.description,
				"tax_amount" : 0,
			})

	doc.calculate_taxes_and_totals()
	doc.insert(ignore_permissions=True)
	if sdoc.auto_post and sdoc.auto_post.lower() == "true":
		doc.submit()
