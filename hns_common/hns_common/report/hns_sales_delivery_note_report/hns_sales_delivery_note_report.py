# Copyright (c) 2023, HNS and contributors
# For license information, please see license.txt
# import frappe

import frappe
from frappe import _
from frappe.utils	import flt
from frappe.utils import date_diff, flt, getdate

def execute(filters=None):
	if not filters:
		return [], [], None, []

	validate_filters(filters)
	columns = get_columns(filters)
	conditions = get_conditions(filters)
	data = get_data(conditions, filters)

	if not data:
		return [], [], None, []
	return columns, data, None, None


def validate_filters(filters):
	from_date, to_date = filters.get("from_date"), filters.get("to_date")

	if not from_date and to_date:
		frappe.throw(_("From and To Dates are required."))
	elif date_diff(to_date, from_date) < 0:
		frappe.throw(_("To Date cannot be before From Date."))
  
	return validate_filters 
	
def get_conditions(filters):
	conditions = ""
	if filters.get("company"):
		conditions += " and a.company = %(company)s"

	if filters.get("from_date") and filters.get("to_date"):
		conditions += " and a.posting_date between %(from_date)s and %(to_date)s"
  
	if filters.get("customer") and filters.get("customer"):
		conditions += " and a.customer = %(customer)s"
  	
	if filters.get("item_code") and filters.get("item_code"):
		conditions += " and b.item_code in %(item_code)s"
	if filters.get("item_group") and filters.get("item_group"):
		conditions += " and d.item_group in %(item_group)s"
	
	return conditions			

