# Copyright (c) 2023, HNS and contributors
# For license information, please see license.txt

# import frappe


import frappe
from frappe import _
from frappe.utils import date_diff,flt
def execute(filters=None):
	columns=get_columns(filters)
	conditions = get_conditions(filters)
	data = get_data(conditions, filters)
	return columns, data
	

def validate_filters(filters):
	from_date, to_date = filters.get("from_date"), filters.get("to_date")

	if not from_date and to_date:
		frappe.throw(_("From and To Dates are required."))
	elif date_diff(to_date, from_date) < 0:
		frappe.throw(_("To Date cannot be before From Date."))
	
	return validate_filters

def get_conditions(filters):
	conditions = ""
	if filters.get("from_date") and filters.get("to_date"):
		conditions += " and a.transaction_date between %(from_date)s and %(to_date)s"
  
	if filters.get("supplier") and filters.get("supplier"):
		conditions += " and a.supplier in %(supplier)s"
  	
	if filters.get("company"):
		conditions += " and a.company = %(company)s"
	if filters.get("supplier_group") and filters.get("supplier_group"):
		conditions += " and c.supplier_group in %(supplier_group)s"
	if filters.get("item_code") and filters.get("item_code"):
		conditions += " and b.item_code in %(item_code)s"
	if filters.get("item_group") and filters.get("item_group"):
		conditions += " and d.item_group in %(item_group)s"
	if filters.get("docstatus") and filters.get("docstatus"):
		conditions += " and a.status in %(docstatus)s"
	return conditions

