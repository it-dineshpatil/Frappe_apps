// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["HNS Purchase Receipt Report"] = {
	"filters": [
		{
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": frappe.defaults.get_user_default("Company")
		},
		{
			"fieldname": "from_date",
			"label": __("From Date"),
			"fieldtype": "Date",
			"default": frappe.datetime.add_months(frappe.datetime.get_today(), -1)
		},
		{
			"fieldname": "to_date",
			"label": __("To Date"),
			"fieldtype": "Date",
			"default": frappe.datetime.get_today()
		},
		{
			"fieldname":"supplier",
			"label": __("Supplier"),
			"fieldtype": "MultiSelectList",
			"width": "80",
			"options": "Supplier",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Supplier", txt);
			}
		},
		{
			"fieldname":"supplier_group",
			"label": __("Supplier Group"),
			"fieldtype": "MultiSelectList",
			"width": "80",
			"options": "Supplier",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Supplier Group", txt);
			}
		},	{
			"fieldname":"item_code",
			"label": __("Item"),
			"fieldtype": "MultiSelectList",
			"width": "80",
			"options": "Item",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Item", txt);
			}
		},
		
		{
			"fieldname":"item_group",
			"label": __("Item Group"),
			"fieldtype": "MultiSelectList",
			"width": "80",
			"options": "Item Group",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Item Group", txt);
			}
		},
		{
			"fieldname": "docstatus",
			"label": __("Status"),
			"fieldtype": "MultiSelectList",
			"width": "80",
			get_data: function(txt) {
				let status = ["Draft", "To Bill", "Completed", "Return Issued", "Cancelled", "Closed"]
				let options = []
				for (let option of status){
					options.push({
						"value": option,
						"label": __(option),
						"description": ""
					})
				}
				return options
			}
		},
		{
			"fieldname":"group_by",
			"label": __("Group By"),
			"fieldtype": "Select",
			"options": [
				"",
				{ "value": "Date", "label": __("Date") },
				{ "value": "Item", "label": __("Item") },
				{ "value": "Item Group", "label": __("Item Group") },
				{ "value": "Supplier", "label": __("Supplier") },
				{ "value": "Supplier Group", "label": __("Supplier Group") },
				{ "value": "Warehouse", "label": __("Warehouse")}
			],
			"default": ""
		}
	],
	"formatter" : function(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (data && data.bold) {
			value = value.bold();
		}
		return value;
	}
};
