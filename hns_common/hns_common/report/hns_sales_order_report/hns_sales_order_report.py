# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils	import flt
import re

from frappe.utils.data import date_diff

def execute(filters=None):
	columns=get_columns(filters)
	conditions = get_conditions(filters)
	data = get_data(conditions, filters)
	return columns, data

def get_columns(filters):
	columns=[
 
		{
		  	"label": _("Sales Order No"),
		  	"fieldname": "name",
			"fieldtype": "Link",
			"options": "Sales Order",
		  	"width":120
		  },
		{
		  	"label": _("Date"),
		  	"fieldname": "date",
		  	"fieldtype": "Date",
		  	"width":110
		  },		     
		{
		  	"label": _("Customer"),
		  	"fieldname": "customer",
			"fieldtype": "Link",
			"options": "Customer",
		  	"width":120
		  },
		{
		  	"label": _("Customer Name"),
		  	"fieldname": "customer_name",
		  	"fieldtype": "Data",
		  	"width":250
		  },
		{
		  	"label": _("Item Code"),
		  	"fieldname": "item_code",
		  	"fieldtype": "Data",
		  	"width":100
		  },
		{
		  	"label": _("Item Name"),
		  	"fieldname": "item_name",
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
		  	"fieldname": "uom",
		  	"fieldtype": "Data",
		  	"width":60
		  },
		{
		  	"label": _("Rate"),
		  	"fieldname": "rate",
		  	"fieldtype": "Float",
		  	"width":100
		  },
		{
		  	"label": _("Order Qty"),
		  	"fieldname": "qty",
		  	"fieldtype": "Float",
		  	"width":100
		  },
		{
		  	"label": _("Amount"),
		  	"fieldname": "amount",
		  	"fieldtype": "Float",
		  	"width":150
		  }
		,{
		  	"label": _("Delivered Qty"),
		  	"fieldname": "delivered_qty",
		  	"fieldtype": "Float",
		  	"width":120
		  }
		,{
		  	"label": _("Balance Qty"),
		  	"fieldname": "balance_qty",
		  	"fieldtype": "Float",
		  	"width":120
		  }    
	]
	return columns

def validate_filters(filters):
	from_date, to_date = filters.get("from_date"), filters.get("to_date")

	if not from_date and to_date:
		frappe.throw(_("From and To Dates are required."))
	elif date_diff(to_date, from_date) < 0:
		frappe.throw(_("To Date cannot be before From Date."))

def get_conditions(filters):
	conditions = ""
	if filters.get("company"):
		conditions += " and a.company = %(company)s"

	if filters.get("from_date") and filters.get("to_date"):
		conditions += " and a.transaction_date between %(from_date)s and %(to_date)s"
  
	if filters.get("customer") and filters.get("customer"):
		conditions += " and a.customer = %(customer)s"

	if filters.get("item_group") and filters.get("item_group"):
		conditions += " and d.item_group = %(item_group)s"	
	
	return conditions

