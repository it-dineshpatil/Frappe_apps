// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Tool to Diagnose Party Balance Discrepancy - HnsTools"] = {
	"filters": [
       {
            fieldname: "filt_company",
            label: "Company",
            fieldtype: "Link",
            options: "Company",
            //reqd: 1,
            default: frappe.defaults.get_user_default('company')
        },
        {
            fieldname: "filt_fdat",
            label: "From Date",
            fieldtype: "Date",
			//"default": frappe.defaults.get_user_default("year_start_date"),
		    "default": erpnext.utils.get_fiscal_year(frappe.datetime.get_today(),true)[1]
        },
        {
            fieldname: "filt_tdat",
            label: "Upto Date",
            fieldtype: "Date",
            "default": frappe.datetime.get_today(),
        }, 
        {
            fieldname: "filt_doctype",
            label: "Select Party Type",
            fieldtype: "Link",
            options: "DocType", 
            reqd: 1,
            default: "Customer",
            
            get_query : function() {
                return {
                    filters: [
                        ["name", "in", ["Customer", "Supplier"]]
                    ]
                }
            },
        
            on_change: function() {
                let doctype = frappe.query_report.get_filter_value("filt_doctype");
        
                let f = frappe.query_report.get_filter("filt_party");
                if (f) {
                    // Update placeholder (this works reliably)
                    f.$input.attr("placeholder", __("Select " + doctype));
        
                    // Optional: add small helper text under field
                    if (f.$wrapper) {
                        f.$wrapper.find(".help-box").remove();
                        $(`<div class="help-box text-muted small">Select ${doctype}</div>`).appendTo(f.$wrapper);
                    }
        
                    f.refresh();
                }
        
                frappe.query_report.set_filter_value("filt_party", []);
            }
        },
        
        {
            fieldname: "filt_party",
            label: __("Party"),
            fieldtype: "MultiSelectList",
        
            get_data: function(txt) {
                let doctype = frappe.query_report.get_filter_value("filt_doctype");
                if (!doctype) return [];
        
                return frappe.db.get_link_options(doctype, txt);
            }
        },	    


        {
            fieldname: "filt_repo_choice",
            label: "Select Report Choice",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            default: "Summary",
            //reqd: 1,
        },        
        
        {
            fieldname: "all_party",
            label: "Show All Party",
            fieldtype: "Check",
            default: 0,
            depends_on: 'eval:doc.filt_repo_choice=="Summary" ' , 
        },        
        
	],
	
	
	
	onload: function (report) {
    	hns.report.report_choice(report,"filt_repo_choice")
    	hns.report.add_marquee("ATTENTION : => Just Developped Report...  ")
    	
        const filters = [
            { fieldname: 'filt_company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'Upto Date' },
            { fieldname: 'filt_doctype', message: 'Select Party Type' },
            { fieldname: 'filt_repo_choice', message: 'Select Report' },
            { fieldname: 'filt_party', message: 'Select Party' },
            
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


