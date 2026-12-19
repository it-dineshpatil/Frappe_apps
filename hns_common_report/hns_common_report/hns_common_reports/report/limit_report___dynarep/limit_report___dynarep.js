// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Limit Report - DynaRep"] = {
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
			reqd: 1,
			"default": erpnext.utils.get_fiscal_year(frappe.datetime.get_today(),true)[1],
			//"hidden":1
		},
		{
			"fieldname": "to_date",
			"label": __("To Date"),
			"fieldtype": "Date",
			reqd: 1,
			"default": frappe.datetime.get_today(),
		   // "hidden":1
		},
/*
	{
		fieldname: "filt_income_exp",
		label: "Income / Expense ",
		fieldtype: "Select",
		options: ["Income","Expense"],
		default: "Expense",
	}, 

	{
		fieldname: "filt_account",
		label: "Account Schedule",
		fieldtype: "MultiSelectList",
		options: "Account",  
			"get_data": function(txt) {
			return frappe.db.get_link_options("Account", txt, {
						"company"  : frappe.query_report.get_filter_value("company"),
						"is_group" : 1
					})
		}
	}, 
*/        
	{
		fieldname: "filt_account",
		label: "Account Schedule",
		fieldtype: "MultiSelectList",
		options: "Account",  
			"get_data": function(txt) {
			return frappe.db.get_link_options("Account", txt, {
						"company"  : frappe.query_report.get_filter_value("company"),
						"is_group" : 1
					})
		}
	},         
	
	{
		fieldname: "filt_grt_les",
		label: "Greater / Less",
		fieldtype: "Select",
		options : ["Greater","Less"],
		default: "",
	},      
	{
		fieldname: "filt_limit",
		label: "Limit",
		fieldtype: "Int",
		default: 1,
	},   

		{
			fieldname: "filt_repo_choice",
			label: "Select Report",
			fieldtype: "Autocomplete",
			options: hns.report.get_report_choice_options(),
			reqd: 1
	},
		{
            fieldname: "filt_execute",
            label: "Execute Report",
            fieldtype: "Check",
            default: 0,
            reqd : 1,            
        },  	
],
// onload: function (report) {
// 	hns.report.report_choice(report,"filt_repo_choice")
// },
// formatter:function(value, row, column, data, default_formatter){
// 	return hns.report.default_formatter(value, row, column, data, default_formatter);
// }
	onload: function (report) {
		hns.report.add_marquee("ATTENTION : => This report shows Account Group based Expense and Income accounts with summary of each against field and limit provided...  ")
    	hns.report.report_choice(report,"filt_repo_type")
        const filters = [
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'from_date', message: 'From Date' },
            { fieldname: 'to_date', message: 'To date' },
            { fieldname: 'filt_account', message: 'Account Schedule' },
            { fieldname: 'filt_grt_les', message: 'Greater / Less'},
            { fieldname: 'filt_limit', message: 'Limit'},
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_repo_type', message: 'Select Report Type' },
           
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

};