def get_data(conditions,filters):
	data=[]
	gtotalqty=[]
	gtotalamt=[]
	gtotaldelqty=[]
	gtotalbalqty=[]

	if filters.get("group_by"):			
		sel_col = ""

		if filters.get("group_by") == "Item":
			
			sel_col = "b.item_code"
			orderbycol = " ORDER BY  b.item_name  ASC"
		elif filters.get("group_by") == "Customer":
			sel_col = "a.customer_name"
			orderbycol = " ORDER BY  a.customer_name  ASC"
		elif filters.get("group_by") == "Posting Date":
			sel_col = "a.transaction_date"
			orderbycol = " ORDER BY  a.transaction_date  ASC"
		elif filters.get("group_by") == "Item Group":
			sel_col = "f.item_group_name"
			orderbycol = " ORDER BY  f.item_group_name ASC"		

		CustData = frappe.db.sql(
			""" SELECT 	Distinct """+sel_col+"""
				from `tabSales Order` a
				left join `tabSales Order Item` b on a.name=b.parent
				Left Join `tabItem` as d On b.item_code = d.name				
				Left Join `tabItem Group` as f On d.item_group = f.name
				WHERE a.docstatus = 1
				{conditions}
				{orderbycol}
			""".format(
				conditions=conditions,orderbycol=orderbycol
			),
			filters,
			as_dict=1,
		)
		
		totalqty=[]
		totalamt=[]
		totaldelqty=[]
		totalbalqty=[]
		
		for k in CustData:
			totalqty=[]
			totalamt=[]
			totaldelqty=[]
			totalbalqty=[]
		
			if filters.get("group_by") == "Item":
				data.append({"name":k.get("item_code")})
				customer = k.get("item_code")
				conditions1  = " and b.item_code = '"+(customer) +"'"
			elif filters.get("group_by") == "Customer":
				data.append({"name":k.get("customer_name")})
				customer = k.get("customer_name")
				conditions1 = " and a.customer_name = '"+ str(customer) +"'"
			elif filters.get("group_by") == "Posting Date":
				vdt= re.sub(r'(\d{4})-(\d{1,2})-(\d{1,2})', '\\3-\\2-\\1', str(k.get("transaction_date")))	
				data.append({"name":vdt})				
				customer = k.get("transaction_date")												
				conditions1 = " and a.transaction_date = '"+ str(customer) +"'"				
			elif filters.get("group_by") == "Item Group":
				data.append({"name":k.get("item_group_name")})
				customer = k.get("item_group_name")
				conditions1 = " and f.item_group_name = '"+ str(customer) +"'"		

			if customer:
				# print("Query Print : ",
				# 	"""
				# 	SELECT
				# 		a.transaction_date date,a.name,a.customer,a.customer_name
				# 		,b.item_code,b.item_name,f.item_group_name itemgroup,uom,rate,qty,amount,delivered_qty,qty-delivered_qty balance_qty
				# 	from `tabSales Order` a
				# 	left join `tabSales Order Item` b on a.name=b.parent
				# 	Left Join `tabItem` as d On b.item_code = d.name				
				# 	Left Join `tabItem Group` as f On d.item_group = f.name					
				# 	WHERE a.docstatus = 1
				# 		{conditions}
				# 		{conditions1}
				# 	""".format(
				# 			conditions=conditions,conditions1=conditions1
				# 		),
				# 		filters,						
				# )

				invoice_details = frappe.db.sql(
					"""
					SELECT
						a.transaction_date date,a.name,a.customer,a.customer_name
						,b.item_code,b.item_name,f.item_group_name itemgroup,uom,rate,qty,amount,delivered_qty,qty-delivered_qty balance_qty
					from `tabSales Order` a
					left join `tabSales Order Item` b on a.name=b.parent
					Left Join `tabItem` as d On b.item_code = d.name				
					Left Join `tabItem Group` as f On d.item_group = f.name					
					WHERE a.docstatus = 1
						{conditions}
						{conditions1}
					""".format(
							conditions=conditions,conditions1=conditions1
						),
						filters,
						as_dict=1,
				)
				
				for j in invoice_details:
					totalqty.append(j.get("qty"))
					totalamt.append(j.get("amount"))
					totaldelqty.append(j.get("delivered_qty"))
					totalbalqty.append(j.get("balance_qty"))	

					gtotalqty.append(j.get("qty"))
					gtotalamt.append(j.get("amount"))
					gtotaldelqty.append(j.get("delivered_qty"))
					gtotalbalqty.append(j.get("balance_qty"))	

					data.append(j)
			data.append({"name":"<b>Total</b>"
			,"bold":1
			,"amount":flt(sum(totalamt))
			,"qty":flt(sum(totalqty))
			,"delivered_qty":str(format(sum(totaldelqty),".2f"))
			,"balance_qty":str(format(sum(totalbalqty),".2f"))
			})

		data.append({"name":"<b>Grand Total</b>","amount":flt(sum(gtotalamt))
		,"bold":1
		,"qty":str(format(sum(gtotalqty),".2f"))
		,"delivered_qty":str(format(sum(gtotaldelqty),".2f"))
		,"balance_qty":str(format(sum(gtotalbalqty),".2f"))
		})
	else:

		sql = 	"""
				select a.transaction_date date,a.name,a.customer,a.customer_name
				,b.item_code,b.item_name,f.item_group_name itemgroup,uom,rate,qty,amount,delivered_qty,qty-delivered_qty balance_qty
				from `tabSales Order` a
				left join `tabSales Order Item` b on a.name=b.parent
				Left Join `tabItem` as d On b.item_code = d.name				
				Left Join `tabItem Group` as f On d.item_group = f.name
				WHERE a.docstatus = 1
				{conditions}
				""".format(
						conditions=conditions
					)		
		data = frappe.db.sql(sql, filters, as_dict=1)

		for j in data:
			gtotalqty.append(j.get("qty"))
			gtotalamt.append(j.get("amount"))
			gtotaldelqty.append(j.get("delivered_qty"))
			gtotalbalqty.append(j.get("balance_qty"))						

		data.append({"name":"<b>Grand Total</b>","amount":flt(sum(gtotalamt))
		,"bold":1
		,"qty":str(format(sum(gtotalqty),".2f"))
		,"delivered_qty":str(format(sum(gtotaldelqty),".2f"))
		,"balance_qty":str(format(sum(gtotalbalqty),".2f"))
		})

	return data

	