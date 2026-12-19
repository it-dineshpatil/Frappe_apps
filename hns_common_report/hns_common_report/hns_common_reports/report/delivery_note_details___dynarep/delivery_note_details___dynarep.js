// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt 
var mcol = 0;
var mfld = "";
frappe.query_reports["Delivery Note Details - DynaRep"] = {
	"filters": [
	     {
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": frappe.defaults.get_user_default("Company")
	    },
 {
            fieldname: "filt_customer",
            label: "Customer",
            fieldtype: "MultiSelectList",
            options: "Customer",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Customer',txt,{});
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
    
	    //=======================================================================================
    	{
            fieldname: "filt_doc_status",
            label: "Select Doc Status",
            fieldtype: "Select",
            options: ["","Submitted + Draft","Only Submitted","Draft","On Hold","To Receive and Bill","To Bill",
                        "To Receive","Completed","Cancelled","Closed","Delivered"],
            default: "Submitted + Draft",
        },
        {
            fieldname: "filt_item",
            label: "Item",
            fieldtype: "MultiSelectList",
            options: "Item",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Item',txt,{});
                },
        },   
//===============================        
        {
            fieldname: "filt_repo_choice",
            label: "Select Report Choice",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            default: "Date Wise Delivery Note",
        },

        {
            fieldname: "show_add_filters",
            label: "Show Additional Filters",
            fieldtype: "Check",
            "default": 0,
        },
		{
            fieldname: "filt_custom_hns_dim_sales_order",
            label: "Sales Order No.",
            fieldtype: "MultiSelectList",
            options: "Sales Order",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Sales Order',txt,{});
                },
            depends_on: 'eval:doc.show_add_filters==1 '  ,    
        },
        
            {
                fieldname: "filt_execute",
                label: "Execute Report",
                fieldtype: "Check",
                default: 0,
                reqd : 1,
                //depends_on: 'eval:doc.new_value||doc.new_value_user_defined ' ,
            },

//===============================        
	],
	// onload: function (report) {
    // 	hns.report.report_choice(report,"filt_repo_choice")
    //     hns.report.add_marquee("ATTENTION : 1] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open... Using Setting button we can add filter, field and many more controls over this report...!  ")
    // },
    // formatter:function(value, row, column, data, default_formatter){
    //     return hns.report.default_formatter(value, row, column, data, default_formatter);
    // }
    onload: function (report) {
    	hns.report.add_marquee("ATTENTION : 1] This report is under development...! 2] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  ")
    

    	hns.report.report_choice(report,"filt_repo_choice")
        const filters = [
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_item', message: 'Select Item' },
            { fieldname: 'filt_customer', message: 'Select Customer'},
            { fieldname: 'filt_custom_hns_dim_sales_order', message: 'Sales Order No.'},
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_doc_status', message: 'Select Doc Status' },
            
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


