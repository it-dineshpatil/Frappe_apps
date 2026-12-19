# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

from india_compliance.gst_india.overrides.transaction import get_place_of_supply

import frappe
from frappe import _, bold
from frappe.model.document import Document
from frappe.model.naming import has_custom_parser,determine_consecutive_week_number
from frappe.utils import now_datetime
from hns_common.gst_calculation import Get_Item_Tax_Temp
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter
from hns_common.hns_common.overrides.custom_naming_series import docs_before_naming
from erpnext.accounts.utils import get_fiscal_year
 
def hns_getseries(key, digits):
	query = f"SELECT current FROM `tabSeries` WHERE name = '{key}'"
	result = frappe.db.sql(query, as_dict=True)
	if result:
		current = result[0]["current"]
		return current

def get_naming_series(self):
	doc = self
	challan_no = 0
	series_name=""
	_sentinel = object()
	naming_series = self.naming_series
	parts=naming_series.split('.')
	today = now_datetime()
	series_set = False
	for e in parts:
		if not e:
			continue
		
		if e == "YY":
			series_name += today.strftime("%y")
		elif e == "MM":
			series_name += today.strftime("%m")
		elif e == "DD":
			series_name += today.strftime("%d")
		elif e == "YYYY":
			series_name += today.strftime("%Y")
		elif e == "WW":
			series_name += determine_consecutive_week_number(today)
		elif e == "timestamp":
			series_name += str(today)
		elif doc and (e.startswith("{") or doc.get(e, _sentinel) is not _sentinel):
			e = e.replace("{", "").replace("}", "")
			series_name += doc.get(e)
		elif method := has_custom_parser(e):
			series_name += frappe.get_attr(method[0])(doc, e)
		elif not e.startswith("#"):
			series_name += e

		if e.startswith("#"):
			if not series_set:
				digits = len(e)
				challan_no = hns_getseries(series_name, digits)
				series_set = True
				return challan_no
			
