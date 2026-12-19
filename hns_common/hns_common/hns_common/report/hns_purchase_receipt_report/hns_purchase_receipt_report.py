# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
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

def get_conditions(filters):
	conditions = ""
	if filters.get("from_date") and filters.get("to_date"):
		conditions += " and a.posting_date between %(from_date)s and %(to_date)s"

	if filters.get("company"):
		conditions += " and a.company = %(company)s"

	if filters.get("supplier"):
		conditions += " and a.supplier in %(supplier)s"
	
	if filters.get("supplier_group"):
		conditions += " and b.supplier_group in %(supplier_group)s"

	if filters.get("item_code"):
		conditions += " and c.item_code in %(item_code)s"

	if filters.get("item_group"):
		conditions += " and d.item_group in %(item_group)s"

	# if filters.get("docstatus"):
	# 	conditions += " and a.status in %(docstatus)s"
	
	return conditions

def get_data(conditions, filters):
	gqty_total=[]
	gamt_total=[]
	data=[]
	if filters.get("group_by"):

		if filters.get("group_by") == "Date":
			groupbycol = " GROUP BY a.posting_date"
			orderbycol = " ORDER BY a.posting_date"
			columnlist = " a.posting_date"

		elif filters.get("group_by") == "Item":
			groupbycol = " GROUP BY c.item_code"
			orderbycol = " ORDER BY d.item_name  ASC"
			columnlist = " c.item_code,d.item_name"

		elif filters.get("group_by") == "Item Group":
			groupbycol = " GROUP BY d.item_group"
			orderbycol = " ORDER BY d.item_group ASC"
			columnlist = " d.item_group"

		elif filters.get("group_by") == "Supplier":
			groupbycol = " GROUP BY a.supplier_name"
			orderbycol = " ORDER BY a.supplier ASC"
			columnlist = " a.supplier,a.supplier_name"

		elif filters.get("group_by") == "Supplier Group":
			groupbycol = " GROUP BY b.supplier_group"
			orderbycol = " ORDER BY b.supplier_group ASC"
			columnlist = " b.supplier_group"

		elif filters.get("group_by") == "Warehouse":
			groupbycol = " GROUP BY c.warehouse"
			orderbycol = " ORDER BY c.warehouse ASC"
			columnlist = " c.warehouse"

		CustData = frappe.db.sql(
			""" SELECT {columnlist}
   				FROM `tabPurchase Receipt` AS a
				LEFT JOIN `tabSupplier` AS b ON a.supplier=b.name
				LEFT JOIN `tabPurchase Receipt Item` AS c ON a.name=c.parent
				LEFT JOIN `tabItem` AS d ON c.item_code=d.name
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
			if filters.get("group_by") == "Date":
				data.append({"groupname":k.get("posting_date")})
				vsupplier_name = k.get("posting_date")
				conditions1  = " and a.posting_date = '"+ str(vsupplier_name) +"'"

			elif filters.get("group_by") == "Item":
				data.append({"groupname":k.get("item_code")})
				vsupplier_name = k.get("item_code")
				conditions1  = ' and c.item_code = "'+ str(vsupplier_name) +'"'

			elif filters.get("group_by") == "Item Group":
				data.append({"groupname":k.get("item_group")})
				vsupplier_name = k.get("item_group")
				conditions1  = " and d.item_group = '"+ str(vsupplier_name) +"'"

			elif filters.get("group_by") == "Supplier":
				data.append({"groupname":k.get("supplier_name")})
				vsupplier = k.get("supplier")
				vsupplier_name = k.get("supplier_name")
				conditions1  = ' and a.supplier_name = "'+ str(vsupplier_name) +'"'

			elif filters.get("group_by") == "Supplier Group":
				data.append({"groupname":k.get("supplier_group")})
				vsupplier_name = k.get("supplier_group")
				conditions1  = " and b.supplier_group = '"+ str(vsupplier_name) +"'"

			elif filters.get("group_by") == "Warehouse":
				data.append({"groupname":k.get("warehouse")})
				vsupplier_name = k.get("warehouse")
				conditions1  = " and c.warehouse = '"+ str(vsupplier_name) +"'"

			if vsupplier_name:
				# print("line no. : 145",conditions1)
				invoice_details = frappe.db.sql(
					"""
						SELECT 
						a.posting_date,
						a.name as receipt_id,
						c.purchase_order,
						a.supplier,
						a.supplier_name,
						b.supplier_group,
						c.warehouse,
						d.item_group,
						c.item_code,
						d.item_name,
						c.uom,
						c.qty,
						c.rate,
						c.amount
						FROM `tabPurchase Receipt` AS a
						LEFT JOIN `tabSupplier` AS b ON a.supplier=b.name
						LEFT JOIN `tabPurchase Receipt Item` AS c ON a.name=c.parent
						LEFT JOIN `tabItem` AS d ON c.item_code=d.name
						WHERE 1=1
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

			data.append({"uom":"<b>Total</b>"
				,"bold":1,"qty":str(format(sum(qty_total),".2f"))
				,"amount":str(format(sum(amt_total),".2f"))
			})
		data.append({"uom":"<b>Grand Total</b>"
			,"bold":1,"qty":str(format(sum(gqty_total),".2f"))
			,"amount":str(format(sum(gamt_total),".2f"))
		})
	else:	

		sql = """
			SELECT 
			a.posting_date,
			a.name as receipt_id,
			c.purchase_order,
			a.supplier,
			a.supplier_name,
			b.supplier_group,
			c.warehouse,
			d.item_group,
			c.item_code,
			c.item_name,
			c.uom,
			c.qty,
			c.rate,
			c.amount
			FROM `tabPurchase Receipt` AS a
			LEFT JOIN `tabSupplier` AS b ON a.supplier=b.name
			LEFT JOIN `tabPurchase Receipt Item` AS c ON a.name=c.parent
			LEFT JOIN `tabItem` AS d ON c.item_code=d.name
			WHERE 1=1
			{conditions}
			""".format(
					conditions=conditions
				)
		data = frappe.db.sql(sql, filters, as_dict=1)
		for j in data:
			gqty_total.append( (j.get("qty")) if (j.get("qty")) else 0)
			gamt_total.append( (j.get("amount")) if (j.get("amount")) else 0)

		data.append({"uom":"<b>Grand Total</b>"
			,"bold":1,"qty":str(format(sum(gqty_total),".2f")) 
			,"amount":str(format(sum(gamt_total),".2f"))		
		})	
	return data

def get_columns(filters):
	if filters.get("group_by") == "Date":
		columns = [
			{
				"label": _("Posting Date"),
				"fieldname": "groupname",
				"fieldtype": "Date",
				"width" : 150	
			},
			{
				"label": _("Purchase Receipt No."),
				"fieldname": "receipt_id",
				"fieldtype": "Link",
				"options": "Purchase Receipt",
				"width": 200
			},
			{
				"label": _("Purchase Order No."),
				"fieldname": "purchase_order",
				"fieldtype": "Link",
				"options": "Purchase Order",
				"width": 200
			},
			{
				"label": _("Supplier Code"),
				"fieldname": "supplier",
				"fieldtype": "Link",
				"options": "Supplier",
				"width": 100
			},
			{
				"label": _("Supplier Name"),
				"fieldname": "supplier_name",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Supplier Group"),
				"fieldname": "supplier_group",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Warehouse"),
				"fieldname": "warehouse",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Item Group"),
				"fieldname": "item_group",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Item Code"),
				"fieldname": "item_code",
				"fieldtype": "Link",
				"options": "Item",
				"width": 100
			},
			{
				"label": _("Item Name"),
				"fieldname": "item_name",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("UOM"),
				"fieldname": "uom",
				"fieldtype": "Data",
				"width": 100
			},
			{
				"label": _("Qty"),
				"fieldname": "qty",
				"fieldtype": "Float",
				"width": 100
			},
			{
				"label": _("Rate"),
				"fieldname": "rate",
				"fieldtype": "Currency",
				"width": 100
			},
			{
				"label": _("Amount"),
				"fieldname": "amount",
				"fieldtype": "Currency",
				"width": 200
			}
		]
	elif filters.get("group_by") == "Item":
		columns = [
			{
				"label": _("Item"),
				"fieldname": "groupname",
				"fieldtype": "Link",
				"options": "Item",
				"width"	   :150	
			},
			{
				"label": _("Date"),
				"fieldname": "posting_date",
				"fieldtype": "Date",
				"width": 100
			},
			{
				"label": _("Purchase Receipt No."),
				"fieldname": "receipt_id",
				"fieldtype": "Link",
				"options": "Purchase Receipt",
				"width": 200
			},
			{
				"label": _("Purchase Order No."),
				"fieldname": "purchase_order",
				"fieldtype": "Link",
				"options": "Purchase Order",
				"width": 200
			},
			{
				"label": _("Supplier Code"),
				"fieldname": "supplier",
				"fieldtype": "Link",
				"options": "Supplier",
				"width": 100
			},
			{
				"label": _("Supplier Name"),
				"fieldname": "supplier_name",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Supplier Group"),
				"fieldname": "supplier_group",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Warehouse"),
				"fieldname": "warehouse",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Item Group"),
				"fieldname": "item_group",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Item Name"),
				"fieldname": "item_name",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("UOM"),
				"fieldname": "uom",
				"fieldtype": "Data",
				"width": 100
			},
			{
				"label": _("Qty"),
				"fieldname": "qty",
				"fieldtype": "Float",
				"width": 100
			},
			{
				"label": _("Rate"),
				"fieldname": "rate",
				"fieldtype": "Currency",
				"width": 100
			},
			{
				"label": _("Amount"),
				"fieldname": "amount",
				"fieldtype": "Currency",
				"width": 200
			}
		]
	elif filters.get("group_by") == "Item Group":
		columns = [
			{
				"label": _("Item Group"),
				"fieldname": "groupname",
				"fieldtype": "Data",
				"width"	   :250	
			},
			{
				"label": _("Date"),
				"fieldname": "posting_date",
				"fieldtype": "Date",
				"width": 100
			},
			{
				"label": _("Purchase Receipt No."),
				"fieldname": "receipt_id",
				"fieldtype": "Link",
				"options": "Purchase Receipt",
				"width": 200
			},
			{
				"label": _("Purchase Order No."),
				"fieldname": "purchase_order",
				"fieldtype": "Link",
				"options": "Purchase Order",
				"width": 200
			},
			{
				"label": _("Supplier Code"),
				"fieldname": "supplier",
				"fieldtype": "Link",
				"options": "Supplier",
				"width": 100
			},
			{
				"label": _("Supplier Name"),
				"fieldname": "supplier_name",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Supplier Group"),
				"fieldname": "supplier_group",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Warehouse"),
				"fieldname": "warehouse",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Item Code"),
				"fieldname": "item_code",
				"fieldtype": "Link",
				"options": "Item",
				"width": 100
			},
			{
				"label": _("Item Name"),
				"fieldname": "item_name",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("UOM"),
				"fieldname": "uom",
				"fieldtype": "Data",
				"width": 100
			},
			{
				"label": _("Qty"),
				"fieldname": "qty",
				"fieldtype": "Float",
				"width": 100
			},
			{
				"label": _("Rate"),
				"fieldname": "rate",
				"fieldtype": "Currency",
				"width": 100
			},
			{
				"label": _("Amount"),
				"fieldname": "amount",
				"fieldtype": "Currency",
				"width": 200
			}
		]
	elif filters.get("group_by") == "Supplier":
		columns = [
			{
				"label": _("Supplier"),
				"fieldname": "groupname",
				"fieldtype": "Link",
				"options": "Supplier",
				"width"	   :250	
			},
			{
				"label": _("Date"),
				"fieldname": "posting_date",
				"fieldtype": "Date",
				"width": 100
			},
			{
				"label": _("Purchase Receipt No."),
				"fieldname": "receipt_id",
				"fieldtype": "Link",
				"options": "Purchase Receipt",
				"width": 200
			},
			{
				"label": _("Purchase Order No."),
				"fieldname": "purchase_order",
				"fieldtype": "Link",
				"options": "Purchase Order",
				"width": 200
			},
			{
				"label": _("Supplier Name"),
				"fieldname": "supplier_name",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Supplier Group"),
				"fieldname": "supplier_group",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Warehouse"),
				"fieldname": "warehouse",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Item Group"),
				"fieldname": "item_group",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Item Code"),
				"fieldname": "item_code",
				"fieldtype": "Link",
				"options": "Item",
				"width": 100
			},
			{
				"label": _("Item Name"),
				"fieldname": "item_name",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("UOM"),
				"fieldname": "uom",
				"fieldtype": "Data",
				"width": 100
			},
			{
				"label": _("Qty"),
				"fieldname": "qty",
				"fieldtype": "Float",
				"width": 100
			},
			{
				"label": _("Rate"),
				"fieldname": "rate",
				"fieldtype": "Currency",
				"width": 100
			},
			{
				"label": _("Amount"),
				"fieldname": "amount",
				"fieldtype": "Currency",
				"width": 200
			}
		]
	elif filters.get("group_by") == "Supplier Group":
		columns = [
			{
				"label": _("Supplier Group"),
				"fieldname": "groupname",
				"fieldtype": "Data",
				"width"	   :250	
			},
			{
				"label": _("Date"),
				"fieldname": "posting_date",
				"fieldtype": "Date",
				"width": 100
			},
			{
				"label": _("Purchase Receipt No."),
				"fieldname": "receipt_id",
				"fieldtype": "Link",
				"options": "Purchase Receipt",
				"width": 200
			},
			{
				"label": _("Purchase Order No."),
				"fieldname": "purchase_order",
				"fieldtype": "Link",
				"options": "Purchase Order",
				"width": 200
			},
			{
				"label": _("Supplier Code"),
				"fieldname": "supplier",
				"fieldtype": "Link",
				"options": "Supplier",
				"width": 100
			},
			{
				"label": _("Supplier Name"),
				"fieldname": "supplier_name",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Warehouse"),
				"fieldname": "warehouse",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Item Group"),
				"fieldname": "item_group",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Item Code"),
				"fieldname": "item_code",
				"fieldtype": "Link",
				"options": "Item",
				"width": 100
			},
			{
				"label": _("Item Name"),
				"fieldname": "item_name",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("UOM"),
				"fieldname": "uom",
				"fieldtype": "Data",
				"width": 100
			},
			{
				"label": _("Qty"),
				"fieldname": "qty",
				"fieldtype": "Float",
				"width": 100
			},
			{
				"label": _("Rate"),
				"fieldname": "rate",
				"fieldtype": "Currency",
				"width": 100
			},
			{
				"label": _("Amount"),
				"fieldname": "amount",
				"fieldtype": "Currency",
				"width": 200
			}
		]
	elif filters.get("group_by") == "Warehouse":
		columns = [
			{
				"label": _("Warehouse"),
				"fieldname": "groupname",
				"fieldtype": "Data",
				"width"	   :250	
			},
			{
				"label": _("Date"),
				"fieldname": "posting_date",
				"fieldtype": "Date",
				"width": 100
			},
			{
				"label": _("Purchase Receipt No."),
				"fieldname": "receipt_id",
				"fieldtype": "Link",
				"options": "Purchase Receipt",
				"width": 200
			},
			{
				"label": _("Purchase Order No."),
				"fieldname": "purchase_order",
				"fieldtype": "Link",
				"options": "Purchase Order",
				"width": 200
			},
			{
				"label": _("Supplier Code"),
				"fieldname": "supplier",
				"fieldtype": "Link",
				"options": "Supplier",
				"width": 100
			},
			{
				"label": _("Supplier Name"),
				"fieldname": "supplier_name",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Supplier Group"),
				"fieldname": "supplier_group",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Item Group"),
				"fieldname": "item_group",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Item Code"),
				"fieldname": "item_code",
				"fieldtype": "Link",
				"options": "Item",
				"width": 100
			},
			{
				"label": _("Item Name"),
				"fieldname": "item_name",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("UOM"),
				"fieldname": "uom",
				"fieldtype": "Data",
				"width": 100
			},
			{
				"label": _("Qty"),
				"fieldname": "qty",
				"fieldtype": "Float",
				"width": 100
			},
			{
				"label": _("Rate"),
				"fieldname": "rate",
				"fieldtype": "Currency",
				"width": 100
			},
			{
				"label": _("Amount"),
				"fieldname": "amount",
				"fieldtype": "Currency",
				"width": 200
			}
		]
	elif not filters.get("group_by"):
		columns = [
			{
				"label": _("Date"),
				"fieldname": "posting_date",
				"fieldtype": "Date",
				"width": 100
			},
			{
				"label": _("Purchase Receipt No."),
				"fieldname": "receipt_id",
				"fieldtype": "Link",
				"options": "Purchase Receipt",
				"width": 200
			},
			{
				"label": _("Purchase Order No."),
				"fieldname": "purchase_order",
				"fieldtype": "Link",
				"options": "Purchase Order",
				"width": 200
			},
			{
				"label": _("Supplier Code"),
				"fieldname": "supplier",
				"fieldtype": "Link",
				"options": "Supplier",
				"width": 100
			},
			{
				"label": _("Supplier Name"),
				"fieldname": "supplier_name",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Supplier Group"),
				"fieldname": "supplier_group",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Warehouse"),
				"fieldname": "warehouse",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Item Group"),
				"fieldname": "item_group",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("Item Code"),
				"fieldname": "item_code",
				"fieldtype": "Link",
				"options": "Item",
				"width": 100
			},
			{
				"label": _("Item Name"),
				"fieldname": "item_name",
				"fieldtype": "Data",
				"width": 250
			},
			{
				"label": _("UOM"),
				"fieldname": "uom",
				"fieldtype": "Data",
				"width": 100
			},
			{
				"label": _("Qty"),
				"fieldname": "qty",
				"fieldtype": "Float",
				"width": 100
			},
			{
				"label": _("Rate"),
				"fieldname": "rate",
				"fieldtype": "Currency",
				"width": 100
			},
			{
				"label": _("Amount"),
				"fieldname": "amount",
				"fieldtype": "Currency",
				"width": 200
			}
		]
	return columns
