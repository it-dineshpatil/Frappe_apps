# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

from erpnext.accounts.utils import get_fiscal_year
import frappe
from frappe.database.database import getdate
from frappe.model.document import Document
from frappe.boot import get_bootinfo
from erpnext.accounts.party import get_party_account
from collections import defaultdict
from erpnext.stock.get_item_details import get_item_tax_template


class HnsCreditNoteDebitNote(Document):

	@frappe.whitelist()
	def invoice_wise_detail(self):
		if self.items:
			html_data = []
			# unique_invoices = {i.invoice_no for i in self.items}
			# print("Line no 19 : ", unique_invoices)
			invoice_amt = 0
			outstanding_amt = 0
			debit = 0
			credit = 0
			tds = 0
			adjustment = 0
			# for item in unique_invoices:
			seen_invoices = set()
			for i in self.items:
				# if item == i.invoice_no:
				# if i.approve == 1:
					if i.invoice_no not in seen_invoices:
						invoice_amt += i.invoice_amount
						outstanding_amt += i.outstanding_amount
		
						if frappe.db.exists("Journal Entry", {"custom_reference_doc":self.name, "voucher_type":"Journal Entry"}):
							jdoc = frappe.get_cached_doc("Journal Entry", {"custom_reference_doc":self.name, "voucher_type":"Journal Entry"})
							for j in jdoc.accounts:
								if j.reference_name == i.invoice_no:
									tds += j.credit_in_account_currency
						elif self.docstatus == 0:
							if self.bill_wise_tds_calculation == 1:
								inv_total = frappe.get_cached_value("Sales Invoice", i.invoice_no, "total")
								tds += (inv_total * self.tds_rate)/100
							else:
								tds += self.tds_amount
								
						seen_invoices.add(i.invoice_no)

					if i.mode == "DNote":
						debit += i.net_amount
					if i.mode == "CNote":
						credit += i.net_amount
					if i.mode == "Adjustment":
						adjustment += i.net_amount

			html_data.append({
				"invoice_amt": frappe.utils.flt(invoice_amt),
				"outstanding_amt": frappe.utils.flt(outstanding_amt),
				"debit_amt": debit,
				"credit_amt": credit,
				"adjustment": adjustment,
				"tds":tds})
			return html_data

	@frappe.whitelist()
	def item_wise_approve_details(self):
		if self.items:
			item_totals = {}

			for row in self.items:
				if not row.item_code and not row.net_amount:
					continue
				if row.item_code not in item_totals:
					item_totals[row.item_code] = 0

				item_totals[row.item_code] += row.net_amount

			html_data = []

			for item_code, net_amount in item_totals.items():
				html_data.append({
					"item_code": item_code,
					"net_amount": net_amount
				})

			return html_data

	def validate(self):
		if self.items and self.bill_wise_tds_calculation == 0 and self.tds_bill:
			invoice_list = [d.invoice_no for d in self.items]

			if self.tds_bill not in invoice_list:
				frappe.throw(f"Invoice No {self.tds_bill} is not available in Items.")

		if len(self.items) > 0:
			total_amount = 0
			tax_amount = 0
			taxes_charges = 0
			# grand_total = 0
			add_total = 0
			bill_amount = 0
			adjustment = 0

			seen_invoices = set()
			for i in self.items:
				if self.party_type == 'Customer':
					party = frappe.get_cached_doc("Customer",self.party)
				
				elif self.party_type == 'Supplier':
					party = frappe.get_cached_doc("Supplier",self.party)
				# print("Line no 111 : ", party)
				if party.tax_category and i.item_code:
					# item_tax = frappe.get_cached_doc("Item Tax",{"parent":i.item_code,"tax_category":party.tax_category})
					args = {
						"item_code": i.item_code,
						"company": self.company,
						"tax_category": party.tax_category,
						"posting_date": self.transaction_date
					}
					item_tax = get_item_tax_template(args)
					# print("Line no 114 : ", item_tax)
					tax_temp = frappe.get_cached_doc("Item Tax Template",item_tax)
					# print("Line no 116 : ", tax_temp)
					final_amount = round(i.actual_rate,2)
					# print("Line no 158 : ", final_amount)
					tax_amount = round((final_amount/(1 + (tax_temp.gst_rate/100))),2)
					# print("Line no 160 : ", tax_amount)
					i.amount = round(tax_amount,2)
					# print("Line no 161 : ", i.amount )
					i.tax_amount =  round(final_amount,2) -  round(tax_amount,2)
					i.net_amount =  round(final_amount,2)
				else:
					frappe.throw("Party Tax Category Not Found.")
				
				tax_amount +=  round(i.tax_amount,2) if i.tax_amount else 0
				# grand_total +=  round(i.net_amount,2) if i.net_amount else 0
				add_total +=  round(i.additional_discount,2) if i.additional_discount else 0
				taxes_charges +=  round(i.tax_amount,2) if i.tax_amount else 0
				if i.mode == "CNote" or i.mode == "DNote":
					total_amount += i.rate
				if i.mode == "Adjustment":
					adjustment += round(i.net_amount,2) if i.net_amount else 0
     
				if i.invoice_no not in seen_invoices:
					bill_amount +=  round(i.invoice_amount,2) if i.invoice_amount else 0
					seen_invoices.add(i.invoice_no)

				for a in self.accounts:
					if a.idx == i.link_to_account:
						i.link_to_account = a.name

			self.db_set("total",  round(total_amount,2))
			self.db_set("total_taxes_and_charges",  round(taxes_charges,2))
			self.db_set("grand_total",  round(total_amount,2))
			self.db_set("additional_total",  round(add_total,2))
			self.db_set("total_bill_amount",  round(bill_amount,2))
			self.db_set("total_adjustment",  round(adjustment,2))
			self.accounts = []

	def before_save(self):
		for i in self.items:
			if i.mode.strip() == "CNote":
				if i.item_code:
					cash_disc = frappe.get_cached_value("Item", i.item_code, "custom_is_cash_discount")
					if cash_disc == 1:
						sdoc = frappe.get_cached_value("Sales Invoice", i.invoice_no, ['custom_hns_sub_transaction_mode', 'custom_billing_cycle_date', 'customer', 'posting_date', 'due_date'], as_dict=1)
						if sdoc.custom_hns_sub_transaction_mode == "Invoice":
							if self.credit_note_calculation_on == "Posting Date":
								diff_calculation_date = getdate(sdoc.posting_date)
							elif self.credit_note_calculation_on == "Due Date":
								diff_calculation_date = getdate(sdoc.due_date)
							elif self.credit_note_calculation_on == "Billing Cycle Date":
								diff_calculation_date = getdate(sdoc.custom_billing_cycle_date)
		
							posting_date = getdate(self.payment_date)
							# billing_cycle_date = getdate(sdoc.custom_billing_cycle_date)
							diff_in_days = abs((posting_date - diff_calculation_date).days)
							
							cust_doc = frappe.get_cached_doc("Customer", sdoc.customer)
							
							if cust_doc.custom_discount_detail:
								for nv in cust_doc.custom_discount_detail:
									if diff_in_days >= nv.from_day and diff_in_days <= nv.to_day:
										total_dis_amt = round(((i.invoice_amount * nv.discount) / 100),2)
										# print("Line no 130 : ", total_dis_amt)
										if i.amount > total_dis_amt:
											self.allow_workflow = 1
										else:
											self.allow_workflow = 0
									else:
										if diff_in_days > nv.to_day:
											self.allow_workflow = 1
							else:
								self.allow_workflow = 0
											# frappe.throw(f"Discount not Allow more than {total_dis_amt}")
					elif cash_disc == 0:
						self.allow_workflow = 1
						break
					else:
						self.allow_workflow = 0

	def before_submit(self):
		if not self.tds_date:
			frappe.throw("TDS Date is required")

		tds_date = getdate(self.tds_date)
		tds_fy = get_fiscal_year(tds_date)[0]   
		# print("Line no 190 : ", self.items)
		
		if self.bill_wise_tds_calculation == 1:
			# print("Line no 193 : ", self.bill_wise_tds_calculation)
			if not self.items:
				return

			for row in self.items:
				if row.invoice_no:
					if not frappe.db.exists("Sales Invoice", row.invoice_no):
						frappe.throw(f"Sales Invoice {row.invoice_no} not found")

					posting_date = frappe.db.get_value(
						"Sales Invoice", row.invoice_no, "posting_date"
					)

					inv_fy = get_fiscal_year(posting_date)[0]

					if inv_fy != tds_fy:
						frappe.throw(
							f"TDS Date Fiscal Year ({tds_fy}) does not match "
							f"Sales Invoice {row.invoice_no} Fiscal Year ({inv_fy})"
						)
		else:
			# print("Line no 193 : ", self.bill_wise_tds_calculation)
			if self.tds_bill:
				if not frappe.db.exists("Sales Invoice", self.tds_bill):
					frappe.throw(f"Sales Invoice {self.tds_bill} not found")

				posting_date = frappe.db.get_value(
					"Sales Invoice", self.tds_bill, "posting_date"
				)

				inv_fy = get_fiscal_year(posting_date)[0]

				if inv_fy != tds_fy:
					frappe.throw(
						f"TDS Date Fiscal Year ({tds_fy}) does not match "
						f"Sales Invoice {self.tds_bill} Fiscal Year ({inv_fy})"
					)
		# print("Line no 232 : ", len(self.items))
		# frappe.throw("test")
		if len(self.items) > 0:
			self.credit_note_creation()
			self.debit_note_creation()
			self.generate_tds_jv()
   
	def on_submit(self):
		if self.items:
			self.generate_reconcile()
			invoice_map = {}

			for row in self.items:
				if not frappe.db.exists("Sales Invoice", row.invoice_no):
					frappe.throw(f"Sales Invoice {row.invoice_no} not found")

				if row.invoice_no and row.qty and row.rate and row.mode:
					if row.invoice_no not in invoice_map:
						invoice_map[row.invoice_no] = {
							"credit_qty": 0,
							"credit_amount": 0,
							"debit_qty": 0,
							"debit_amount": 0,
						}

					if row.mode == "CNote":
						invoice_map[row.invoice_no]["credit_qty"] += row.qty
						invoice_map[row.invoice_no]["credit_amount"] += row.rate

					elif row.mode == "DNote":
						invoice_map[row.invoice_no]["debit_qty"] += row.qty
						invoice_map[row.invoice_no]["debit_amount"] += row.rate

			for inv, data in invoice_map.items():
				update_fields = {}

				if data["credit_qty"]:
					update_fields["custom_credit_qty"] = data["credit_qty"]
					update_fields["custom_credit_amount"] = data["credit_amount"]

				if data["debit_qty"]:
					update_fields["custom_debit_qty"] = data["debit_qty"]
					update_fields["custom_debit_amount"] = data["debit_amount"]

				if update_fields:
					frappe.db.set_value("Sales Invoice",inv,update_fields,update_modified=False)

	def before_cancel(self):
		if frappe.db.exists("Journal Entry", {"custom_reference_doc":self.name, "docstatus":1}):
			jdoc = frappe.db.get_all("Journal Entry", {"custom_reference_doc":self.name, "docstatus":1})
			if jdoc:
				for k in jdoc:
					frappe.get_doc("Journal Entry", k.name).cancel()

		if frappe.db.exists("Sales Invoice", {"custom_hns_credit_note_debit_note":self.name, "docstatus":1}):
			sdoc = frappe.db.get_all("Sales Invoice", {"custom_hns_credit_note_debit_note":self.name, "docstatus":1})
			if sdoc:
				for i in sdoc:
					frappe.get_doc("Sales Invoice", i.name).cancel()
     
		if frappe.db.exists("Purchase Invoice", {"custom_hns_credit_note_debit_note":self.name, "docstatus":1}):
			pdoc = frappe.db.get_all("Purchase Invoice", {"custom_hns_credit_note_debit_note":self.name, "docstatus":1})
			if pdoc:
				for j in pdoc:
					frappe.get_doc("Purchase Invoice", j.name).cancel()

		if self.party_type=='Customer':
			doctype = "Sales Invoice"
		elif self.party_type=='Supplier':
			doctype = "Purchase Invoice"
		for m in self.items:
			frappe.db.set_value(doctype, m.invoice_no, "custom_is_credit_debit", 0, update_modified=False)
   
			update_fields = {}

			if m.mode == "CNote":
				update_fields["custom_credit_qty"] = 0
				update_fields["custom_credit_amount"] = 0.00

			elif m.mode == "DNote":
				update_fields["custom_debit_qty"] = 0
				update_fields["custom_debit_amount"] = 0.00

			if update_fields:
				frappe.db.set_value("Sales Invoice",m.invoice_no,update_fields,update_modified=False)

	@frappe.whitelist()
	def get_warehouse(doc,invoice,item):
		if doc.party_type == 'Customer':
			warehouse = frappe.get_cached_value("Sales Invoice Item",{"parent":invoice,"item_code":item},"warehouse")

		elif doc.party_type == 'Supplier':
			warehouse = frappe.get_cached_value("Purchase Invoice Item",{"parent":invoice,"item_code":item},"warehouse")

		return warehouse

	@frappe.whitelist()
	def get_item_details(doc,invoice,item):
		if doc.party_type == 'Customer':
			idoc = frappe.get_cached_value("Sales Invoice Item", {"parent":invoice,"item_code":item}, ["rate","warehouse"], as_dict=1)

		elif doc.party_type == 'Supplier':
			idoc = frappe.get_cached_value("Purchase Invoice Item",{"parent":invoice,"item_code":item},["rate","warehouse"], as_dict=1)

		return idoc.rate,idoc.warehouse

	@frappe.whitelist()
	def get_batch_qty(doc,batch_no,item_code,voucher):
		if item_code:
			if doc.party_type == 'Customer':
				invoice_item = frappe.get_cached_doc("Sales Invoice Item",{"parent":voucher,"item_code":item_code})
				if not invoice_item.delivery_note:
					voucher_no = voucher
					child_doctype= "Sales Invoice Item"
				else:
					voucher_no = invoice_item.delivery_note
					child_doctype= "Delivery Note Item"

			elif doc.party_type == 'Supplier':
				invoice_item = frappe.get_cached_doc("Purchase Invoice Item",{"parent":voucher,"item_code":item_code})
				if not invoice_item.purchase_receipt:
					voucher_no = voucher
					child_doctype= "Purchase Invoice Item"
				else:
					voucher_no = invoice_item.purchase_receipt
					child_doctype = "Purchase Receipt Item"

		sql_query = f"""
			SELECT (CASE WHEN t6.r_qty THEN ((abs(t2.qty))-t6.r_qty) ELSE (abs(t2.qty)) END) as batch_qty
			FROM `tabSerial and Batch Bundle` as t1
			LEFT JOIN `tabSerial and Batch Entry` as t2 on t1.name=t2.parent
			LEFT JOIN `tab{child_doctype}` as t3 on t3.parent=t1.voucher_no
			LEFT JOIN (
				SELECT t4.item_code,t4.returned_against,t5.qty as r_qty 
				FROM `tabSerial and Batch Bundle` as t4
				LEFT JOIN `tabSerial and Batch Entry` as t5 on t4.name=t5.parent 
				WHERE t4.docstatus=1) as t6 on t3.name = t6.returned_against
			where 1=1
			and t1.voucher_no='{voucher_no}'
			and t1.item_code='{item_code}'
			and t1.company='{doc.company}'
			"""

		batch = frappe.db.sql(sql_query, as_dict=True)

		return batch

	@frappe.whitelist()
	def get_batch(doc,invoice,item,has_batch):
		if item:
			if has_batch==1:
				if doc.party_type == 'Customer':
					invoice_item = frappe.get_cached_doc("Sales Invoice Item",{"parent":invoice,"item_code":item})
					if not invoice_item.delivery_note:
						voucher_no = invoice
					else:
						voucher_no = invoice_item.delivery_note

				elif doc.party_type == 'Supplier':
					invoice_item = frappe.get_cached_doc("Purchase Invoice Item",{"parent":invoice,"item_code":item})
					if not invoice_item.purchase_receipt:
						voucher_no = invoice
					else:
						voucher_no = invoice_item.purchase_receipt

				bootinfo = get_bootinfo()
				if bootinfo['Doctype~Hns Credit Note Debit Note~hns_textile_qc'] == 'True' and doc.party_type == 'Supplier' and invoice_item.purchase_receipt:
					sql_query = f"""
						Select t3.batch_no as qc_batch
						FROM `tabPurchase Invoice Item` as t1
						LEFT JOIN `tabHns Textile Qc` as t2 ON t1.purchase_receipt = t2.challan_no
						LEFT JOIN `tabHns Textile Qc Item` as t3 ON t2.name = t3.parent
						WHERE 1=1
						and t3.qc_mode = 'Rejected'
						and t2.docstatus = 1
						and t1.parent='{invoice_item.parent}'
						and t3.item_code='{item}'
						and t2.company = '{doc.company}'
						GROUP BY t3.item_code,t3.batch_no
						"""
					batch = frappe.db.sql(sql_query, as_dict=False)

				else:
					sql_query = f"""
						SELECT t2.batch_no
						,CONCAT("Batch Qty : ",(abs(t2.qty))) as batch_qty
						FROM `tabSerial and Batch Bundle` as t1
						LEFT JOIN `tabSerial and Batch Entry` as t2 on t1.name=t2.parent
						where 1=1
						and t1.voucher_no='{voucher_no}'
						and t1.item_code='{item}'
						and t1.company = '{doc.company}'
						"""
					batch = frappe.db.sql(sql_query, as_dict=False)

				return batch

			else:
				if doc.party_type == 'Customer':
					invoice_item = frappe.get_cached_doc("Sales Invoice Item",{"parent":invoice,"item_code":item})
					if not invoice_item.delivery_note:
						return invoice_item.rate
					else:
						voucher_no = frappe.get_cached_doc("Delivery Note Item",{"dn_detail":invoice_item.pr_detail})
						return voucher_no.rate

				elif doc.party_type == 'Supplier':
					invoice_item = frappe.get_cached_doc("Purchase Invoice Item",{"parent":invoice,"item_code":item})
					if not invoice_item.purchase_receipt:
						return invoice_item.rate
					else:
						voucher_no = frappe.get_cached_doc("Purchase Receipt Item",{"pr_detail":invoice_item.pr_detail})
						return voucher_no.rate

	@frappe.whitelist()
	def item_filter(doc,invoice_no):
		if doc.party_type == 'Customer':
			if invoice_no:
				item = frappe.db.sql(
					"""
					Select t1.item_code From `tabSales Invoice Item` as t1
					LEFT JOIN `tabSales Invoice` as t2 on t1.parent=t2.name
					WHERE 1=1
					and t2.docstatus=1
					and t2.company='{company}'
					and t1.parent='{sales_invoice}'
					""".format(
						sales_invoice=invoice_no,
						company=doc.company
						)
						# as_dict=1
					)
				return item
		elif doc.party_type == 'Supplier':
			if invoice_no:
				bootinfo = get_bootinfo()
				if bootinfo['Doctype~Hns Credit Note Debit Note~hns_textile_qc'] == 'True':
					hns_textile_qc = frappe.db.exists("DocType","Hns Textile Qc")
					if hns_textile_qc:
						item = frappe.db.sql(
							"""
							Select t3.item_code as qc_item
							FROM `tabPurchase Invoice Item` as t1
							LEFT JOIN `tabHns Textile Qc` as t2 ON t1.purchase_receipt = t2.challan_no
							LEFT JOIN `tabHns Textile Qc Item` as t3 ON t2.name = t3.parent
							WHERE 1=1
							and t3.qc_mode = 'Rejected'
							and t2.docstatus = 1
							and t2.company='{company}'
							and t1.parent='{purchase_invoice}'
							GROUP BY t3.item_code
							""".format(
								purchase_invoice=invoice_no,
								company=doc.company
								)
								# as_dict=1
							)

				else:
					item = frappe.db.sql(
						"""
						Select t1.item_code From `tabPurchase Invoice Item` as t1
						LEFT JOIN `tabPurchase Invoice` as t2 on t1.parent=t2.name
						WHERE 1=1
						and t2.docstatus=1
						and t2.company='{company}'
						and t1.parent='{purchase_invoice}'
						""".format(
							purchase_invoice=invoice_no,
							company=doc.company
							)
							# as_dict=1
						)

				return item

	@frappe.whitelist()
	def get_naming_series(self):
		if self.party_type=='Customer':
			return frappe.get_meta("Sales Invoice").get_naming_series_options()
		elif self.party_type=='Supplier':
			return frappe.get_meta("Purchase Invoice").get_naming_series_options()

	@frappe.whitelist()
	def get_warehouse1(self,method):
		for i in self.accounts:
			if i.item_1:
				def_warehouse = frappe.get_cached_value("Sales Invoice Item",{"parent":i.invoice_no,"item_code":i.item_1},"warehouse")
				return def_warehouse

	@frappe.whitelist()
	def default_account(doc,item_code):
		if item_code:
			def_account = frappe.get_cached_value("Item Default",{"parent":item_code, "company":doc.company},"income_account")

			return def_account

	@frappe.whitelist()
	def credit_note_creation(self):
		if len(self.items) > 0:
			if self.party_type=='Customer':
				doctype = "Sales Invoice"
				ref_party_type = 'customer'

			elif self.party_type=='Supplier':
				doctype = "Purchase Invoice"
				ref_party_type = 'supplier'

			if self.item_wise_cndn == 0:
				for i in self.items:
					if i.approve == 1 and i.mode == "CNote":
						c_doc = frappe.new_doc(doctype)
						c_doc.company=self.company
						c_doc.set_posting_time=1
						c_doc.posting_date=self.transaction_date
						c_doc.due_date=self.transaction_date
						c_doc.custom_hns_credit_note_debit_note=self.name
						c_doc.naming_series=self.invoice_series
						c_doc.disable_rounded_total=0
						c_doc.update_outstanding_for_self=self.update_outstanding_for_self
						c_doc.return_against = i.invoice_no
						c_doc.is_return=1
						c_doc.customer = self.party
						c_doc.custom_hns_sub_transaction_mode='Credit Note'
		
						invoice = frappe.get_cached_doc(doctype,i.invoice_no)
		
						if self.party_type=='Customer':
							party = invoice.customer
						elif self.party_type=='Supplier':
							party = invoice.supplier
		
						item = frappe.get_cached_doc("Item",i.item_code)	
		
						if ref_party_type == 'customer':
							c_qty = (-abs(i.qty))

						elif ref_party_type == 'supplier':
							c_qty = (abs(i.qty))
		
						if self.merge_document == 0: 
							if i.mode=='CNote':
								c_doc.append("items",{
									"item_code":i.item_code,
									"qty": c_qty,
									"uom":item.stock_uom,
									"rate":i.amount,
									"amount":i.amount,
									"mode":i.mode
								})
		
						if self.merge_document == 1:
							if self.party_type=='Customer':
								if i.mode=='CNote':
									c_doc.append("items",{
										"item_code":i.item_code,
										"qty": c_qty,
										"uom":item.stock_uom,
										"rate":i.amount,
										"amount":i.amount,
										"mode":i.mode
									})
							
							if self.party_type=='Supplier':
								if i.mode=='CNote':
									c_doc.append("items",{
										"item_code":i.item_code,
										"qty": c_qty,
										"uom":item.stock_uom,
										"rate":i.amount,
										"amount":i.amount,
										"mode":i.mode
									})
								
						frappe.db.set_value(doctype, i.invoice_no, "custom_is_credit_debit", 1, update_modified=False)
					
						if party:
							vgst_category=frappe.get_cached_value(self.party_type, party,"gst_category")
							# print("Line no 575 : ", vgst_category)
							if ref_party_type == 'supplier' and vgst_category == 'Registered Regular':
								vtax_category=frappe.get_cached_value("Supplier", party,"tax_category")

							else:
								vtax_category=frappe.get_cached_value("Customer", party,"tax_category")
							# print("Line no 581 : ", vtax_category)
							if vtax_category:
								if ref_party_type == 'customer':
									tb_taxes = frappe.get_cached_doc("Sales Taxes and Charges Template", {"tax_category":vtax_category, "company":self.company})
								elif ref_party_type == 'supplier':
									tb_taxes = frappe.get_cached_doc("Purchase Taxes and Charges Template", {"tax_category":vtax_category, "company":self.company})
								# print("Line no 587 : ", tb_taxes)
								if tb_taxes:
									c_doc.taxes_and_charges = tb_taxes.name
									for charge in tb_taxes.get("taxes"):
										c_doc.append("taxes", {
											"charge_type": charge.charge_type,
											"account_head": charge.account_head,
											"description": charge.description,
											"tax_amount": 0,
										})

						c_doc.calculate_taxes_and_totals()
						if c_doc.grand_total:
							c_doc.save()
							c_doc.submit()
			else:
				grouped = {}
				for row in self.items:
					if row.approve == 1 and row.mode=='CNote':
						key = row.item_code

						if key not in grouped:
							grouped[key] = {
								"qty": 0,
								"amount": 0,
								"mode": row.mode,
								"invoice_nos": []
							}

						grouped[key]["qty"] += abs(row.qty or 0)
						grouped[key]["amount"] += row.amount or 0

						if row.invoice_no:
							if row.invoice_no not in grouped[key]["invoice_nos"]:
								grouped[key]["invoice_nos"].append(row.invoice_no)

				# print("Item + Mode Grouped : ", grouped)

				for item_code, values in grouped.items():
					c_doc = frappe.new_doc(doctype)
					c_doc.company = self.company
					c_doc.set_posting_time = 1
					c_doc.posting_date = self.transaction_date
					c_doc.due_date = self.transaction_date
					c_doc.custom_hns_credit_note_debit_note = self.name
					c_doc.naming_series = self.invoice_series
					c_doc.disable_rounded_total = 0
					c_doc.update_outstanding_for_self = self.update_outstanding_for_self
					c_doc.is_return = 1
					c_doc.customer = self.party
					c_doc.custom_hns_sub_transaction_mode = "Credit Note"
					

					item = frappe.get_cached_doc("Item",item_code)

					if ref_party_type == "customer":
						c_qty = -abs(values["qty"])
					elif ref_party_type == "supplier":
						c_qty = abs(values["qty"])
					else:
						c_qty = -abs(values["qty"])


					qty = c_qty
					rate = 0
					if values["qty"]:
						rate = abs(values["amount"]) / abs(values["qty"])

					c_doc.append("items", {
						"item_code": item_code,
						"qty": qty,
						"uom": item.stock_uom,
						"rate": rate,
						"mode": values["mode"]
					})

					for invoice_no in values["invoice_nos"]:
						frappe.db.set_value(
							doctype,
							invoice_no,
							"custom_is_credit_debit",
							1,
							update_modified=False
						)

					if self.party:
						vgst_category = frappe.get_cached_value(
							self.party_type,
							self.party,
							"gst_category"
						)

						if (ref_party_type == "supplier" and vgst_category == "Registered Regular"):
							vtax_category = frappe.get_cached_value("Supplier",self.party,"tax_category")
						else:
							vtax_category = frappe.get_cached_value("Customer",self.party,"tax_category")


						if vtax_category:
							if ref_party_type == "customer":
								tb_taxes = frappe.get_cached_doc(
									"Sales Taxes and Charges Template",
									{
										"tax_category": vtax_category,
										"company": self.company
									}
								)
							elif ref_party_type == "supplier":
								tb_taxes = frappe.get_cached_doc(
									"Purchase Taxes and Charges Template",
									{
										"tax_category": vtax_category,
										"company": self.company
									}
								)
							else:
								tb_taxes = None

							if tb_taxes:
								c_doc.taxes_and_charges = tb_taxes.name
								for charge in tb_taxes.get("taxes"):
									c_doc.append("taxes", {
										"charge_type": charge.charge_type,
										"account_head": charge.account_head,
										"description": charge.description,
										"tax_amount": 0
									})

					c_doc.calculate_taxes_and_totals()
					if c_doc.grand_total:
						c_doc.save()
						c_doc.submit()
						self.cdoc_generate_reconcile(c_doc.name, values["invoice_nos"], item_code)

	@frappe.whitelist()
	def debit_note_creation(self):
		if len(self.items) > 0:
			if self.party_type=='Customer':
				doctype = "Sales Invoice"
				ref_party_type = 'customer'

			elif self.party_type=='Supplier':
				doctype = "Purchase Invoice"
				ref_party_type = 'supplier'

			if self.item_wise_cndn == 0:
				for i in self.items:
					if i.approve == 1 and i.mode == "DNote":
						d_doc = frappe.new_doc(doctype)
						d_doc.set_posting_time=1
						d_doc.company=self.company
						d_doc.posting_date=self.transaction_date
						d_doc.due_date=self.transaction_date
						d_doc.custom_hns_credit_note_debit_note=self.name
						d_doc.naming_series=self.invoice_series
						d_doc.disable_rounded_total=0
						d_doc.custom_hns_sub_transaction_mode = "Debit Note"
						d_doc.customer = self.party
						if ref_party_type == 'customer':
							d_doc.is_debit_note = 1
						elif ref_party_type == 'supplier':
							d_doc.is_return=1
							d_doc.bill_no = 1

						invoice = frappe.get_cached_doc(doctype,i.invoice_no)
		
						if self.party_type=='Customer':
							party = invoice.customer
						elif self.party_type=='Supplier':
							party = invoice.supplier
		
						item = frappe.get_cached_doc("Item",i.item_code)	
		
						if ref_party_type == 'customer':
							d_qty = (abs(i.qty))

						elif ref_party_type == 'supplier':
							d_qty = (-abs(i.qty))
		
						if self.merge_document == 0: 
							if i.mode=='DNote':
								d_doc.append("items",{
									"item_code":i.item_code,
									"qty": d_qty,
									"uom":item.stock_uom,
									"rate":i.amount,
									"amount":i.amount,
									"mode":i.mode
								})
		
						if self.merge_document == 1:
							if self.party_type=='Customer':
								if i.mode=='DNote':
									d_doc.append("items",{
										"item_code":i.item_code,
										"qty": d_qty,
										"uom":item.stock_uom,
										"rate":i.amount,
										"amount":i.amount,
										"mode":i.mode
									})
							if self.party_type=='Supplier':
								if i.mode=='DNote':
									d_doc.append("items",{
										"item_code":i.item_code,
										"qty": d_qty,
										"uom":item.stock_uom,
										"rate":i.amount,
										"amount":i.amount,
										"mode":i.mode
									})
						frappe.db.set_value(doctype, i.invoice_no, "custom_is_credit_debit", 1, update_modified=False)
					
						if party:
							vgst_category=frappe.get_cached_value(self.party_type, party,"gst_category")
							# print("Line no 575 : ", vgst_category)
							if ref_party_type == 'supplier' and vgst_category == 'Registered Regular':
								vtax_category=frappe.get_cached_value("Supplier", party,"tax_category")

							else:
								vtax_category=frappe.get_cached_value("Customer", party,"tax_category")
							# print("Line no 581 : ", vtax_category)
							if vtax_category:
								if ref_party_type == 'customer':
									tb_taxes = frappe.get_cached_doc("Sales Taxes and Charges Template", {"tax_category":vtax_category, "company":self.company})
								elif ref_party_type == 'supplier':
									tb_taxes = frappe.get_cached_doc("Purchase Taxes and Charges Template", {"tax_category":vtax_category, "company":self.company})
								# print("Line no 587 : ", tb_taxes)
								if tb_taxes:
									d_doc.taxes_and_charges = tb_taxes.name
									for charge in tb_taxes.get("taxes"):
										d_doc.append("taxes", {
											"charge_type": charge.charge_type,
											"account_head": charge.account_head,
											"description": charge.description,
											"tax_amount": 0,
										})

						d_doc.calculate_taxes_and_totals()
						if d_doc.grand_total:
							d_doc.save()
							d_doc.submit()
			else:
				grouped = {}
				for row in self.items:
					if row.approve == 1 and row.mode=='DNote':
						key = row.item_code

						if key not in grouped:
							grouped[key] = {
								"qty": 0,
								"amount": 0,
								"mode": row.mode,
								"invoice_nos": []
							}

						grouped[key]["qty"] += abs(row.qty or 0)
						grouped[key]["amount"] += row.amount or 0

						if row.invoice_no:
							if row.invoice_no not in grouped[key]["invoice_nos"]:
								grouped[key]["invoice_nos"].append(row.invoice_no)

				# print("Item + Mode Grouped : ", grouped)

				for item_code, values in grouped.items():
					d_doc = frappe.new_doc(doctype)
					d_doc.company = self.company
					d_doc.set_posting_time = 1
					d_doc.posting_date = self.transaction_date
					d_doc.due_date = self.transaction_date
					d_doc.custom_hns_credit_note_debit_note = self.name
					d_doc.naming_series = self.invoice_series
					d_doc.disable_rounded_total = 0
					d_doc.update_outstanding_for_self = self.update_outstanding_for_self
					d_doc.is_return = 1
					d_doc.customer = self.party
					d_doc.custom_hns_sub_transaction_mode = "Debit Note"
					d_doc.bill_no = 1
					
					item = frappe.get_cached_doc("Item",item_code)

					if ref_party_type == "customer":
						d_qty = abs(values["qty"])
					elif ref_party_type == "supplier":
						d_qty = -abs(values["qty"])
					else:
						d_qty = abs(values["qty"])


					qty = d_qty
					rate = 0
					if values["qty"]:
						rate = abs(values["amount"]) / abs(values["qty"])

					d_doc.append("items", {
						"item_code": item_code,
						"qty": qty,
						"uom": item.stock_uom,
						"rate": rate,
						"mode": values["mode"]
					})

					for invoice_no in values["invoice_nos"]:
						frappe.db.set_value(
							doctype,
							invoice_no,
							"custom_is_credit_debit",
							1,
							update_modified=False
						)

					if self.party:
						vgst_category = frappe.get_cached_value(
							self.party_type,
							self.party,
							"gst_category"
						)

						if (ref_party_type == "supplier" and vgst_category == "Registered Regular"):
							vtax_category = frappe.get_cached_value("Supplier",self.party,"tax_category")
						else:
							vtax_category = frappe.get_cached_value("Customer",self.party,"tax_category")


						if vtax_category:
							if ref_party_type == "customer":
								tb_taxes = frappe.get_cached_doc(
									"Sales Taxes and Charges Template",
									{
										"tax_category": vtax_category,
										"company": self.company
									}
								)
							elif ref_party_type == "supplier":
								tb_taxes = frappe.get_cached_doc(
									"Purchase Taxes and Charges Template",
									{
										"tax_category": vtax_category,
										"company": self.company
									}
								)
							else:
								tb_taxes = None

							if tb_taxes:
								d_doc.taxes_and_charges = tb_taxes.name
								for charge in tb_taxes.get("taxes"):
									d_doc.append("taxes", {
										"charge_type": charge.charge_type,
										"account_head": charge.account_head,
										"description": charge.description,
										"tax_amount": 0
									})

					d_doc.calculate_taxes_and_totals()
					if d_doc.grand_total:
						d_doc.save()
						d_doc.submit()
			
	@frappe.whitelist()
	def generate_tds_jv(self):
		if self.tds_bill and self.tds_amount and self.tds_account and self.bill_wise_tds_calculation == 0:
			if self.party_type == "Customer":
				cost_center = None
				
				scost_center = frappe.get_cached_value("Sales Invoice", self.tds_bill, "cost_center")
				incost_center = scost_center

				jv = frappe.new_doc("Journal Entry")
				jv.is_system_generated = 1
				jv.pay_to_recd_from = self.party
				jv.posting_date = self.tds_date if self.tds_date else self.transaction_date
				
				jv.voucher_type = "Journal Entry"
				jv.append("accounts",{
						"party_type": self.party_type,
						"party": self.party,
						"account": get_party_account(self.party_type, self.party, self.company),
						"cost_center": incost_center,
						"credit": self.tds_amount,
						"credit_in_account_currency": self.tds_amount,
						"exchange_rate": 1,
						"is_advance": 'No',
						"reference_name": self.tds_bill,
						"reference_type": "Sales Invoice"
					})
				jv.append("accounts",{
					"account": self.tds_account,
					"against_account": self.party,
					"debit": self.tds_amount,
					"debit_in_account_currency": self.tds_amount,
					"cost_center": incost_center,
					"exchange_rate":1,
					"is_advance":'No'
				})
			jv.custom_reference_doc = self.name
			jv.save()
			jv.submit()
   
		if self.tds_rate > 0 and self.tds_account and self.items and self.bill_wise_tds_calculation == 1:
			if self.party_type == "Customer":
				
				unique_invoices = {i.invoice_no for i in self.items if i.approve == 1}
				
				jv = frappe.new_doc("Journal Entry")
				jv.is_system_generated = 1
				jv.pay_to_recd_from = self.party
				jv.posting_date = self.tds_date if self.tds_date else self.transaction_date
				
				jv.voucher_type = "Journal Entry"
				
				for item in unique_invoices:
					ref_type = None
					tds_amount = 0
					cost_center = None
				
					invoice = frappe.get_cached_value("Sales Invoice", item, ["cost_center", "total"], as_dict=1)
					tds_amount = (invoice.total * self.tds_rate) / 100
					ref_type = "Sales Invoice"
					cost_center = invoice.cost_center
					
					jv.append("accounts",{
						"party_type": self.party_type,
						"party": self.party,
						"account": get_party_account(self.party_type, self.party, self.company),
						"cost_center": cost_center,
						"credit": round(tds_amount),
						"credit_in_account_currency": round(tds_amount),
						"exchange_rate": 1,
						"is_advance": 'No',
						"reference_name": item,
						"reference_type": ref_type
					})
					jv.append("accounts",{
						"account": self.tds_account,
						"against_account": self.party,
						"debit": round(tds_amount),
						"debit_in_account_currency": round(tds_amount),
						"cost_center": cost_center,
						"exchange_rate":1,
						"is_advance":'No'
					})
				jv.custom_reference_doc = self.name
				jv.save()
				jv.submit()
    
	@frappe.whitelist()
	def cdoc_generate_reconcile(doc, cdoc, cdoc_invoices, item_code):
		if doc.items:
			pdoc = frappe.get_doc("Payment Reconciliation")
			pdoc.company = doc.company
			pdoc.party_type = doc.party_type
			pdoc.party = doc.party
			pdoc.receivable_payable_account = get_party_account(doc.party_type, doc.party, doc.company)
			pdoc.invoice_limit = 0
			pdoc.payment_limit = 0
			pdoc.get_unreconciled_entries()
			pdoc.set("allocation", [])

			for row in doc.items:

				if row.invoice_no not in cdoc_invoices:
					continue

				if row.item_code != item_code:
					continue

				invoice = next(
					(
						d for d in pdoc.invoices
						if d.invoice_number == row.invoice_no
					),
					None
				)

				if not invoice:
					continue

				allocated_amount = min(
					row.net_amount or 0,
					invoice.outstanding_amount or 0
				)

				if allocated_amount <= 0:
					continue

				pdoc.append("allocation", {
					"reference_type": invoice.invoice_type,
					"reference_name": cdoc,
					"invoice_type": invoice.invoice_type,
					"invoice_number": invoice.invoice_number,
					"allocated_amount": allocated_amount,
					"unreconciled_amount": allocated_amount,
					"amount": allocated_amount,
					"difference_amount": 0,
					"gain_loss_posting_date": frappe.utils.getdate(),
					"exchange_rate": invoice.exchange_rate or 1,
					"currency": invoice.currency
				})

			if pdoc.allocation:
				pdoc.reconcile()
    
	@frappe.whitelist()
	def generate_reconcile(self):
		if self.items and any((i.mode == "Adjustment" and i.approve == 1) for i in self.items):
			pdoc = frappe.get_doc("Payment Reconciliation")
			pdoc.company = self.company
			pdoc.party_type = self.party_type
			pdoc.party = self.party
			pdoc.receivable_payable_account = get_party_account(self.party_type, self.party, self.company)
			for i in self.items:
				if i.mode == "Adjustment" and i.approve == 1:
					rdoc = frappe.get_cached_value(i.invoice_type, i.invoice_no, ["posting_date", "rounded_total", "outstanding_amount"], as_dict=1)
					pdoc.append("invoices", {
						"invoice_type": i.invoice_type,
						"invoice_number": i.invoice_no,
						"invoice_date": rdoc.posting_date,
						"amount": rdoc.rounded_total,
						"outstanding_amount": rdoc.outstanding_amount
					})

					paydoc = frappe.get_cached_value("Payment Entry", i.payment_entry, ["posting_date", "paid_amount", "unallocated_amount"], as_dict=1)
					pdoc.append("payments", {
						"reference_type": "Payment Entry",
						"reference_name": i.payment_entry,
						"posting_date": paydoc.posting_date,
						"amount": paydoc.paid_amount
					})

					pdoc.append("allocation",{
						"reference_type": "Payment Entry",
						"reference_name": i.payment_entry,
						"invoice_type": i.invoice_type,
						"invoice_number": i.invoice_no,
						"allocated_amount": i.net_amount,
						"amount": paydoc.unallocated_amount
					})
			if len(pdoc.allocation) > 0:
				pdoc.reconcile()
    