class GatePassInOut(Document):

	def before_naming(doc,method="before_naming"):		
		docs_before_naming(doc, method)

	def validate(self):
		for i in self.item:
			item_data = frappe.db.get_value("Item", i.item_code, ["has_batch_no","has_serial_no"],as_dict=True)
			if (item_data.has_serial_no == 1 or item_data.has_batch_no == 1) and not i.serial_and_batch_bundle:
				frappe.throw(
					_("At row {0}: Serial and Batch Bundle is mandatory for Item {1}").format(
						bold(i.idx), bold(i.item_code)
					),
					title=_("Serial / Batch No is mandatory"),
				)

		igst = []
		cgst = []
		sgst = []
		netamt = []
		for item in self.item:
			netamt.append(frappe.utils.flt(item.amount))
			if item.item_code and self.tax_category and (self.supplier_address or self.customer_address):
				if self.supplier_address:
					gstin,tax_category = frappe.db.get_value("Address",self.supplier_address,["gstin","tax_category"])
				elif self.customer_address:
					gstin,tax_category = frappe.db.get_value("Address",self.customer_address,["gstin","tax_category"])
				if gstin:
					fTax_cat = tax_category if tax_category else self.tax_category
					tax_data = Get_Item_Tax_Temp(self.company, fTax_cat, item.item_code, item.amount)
					if tax_data:
						if tax_data.get("responce_message"):
							frappe.throw(tax_data.get("responce_message"))

						igst.append(frappe.utils.flt(tax_data.get('igst_tax_amount')))
						cgst.append(frappe.utils.flt(tax_data.get('cgst_tax_amount')))
						sgst.append(frappe.utils.flt(tax_data.get('sgst_tax_amount')))
						
						item.cgst_rate = tax_data.get('cgst_tax_rate')
						item.cgst_amount = tax_data.get('cgst_tax_amount')

						item.sgst_rate = tax_data.get('sgst_tax_rate')
						item.sgst_amount = tax_data.get('sgst_tax_amount')

						item.igst_rate = tax_data.get('igst_tax_rate')
						item.igst_amount = tax_data.get('igst_tax_amount')
		self.total_igst=sum(igst) if igst else 0
		self.total_cgst=sum(cgst) if cgst else 0
		self.total_sgst=sum(sgst) if sgst else 0
		self.total_amount=sum(netamt) + self.total_igst + self.total_cgst + self.total_sgst

	def before_save(self):
		if not str(self.challan_no or "").strip() and self.mode == "Out":
			challan_no = 0
			rule_list = frappe.get_all("Document Naming Rule",{"document_type":self.doctype,"disabled":0})
			fiscal_year = get_fiscal_year(self.transaction_date, as_dict=True)
			if rule_list:
				for i in rule_list:
					if frappe.db.exists("Document Naming Rule Condition",{"parent":i.name,"value":"Out"}):
						date_ok = frappe.db.count("Document Naming Rule Condition", {
							"parent": i.name,
							"field": "transaction_date",
							"condition": ["in", [">=", "<="]],
							"value": ["in", [fiscal_year.year_start_date, fiscal_year.year_end_date]]
						}) == 2
						if date_ok:
							rule = frappe.get_doc("Document Naming Rule",{"name":i.name})
							# print("Line no 201 : ", rule.counter)
							if rule.counter:
								self.challan_no = rule.counter
								break
			else:
				if self.naming_series:
					challan_no = get_naming_series(self)
					if challan_no:
						self.challan_no=challan_no

	def before_submit(self):
		savepoint = "stock_entry_saving"
		try:
			frappe.db.savepoint(savepoint)
			if self.item:
				for j in self.item:
					if j.itemid:
						frappe.db.sql(f"""update `tabGate Pass InOut Item` 
									set recqty = recqty + {j.qty}
									where name = '{j.itemid}'""")

			if self.mode == "Out":
				item = []
				for row in self.item:
					inv_diam = get_inventory_dimension(row, doc=self, mode="out")
					stock_item = frappe.db.get_value("Item",{"name":row.item_code},"is_stock_item")
					item_dict={}
					if stock_item == 1:
						if self.is_transfer_entry == 1 and self.target_warehouse:
							target_warehouse = row.t_warehouse if row.t_warehouse else self.target_warehouse
						else:
							target_warehouse = row.s_warehouse if row.s_warehouse else self.warehouse
						item_dict = {
							"s_warehouse":row.s_warehouse if row.s_warehouse else self.warehouse,
							"t_warehouse":target_warehouse,
							"item_code":row.item_code,
							"item_name":row.item_name,
							"qty":row.qty,
							"uom":row.uom,
							"serial_and_batch_bundle":row.serial_and_batch_bundle if row.serial_and_batch_bundle else ""
						}
					if inv_diam:
						item_dict.update(inv_diam)
					if item_dict:
						item.append(item_dict)

				if self.return_status == "No" and self.is_transfer_entry == 1 and self.transfer_mode == "Repack" and self.item and self.new_items:
					self.generate_repack_entry()
				elif self.is_transfer_entry == 1 and self.target_warehouse and len(item) > 0 and self.transfer_mode == "Transfer":
					self.generate_transfer_entry(item)
				elif self.is_transfer_entry == 0:
					if len(item) > 0:
						doc = frappe.new_doc("Stock Entry")
						doc.stock_entry_type = "Material Issue"
						doc.set_posting_time = 1
						doc.posting_date = self.transaction_date
						doc.posting_time = frappe.utils.nowtime()
						doc.remarks = self.remarks
						doc.company=self.company
						doc.custom_is_system_generated=1
						doc.custom_reference_document = self.name
						doc.custom_reference_doc_name = self.doctype
      
						doc.transporter = self.transporter
						doc.gst_transporter_id = self.gst_transporter_id
						doc.distance = self.distance_in_km
						doc.mode_of_transport = self.mode_of_transport
						doc.lr_date = self.transport_receipt_date
						doc.gst_vehicle_type = self.gst_vehicle_type
						
						doc.set("items", item)
						doc.bill_from_address=self.company_address
						if self.company_address:
							cmp_doc = frappe.get_cached_value("Address", self.company_address, ["gstin", "gst_category"], as_dict=1)
							if cmp_doc:
								doc.bill_from_gstin = cmp_doc.gstin
								doc.bill_from_gst_category = cmp_doc.gst_category
						if self.customer_address:
							doc.bill_to_address=self.customer_address
							pty_doc = frappe.get_cached_value("Address", self.customer_address, ["gstin", "gst_category"], as_dict=1)
							if pty_doc:
								doc.bill_to_gstin = pty_doc.gstin
								doc.bill_to_gst_category = pty_doc.gst_category
								doc.place_of_supply = get_place_of_supply(doc, doc.doctype)
						if self.supplier_address:
							doc.bill_to_address=self.supplier_address
							pty_doc = frappe.get_cached_value("Address", self.supplier_address, ["gstin", "gst_category"], as_dict=1)
							if pty_doc:
								doc.bill_to_gstin = pty_doc.gstin
								doc.bill_to_gst_category = pty_doc.gst_category
								doc.place_of_supply = get_place_of_supply(doc, doc.doctype)
						
						doc.save(ignore_permissions=True)
						doc.submit()
			else:
				item = []
				for row in self.item:
					inv_diam = get_inventory_dimension(row, doc=self, mode="in")
					stock_item = frappe.db.get_value("Item",{"name":row.item_code},"is_stock_item")
					item_dict={}
					if stock_item == 1:
						if self.is_transfer_entry == 1 and self.target_warehouse:
							target_warehouse = row.t_warehouse if row.t_warehouse else self.target_warehouse
							source_warehouse = row.s_warehouse if row.s_warehouse else self.warehouse
						else:
							target_warehouse = row.t_warehouse if row.t_warehouse else self.warehouse
							source_warehouse = None
						item_dict = {
							"s_warehouse":source_warehouse,
							"t_warehouse":target_warehouse,
							"item_code":row.item_code,
							"item_name":row.item_name,
							"qty":row.qty,
							"uom":row.uom,
							"serial_and_batch_bundle":row.serial_and_batch_bundle if row.serial_and_batch_bundle else ""
						}
					if inv_diam:
						item_dict.update(inv_diam)
					if item_dict:
						item.append(item_dict)
		
				if self.return_status == "No" and self.is_transfer_entry == 1 and self.transfer_mode == "Repack" and self.item and self.new_items:
					self.generate_repack_entry()
				elif self.is_transfer_entry == 1 and self.target_warehouse and len(item) > 0 and self.transfer_mode == "Transfer":
					self.generate_transfer_entry(item)
				elif self.is_transfer_entry == 0 and self.item:
					# print("Line no 256 : ", item)
					doc = frappe.new_doc("Stock Entry")
					doc.stock_entry_type = "Material Receipt"
					doc.purpose = "Material Receipt"
					doc.set_posting_time = 1
					doc.posting_date = self.transaction_date
					doc.posting_time = frappe.utils.nowtime()
					doc.remarks = self.remarks
					doc.company=self.company
					doc.custom_is_system_generated=1
     
					doc.transporter = self.transporter
					doc.gst_transporter_id = self.gst_transporter_id
					doc.distance = self.distance_in_km
					doc.mode_of_transport = self.mode_of_transport
					doc.lr_date = self.transport_receipt_date
					doc.gst_vehicle_type = self.gst_vehicle_type
           
					if frappe.db.exists("Custom Field", {"dt":"Stock Entry", "fieldname":"custom_reference_doc"}):
						doc.custom_reference_doc = self.doctype
					doc.custom_reference_document = self.name
					doc.custom_reference_doc_name = self.doctype
					doc.set("items", item)
					# print("Line no 278 :", doc.as_dict())
					# doc.insert(
					# 	ignore_permissions=True|False, # ignore write permissions during insert
					# 	ignore_links=True|False, # ignore Link validation
					# 	ignore_if_duplicate=True|False, # don't insert if DuplicateEntryError is thrown
					# 	ignore_mandatory=True|False # insert even if mandatory fields are not set
					# )
					doc.save(ignore_permissions=True)
					doc.submit()

				mpi_auto_generate = read_parameter("Gate Pass InOut","Purchase Auto Invoice Generate")
				if mpi_auto_generate and mpi_auto_generate.lower() == "true" and self.purchase_generate == 1:
					if self.purchase_item:
						self.generate_invoice(self.purchase_item)

			
		except Exception as e:
			frappe.db.rollback(save_point=savepoint)
			frappe.log_error(
				message=frappe.get_traceback(),
				title=f"Gate Pass InOut : Stock Entry: {self.name}"
			)
			frappe.throw(str(e))

	def generate_transfer_entry(self, item):
		st_doc = frappe.new_doc("Stock Entry")
		st_doc.stock_entry_type = "Material Transfer"
		st_doc.company = self.company
		st_doc.custom_is_system_generated = 1
		st_doc.set_posting_time = 1
		st_doc.posting_time = self.posting_time
		st_doc.posting_date = self.transaction_date
		st_doc.from_warehouse = self.warehouse
		st_doc.to_warehouse = self.target_warehouse
		st_doc.custom_reference_document = self.name
		st_doc.custom_reference_doc_name = self.doctype
  
		st_doc.transporter = self.transporter
		st_doc.gst_transporter_id = self.gst_transporter_id
		st_doc.distance = self.distance_in_km
		st_doc.mode_of_transport = self.mode_of_transport
		st_doc.lr_date = self.transport_receipt_date
		st_doc.gst_vehicle_type = self.gst_vehicle_type

		st_doc.set("items", item)
		st_doc.bill_from_address=self.company_address
		if self.company_address:
			cmp_doc = frappe.get_cached_value("Address", self.company_address, ["gstin", "gst_category"], as_dict=1)
			if cmp_doc:
				st_doc.bill_from_gstin = cmp_doc.gstin
				st_doc.bill_from_gst_category = cmp_doc.gst_category
		if self.customer_address:
			st_doc.bill_to_address=self.customer_address
			pty_doc = frappe.get_cached_value("Address", self.customer_address, ["gstin", "gst_category"], as_dict=1)
			if pty_doc:
				st_doc.bill_to_gstin = pty_doc.gstin
				st_doc.bill_to_gst_category = pty_doc.gst_category
				st_doc.place_of_supply = get_place_of_supply(st_doc, st_doc.doctype)
		if self.supplier_address:
			st_doc.bill_to_address=self.supplier_address
			pty_doc = frappe.get_cached_value("Address", self.supplier_address, ["gstin", "gst_category"], as_dict=1)
			if pty_doc:
				st_doc.bill_to_gstin = pty_doc.gstin
				st_doc.bill_to_gst_category = pty_doc.gst_category
				st_doc.place_of_supply = get_place_of_supply(st_doc, st_doc.doctype)
		st_doc.save(ignore_permissions=True)
		st_doc.submit()
  
	def generate_repack_entry(self):
		if self.new_items and self.item:
			repack_item = []
			for row in self.item:
				stock_item = frappe.get_cached_value("Item",{"name":row.item_code},"is_stock_item")
				item_dict={}
				if stock_item == 1:
					item_dict = {
						"s_warehouse":row.s_warehouse if row.s_warehouse else self.warehouse,
						"item_code":row.item_code,
						"item_name":row.item_name,
						"qty":row.qty,
						"uom":row.uom,
						"serial_and_batch_bundle":row.serial_and_batch_bundle if row.serial_and_batch_bundle else ""
					}
				
				if item_dict:
					repack_item.append(item_dict)

			for i in self.new_items:
				finish_stock_item = frappe.get_cached_value("Item",i.item_code,"is_stock_item")
				finish_dict={}
				if finish_stock_item == 1:
					finish_dict = {
						"t_warehouse":i.warehouse,
						"item_code":i.item_code,
						"item_name":i.item_name,
						"qty":i.qty,
						"uom":i.uom
					}
				if finish_dict:
					repack_item.append(finish_dict)
     
			repack_doc = frappe.new_doc("Stock Entry")
			repack_doc.stock_entry_type = "Repack"
			repack_doc.company = self.company
			repack_doc.custom_is_system_generated = 1
			repack_doc.set_posting_time = 1
			repack_doc.posting_time = self.posting_time
			repack_doc.posting_date = self.transaction_date
			repack_doc.custom_reference_document = self.name
			repack_doc.custom_reference_doc_name = self.doctype
   
			repack_doc.transporter = self.transporter
			repack_doc.gst_transporter_id = self.gst_transporter_id
			repack_doc.distance = self.distance_in_km
			repack_doc.mode_of_transport = self.mode_of_transport
			repack_doc.lr_date = self.transport_receipt_date
			repack_doc.gst_vehicle_type = self.gst_vehicle_type
         
			repack_doc.set("items", repack_item)
			repack_doc.save(ignore_permissions=True)
			repack_doc.submit()

	def before_cancel(self):
		if self.item:
			for j in self.item:
				if j.itemid:
					frappe.db.sql(f"""update `tabGate Pass InOut Item` 
								set recqty = recqty - {j.qty}
								where name = '{j.itemid}'""")
		
		mpi_auto_generate = read_parameter("Gate Pass InOut","Purchase Auto Invoice Generate")
		if self.purchase_generate == 1 or mpi_auto_generate.lower() == "false":
			if frappe.db.exists("Purchase Invoice",{"custom_reference_document":self.name}):
				pdoc = frappe.get_doc("Purchase Invoice",{"custom_reference_document":self.name})
				pdoc.cancel()
				frappe.msgprint("Purchase Invoice {0} Cancel !!!".format(pdoc))

		if frappe.db.exists("Stock Entry",{"custom_reference_document":self.name}):
			doc=frappe.get_value("Stock Entry",{"custom_reference_document":self.name},"name")
			if doc:
				se=frappe.get_doc("Stock Entry",doc)
				se.cancel()
				frappe.msgprint("Stock Entry {0} Cancel !!!".format(doc))

	@frappe.whitelist()
	def Add_Bin_Cur_Stk(self, item, warehouse):
		return frappe.db.get_value("Bin", {"item_code": item, "warehouse": warehouse}, "actual_qty") or 0

	@frappe.whitelist()
	def get_item_from_barcode(self,item_barcode):
		sql_query = f"""
			Select a.parent as itm_name
			From `tabItem Barcode` As a
			Where a.barcode = '{item_barcode}'
		"""
		results = frappe.db.sql(sql_query, as_dict=True)
		for i in results:
			return i.itm_name

	@frappe.whitelist()
	def generate_invoice(self,item):
		if not frappe.db.exists("Purchase Invoice",{"custom_reference_document":self.name,"docstatus":1}):
			pdoc = frappe.new_doc("Purchase Invoice")
			pdoc.supplier = self.party
			pdoc.set_posting_time = 1
			pdoc.posting_date = self.transaction_date
			pdoc.posting_time = frappe.utils.nowtime()
			pdoc.bill_no = self.challan_no

			amount = 0
			for i in self.item:
				amount = amount + i.amount
			pdoc.append("items",{
				"item_code":item,
				"qty": 1,
				"rate": amount
			})
			vgst_category=frappe.db.get_value("Supplier",self.party,"gst_category")
			if vgst_category != "Unregistered":		
				vtax_category=frappe.db.get_value("Supplier",self.party,"tax_category")
				if vtax_category:
					vtemplate=frappe.db.get_value("Purchase Taxes and Charges Template",{"tax_category":vtax_category,"company":self.company},"name")
					tb_taxes = frappe.get_doc("Purchase Taxes and Charges Template", vtemplate)
					
					for charge in tb_taxes.get("taxes"):
						pdoc.append("taxes", {
							"charge_type": charge.charge_type,
							"account_head": charge.account_head,
							"description": charge.description,
							"tax_amount": 0,
						})
					
			pdoc.calculate_taxes_and_totals()
			pdoc.custom_reference_document = self.name
			pdoc.insert(ignore_permissions=True)
			pdoc.submit()
			return True
		else:
			frappe.throw("Invoice Already Exists.")
			return False

