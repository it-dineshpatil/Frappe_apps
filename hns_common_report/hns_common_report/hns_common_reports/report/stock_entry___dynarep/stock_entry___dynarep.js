// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Stock Entry - DynaRep"] = {
	"filters": [

	     {
			"fieldname": "company",
			"label":("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": frappe.defaults.get_user_default("Company")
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
        {
            fieldname: "filt_stock_entry_type",
            label: "Stock Entry Type",
            fieldtype: "MultiSelectList",
            options: "Stock Entry Type",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Stock Entry Type',txt,{});
                },
        },
        {
            fieldname: "filt_item_group",
            label: "Item Group",
            fieldtype: "MultiSelectList",
            options: "Item Group",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Item Group',txt,{});
                },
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
        {
            fieldname: "filt_repo_choice",
            label: "Select Report Choice",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            default: "Material Receipt-Issue"
        }, 
        {
            fieldname: "show_add_filters",
            label: "Show Additional Options",
            fieldtype: "Check",
            "default": 0,
        },
       
        {
            fieldname: "filt_sales_order",
            label: "Sales Order No.",
            fieldtype: "MultiSelectList",
            options: "Sales Order",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Sales Order',txt,{});
                },
            depends_on: 'eval:doc.show_add_filters==1 '  ,    
        },
        {
            fieldname: "filt_from_warehouse",
            label: "From Warehouse",
            fieldtype: "MultiSelectList",
            options: "Warehouse",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Warehouse',txt,{});
                },
            depends_on: 'eval:doc.show_add_filters==1 '  ,  
        },
        {
            fieldname: "filt_to_warehouse",
            label: "To Warehouse",
            fieldtype: "MultiSelectList",
            options: "Warehouse",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Warehouse',txt,{});
                },
            depends_on: 'eval:doc.show_add_filters==1 '  ,  
        },
        {
            fieldname: "filt_work_order",
            label: "Work Order",
            fieldtype: "MultiSelectList",
            options: "Work Order",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Work Order',txt,{});
                },
            depends_on: 'eval:doc.show_add_filters==1 '  ,  
        },
//===============================================================================================

        {
            fieldname: "filt_execute",
            label: "Execute Report",
            fieldtype: "Check",
            default: 0,
            reqd : 1,
            //depends_on: 'eval:doc.new_value||doc.new_value_user_defined ' ,
        }, 
	],

	//---
    onload: function (report) {
    	hns.report.add_marquee("ATTENTION : *** Hns Report *** 1] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open \
               ")
    
    	//hns.report.report_choice(report,"filt_repo_type")

        hns.report.report_choice(report,"filt_repo_choice")

        const filters = [
			{ fieldname: "fr_date", message: "From Date" },
			{ fieldname: "company", message: "Company" },
			{ fieldname: "filt_fdat", message: "From Date" },
			{ fieldname: "filt_tdat", message: "To Date" },
			{ fieldname: "filt_stock_entry_type", message: "Stock Entry Type" },
			{ fieldname: "filt_item_group", message: "Item Group" },
			{ fieldname: "filt_item", message: "Item" },
			
			{ fieldname: "filt_sales_order", message: "Sales Order No." },
			{ fieldname: "filt_from_warehouse", message: "From Warehouse" },
			{ fieldname: "filt_to_warehouse", message: "To Warehouse" },
			{ fieldname: "filt_work_order", message: "Work Order" },

            { fieldname: 'filt_repo_choice', message: 'Select Grouping For Chart' },
                      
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