def apply_taxes(self, c_doc, party, ref_party_type, doctype):
	if not party:
		return

	gst_category = frappe.get_cached_value(self.party_type, party, "gst_category")
	if ref_party_type == 'supplier' and gst_category == 'Registered Regular':
		tax_category = frappe.get_cached_value("Supplier", party, "tax_category")
	else:
		tax_category = frappe.get_cached_value("Customer", party, "tax_category")

	if not tax_category:
		return

	if ref_party_type == 'customer':
		tb_taxes = frappe.get_cached_doc("Sales Taxes and Charges Template",
			{"tax_category": tax_category, "company": self.company})
	else:
		tb_taxes = frappe.get_cached_doc("Purchase Taxes and Charges Template",
			{"tax_category": tax_category, "company": self.company})

	if tb_taxes:
		c_doc.taxes_and_charges = tb_taxes.name
		for charge in tb_taxes.get("taxes"):
			c_doc.append("taxes", {
				"charge_type": charge.charge_type,
				"account_head": charge.account_head,
				"description": charge.description,
				"tax_amount": 0,
			})
				
# def set_summay_entry(udoc, mode):
# 	items = udoc.items
	
# 	grouped = {}
# 	print("Line no 959 : ", grouped)
# 	for row in items:
# 		if row.item_code not in grouped:
# 			grouped[row.item_code] = {
# 				"rate": 0,
# 				"amount": 0}