@frappe.whitelist()
def get_gate_pass_in(party, warehouse=None, is_transfer=0):
	condition = ""
	if is_transfer == "1":
		condition += f"AND a.target_warehouse = '{warehouse}'"
	sql_query = f"""SELECT 
			a.name as mainname
			,a.party
			,b.item_code
			,(b.qty - b.recqty) as qty
			,b.current_stock
			,b.rate
			,b.amount
			,b.return_status
			,b.name,b.date
			,b.uom
			,b.s_warehouse
			,b.t_warehouse
			,b.description
			,c.item_name
		FROM `tabGate Pass InOut` as a 
		LEFT JOIN `tabGate Pass InOut Item` as b On a.name = b.parent
		LEFT JOIN `tabItem` as c On b.item_code = c.name 
		WHERE a.party = '{party}' 
		AND b.return_status = "Yes" 
		AND a.mode = "In" 
		AND a.docstatus = 1
		{condition}"""
	results = frappe.db.sql(sql_query, as_dict=True)
	item = []
	for row in results:
		if row.qty > 0:
			if is_transfer == "1":
				target_warehouse = row.s_warehouse
				source_warehouse = row.target_warehouse if row.target_warehouse else row.t_warehouse
			else:
				source_warehouse = row.s_warehouse
				target_warehouse = row.t_warehouse
			item.append({
				"name":row.mainname,
				"item_code":row.item_code,
				"qty":row.qty,
				"current_stock":row.current_stock,
				"rate":row.rate,
				"amount":row.amount,
				"itemid":row.name,
				"item_name":row.item_name,
				"date":row.date,
				"return_status":row.return_status,
				"uom":row.uom,
				"s_warehouse":source_warehouse,
				"t_warehouse":target_warehouse,
				"description":row.description
			})
	return item

