// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["MIS Reports - HnsReport"] = {
	"filters": [
        {
            fieldname: "select_mis_report",
            label: "Select Report",
            fieldtype: "Link",
            //options: "MIS Report Template - Hns", 
            options: "MIS Report Template  - Hns",
			reqd: 1,
            default: "",
        },
		{
            fieldname: "filt_repo_type",
            label: "Select Report Type",
            fieldtype: "Select",
            options: ["Refresh Report","Refresh Again",
                    ],
            default: "",
            reqd: 1,
        },
//===============================================================================================        
        {
            fieldname: "user_period",
            label: "Filter Period",
            fieldtype: "Link",
            options: "Hns Period Master",
            default: "YTD"
        },
        {
            fieldname: "user_fdat",
            label: "Filter From Date",
            fieldtype: "Date",
			//"default": frappe.defaults.get_user_default("year_start_date"),
            depends_on: 'eval:doc.user_period==null  '         
        },
        {
            fieldname: "user_tdat",
            label: "Filter Upto Date",
            fieldtype: "Date",
            //"default": frappe.datetime.get_today(),
            depends_on: 'eval:doc.user_period==null  '         
        },
//===============================================================================================        
		{
            fieldname: "filt_debug_mode",
            label: "Debug Mode",
            fieldtype: "Check",
            default: "0",
        }, 

	]
   
};
