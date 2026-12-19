// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Master Duplicate Search - HnsTools"] = {
	"filters": [
        {
            fieldname: "filt_mode",
            label: "Filter Mode",
            fieldtype: "Select",
            options: ["GL Account","Customer","Supplier","Employee","Item","GSTIN No.",],
            default: "",
            reqd: 1,
            on_change: function() {
            let mode = frappe.query_report.get_filter_value("filt_mode");
        
            // reset values
            frappe.query_report.set_filter_value("filt_account_grp", []);
            frappe.query_report.set_filter_value("filt_account", []);
            frappe.query_report.set_filter_value("filt_customer_group", []);
            frappe.query_report.set_filter_value("filt_hns_customer_group", []);
            frappe.query_report.set_filter_value("filt_cust", []);
            frappe.query_report.set_filter_value("filt_supp", []);
            frappe.query_report.set_filter_value("filt_supp_grp", []);
        
            frappe.query_report.set_filter_value("filt_cust", "");
            frappe.query_report.set_filter_value("filt_supp", "");
            frappe.query_report.set_filter_value("filt_emp", "");
        
            // ✅ Set filt_repo_choice dynamically
            if (mode === "GL Account") {
                frappe.query_report.set_filter_value("filt_repo_choice", "GL Account");
            } else if (mode === "Customer") {
                frappe.query_report.set_filter_value("filt_repo_choice", "Customer");
            } else if (mode === "Supplier") {
                frappe.query_report.set_filter_value("filt_repo_choice", "Supplier");
            } else if (mode === "Employee") {
                frappe.query_report.set_filter_value("filt_repo_choice", "Employee");

            } else if (mode === "Item") {
                frappe.query_report.set_filter_value("filt_repo_choice", "Item");
                
            } else if (mode === "GSTIN No.") {
                frappe.query_report.set_filter_value("filt_repo_choice", "GSTIN No.");
            }
        
            frappe.query_report.refresh();
            }
        },
        
        
            {
                fieldname: "filt_repo_choice",
                label: "Select Report Choice",
                //fieldtype: "Autocomplete",
                fieldtype: "Data",
                options: hns.report.get_report_choice_options(),
                //reqd: 1,
            },     

	     {
			fieldname: "company",
			label:"Company",
			fieldtype: "Link",
			options: "Company",
			default: frappe.defaults.get_user_default("Company"),
			depends_on : "eval:doc.filt_mode == 'GL Account' ",
	    },  
	     {
			fieldname: "match_percentage",
			label:"Match %",
			fieldtype: "Data",
			default: "100",
			depends_on : "eval:doc.filt_mode != 'GSTIN No.' ",
	    },  	    
    //===============================        
    	],
    	onload: function (report) {
        	hns.report.report_choice(report,"filt_repo_choice")
        	hns.report.add_marquee("ATTENTION :  => Always use <b>Print</b> option to see the report, <b>Duplicates will be visible only on Print...</b>  => Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  \
    			")    	
        
const filters = [
            { fieldname: 'filt_mode', message: 'Filter Mode' },
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'match_percentage', message: 'Match %' },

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
    
    
    
