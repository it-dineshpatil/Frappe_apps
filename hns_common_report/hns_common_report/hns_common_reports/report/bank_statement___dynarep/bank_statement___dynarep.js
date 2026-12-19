// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Bank Statement - DynaRep"] = {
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
            fieldtype: "Date",
            options: "",
            default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
        },
       
        {
            fieldname: "to_date",
            label: "Ason Date",
            fieldtype: "Date",
            options: "",
            default: new Date()
        },
       
    	{
    		"fieldname": "paid_bank",
    		"label": __("Paid From Bank Account"),
    		"fieldtype": "Link",
    		"options": "Account",
    		"default": frappe.defaults.get_user_default("Account"),
		     reqd: 1,
    		"get_query": function() {
    			return {
    				"filters": {
    					"account_type": ["in", ["Bank", "Cash"]],
    					"is_group": 0,"company": frappe.query_report.get_filter_value("company")
    				
    				}
    			};
    		},
        },
 
    	{
                fieldname: "filt_repo_choice",
                label: "Select Grouping For Chart",
                fieldtype: "Autocomplete",
                options: hns.report.get_report_choice_options(),
                reqd: 1,
                default: "Register Report"
                
               
        },
        {
            fieldname: "filt_execute",
            label: "Execute Report",
            fieldtype: "Check",
            default: 0,
            reqd : 1,
            //depends_on: 'eval:doc.new_value||doc.new_value_user_defined ' ,
        }, 
    	],
    	
    	
    	
	onload: function (report) {
    	hns.report.report_choice(report,"filt_repo_choice")
    	hns.report.add_marquee("ATTENTION : 1] Always use Ctrl+F5 to refresh screen in case First time using report and facing error... ")
        const filters = [
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'from_date', message: 'From Date' },
            { fieldname: 'to_date', message: 'To date' },
            { fieldname: 'paid_bank', message: 'Paid Bank' }, 
			{ fieldname: 'filt_repo_choice', message: 'Report Choice' },  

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
