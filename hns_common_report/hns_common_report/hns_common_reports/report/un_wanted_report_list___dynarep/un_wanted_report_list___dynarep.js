// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Un-wanted Report List - DynaRep"] = {
	"filters": [
	     {
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": frappe.defaults.get_user_default("Company"),
			reqd : 1,
	    },
     	//=================================================================================================
        
        {
            fieldname: "filt_repo_choice",
            label: "Select Report Choice",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            //reqd: 1,
        },  

        {
            fieldname: "filter_selection",
            label: "Show Report Removal List",
            fieldtype: "Check",
            "default": 1,
        },        
        
        
/*
        {
            fieldname: "show_add_filters",
            label: "Show Additional Filters",
            fieldtype: "Check",
            "default": 0,
        },
 	    {
            fieldname: "filt_fdat",
            label: "Create From Date",
            fieldtype: "Date",
            options: "",
            //default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
            default: "2000-01-01",
            depends_on: 'eval:doc.show_add_filters==1 '  , 
        },
 	    {
            fieldname: "filt_tdat",
            label: "Create To Date",
            fieldtype: "Date",
            options: "",
            default: frappe.datetime.get_today(),
            depends_on: 'eval:doc.show_add_filters==1 '  , 
        },
  */      
//===============================        
	],
	onload: function (report) {
    	hns.report.report_choice(report,"filt_repo_choice")
        const filters = [
            { fieldname: 'company', message: 'Company' },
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
