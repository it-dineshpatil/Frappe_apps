// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Unreconciled Entry For Party - HnsTools"] = {
	"filters": [
	    {
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": frappe.defaults.get_user_default("Company")
	    },
        {
            fieldname: "filt_from_date",
            label: "From Date",
            fieldtype: "Date",
            options: "",
            default: new Date()
        },
	    {
            fieldname: "filt_to_date",
            label: "To Date",
            fieldtype: "Date",
            options: "",
            default: new Date()
        },
       
	    {
            "fieldname": "filt_customer",
            "label": ("Customer Name"),
            "fieldtype": "MultiSelectList",
            "options": "Customer",
            "get_data" : function(txt){
			    return frappe.db.get_link_options("Customer",txt)
			}
        },
        {
            "fieldname": "filt_supplier",
            "label": ("Supplier Name"),
            "fieldtype": "MultiSelectList",
            "options": "Supplier",
            "get_data" : function(txt){
			    return frappe.db.get_link_options("Supplier",txt)
			}
        },
		{
        fieldname: "filt_repo_choice",
        label: "Select Grouping For Chart",
        fieldtype: "Autocomplete",
        options: hns.report.get_report_choice_options(),
        default: "Customer Report",
         reqd: 1,
        },
	],
	onload: function (report) {
    	hns.report.report_choice(report,"filt_repo_type")
    	hns.report.add_marquee("ATTENTION : 1] Always use Ctrl+F5 to refresh screen in case First time using report and facing error... ")
        const filters = [
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'filt_from_date', message: 'From Date' },
            { fieldname: 'filt_to_date', message: 'To date' },
            { fieldname: 'filt_customer', message: 'Customer' }, 
			{ fieldname: 'filt_supplier', message: 'Supplier' },    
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

   
}
	