@frappe.whitelist()
def get_gate_pass_out(party, warehouse=None, is_transfer=0):
	condition = ""
	if is_transfer == "1":
		condition += f"AND a.target_warehouse = '{warehouse}'"
	sql_query = f"""SELECT 
			a.name as mainname
			,a.party
			,a.target_warehouse
			,b.item_code
			,b.remarks
			,(b.qty - b.recqty) as qty
			,b.name
			,b.date
			,b.uom
			,b.s_warehouse
			,b.t_warehouse
			,b.current_stock
			,b.rate
			,b.amount
			,b.name
			,c.item_name
			,b.return_status
			,b.description
		FROM `tabGate Pass InOut` as a 
		LEFT JOIN `tabGate Pass InOut Item` as b On a.name = b.parent
		LEFT JOIN `tabItem` as c On b.item_code = c.name 
		WHERE a.party = '{party}' 
		AND b.return_status = "Yes" 
		AND a.mode = "Out" 
		AND (b.qty - b.recqty) != 0 
		AND a.docstatus = 1
		{condition}
	"""
	# print("Line no 539 : ", sql_query)
	results = frappe.db.sql(sql_query, as_dict=True)
	item = []
	for row in results:
		if row.qty > 0 :
			if is_transfer == "1":
				target_warehouse = row.s_warehouse
				source_warehouse = row.target_warehouse if row.target_warehouse else row.t_warehouse
			else:
				source_warehouse = row.t_warehouse
				target_warehouse = row.s_warehouse

			item.append({
				"name":row.mainname,
				"item_code":row.item_code,
				"qty":row.qty,
				"current_stock":row.current_stock,
				"rate":row.rate,
				"amount":row.amount,
				"itemid":row.name,
				"item_name":row.item_name,
				"date":row.date,
				"return_status":row.return_status,
				"uom":row.uom,
				"s_warehouse":source_warehouse,
				"t_warehouse":target_warehouse,
				"remarks":row.remarks,
				"description":row.description
			})
	return item

@frappe.whitelist()
def get_inventory_dimension(row, doc, mode):
	sql = """SELECT 
    			name 
			FROM `tabInventory Dimension` 
			WHERE (apply_to_all_doctypes=1 OR document_type=%s) 
			AND disabled=0"""
	res = frappe.db.sql(sql, doc.doctype, as_dict=1)
	if res:
		inv_diam = {}
		for item in res:
			# if mode == "out":
			final_item = item.name.lower().replace(" ", "_")
			# else:
			to_final_item = "to_" + item.name.lower().replace(" ", "_")
			if hasattr(row, final_item):
				inv_diam[final_item] = row.get(final_item)
			if hasattr(row, to_final_item):
				inv_diam[to_final_item] = row.get(to_final_item)
		return inv_diam