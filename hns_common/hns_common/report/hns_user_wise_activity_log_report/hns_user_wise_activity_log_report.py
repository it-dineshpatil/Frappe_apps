# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

from datetime import datetime
import frappe
from frappe import _
from frappe.utils.data import date_diff
from frappe.utils import cstr, flt
from hns_common.custom_group_report import report_grp_subgrp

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
		conditions += " and DATE(a.creation) between %(from_date)s and %(to_date)s"
	
	return conditions

def get_data(conditions, filters):
	doctypes = ["Item", "Customer", "Supplier", "Material Request", "Purchase Order", "Purchase Receipt", "Purchase Invoice", "Payment Entry",
	"Journal Entry", "Sales Order", "Delivery Note", "Sales Invoice", "Stock Entry"
	,"HNS Transit Stock","HNS Taka Dispatch","HNS Pre Purchase Order","Grey Godown Inward","Hns Textile Qc","HNS Jobwork Order"
	,"HNS Jobwork Issue","HNS Jobwork Receive","Hns Cutting","Hns Reprocess Issue","Hns Reprocess Receive","Hns Va Issue","Hns Va Receive"]

	data=[]
	UserData=[]

	for doctype in doctypes:
		if frappe.db.exists("DocType",doctype):
			if filters.get("group_by")=="Employee":
				groupbycol=" GROUP BY a.owner"
			elif filters.get("group_by")=="DocType":
				groupbycol= " GROUP BY doctype,username"
			elif filters.get("group_by")=="Date":
				groupbycol= " GROUP BY date"
			# elif filters.get("group_by")=="DocType + Date":
			# 	groupbycol="GROUP BY doctype,DATE(a.creation)"
			# 	groupname="doctype"
			# 	groupname1="date"
			# elif filters.get("group_by")=="DocType + Employee":
			# 	groupbycol="GROUP BY doctype,a.owner"
			# 	groupname="doctype"
			# 	groupname1="username"
			# elif filters.get("group_by")=="Date + DocType":
			# 	groupbycol="GROUP BY DATE(a.creation),doctype"
			# 	groupname="date"
			# 	groupname1="doctype"
			# elif filters.get("group_by")=="Date + Employee":
			# 	groupbycol="GROUP BY DATE(a.creation),username"
			# 	groupname="date"
			# 	groupname1="username"
			# else:
			# 	groupbycol=None
			# 	groupname="date"
			# 	groupname1="doctype"

			UserData=frappe.db.sql(
				f"""
				SELECT '{doctype}' as doctype,
				a.creation,
				b.full_name as username,
				DATE(a.creation) as date,
				count(*) as entries
				FROM `tab{doctype}` as a
				LEFT JOIN `tabUser` b on b.name = a.owner
				WHERE 1=1
				{conditions}
				{groupbycol}
				ORDER BY a.creation
				""".format(
					doctype=doctype,
					conditions=conditions
					,groupbycol=groupbycol
					),
					filters,
					as_dict=1,
			)

		for row in UserData:
			data.append(row)

	if filters.get("group_by") == "Employee":
		return report_grp_subgrp(data,'separate_grp_column','username','','group_by','entries')

	elif filters.get("group_by") == "DocType":
		return report_grp_subgrp(data,'separate_grp_column','doctype','','group_by','entries')
	
	elif filters.get("group_by") == "Date":
		return report_grp_subgrp(data,'separate_grp_column','date','','group_by','entries')

	else:
		return data

def get_columns(filters):
	columns=[]
	if filters.get("group_by") == "Employee":
		columns.append(
			{
				"label": _("Employee"),
				"fieldname": "group_by", 
				"field_type":"Data",
				"width": 210
			},
		)
		columns.append(
			{
			"label": _("Data"),
			"fieldname": "doctype",
			"fieldtype": "Data",
   			"width"	   :200
			}
		)
	
	elif filters.get("group_by") == "DocType":
		columns.append(
			{
				"label": _("DocType"),
				"fieldname": "group_by", 
				"field_type":"Data",
				"width": 210
			},
		)
		columns.append(
			{
			"label": _("Employee"),
			"fieldname": "username",
			"fieldtype": "Data",
   			"width"	   :200
			}
		)

	elif filters.get("group_by") == "Date":
		columns.append(
			{
				"label": _("Date"),
				"fieldname": "group_by", 
				"field_type":"Data",
				"width": 210
			},
		)
		columns.append(
			{
			"label": _("Employee"),
			"fieldname": "username",
			"fieldtype": "Data",
   			"width"	   :200
			}
		)
		columns.append(
			{
			"label": _("DocType"),
			"fieldname": "doctype",
			"fieldtype": "Data",
   			"width"	   :200
			}
		)
	
	columns += [
		{
			"label": _("No. of Entries"),
			"fieldname": "entries",
			"fieldtype": "Int",
   			"width"	    :150	

		}
	]

	return columns
