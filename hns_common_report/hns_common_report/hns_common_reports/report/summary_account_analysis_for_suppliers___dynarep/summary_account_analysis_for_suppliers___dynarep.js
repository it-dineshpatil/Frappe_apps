// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt
var mcol = 0;
var mfld = "";
frappe.query_reports["Summary Account Analysis for Suppliers - DynaRep"] = {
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
            fieldname: "filt_supplier_group",
            label: "Supplier Group",
            fieldtype: "MultiSelectList",
            options: "Supplier Group",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Supplier Group',txt,{});
                },
        },
        
	    {
            fieldname: "filt_fdat",
            label: "From Date",
            fieldtype: "Date",
            options: "",
            //default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
            default: erpnext.utils.get_fiscal_year(frappe.datetime.get_today(),true)[1]
        },
        {
            fieldname: "filt_tdat",
            label: "To Date",
            fieldtype: "Date",
            options: "",
            default: frappe.datetime.get_today()
        },
        
        {   
            
			"fieldname": "filt_account",
			"label": __("GL Account"),
			"fieldtype": "MultiSelectList",
			"options": "Account",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Account", txt,
				{ "company"  : frappe.query_report.get_filter_value("company"),
				    })
				//is_group: 0 ,'root_type':'Liability'})
			},
		    reqd: 1,	
        },

        {
            fieldname: "filt_level",
            label: "Level",
            fieldtype: "Int",
            "default": 50000,
            reqd: 1,
        },  

        {
            fieldname: "filt_repo_choice",
            label: "Select Report Choice",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            default: "Supplier Wise",
        }, 
        {
            fieldname: "filt_execute",
            label: "Execute Report",
            fieldtype: "Check",
            default: 0,
            reqd : 1,            
        },  
	        
/*
        {
            fieldname: "filt_item",
            label: "Item",
            fieldtype: "MultiSelectList",
            options: "Item",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Item',txt,{});
                },
        },	    
    	//=================================================================================================
    	{
            fieldname: "filt_doc_type",
            label: "Select Doc Type",
            fieldtype: "Select",
            options: ["Purchase Receipt","Purchase Debit Note"],
            default: "Purchase Receipt",
        },
    	{
            fieldname: "filt_doc_status",
            label: "Select Doc Status",
            fieldtype: "Select",
            options: ["Submitted + Draft","Only Submitted","Cancelled"],
            default: "Submitted + Draft",
        },


//===============================        

       
        {
            fieldname: "show_add_filters",
            label: "Show Additional Options",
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
        //============================================================================================
        {
            fieldname: "Info",
            label: "Notes",
            fieldtype: "Small Text",
            default: "Using Setting button we can add filter, field and many more controls over this report...!  ",
            depends_on: 'eval:doc.show_add_filters==1 '  , 
        }, 

 */       
        //========================================================================================        


//===============================        
	],
	onload: function (report) {
    	hns.report.report_choice(report,"filt_repo_choice")
   	    hns.report.add_marquee("ATTENTION : 1] This report is new...! 2] Always use Ctrl+F5 to refresh screen in case Report Type selection list does not open  ")    	
        const filters = [
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_supplier', message:'Supplier'},
            { fieldname: 'filt_supplier_group', message: 'Supplier Group'},
            { fieldname: 'filt_account',message:'GL Account'},
            { fieldname: 'filt_level',message: 'Level'}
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