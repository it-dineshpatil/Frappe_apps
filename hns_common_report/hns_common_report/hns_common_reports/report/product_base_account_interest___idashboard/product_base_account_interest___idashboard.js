// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Product Base Account Interest - iDashboard"] = {
	"filters": [
		{
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": frappe.defaults.get_user_default("Company")
		},

		{
			"fieldname": "filt_fdat",
			"label": __("From Date"),
			"fieldtype": "Date",
			 "default": erpnext.utils.get_fiscal_year(frappe.datetime.get_today(),true)[1]
			//"hidden":1
		},
		{
			"fieldname": "filt_tdat",
			"label": __("To Date"),
			"fieldtype": "Date",
			default : frappe.datetime.get_today(),
		   // "hidden":1
		},
//---
/*
	{
		fieldname: "filt_mode",
		label: "Filter Mode",
		fieldtype: "Select",
		options: ["GL Account","Customer","Supplier","Employee"],
		default: "Customer"
	},
*/
	{
			fieldname: "filt_repo_choice",
			label: "Select Report",
			fieldtype: "Autocomplete",
			options: hns.report.get_report_choice_options(),
			default : "Customer"
	},
	{
		fieldname: "filt_gl_account",
		label: "Account [Mandetory]",
		fieldtype: "Link",
		options: "Account",
		depends_on: 'eval:doc.filt_repo_choice =="GL Account"',
		default: "",
		  "get_query": function() {
				return  {"filters" : {
				  "company"  : frappe.query_report.get_filter_value("company"),
				  "is_group" : 0,
									  
				}
			};
			}
		
	}, 

	{
		fieldname: "filt_cust",
		label: "Customer [Mandetory]",
		fieldtype: "Link",
		options: "Customer",
		depends_on: 'eval:doc.filt_repo_choice=="Customer"',
		default: "",
	},

	{
		fieldname: "filt_supp",
		label: "Supplier [Mandetory]",
		fieldtype: "Link",
		options: "Supplier",
		depends_on: 'eval:doc.filt_repo_choice=="Supplier"',
		default: "",
	},        

	{
		fieldname: "filt_emp",
		label: "Employee [Mandetory]",
		fieldtype: "Link",
		options: "Employee",
		depends_on: 'eval:doc.filt_repo_choice=="Employee"'        
	},

//---   
	{
		fieldname: "filt_rate",
		label: "Interest Rate",
		fieldtype: "Float",
		reqd : 1,
	},
	{
		fieldname: "filt_days",
		label: "Days",
		fieldtype: "Int",
		options: 0,
		reqd: 1,
	},    	
	{
		fieldname: "filt_execute",
		label: "Execute Report",
		fieldtype: "Check",
		default: 0,
		reqd : 1,            
	}, 	
/* 
//===================================================================================================================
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


//=======================================================================================================================        
*/
],
// 
	onload: function (report) {
    	hns.report.add_marquee("ATTENTION : 1] This report is under development...! 2] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  ")
    

    	hns.report.report_choice(report,"filt_repo_type")
        const filters = [
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_gl_account', message: 'Account' },
            { fieldname: 'filt_account', message: 'Cash/Bank Account'},
            { fieldname: 'filt_cust', message: 'Select Customer'},
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_repo_type', message: 'Select Report Type' },
            { fieldname: 'filt_supp', message:'Select Supplier'},
            { fieldname: 'filt_emp', message:'Select Employee'},
            { fieldname: 'filt_rate', message:'Interest Rate'},
            { fieldname: 'filt_days', message:'Days'},
          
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