def get_data(conditions, filters):
	gqty_total=[]
	gamt_total=[]
	grecqty_total=[]
	gbalqty_total=[]
	data=[]
	if filters.get("group_by"):
		if filters.get("group_by") == "Supplier":
			groupbycol = " GROUP BY c.supplier_name"
			orderbycol = " ORDER BY c.name  ASC"
			columnlist = " c.name,c.supplier_name"
		
		elif filters.get("group_by") == "Supplier Group":
			groupbycol = " GROUP BY c.supplier_group"
			orderbycol = " ORDER BY c.name  ASC"
			columnlist = " c.name,c.supplier_group"
   
		elif filters.get("group_by") == "Item":
			groupbycol = " GROUP BY b.item_code"
			orderbycol = " ORDER BY d.item_name  ASC"
			columnlist = " b.item_code,d.item_name"
  		
		elif filters.get("group_by") == "Item Group":
			groupbycol = " GROUP BY d.item_group"
			orderbycol = " ORDER BY d.item_name  ASC"
			columnlist = " d.item_name,d.item_group"
		elif filters.get("group_by") == "Date":
			groupbycol = " GROUP BY a.transaction_date"
			orderbycol = " ORDER BY a.name  ASC"
			columnlist = " a.name,a.transaction_date"
		CustData = frappe.db.sql(
			""" SELECT {columnlist}
   				From `tabPurchase Order` as a
				Left Join `tabPurchase Order Item` as b On a.name = b.parent
				Left Join `tabSupplier` as c On a.supplier = c.name
				Left Join `tabItem` as d On b.item_code = d.name
				WHERE a.docstatus = 1 and a.docstatus !="Completed"
				{conditions}
				{groupbycol}
				{orderbycol}
			""".format(
				conditions=conditions,groupbycol=groupbycol,orderbycol=orderbycol,columnlist=columnlist
			),
			filters,
			as_dict=1,
		)
		qty_total=[]
		amt_total=[]
		recqty_total=[]
		balqty_total=[]

		for k in CustData:
			qty_total=[]
			amt_total=[]
			recqty_total=[]
			balqty_total=[]

			if filters.get("group_by") == "Supplier":
				data.append({"groupname":k.get("supplier_name")})
				vsupplier = k.get("supplier")
				vsupplier_name = k.get("supplier_name")
				conditions1  = " and c.supplier_name = '"+ str(vsupplier_name) +"'"
			
			elif filters.get("group_by") == "Supplier Group":
				data.append({"groupname":k.get("supplier_group")})
				vsupplier = k.get("supplier_group")
				vsupplier_name = k.get("supplier_group")
				conditions1  = " and c.supplier_group = '"+ str(vsupplier_name) +"'"
	
			elif filters.get("group_by") == "Item":
				data.append({"groupname":k.get("item_code")})
				vsupplier_name = k.get("item_code")
				conditions1  = " and b.item_code = '"+ str(vsupplier_name) +"'"
    		
			elif filters.get("group_by") == "Item Group":
				data.append({"groupname":k.get("item_group")})
				vsupplier_name = k.get("item_group")
				conditions1  = " and d.item_group = '"+ str(vsupplier_name) +"'"
			elif filters.get("group_by") == "Date":
				data.append({"groupname":k.get("transaction_date")})
				vsupplier_name = k.get("transaction_date")
				conditions1  = " and a.transaction_date = '"+ str(vsupplier_name) +"'"		
			if vsupplier_name:
				invoice_details = frappe.db.sql(
					"""
						SELECT
							 a.transaction_date as date
							,a.schedule_date as reqdate
							,a.name as pono
							,a.supplier as suppliercode
							,c.supplier_name as suppliername
							,c.supplier_group as suppliergroup
							,b.item_code as itemcode
							,d.item_name as itemname
							,d.item_group as itemgroup
							,b.uom as uom
							,b.qty as qty
							,b.rate as rate
							,b.amount as amount
							,b.received_qty as recqty
							,(b.qty-b.received_qty) as balqty
							,DATEDIFF(Now(),a.transaction_date ) AS day_difference
						FROM 
							`tabPurchase Order` as a 
						LEFT JOIN  `tabPurchase Order Item` as b 
							ON a.name = b.parent	
						LEFT JOIN `tabSupplier` as c 
							ON a.supplier = c.name
						LEFT JOIN `tabItem` as d
							ON b.item_code = d.name
						LEFT JOIN `tabUOM` as e
							ON b.uom = e.name
						LEFT JOIN `tabItem Group` as f 
							ON d.item_group = f.name
						WHERE a.docstatus = 1 and a.docstatus !="Completed"
						{conditions}
						{conditions1}
				""".format(
						conditions=conditions,conditions1=conditions1
					),
					filters,
					as_dict=1,
				)
				for j in invoice_details:
					qty_total.append(j.get("qty"))
					amt_total.append(j.get("amount"))
					recqty_total.append(j.get("recqty"))
					balqty_total.append(j.get("balqty"))
					gqty_total.append(j.get("qty"))
					gamt_total.append(j.get("amount"))
					grecqty_total.append(j.get("recqty"))
					gbalqty_total.append(j.get("balqty"))
					data.append(j)
         
			data.append({"groupname":"<b>Total</b>"
			,"bold":1,"qty":flt(sum(qty_total))
      		,"recqty":flt(sum(recqty_total))
   			,"amount":flt(sum(amt_total))
	   		,"balqty":flt(sum(balqty_total))
			})
		data.append({"groupname":"<b>Grand Total</b>"
		,"bold":1
		,"amount":flt(sum(gamt_total))
		,"qty":str(format(sum(gqty_total),".2f"))
		,"recqty":str(format(sum(grecqty_total),".2f"))
		,"balqty":str(format(sum(gbalqty_total),".2f"))
		})
	else:
		data = frappe.db.sql(
			""" 
			SELECT
				 a.transaction_date as date
				,a.schedule_date as reqdate
				,a.name as pono
				,a.supplier as suppliercode
				,c.supplier_name as suppliername
				,c.supplier_group as suppliergroup
				,b.item_code as itemcode
				,d.item_name as itemname
				,d.item_group as itemgroup
				,b.uom as uom
				,b.qty as qty
				,b.rate as rate
				,b.amount as amount
				,b.received_qty as recqty
				# ,a.hns_product_division
				# ,a.hns_site_location
				,b.material_request
				,mr.custom_hns_dim_sales_order
				,(b.qty-b.received_qty) as balqty
				,DATEDIFF(Now(),a.transaction_date ) AS day_difference
			FROM 
				`tabPurchase Order` as a 
			LEFT JOIN  `tabPurchase Order Item` as b 
				ON a.name = b.parent	
			LEFT JOIN `tabSupplier` as c 
				ON a.supplier = c.name
			LEFT JOIN `tabItem` as d
				ON b.item_code = d.name
			LEFT JOIN `tabUOM` as e
				ON b.uom = e.name
			LEFT JOIN `tabItem Group` as f 
				ON d.item_group = f.name
			LEFT JOIN `tabMaterial Request` as mr
				ON b.material_request = mr.name
			WHERE a.docstatus = 1 and a.docstatus !="Completed"
   			{conditions}
			""".format(
					conditions=conditions
				),
			filters,
			as_dict=1,	
		)
		for j in data:
			gqty_total.append(j.get("qty"))
			gamt_total.append(j.get("amount"))
			gbalqty_total.append(j.get("balqty"))

		data.append({"pono":"<b>Grand Total</b>"
		,"bold":1
		,"amount":flt(sum(gamt_total))		
		,"qty":flt(format(sum(gqty_total),".2f"))
  		,"balqty":flt(format(sum(gbalqty_total),".2f"))

		})		
	return data
