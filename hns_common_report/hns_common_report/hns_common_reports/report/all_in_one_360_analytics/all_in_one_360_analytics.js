// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["All in One 360 Analytics"] = {
	"filters": [
	     {
		    fieldname: "company",
    		    label: "Company",
		    // fieldtype: "MultiSelectList",
            fieldtype: "Link",
            options: "Company",
            // get_data: function(txt) {
            //     return frappe.db.get_link_options('Company',txt);
            //     },
		},
    		
        {
            fieldname: "filt_mode",
            label: "Filter Mode",
            fieldtype: "Select",
            options: ["Customer"],
            //options: ["GL Account","Customer","Supplier","Employee"],
            default: "Customer"
        },
        {
            fieldname: "filt_account",
            label: "GL Account",
            fieldtype: "MultiSelectList",
            depends_on: 'eval:doc.filt_mode=="GL Account"',
            options: "Account",
            get_data: function(txt) {
                let companies = frappe.query_report.get_filter_value("company");
        
                return frappe.db.get_link_options("Account", txt, {
                    company: ["in", companies],
                    is_group: 0
                });
            }
        },    
        {
            fieldname: "filt_cust",
            label: "Customer",
            fieldtype: "Link",
            options: "Customer",
            depends_on: 'eval:doc.filt_mode=="Customer"',
            default: "",
        },
        {
            fieldname: "filt_supp",
            label: "Supplier",
            fieldtype: "Link",
            options: "Supplier",
            depends_on: 'eval:doc.filt_mode=="Supplier"',
            default: "",
        },  
        {
            fieldname: "filt_emp",
            label: "Employee",
            fieldtype: "Link",
            options: "Employee",
            depends_on: 'eval:doc.filt_mode=="Employee"'        
        },        
        
//===
        {
            fieldname: "select_mis_report",
            label: "Select Report ",
            fieldtype: "Link",
            //options: "MIS Report Template - Hns", 
            options: "MIS Report Template  - Hns",
            default: "dhhevcloej",
        },
		{
            fieldname: "filt_repo_type",
            label: "Select Report Type",
            fieldtype: "Select",
            options: ["Refresh Report","Refresh Again",
                    ],
            default: "Refresh Report",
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

	],
       	onload: function (report) {
        	hns.report.report_choice(report,"filt_repo_choice")
        	hns.report.add_marquee("ATTENTION : 1] Always use Ctrl+F5 to refresh screen in case Mode And Report selection list does not open...  ")    	
        //---
            let company = frappe.defaults.get_user_default("company");
                if (company) {
                    report.set_filter_value("company", [company]);
                }
        //===
            const filters = [
                        { fieldname: 'company', message: 'Company' },
                        { fieldname: 'filt_mode', message: 'Filter Mode' },
                        { fieldname: 'filt_account', message:'GL Account'},
                        { fieldname: 'filt_cust', message:'Customer'},
                        { fieldname: 'filt_supp', message:'Supplier'},
                        { fieldname: 'filt_emp', message:'Employee'},
                        { fieldname: 'select_mis_report', message:'Select Report'},
                        { fieldname: 'filt_repo_type', message:'Select Report Type'},
                        { fieldname: 'user_period', message:'Filter Period'},
                        { fieldname: 'user_fdat', message:'Filter From Date'},
                        { fieldname: 'user_tdat', message:'Filter Upto Date'},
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
        },
    

};
