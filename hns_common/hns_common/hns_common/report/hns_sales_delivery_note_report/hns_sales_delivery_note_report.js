// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Hns Sales Delivery Note Report"] = {
	"filters": [
		{
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"width": "80",
			"options": "Company",
			"reqd": 1,
			"default": frappe.defaults.get_default("company")
		},
		{
			"fieldname":"from_date",
			"label": __("From Date"),
			"fieldtype": "Date",
			"width": "80",
			"reqd": 1,
			"default": frappe.datetime.add_months(frappe.datetime.get_today(), -1),
		},
		{
			"fieldname":"to_date",
			"label": __("To Date"),
			"fieldtype": "Date",
			"width": "80",
			"reqd": 1,
			"default": frappe.datetime.get_today()
		},
		{
			"fieldname": "customer",
			"label": __("Cusotmer Name"),
			"fieldtype": "MultiSelectList",
			"width": "80",
			"options": "Customer",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Customer", txt);
			},
			
		},
		{
			"fieldname": "item_code",
			"label": __("Item"),
			"fieldtype": "MultiSelectList",
			"width": "80",
			"options": "Item",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Item", txt);
			},
			
		},
		{
			"fieldname": "item_group",
			"label": __("Item Group"),
			"fieldtype": "MultiSelectList",
			"width": "80",
			"options": "Item Group",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Item Group", txt);
			},
			
		},
		{
			"fieldname":"group_by",
			"label": __("Group By"),
			"fieldtype": "Select",
			"options": [
				"",
				{ "value": "Customer", "label": __("Customer") },
				{ "value": "ItemGroup", "label": __("Item Group") },
				{ "value": "Item", "label": __("Item") },

				
			],
			"default": ""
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