def get_columns(filters):
	if filters.get("group_by") == "Supplier":
		columns=[
			{
				"label": _("Supplier"),
				"fieldname": "groupname",
				"fieldtype": "Data",
				"width"	   :250	
			},
			{
				"label": _("Date"),
				"fieldname": "date",
				"fieldtype": "Date",
				"width"	   :100	
			},
			{
				"label": _("ReqDate"),
				"fieldname": "reqdate",
				"fieldtype": "Date",
				"width"	   :100	
			},
		
			{
				"label": _("Pruchase Order No"),
				"fieldname": "pono",
				"fieldtype": "Data",
				"width"	   :150	
			},
				
			{
				"label": _("Supplier Code"),
				"fieldname": "suppliercode",
				"fieldtype": "Data",
				"width"	   :150	
			},
			{
				"label": _("Supplier Name"),
				"fieldname": "suppliername",
				"fieldtype": "Data",
				"width"	   :250	

			},
			{
				"label": _("Supplier Group"),
				"fieldname": "suppliergroup",
				"fieldtype": "Data",
				"width"	   :200	

			},
			{
				"label": _("Item Code"),
				"fieldname": "itemcode",
				"fieldtype": "Data",
				"width"	    :150	

			},
			{
				"label": _("Item Name"),
				"fieldname": "itemname",
				"fieldtype": "Data",
				"width"	    :200	

			},
			{
				"label": _("Item Group"),
				"fieldname": "itemgroup",
				"fieldtype": "Data",
				"width"	    :200	

			},
			{
				"label": _("UOM"),
				"fieldname": "uom",
				"fieldtype": "Data",
				"width"	    :150	

			},
			{
				"label": _("Quantity"),
				"fieldname": "qty",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("Rate"),
				"fieldname": "rate",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("Amount"),
				"fieldname": "amount",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("RecQuantity"),
				"fieldname": "recqty",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("BalQuantity"),
				"fieldname": "balqty",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("PendingDays"),
				"fieldname": "day_difference",
				"fieldtype": "Float",
				"width"	    :150		

			},
	]
	elif filters.get("group_by") == "Supplier Group":
		columns=[
				{
					"label": _("Supplier Group"),
					"fieldname": "groupname",
					"fieldtype": "Data",
					"width"	   :150	
				},
				
			{
				"label": _("Date"),
				"fieldname": "date",
				"fieldtype": "Date",
				"width"	   :100	
			},
			{
				"label": _("ReqDate"),
				"fieldname": "reqdate",
				"fieldtype": "Date",
				"width"	   :100	
			},
		
			{
				"label": _("Pruchase Order No"),
				"fieldname": "pono",
				"fieldtype": "Data",
				"width"	   :150	
			},
				
			{
				"label": _("Supplier Code"),
				"fieldname": "suppliercode",
				"fieldtype": "Data",
				"width"	   :150	
			},
			{
				"label": _("Supplier Name"),
				"fieldname": "suppliername",
				"fieldtype": "Data",
				"width"	   :250	

			},
			{
				"label": _("Supplier Group"),
				"fieldname": "suppliergroup",
				"fieldtype": "Data",
				"width"	   :200	

			},
			{
				"label": _("Item Code"),
				"fieldname": "itemcode",
				"fieldtype": "Data",
				"width"	    :150	

			},
			{
				"label": _("Item Name"),
				"fieldname": "itemname",
				"fieldtype": "Data",
				"width"	    :200	

			},
			{
				"label": _("Item Group"),
				"fieldname": "itemgroup",
				"fieldtype": "Data",
				"width"	    :200	

			},
			{
				"label": _("UOM"),
				"fieldname": "uom",
				"fieldtype": "Data",
				"width"	    :150	

			},
			{
				"label": _("Quantity"),
				"fieldname": "qty",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("Rate"),
				"fieldname": "rate",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("Amount"),
				"fieldname": "amount",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("RecQuantity"),
				"fieldname": "recqty",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("BalQuantity"),
				"fieldname": "balqty",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("PendingDays"),
				"fieldname": "day_difference",
				"fieldtype": "Float",
				"width"	    :150		

			},
		]
	elif filters.get("group_by") == "Date":
		columns=[
				{
					"label": _("Date"),
					"fieldname": "groupname",
					"fieldtype": "Data",
					"width"	   :150	
				},
				
			{
				"label": _("Date"),
				"fieldname": "date",
				"fieldtype": "Date",
				"width"	   :100	
			},
			{
				"label": _("ReqDate"),
				"fieldname": "reqdate",
				"fieldtype": "Date",
				"width"	   :100	
			},
		
			{
				"label": _("Pruchase Order No"),
				"fieldname": "pono",
				"fieldtype": "Data",
				"width"	   :150	
			},
				
			{
				"label": _("Supplier Code"),
				"fieldname": "suppliercode",
				"fieldtype": "Data",
				"width"	   :150	
			},
			{
				"label": _("Supplier Name"),
				"fieldname": "suppliername",
				"fieldtype": "Data",
				"width"	   :250	

			},
			{
				"label": _("Supplier Group"),
				"fieldname": "suppliergroup",
				"fieldtype": "Data",
				"width"	   :200	

			},
			{
				"label": _("Item Code"),
				"fieldname": "itemcode",
				"fieldtype": "Data",
				"width"	    :150	

			},
			{
				"label": _("Item Name"),
				"fieldname": "itemname",
				"fieldtype": "Data",
				"width"	    :200	

			},
			{
				"label": _("Item Group"),
				"fieldname": "itemgroup",
				"fieldtype": "Data",
				"width"	    :200	

			},
			{
				"label": _("UOM"),
				"fieldname": "uom",
				"fieldtype": "Data",
				"width"	    :150	

			},
			{
				"label": _("Quantity"),
				"fieldname": "qty",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("Rate"),
				"fieldname": "rate",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("Amount"),
				"fieldname": "amount",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("RecQuantity"),
				"fieldname": "recqty",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("BalQuantity"),
				"fieldname": "balqty",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("PendingDays"),
				"fieldname": "day_difference",
				"fieldtype": "Float",
				"width"	    :150		

			},
		]
	elif filters.get("group_by") == "Item":
		columns=[
				{
					"label": _("Item Name"),
					"fieldname": "groupname",
					"fieldtype": "Data",
					"width"	   :150	
				},
				
			{
				"label": _("Date"),
				"fieldname": "date",
				"fieldtype": "Date",
				"width"	   :100	
			},
			{
				"label": _("ReqDate"),
				"fieldname": "reqdate",
				"fieldtype": "Date",
				"width"	   :100	
			},
		
			{
				"label": _("Pruchase Order No"),
				"fieldname": "pono",
				"fieldtype": "Data",
				"width"	   :150	
			},
				
			{
				"label": _("Supplier Code"),
				"fieldname": "suppliercode",
				"fieldtype": "Data",
				"width"	   :150	
			},
			{
				"label": _("Supplier Name"),
				"fieldname": "suppliername",
				"fieldtype": "Data",
				"width"	   :250	

			},
			{
				"label": _("Supplier Group"),
				"fieldname": "suppliergroup",
				"fieldtype": "Data",
				"width"	   :200	

			},
			{
				"label": _("Item Code"),
				"fieldname": "itemcode",
				"fieldtype": "Data",
				"width"	    :150	

			},
			{
				"label": _("Item Name"),
				"fieldname": "itemname",
				"fieldtype": "Data",
				"width"	    :200	

			},
			{
				"label": _("Item Group"),
				"fieldname": "itemgroup",
				"fieldtype": "Data",
				"width"	    :200	

			},
			{
				"label": _("UOM"),
				"fieldname": "uom",
				"fieldtype": "Data",
				"width"	    :150	

			},
			{
				"label": _("Quantity"),
				"fieldname": "qty",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("Rate"),
				"fieldname": "rate",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("Amount"),
				"fieldname": "amount",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("RecQuantity"),
				"fieldname": "recqty",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("BalQuantity"),
				"fieldname": "balqty",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("PendingDays"),
				"fieldname": "day_difference",
				"fieldtype": "Float",
				"width"	    :150		

			},
		]
	elif filters.get("group_by") == "Item Group":
		columns=[
				{
					"label": _("Item Group"),
					"fieldname": "groupname",
					"fieldtype": "Data",
					"width"	   :150	
				},
				{
					"label": _("Date"),
					"fieldname": "date",
					"fieldtype": "Date",
					"width"	   :150	
				},
				{
					"label": _("ReqDate"),
					"fieldname": "reqdate",
					"fieldtype": "Date",
					"width"	   :150	
				},
			
				{
					"label": _("Pruchase Order No"),
					"fieldname": "pono",
					"fieldtype": "Data",
					"width"	   :150	
				},
					
				{
					"label": _("Supplier Code"),
					"fieldname": "suppliercode",
					"fieldtype": "Data",
					"width"	   :150	
				},
				{
					"label": _("Supplier Name"),
					"fieldname": "suppliername",
					"fieldtype": "Data",
					"width"	   :200	

				},
				{
					"label": _("Supplier Group"),
					"fieldname": "suppliergroup",
					"fieldtype": "Data",
					"width"	   :200	

				},
				{
					"label": _("Item Code"),
					"fieldname": "itemcode",
					"fieldtype": "Data",
					"width"	    :150	

				},
				{
					"label": _("Item Name"),
					"fieldname": "itemname",
					"fieldtype": "Data",
					"width"	    :150	

				},
				{
					"label": _("Item Group"),
					"fieldname": "itemgroup",
					"fieldtype": "Data",
					"width"	    :150	

				},
				{
					"label": _("UOM"),
					"fieldname": "uom",
					"fieldtype": "Data",
					"width"	    :150	

				},
				{
					"label": _("Quantity"),
					"fieldname": "qty",
					"fieldtype": "Float",
					"width"	    :180		

				},
				{
					"label": _("Rate"),
					"fieldname": "rate",
					"fieldtype": "Float",
					"width"	    :180		

				},
				{
					"label": _("Amount"),
					"fieldname": "amount",
					"fieldtype": "Float",
					"width"	    :180		

				},
				{
					"label": _("RecQuantity"),
					"fieldname": "recqty",
					"fieldtype": "Float",
					"width"	    :180		

				},
				{
					"label": _("BalQuantity"),
					"fieldname": "balqty",
					"fieldtype": "Float",
					"width"	    :180		

				},
				{
					"label": _("PendingDays"),
					"fieldname": "day_difference",
					"fieldtype": "Data",
					"width"	    :180		

				},
		]
	elif not filters.get("group_by"):
		columns=[
				
				
			{
				"label": _("Date"),
				"fieldname": "date",
				"fieldtype": "Date",
				"width"	   :100	
			},
			# {
			# 	"label": _("Division"),
			# 	"fieldname": "hns_product_division",
			# 	"fieldtype": "Data",
			# 	"width"	    :150
			# },
			# {
			# 	"label": _("Location"),
			# 	"fieldname": "hns_site_location",
			# 	"fieldtype": "Data",
			# 	"width"	    :150		

			# },
			{
				"label": _("PR Request"),
				"fieldname": "material_request",
				"fieldtype": "Data",
				"width"	    :150		

			},
			{
				"label": _("Sales Order"),
				"fieldname": "custom_hns_dim_sales_order",
				"fieldtype": "Data",
				"width"	    :150		

			},
			{
				"label": _("ReqDate"),
				"fieldname": "reqdate",
				"fieldtype": "Date",
				"width"	   :150	
			},
		
			{
				"label": _("Pruchase Order No"),
				"fieldname": "pono",
				"fieldtype": "Data",
				"width"	   :200	
			},
				
			{
				"label": _("Supplier Code"),
				"fieldname": "suppliercode",
				"fieldtype": "Data",
				"width"	   :150	
			},
			{
				"label": _("Supplier Name"),
				"fieldname": "suppliername",
				"fieldtype": "Data",
				"width"	   :250	

			},
			{
				"label": _("Supplier Group"),
				"fieldname": "suppliergroup",
				"fieldtype": "Data",
				"width"	   :200	

			},
			{
				"label": _("Item Code"),
				"fieldname": "itemcode",
				"fieldtype": "Data",
				"width"	    :150	

			},
			{
				"label": _("Item Name"),
				"fieldname": "itemname",
				"fieldtype": "Data",
				"width"	    :200	

			},
			{
				"label": _("Item Group"),
				"fieldname": "itemgroup",
				"fieldtype": "Data",
				"width"	    :200	

			},
			{
				"label": _("UOM"),
				"fieldname": "uom",
				"fieldtype": "Data",
				"width"	    :150	

			},
			{
				"label": _("Quantity"),
				"fieldname": "qty",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("Rate"),
				"fieldname": "rate",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("Amount"),
				"fieldname": "amount",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("RecQuantity"),
				"fieldname": "recqty",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("BalQuantity"),
				"fieldname": "balqty",
				"fieldtype": "Float",
				"width"	    :150		

			},
			{
				"label": _("PendingDays"),
				"fieldname": "day_difference",
				"fieldtype": "Float",
				"width"	    :150		

			},
			   			
		]
	
	return columns