// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Item Group + Warehouse Wise Stock - DynaRep"] = {
	"filters": [

        {
            "fieldname": "company",
            "label": __("Company"),
            "fieldtype": "Link",
            "options": "Company",
            "default": frappe.defaults.get_user_default("Company")
        },
        {
            fieldname: "from_date",
            label: "From Date",
            hidden_label: true, 
            fieldtype: "Date",
            options: "",
            default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
            description:"From Date",
			hidden : 1,
        },
        {
            fieldname: "to_date",
            label: "As on Date",
            fieldtype: "Date",
            options: "",
            default: new Date(),
			read_only: 1,
        },
        {
			"fieldname": "warehouse",
			"label": __("Warehouse"),
			"fieldtype": "MultiSelectList",
			"options": "Warehouse",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Warehouse", txt)
			}
    	},
	    {
			"fieldname": "item_group",
			"label": __("Item Group"),
			"fieldtype": "MultiSelectList",
			"options": "Item Group",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Item Group", txt)
			}
    	},
        {
            fieldname: "filt_repo_choice",
            label: "Select Report",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            default :  "Regsiter Report",         
        },
        {
            fieldname: "filt_execute",
            label: "Execute Report",
            fieldtype: "Check",
            default: 0,
            reqd : 1,            
        },          
    ],
	//---
    onload: function (report) {
    	hns.report.add_marquee("ATTENTION : *** Hns Report *** 1] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open \
               ")
    
    	//hns.report.report_choice(report,"filt_repo_type")
    	hns.report.report_choice(report,"filt_repo_choice")
        const filters = [
			{ fieldname: "company", message: "Company" },
			{ fieldname: "from_date", message: "From Date" },
			{ fieldname: "to_date", message: "As on Date" },
			{ fieldname: "warehouse", message: "Warehouse" },
			{ fieldname: "item_group", message: "Item Group" },
            { fieldname: 'filt_repo_choice', message: 'Select Report' },
                      
        ];
        
        filters.forEach(filter => {
            let f = report.get_filter(filter.fieldname);
            if (f && f.$wrapper) {
                f.$wrapper.find('.custom-label').remove();
                $('<div class="custom-label" style="font-size:11px;">' + filter.message + '</div>').appendTo(f.$wrapper);
            }
        });
    },
	formatter:function(value, row, column, data, default_formatter){
        return hns.report.default_formatter(value, row, column, data, default_formatter);
    }
//===

};
