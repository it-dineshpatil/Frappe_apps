// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Hns Punch Data Location"] = {
	"filters": [
		{
			"fieldname": "Employee",
			"label": __("Employee"),
			"fieldtype": "Link",
			"width": "200",
			"options": "Employee",
			"reqd": 1,
		},
		{
			"fieldname": "date",
			"label": __("Date"),
			"fieldtype": "Date",
			"default": frappe.datetime.add_months(frappe.datetime.get_today())
		},
	]
	

};