# 		grouped[row.item_code]["rate"] += row.rate or 0
# 		grouped[row.item_code]["amount"] += row.amount or 0
# 	print("Line no 959 : ", grouped)
# 	udoc.set("items", [])

# 	for item_code, values in grouped.items():
# 		row = udoc.append("items", {})
# 		row.item_code = item_code
# 		row.qty = 1 if mode =="DNote" else -1
# 		row.rate = values.get("rate", 0)
# 		row.amount = values.get("amount", 0)
  
@frappe.whitelist()
def get_outstanding_invoices(doc, filters):
	doc = frappe.parse_json(doc)
	filters = frappe.parse_json(filters)
	
	my_filters = { "docstatus": 1,
        "is_return": 0,
		"customer": doc.get("party"),
		"company" : doc.get("company") }

	greater = frappe.utils.flt(filters.get("outstanding_amt_greater_than"))
	less = frappe.utils.flt(filters.get("outstanding_amt_less_than"))

	if greater > 0:
		my_filters["outstanding_amount"] = [">", greater]
	elif less > 0:
		my_filters["outstanding_amount"] = ["<", less]
	else:
		my_filters["outstanding_amount"] = [">", 0]
		
	if (filters.get("from_posting_date") and filters.get("to_posting_date")):
		my_filters["posting_date"] = ["between", [filters.get("from_posting_date"), filters.get("to_posting_date")]]

	if (filters.get("from_due_date") and filters.get("to_due_date")):
		my_filters["due_date"] = ["between", [filters.get("from_due_date"), filters.get("to_due_date")]]

	if doc.get("company"):
		my_filters["company"] = doc.get("company")

	if filters.get("cost_center"):
		my_filters["cost_center"] = filters.get("cost_center")
	
	si_list = frappe.db.get_list("Sales Invoice", filters = my_filters, fields = ["name", "outstanding_amount", "customer", "custom_billing_cycle_date", "custom_hns_sub_transaction_mode", "rounded_total", "total"])
	if si_list:
		return si_list
	else:
		frappe.throw("Record Not Found.")