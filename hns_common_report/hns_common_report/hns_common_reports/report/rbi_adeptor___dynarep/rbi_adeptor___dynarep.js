// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["RBI Adeptor - DynaRep"] = {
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
            label: "To Date",
            fieldtype: "Date",
            options: "",
            default: new Date()
        },
        {
            "fieldname": "supplier",
            "label": __("Supplier"),
            "fieldtype": "MultiSelectList",
            "options": "Supplier",
            "get_data": function(txt) {
                return frappe.db.get_link_options("Supplier", txt);
            }
        },
        {
            "fieldname": "broker",
            "label": __("Broker"),
            "fieldtype": "MultiSelectList",
            "options": "Supplier",
            "get_data": function(txt) {
                return frappe.db.get_link_options("Supplier", txt);
            }
        },
        {
            "fieldname": "document_no",
            "label": __("Document No"),
            "fieldtype": "Data"
        },
        {
            "fieldname": "paid_bank",
            "label": __("Paid From Bank Account"),
            "fieldtype": "Link",
            "options": "Account",
            "default": frappe.defaults.get_user_default("Account"),
            "get_query": function() {
                return {
                    "filters": {
                        "account_type": ["in", ["Bank", "Cash"]],
                        "is_group": 0
                    }
                };
            },
        },
       
        {
            "fieldname": "bill_no",
            "label": __("Bill No"),
            "fieldtype": "Data"
        },
        {
            "fieldname": "unallocated_amount",
            "label": __("Unallocated Payment"),
            "fieldtype": "Check"
        },

        {
            fieldname: "filt_repo_choice",
            label: "Select Report",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            default: "Register Report"
           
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
			{ fieldname: "to_date", message: "To Date" },
			{ fieldname: "supplier", message: "Supplier" },
			{ fieldname: "broker", message: "Broker" },
			{ fieldname: "document_no", message: "Document No" },
			{ fieldname: "paid_bank", message: "Paid From Bank Account" },
			{ fieldname: "bill_no", message: "Bill No" },

            { fieldname: 'filt_repo_choice', message: 'Select Report' }
                      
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