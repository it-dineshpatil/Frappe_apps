# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils.data import flt
import math
from frappe.model.document import Document
from frappe import utils
from datetime import datetime

class HnsIntegrationControlCenter(Document):
	@frappe.whitelist()
	def save_preordedr(self):		
		doc=frappe.db.sql("""
		select distinct order_no from `tabHns Integration Website Ecomp` 
		where 1=1 and posting_status='Pending'
		# and website_order_status = "Pending"
		order by order_no
		""",as_dict=1)
		totalrecord=0
		for i in doc:
			vorderno=i.order_no
			doc_order=[]
			doc_order=frappe.db.sql("""
			select name from `tabHns Integration Website Ecomp` 
			where 1=1 and order_no='{conditions}'
			order by order_no
			"""	.format(
				conditions=i.order_no
				),				
				as_dict=1,	
			)
			doc_saleorder=frappe.new_doc("Pre Order")
			
			for j, val in enumerate(doc_order):				
				doc_websiteorder = frappe.get_doc("Hns Integration Website Ecomp",val.name)				
				if j==0:					
					# doc_saleorder.customer="CB00073"
					customer=frappe.db.sql	("""
											select default_value from `tabHns Para Field Item`
											where parent='Pre Order' and fieldname ='customer' 
											"""
											)
					customer=customer[0]
					doc_saleorder.customer=customer
					doc_saleorder.order_date= doc_websiteorder.order_date				

					saleperson=frappe.db.sql	("""
											select default_value from `tabHns Para Field Item`
											where parent='Pre Order' and fieldname ='sales_person' 
											"""
											)	
					doc_saleorder.sales_person=saleperson[0]					
					order_type=[]
					order_type=frappe.db.sql("""
											select default_value from `tabHns Para Field Item`
											where parent='Pre Order' and fieldname ='order_type' 
											"""
											)										
					otype = "".join(order_type[0])					
					doc_saleorder.order_type=otype
					doc_saleorder.order_no=doc_websiteorder.order_no

					Address=frappe.db.get_value("Address",{"email_id":doc_websiteorder.email},["name"])
					if Address:
						doc_saleorder.customer_address= Address
						
						Contact=frappe.db.get_value("Contact",{"address":Address},["name"])
						if Contact:
							doc_saleorder.contact_person= Contact

					doc_saleorder.discount_=doc_websiteorder.discount
					doc_saleorder.discount_amount=doc_websiteorder.discount_amount
					doc_saleorder.gst_rate=doc_websiteorder.gst_rate
					doc_saleorder.tot_gst=doc_websiteorder.gst_amount
					doc_saleorder.total_amount=doc_websiteorder.gross_amount
					doc_saleorder.total_net_amount=doc_websiteorder.total_amount
				
				Itemcode=frappe.db.get_value("Item",{"name":doc_websiteorder.item},"name")													
				ItemName=frappe.db.get_value("Item",{"name":Itemcode},"item_name")				
				Uom=frappe.db.get_value("Item",{"name":Itemcode},"stock_uom")								
				doc_saleorder.append("order_item",{
					"item_code":Itemcode,
					"item_name":ItemName,
					"qty":doc_websiteorder.quantity,
					"uom":Uom,
					"rate": doc_websiteorder.rate,
					# "price_list_rate":doc_websiteorder.rate,
					"amount": flt(doc_websiteorder.quantity) * flt(doc_websiteorder.rate)
				})
				
			doc_saleorder.save(ignore_permissions=True)		
			doc_saleorder.submit()

			if doc_saleorder:
				data = frappe.get_all('Hns Integration Website Ecomp',
				filters={'order_no': doc_websiteorder.order_no},
				fields=['name']
				)
				if data:
					for i in data:
						doc1=frappe.get_doc("Hns Integration Website Ecomp",i.name)
						doc1.posting_status="Close"
						# doc1.website_order_status="Close"
						doc1.save()
				
				totalrecord=totalrecord+1

		now = datetime.now()
		current_time = now.strftime("%H:%M:%S")

		self.append("integration_control_items",{
			"action":"Pre Ordedr",
			"date":utils.now(),
			"time":current_time,
			"no_of_records":totalrecord				
		})

		return True	


	# @frappe.whitelist()
	# # def Add_Doc_Details(self):
	# def save_saleordedr(self):
	# 	print("save_saleordedr")
	# 	doc=frappe.db.sql("""
	# 	select distinct order_no from `tabHns Integration We
	# 	bsite Ecomp` 
	# 	where 1=1 and posting_status='Pending'
	# 	order by order_no
	# 	""",as_dict=1)
	# 	print("Order No:",doc)

	# 	for i in doc:
	# 		vorderno=i.order_no
	# 		doc_order=[]
	# 		doc_order=frappe.db.sql("""
	# 		select name from `tabHns Integration Website Ecomp` 
	# 		where 1=1 and order_no='{conditions}'
	# 		order by order_no
	# 		"""	.format(
	# 			conditions=i.order_no
	# 			),				
	# 			as_dict=1,	
	# 		)
	# 		doc_saleorder=frappe.new_doc("Sales Order")			

	# 		# for j in doc_order:
	# 		totalrecord=0
	# 		for j, val in enumerate(doc_order):
	# 			print(j,val)

	# 			doc_websiteorder = frappe.get_doc("Hns Integration Website Ecomp",val.name)
	# 			# print("J",j)
	# 			if j==0:					
	# 				doc_saleorder.customer="CB00073"
	# 				# transaction_date=utils.now()# utils.today()
	# 				doc_saleorder.transaction_date = doc_websiteorder.order_date
	# 				doc_saleorder.delivery_date=doc_websiteorder.order_date
	# 				doc_saleorder.sales_person="RUTVI SHAH"
	# 				doc_saleorder.po_no="PUR-ORD-SA00001-FC-2023-00001-1"
	# 				doc_saleorder.po_date=doc_websiteorder.order_date
	# 				doc_saleorder.customer_category="CCat-00003"
	# 				# doc_saleorder.order_type=doc_websiteorder.order_type
	# 				doc_saleorder.order_type="Sales"
	# 				doc_saleorder.pre_ordtype="Credit"				
	# 				doc_saleorder.grand_total=doc_websiteorder.total_amount
					
					
	# 				doc_saleorder.append("sales_team",{
	# 					"sales_person":"RUTVI SHAH",
	# 					"allocated_percentage":100,
	# 					# "allocated_amount":doc_websiteorder.gross_amount
	# 				})

	# 			print("111")
	# 			# Itemcode=frappe.db.get_value("Item",{"website_item_code":doc_websiteorder.item},["name"])
	# 			print(doc_websiteorder.item)
	# 			Itemcode=frappe.db.get_value("Item",{"website_item_code":doc_websiteorder.item},"name")										
	# 			hsncode=frappe.db.get_value("Item",{"name":Itemcode},"gst_hsn_code")
	# 			print("Item Code",Itemcode)
	# 			print("hsn",hsncode)

	# 			# ItemName,designcode=frappe.db.get_value("Item",{"name":Itemcode},"item_name,design_code")
	# 			ItemName=frappe.db.get_value("Item",{"name":Itemcode},"item_name")
	# 			designcode=frappe.db.get_value("Item",{"name":Itemcode},"design_code")
	# 			print("Itemcode",Itemcode)
	# 			# print("Itemname",Itemname)
	# 			doc_saleorder.append("items",{
	# 				"item_code":Itemcode,
	# 				"item_name":ItemName,
	# 				"design_code":designcode,
	# 				"gst_hsn_code":hsncode,
	# 				"delivery_date":doc_websiteorder.order_date,
	# 				"qty":doc_websiteorder.quantity,
	# 				"uom":"Mts",
	# 				"rate":doc_websiteorder.rate,
	# 				"amount":doc_websiteorder.gross_amount,					
	# 			})
				
	# 		doc_saleorder.save(ignore_permissions=True)	

	# 		print("Save",doc_saleorder)

	# 		if doc_saleorder:
	# 			totalrecord=totalrecord+1

	# 	print("Total Records: ",totalrecord)				
			# break
			# print("Order No:",doc_order)
