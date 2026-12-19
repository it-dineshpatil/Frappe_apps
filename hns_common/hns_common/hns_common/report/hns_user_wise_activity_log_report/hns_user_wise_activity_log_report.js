// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["HNS User-wise Activity Log Report"] = {
	"filters": [
			{
				"fieldname":"from_date",
				"label": __("From Date"),
				"fieldtype": "Date",
				// "default": frappe.datetime.add_months(frappe.datetime.get_today(),-1),
				"default": frappe.datetime.get_today(),
				"reqd": 1,
			},
			{
				"fieldname":"to_date",
				"label": __("To Date"),
				"fieldtype": "Date",
				"default": frappe.datetime.get_today(),
				"reqd": 1,
			},
			{
				"fieldname":"group_by",
				"label": __("Group By"),
				"fieldtype": "Select",
				"options": [
					// "",
					{ "value": "Employee", "label": __("Employee") },
					{ "value": "DocType", "label": __("DocType") },
					{ "value": "Date", "label": __("Date") },
					// { "value": "Employee + Date", "label": __("Employee + Date") },
					// { "value": "DocType + Date", "label": __("DocType + Date") },
					// { "value": "DocType + Employee", "label": __("DocType + Employee") },
					// { "value": "Date + DocType", "label": __("Date + DocType") },
					// { "value": "Date + Employee", "label": __("Date + Employee") },
				],
				"default": "Employee"
			},
	],
	"formatter" : function(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (data && data.bold) {
			value = value.bold();
		}
		return value;
	}
};