def get_data(conditions, filters):
	gqty_total=[]
	gamt_total=[]
	data=[]
	if filters.get("group_by"):
		if filters.get("group_by") == "Customer":
			groupbycol = " GROUP BY c.customer_name"
			orderbycol = " ORDER BY c.name  ASC"
			columnlist = " c.name,c.customer_name"

		elif filters.get("group_by") == "ItemGroup":
			groupbycol = " GROUP BY f.item_group_name"
			orderbycol = " ORDER BY f.name  ASC"
			columnlist = " f.name,f.item_group_name"

		elif filters.get("group_by") == "Item":
			groupbycol = " GROUP BY b.item_code"
			orderbycol = " ORDER BY d.item_name  ASC"
			columnlist = " b.item_code,d.item_name"

		CustData = frappe.db.sql(
			""" SELECT {columnlist} FROM `tabDelivery Note` as a 
				Left Join `tabDelivery Note Item` as b On a.name = b.parent
				Left Join `tabCustomer` as c On a.customer = c.name
				Left Join `tabItem` as d On b.item_code = d.name
				Left Join `tabUOM` as e On b.uom = e.name
				Left Join `tabItem Group` as f On d.item_group = f.name
				WHERE 1=1  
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
		for k in CustData:
			qty_total=[]
			amt_total=[]

			if filters.get("group_by") == "Customer":
				data.append({"groupname":k.get("customer_name")})
				vsupplier = k.get("customer")
				vsupplier_name = k.get("customer_name")
				conditions1  = " and c.customer_name = '"+ str(vsupplier_name) +"'"
					    
			elif filters.get("group_by") == "ItemGroup":
				data.append({"groupname":k.get("item_group_name")})
				vsupplier = k.get("item_group")
				vsupplier_name = k.get("item_group_name")
				conditions1  = " and f.item_group_name = '"+ str(vsupplier_name) +"'"	

			elif filters.get("group_by") == "Item":
				data.append({"groupname":k.get("item_code")})
				# vsupplier = k.get("item_code")
				vsupplier_name = k.get("item_code")
				conditions1  = " and b.item_code = '"+ str(vsupplier_name) +"'"
				print("Line111:",vsupplier_name,conditions1)
			if vsupplier_name:
				vquery="""Test"""
				print(vquery)
				vquery=	"""
						SELECT
							a.posting_date as date
							,a.name as deliverynote
							,a.customer as customercode
							,c.customer_name as customername
							,b.item_code as itemcode
							,d.item_name as itemname
							,e.uom_name as unit
							,b.qty
							,b.rate
							,b.price_list_rate
							,b.discount_percentage
							,b.amount
							,b.against_sales_order
							,a.company
							,d.item_group
							,f.item_group_name as itemgroup
						FROM 
							`tabDelivery Note` as a 
						LEFT JOIN  `tabDelivery Note Item` as b 
							ON a.name = b.parent	
						LEFT JOIN `tabCustomer` as c 
							ON a.customer = c.name
						LEFT JOIN `tabItem` as d
							ON b.item_code = d.name
						LEFT JOIN `tabUOM` as e
							ON b.uom = e.name
						LEFT JOIN `tabItem Group` as f 
							ON d.item_group = f.name
						WHERE a.docstatus=1
						{conditions}
						{conditions1}
					""".format(
						conditions=conditions,conditions1=conditions1
					)
				print("Line 149 :",vquery)
    
				invoice_details = frappe.db.sql(
					"""
					SELECT
						a.posting_date as date
						,a.name as deliverynote
						,a.customer as customercode
						,c.customer_name as customername
						,b.item_code as itemcode
						,d.item_name as itemname
						,e.uom_name as unit
						,b.qty
						,b.rate
						,b.price_list_rate
						,b.discount_percentage
						,b.amount
						,b.against_sales_order
						,a.company
						,d.item_group
						,f.item_group_name as itemgroup
					FROM 
						`tabDelivery Note` as a 
					LEFT JOIN  `tabDelivery Note Item` as b 
						ON a.name = b.parent	
					LEFT JOIN `tabCustomer` as c 
						ON a.customer = c.name
					LEFT JOIN `tabItem` as d
						ON b.item_code = d.name
					LEFT JOIN `tabUOM` as e
						ON b.uom = e.name
					LEFT JOIN `tabItem Group` as f 
     					ON d.item_group = f.name
					WHERE a.docstatus=1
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
					gqty_total.append(j.get("qty"))
					gamt_total.append(j.get("amount"))
					data.append(j)
			data.append({"groupname":"<b>Total</b>"
			,"bold":1,"qty":flt(sum(qty_total))
   			,"amount":flt(sum(amt_total))
			})
		data.append({"groupname":"<b>Grand Total</b>"
		,"bold":1
		,"amount":flt(sum(gamt_total))
		,"qty":str(format(sum(gqty_total),".2f"))
	
		})
	else:
		data = frappe.db.sql(
			""" 
			SELECT
				a.posting_date as date
				,a.name as deliverynote
				,a.customer as customercode
				,c.customer_name as customername
				,b.item_code as itemcode
				,d.item_name as itemname
				,e.uom_name as unit
				,b.qty
				,b.rate
				,b.price_list_rate
				,b.discount_percentage
				,b.amount
				,b.against_sales_order
				,a.company
				,d.item_group
				,f.item_group_name as itemgroup
			FROM 
				`tabDelivery Note` as a 
			LEFT JOIN  `tabDelivery Note Item` as b 
				ON a.name = b.parent	
			LEFT JOIN `tabCustomer` as c 
				ON a.customer = c.name
			LEFT JOIN `tabItem` as d
				ON b.item_code = d.name
			LEFT JOIN `tabUOM` as e
				ON b.uom = e.name
			LEFT JOIN `tabItem Group` as f 
     			ON d.item_group = f.name
			WHERE a.docstatus=1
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

		data.append({"customercode":"<b>Grand Total</b>"
		,"bold":1
		,"amount":flt(sum(gamt_total))		
		,"qty":flt(format(sum(gqty_total),".2f"))
		})		
	return data




def get_columns(filters):
	if filters.get("group_by") == "Customer":
		columns = [
			{
				"label": _("Customer"),
				"fieldname": "groupname",
				"fieldtype": "Data",
				"width": 180,
			},
			{
				"label": _("Date"),
				"fieldname": "date",
				"fieldtype": "Date",
				"width":120
			},
		
			{		
				"label": _("Delivery Note"),
				"fieldname": "deliverynote",
				"fieldtype": "Link",
				"options": "Delivery Note",
				"width":120
			},
			{
				"label": _("Customer Code"),
				"fieldname": "customercode",
				"fieldtype": "Link",
				"options": "Customer",
				"width":120
			},
			{
				"label": _("Customer Name"),
				"fieldname": "customername",
				"fieldtype": "Data",
				"width":250
			},
			{
				"label": _("Item Code"),
				"fieldname": "itemcode",
				"fieldtype": "Link",
				"options": "Item",
				"width":100
			},
			{
				"label": _("Item Name"),
				"fieldname": "itemname",
				"fieldtype": "Data",
				"width":250
			},
			{	
				"label": _("Item Group"),
				"fieldname": "itemgroup",
				"fieldtype": "Data",
				"width":250
			},
			{
				"label": _("UOM"),
				"fieldname": "unit",
				"fieldtype": "Data",
				"width":250
			},{
				"label": _("QTY"),
				"fieldname": "qty",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Price List Rate"),
				"fieldname": "price_list_rate",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Discount"),
				"fieldname": "discount_percentage",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Rate"),
				"fieldname": "rate",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Amount"),
				"fieldname": "amount",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Sale Order"),
				"fieldname": "against_sales_order",
				"fieldtype": "Link",
				"options": "Sales Order",
				"width":200
			}
		]
	elif filters.get("group_by") == "Item":
		columns = [
			{
				"label": _("Item"),
				"fieldname": "groupname",
				"fieldtype": "Data",
				"width": 180,
			},
			{
				"label": _("Date"),
				"fieldname": "date",
				"fieldtype": "Date",
				"width":120
			},
			{		
				"label": _("Delivery Note"),
				"fieldname": "deliverynote",
				"fieldtype": "Link",
				"options": "Delivery Note",
				"width":120
			},
			{
				"label": _("Customer Code"),
				"fieldname": "customercode",
				"fieldtype": "Link",
				"options": "Customer",
				"width":120
			},
			{
				"label": _("Customer Name"),
				"fieldname": "customername",
				"fieldtype": "Data",
				"width":250
			},
			{
				"label": _("Item Code"),
				"fieldname": "itemcode",
				"fieldtype": "Link",
				"options": "Item",
				"width":100
			},
			{
				"label": _("Item Name"),
				"fieldname": "itemname",
				"fieldtype": "Data",
				"width":250
			},
			{
				"label": _("Item Group"),
				"fieldname": "itemgroup",
				"fieldtype": "Data",
				"width":250
			},
			{
				"label": _("UOM"),
				"fieldname": "unit",
				"fieldtype": "Data",
				"width":250
			},
			{
				"label": _("QTY"),
				"fieldname": "qty",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Price List Rate"),
				"fieldname": "price_list_rate",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Discount"),
				"fieldname": "discount_percentage",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Rate"),
				"fieldname": "rate",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Amount"),
				"fieldname": "amount",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Sale Order"),
				"fieldname": "against_sales_order",
				"fieldtype": "Link",
				"options": "Sales Order",
				"width":200
			}
		]
	elif filters.get("group_by") == "ItemGroup":
		columns = [
			{
				"label": _("ItemGroup"),
				"fieldname": "groupname",
				"fieldtype": "Data",
				"width": 180,
			},
			{
				"label": _("Date"),
				"fieldname": "date",
				"fieldtype": "Date",
				"width":120
			},
			{		
				"label": _("Delivery Note"),
				"fieldname": "deliverynote",
				"fieldtype": "Link",
				"options": "Delivery Note",
				"width":120
			},
			{
				"label": _("Customer Code"),
				"fieldname": "customercode",
				"fieldtype": "Link",
				"options": "Customer",
				"width":120
			},
			{
				"label": _("Customer Name"),
				"fieldname": "customername",
				"fieldtype": "Data",
				"width":250
			},
			{
				"label": _("Item Code"),
				"fieldname": "itemcode",
				"fieldtype": "Link",
				"options": "Item",
				"width":100
			},
			{
				"label": _("Item Name"),
				"fieldname": "itemname",
				"fieldtype": "Data",
				"width":250
			},
   			{
				"label": _("Item Group"),
				"fieldname": "itemgroup",
				"fieldtype": "Data",
				"width":250
			},
			{
				"label": _("UOM"),
				"fieldname": "unit",
				"fieldtype": "Data",
				"width":250
			},
			{
				"label": _("QTY"),
				"fieldname": "qty",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Price List Rate"),
				"fieldname": "price_list_rate",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Discount"),
				"fieldname": "discount_percentage",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Rate"),
				"fieldname": "rate",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Amount"),
				"fieldname": "amount",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Sale Order"),
				"fieldname": "against_sales_order",
				"fieldtype": "Link",
				"options": "Sales Order",
				"width":200
			}
		]
	elif filters.get("group_by") == "Item":
		columns = [
			{
				"label": _("Item"),
				"fieldname": "groupname",
				"fieldtype": "Data",
				"width": 180,
			},
			{
				"label": _("Date"),
				"fieldname": "date",
				"fieldtype": "Date",
				"width":120
			},
			{		
				"label": _("Delivery Note"),
				"fieldname": "deliverynote",
				"fieldtype": "Link",
				"options": "Delivery Note",
				"width":120
			},
			{
				"label": _("Customer Code"),
				"fieldname": "customercode",
				"fieldtype": "Link",
				"options": "Customer",
				"width":120
			},
			{
				"label": _("Customer Name"),
				"fieldname": "customername",
				"fieldtype": "Data",
				"width":250
			},
			{
				"label": _("Item Code"),
				"fieldname": "itemcode",
				"fieldtype": "Link",
				"options": "Item",
				"width":100
			},
			{
				"label": _("Item Name"),
				"fieldname": "itemname",
				"fieldtype": "Data",
				"width":250
			},
			{
				"label": _("Item Group"),
				"fieldname": "itemgroup",
				"fieldtype": "Data",
				"width":250
			},
			{
				"label": _("UOM"),
				"fieldname": "unit",
				"fieldtype": "Data",
				"width":250
			},
			{
				"label": _("QTY"),
				"fieldname": "qty",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Price List Rate"),
				"fieldname": "price_list_rate",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Discount"),
				"fieldname": "discount_percentage",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Rate"),
				"fieldname": "rate",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Amount"),
				"fieldname": "amount",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Sale Order"),
				"fieldname": "against_sales_order",
				"fieldtype": "Link",
				"options": "Sales Order",
				"width":200
			}
		]
	elif not filters.get("group_by"):
		columns = [
			{
				"label": _("Date"),
				"fieldname": "date",
				"fieldtype": "Date",
				"width":120
			},
		
			{		
				"label": _("Delivery Note"),
				"fieldname": "deliverynote",
				"fieldtype": "Link",
				"options": "Delivery Note",
				"width":120
			},
			{
				"label": _("Customer Code"),
				"fieldname": "customercode",
				"fieldtype": "Link",
				"options": "Customer",
				"width":120
			},
			{
				"label": _("Customer Name"),
				"fieldname": "customername",
				"fieldtype": "Data",
				"width":250
			},
			{
				"label": _("Item Code"),
				"fieldname": "itemcode",
				"fieldtype": "Link",
				"options": "Item",
				"width":100
			},
			{
				"label": _("Item Name"),
				"fieldname": "itemname",
				"fieldtype": "Data",
				"width":250
			},
   			{
				"label": _("Item Group"),
				"fieldname": "itemgroup",
				"fieldtype": "Data",
				"width":250
			},
			{
				"label": _("UOM"),
				"fieldname": "unit",
				"fieldtype": "Data",
				"width":250
			},
			{
				"label": _("QTY"),
				"fieldname": "qty",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Price List Rate"),
				"fieldname": "price_list_rate",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Discount"),
				"fieldname": "discount_percentage",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Rate"),
				"fieldname": "rate",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Amount"),
				"fieldname": "amount",
				"fieldtype": "Float",
				"width":200
			},
			{
				"label": _("Sale Order"),
				"fieldname": "against_sales_order",
				"fieldtype": "Link",
				"options": "Sales Order",
				"width":200
			},
   		]
	
	return columns