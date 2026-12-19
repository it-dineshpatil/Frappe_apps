// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["HNS Sales Order Report"] = {
	"filters": [
		{
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"width": "200",
			"options": "Company",
			"reqd": 1,
			"default": frappe.defaults.get_default("company")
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
			"fieldname":"customer",
			"label": __("Customer"),
			// "fieldtype": "MultiSelectList",
			"fieldtype": "Link",
			"width": "80",
			"options": "Customer",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Customer", txt);
			},	
		},
		// {
		// 	"fieldname": "supplier",
		// 	"label": __("Supplier"),
		// 	"fieldtype": "MultiSelectList",
		// 	"options": "Supplier",
		// 	"get_data": function(txt) {
		// 		return frappe.db.get_link_options("Supplier", txt);
		// 	},
		// 	"get_query": () =>{
		// 		return {
		// 			filters: { "docstatus": 1 }
		// 		}
		// 	}
		// },
		{
			"fieldname":"item_group",
			"label": __("Item Group"),
			// "fieldtype": "MultiSelectList",
			"fieldtype": "Link",
			"width": "80",
			"options": "Item Group",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Item Group", txt);
			}
			// ,"get_query": () =>{
			// 	return {
			// 		filters: { "is_group":"No" }
			// 		// "parent_item_group": "Finished Good",
			// 	}
			// }
		},
		{
			"fieldname": "group_by",
			"label": __("Group By"),
			"fieldtype": "Select",
			"options": [
				"",
				{ "value": "Customer", "label": __("Customer") },
				{ "value": "Posting Date", "label": __("Posting Date") },
				{ "value": "Item", "label": __("Item") },
				{ "value": "Item Group", "label": __("Item Group") },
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
