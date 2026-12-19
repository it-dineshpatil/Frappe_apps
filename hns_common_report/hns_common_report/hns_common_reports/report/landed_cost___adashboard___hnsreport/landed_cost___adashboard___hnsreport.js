// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Landed Cost - aDashboard - HnsReport"] = {
	"filters": [
		{
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": frappe.defaults.get_user_default("Company")
	    },
         {
            fieldname: "filt_supplier",
            label: "Supplier",
            fieldtype: "MultiSelectList",
            options: "Supplier",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Supplier',txt,{});
                },
        },
	    {
            fieldname: "filt_fdat",
            label: "From Date",
            fieldtype: "Date",
            options: "",
            default: erpnext.utils.get_fiscal_year(frappe.datetime.get_today(),true)[1]
        },
        {
            fieldname: "filt_tdat",
            label: "To Date",
            fieldtype: "Date",
            options: "",
            default: frappe.datetime.get_today()
        },

//===============================        
	],
	// onload: function (report) {
    // 	//hns.report.report_choice(report,"filt_repo_choice")
    // 	hns.report.add_marquee("ATTENTION : 1] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open ...Using Setting button we can add filter, field and many more controls over this report...!  ")
    // },
    // formatter:function(value, row, column, data, default_formatter){
    //     return hns.report.default_formatter(value, row, column, data, default_formatter);
    // }
    onload: function (report) {
    	hns.report.add_marquee("ATTENTION : 1] This report is under development...! 2] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  ")
    

    	hns.report.report_choice(report,"filt_repo_type")
        const filters = [
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'filt_supplier', message: 'Select Supplier' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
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