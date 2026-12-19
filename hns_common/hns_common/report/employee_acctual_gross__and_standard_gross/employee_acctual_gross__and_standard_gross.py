# Copyright (c) 2023, HNS and contributors
# For license information, please see license.txt

# import frappe

import frappe
from frappe import _
from frappe.utils	import flt

def execute(filters=None):
	columns=get_columns(filters)
	conditions = get_conditions(filters)
	data = get_data(conditions, filters)
	return columns, data
	
def get_columns(filters):
	columns=[
		{
		  	"label": _("Date"),
		  	"fieldname": "date",
		  	"fieldtype": "Date",
		  	"width":110
		},
		{
		  	"label": _("Employee Code"),
		  	"fieldname": "employeecode",
		  	"fieldtype": "Data",
		  	"width":180
		},
		{
		  	"label": _("Employee Attendance Id"),
		  	"fieldname": "attendancedeviceid",
		  	"fieldtype": "Data",
		  	"width":180
		},
		{
		  	"label": _("Employee Name"),
		  	"fieldname": "employee",
		  	"fieldtype": "Data",
		  	"width":200
		},
		{
		  	"label": _("Standard Gross"),
		  	"fieldname": "standardgross",
		  	"fieldtype": "Float",
		  	"width":150
		},
		{
		  	"label": _("Acctual Gross"),
		  	"fieldname": "acctualgross",
		  	"fieldtype": "Float",
		  	"width":150
		},
		
	]
	return columns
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
		conditions += " and c.posting_date between %(from_date)s and %(to_date)s"

	if filters.get("employee"):
		conditions += " and a.employee = %(employee)s "	
	
	if filters.get("month"):
		conditions += " and DATE_FORMAT(c.posting_date, '%%b') = %(month)s"
	return conditions

def get_data(conditions, filters):
	data=[]
	data=frappe.db.sql(
	"""
	Select 
	c.posting_date as date,
	b.employee_name as employee,
	b.name as employeecode,
	b.attendance_device_id as attendancedeviceid,
	a.base as standardgross,
	c.gross_pay as acctualgross
	From `tabSalary Structure Assignment` as a
	Left Join `tabEmployee` as b On a.employee  = b.name
	Left Join `tabSalary Slip` as c On  a.name = c.assign_salary_structure
	Where 1=1 {conditions}
	""".format(
				conditions=conditions
				),
				filters,
				as_dict=1,	
		)
	return data

	