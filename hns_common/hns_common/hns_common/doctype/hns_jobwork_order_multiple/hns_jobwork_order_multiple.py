# Copyright (c) 2023, hns and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils.data import flt
import math

class HnsJobWorkOrderMultiple(Document):

	# @frappe.whitelist()
	# def Get_Mandatory_Dimensions(self):
	# 	meta_purchase_order = frappe.get_meta("Purchase Order")
	# 	print("Line 14:",meta_purchase_order)
	
	@frappe.whitelist()
	def Get_PO_Seires(self):
		return frappe.get_meta("Purchase Order").get_naming_series_options()
	
	@frappe.whitelist()
	def Get_SubContracting_Order_Seires(self):
		return frappe.get_meta("Subcontracting Order").get_naming_series_options()
		
	@frappe.whitelist()
	def total_job_order(self):
		qty=[]
		amt=[]
		qtyi=[]
		amti=[]
		for item in self.get("raw_materials"):
			qty.append(flt(item.qty))
			amt.append(flt(item.amount))
		
		for item in self.get("items"):
			qtyi.append(flt(item.qty))
			amti.append(flt(item.amount))
			
		self.tot_qty=sum(qty)
		self.total_amount=sum(amt)
		self.tot_iqty=sum(qtyi)
		self.total_iamount=sum(amti)

		return True
	
	@frappe.whitelist()
	def fetch_item(self):		
		self.raw_materials=[]
		if self.finish_item:			
			default_bom = frappe.db.get_value("Item",self.finish_item,"default_bom")
			if default_bom:
				doc= frappe.get_doc("BOM",default_bom)
				for i in doc.items:
					item_code= frappe.get_doc("Item",i.item_code)
					self.append("raw_materials",{
						"item_code":i.item_code,
						"item_name":item_code.item_name,
						"uom":item_code.stock_uom,
						"qty":i.qty,
						"rate":i.rate,
						"amount":i.amount
					})
		self.total_job_order()
		return True

	def on_submit(self):
		self.Make_PurchaseOrder()
		self.Make_SubcontractingOrder()
	
	def validate(self):
		if len(self.get("items"))==0:
			frappe.throw("Item Details Not Found !!!")

	def before_cancel(self):
		pass

	def Make_PurchaseOrder(self):
		doc = frappe.new_doc("Purchase Order")
		doc.naming_series=self.purchase_order_series
		doc.supplier=self.supplier
		doc.transaction_date=self.order_date
		doc.schedule_date=self.schedule_date
		doc.is_subcontracted=1
		doc.supplier_warehouse=self.supplier_warehouse
		doc.supplier_address=self.supplier_address
		doc.contact_person=self.contact_person
		doc.billing_address=self.billing_address
		doc.shipping_address=self.shipping_address
		doc.place_of_supply=self.place_of_supply
		if self.cost_center:
			doc.cost_center=self.cost_center
		if self.project:
			doc.project=self.project
		doc.custom_job_work_order_no=self.name

		for item in self.get("items"):
			item_code= frappe.get_doc("Item",item.service_item)
			doc.append("items",{				
					"item_code":item.service_item,
					"item_name":item.service_itemname,
					"fg_item_qty":item.qty,
					"qty":item.qty,
					"rate":item.rate,
					"price_list_rate":item.rate,
					"uom":item_code.stock_uom,
					"fg_item":item.item_code,
					"project":self.project,
					"cost_center":self.cost_center,
					"warehouse":self.warehouse
				})
		# doc.save(ignore_permissions=True)
		if doc.taxes_and_charges:
			taxes = frappe.get_doc("Purchase Taxes and Charges Template",doc.taxes_and_charges)
			if taxes:
				self.taxes=[]
				for tx in taxes.taxes:
					doc.append("taxes",{
						"category":tx.category,
						"add_deduct_tax":tx.add_deduct_tax,
						"charge_type":tx.charge_type,
						"account_head":tx.account_head,
						"description":tx.description					
					})
		doc.save(ignore_permissions=True)
		doc.submit()

	def Make_SubcontractingOrder(self):
		purchase_order = frappe.db.get_value("Purchase Order",{"custom_job_work_order_no":self.name},"name")
		
		doc = frappe.new_doc("Subcontracting Order")
		doc.naming_series=self.subcontracting_order_series
		doc.purchase_order = purchase_order
		doc.supplier=self.supplier
		doc.transaction_date=self.order_date
		doc.schedule_date=self.schedule_date		
		doc.supplier_warehouse=self.supplier_warehouse
		doc.custom_job_work_order_no=self.name
		doc.supplier_address=self.supplier_address
		doc.contact_person=self.contact_person
		doc.billing_address=self.billing_address
		doc.shipping_address=self.shipping_address
		doc.place_of_supply=self.place_of_supply

		for item in self.get("items"):
			default_bom = frappe.get_doc("BOM",item.default_bom)
			po_item = frappe.db.get_value("Purchase Order Item",{"parent":purchase_order,"idx":item.idx},"name")

			Fitem_code= frappe.get_doc("Item",item.item_code)
			doc.append("items",{
					"item_code":item.item_code,
					"item_name":item.item_name,
					"uom":Fitem_code.stock_uom,
					"stock_uom":Fitem_code.stock_uom,
					"bom":item.default_bom,
					"qty":item.qty,
					"service_cost_per_qty":item.rate,
					"rm_cost_per_qty":default_bom.raw_material_cost,
					"rate": flt(item.rate + default_bom.raw_material_cost),
					"amount": flt((item.rate + default_bom.raw_material_cost)) * flt(item.qty),
					"warehouse":self.warehouse,
					"purchase_order_item":po_item
				})
		
			doc.append("service_items",{
					"item_code":item.service_item,
					"item_name":item.service_itemname,
					"fg_item":item.item_code,
					"qty":item.qty,
					"rate":item.rate,
					"amount": flt(item.rate) * flt(item.qty),
					"fg_item_qty":item.qty
				})

		doc.save(ignore_permissions=True)
		doc.submit()
		
	@frappe.whitelist()
	def Make_BOM(self):
		if self.default_bom:
			frappe.throw("BOM Already Created !!!")			

		if not self.default_bom:
			Fitem_code = frappe.get_doc("Item",self.finish_item)
			doc = frappe.new_doc("BOM")
			doc.item = self.finish_item
			doc.item_name = self.finish_itemname
			doc.uom = Fitem_code.stock_uom
			doc.quantity = flt(1.0)
			for i in self.raw_materials:
				item_code= frappe.get_doc("Item",i.item_code)
				doc.append("items",{
						"item_code":i.item_code,
						"item_name":i.item_name,
						"uom":i.uom,
						"stock_uom":i.uom,
						"qty":flt(i.qty),
						"rate":flt(i.rate),
						"amount":flt(i.amount)
					})
			doc.save(ignore_permissions=True)
			doc.submit()

			Fitem_code = frappe.get_doc("Item",self.finish_item)
			Fitem_code.is_sub_contracted_item = 1			
			Fitem_code.save()

			default_bom = frappe.db.get_value("Item",self.finish_item,"default_bom")
			self.default_bom = default_bom
			frappe.msgprint("BOM Created {0} !!!".format(default_bom))
			self.fetch_item()

		return True
	
	@frappe.whitelist()
	def Add_Items_Details(self):

		if not self.service_item:
			frappe.throw("Service Item Not Found !!!")

		if flt(self.job_quantity)==0 or flt(self.job_rate)==0:
			frappe.throw("Job Quantity Or Job Rate Not Found !!!")

		if not self.finish_item:
			frappe.throw("Finish Item Not Found !!!")
		
		if not self.default_bom:
			frappe.throw("Please Make BOM Using Create BOM Button !!! Row Material Item Not Found !!!")
		
		if len(self.get("raw_materials"))==0:
			frappe.throw("Row Material Item Not Found !!!")
		
		
		item_code = frappe.get_doc("Item",self.finish_item)
		self.append("items",{
			"service_item":self.service_item,
			"service_itemname":self.service_itemname,
			"item_code":self.finish_item,
			"item_name":self.finish_itemname,
			"default_bom":self.default_bom,
			"uom":item_code.stock_uom,
			"qty":flt(self.job_quantity),
			"rate":flt(self.job_rate),
			"amount":flt(self.job_quantity) * flt(self.job_rate)
		})
		
		self.total_job_order()
		self.finish_item=""
		self.finish_itemname=""
		self.default_bom=""
		self.raw_materials=[]
		self.total_job_order()
		return True
	