// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Trading Account Balances - DynaRep"] = {
	"filters": [

	     {
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": frappe.defaults.get_user_default("Company")
	    },
        {
            fieldname: "filt_account_group",
            label: "Account Group",
            fieldtype: "MultiSelectList",
            options: "Account",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Account',txt,{is_group:1});
                },
        },
	    {
            fieldname: "filt_fdat",
            label: "From Date",
            fieldtype: "Date",
            options: "",
            default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
        },
        {
            fieldname: "filt_tdat",
            label: "To Date",
            fieldtype: "Date",
            options: "",
            default: frappe.datetime.get_today()
        },	 
    
    	//=================================================================================================
   

        {
            fieldname: "filt_repo_choice",
            label: "Select Report Choice",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            //reqd: 1,
            default : "Trading Balances"
        },   
        {
            fieldname: "filt_execute",
            label: "Execute Report",
            fieldtype: "Check",
            default: 0,
            reqd : 1,            
        },	
        //========================================================================================   
 

//===============================        
	],
	//---
    onload: function (report) {
    	hns.report.add_marquee("ATTENTION : *** Hns Report *** 1] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open \
             ")
    
    	//hns.report.report_choice(report,"filt_repo_type")
    	hns.report.report_choice(report,"filt_repo_choice")
        const filters = [
			{ fieldname: "fr_date", message: "From Date" },
			{ fieldname: "company", message: "Company" },
			{ fieldname: "filt_account_group", message: "Account Group" },
			{ fieldname: "filt_fdat", message: "From Date" },
			{ fieldname: "filt_tdat", message: "To Date" },
			{ fieldname: "filt_repo_choice", message: "Select Report Choice" },
            { fieldname: 'filt_repo_choice', message: 'Select Grouping For Chart' },
                      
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



