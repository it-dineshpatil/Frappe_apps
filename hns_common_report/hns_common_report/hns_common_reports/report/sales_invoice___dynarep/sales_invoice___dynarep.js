// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt
var mcol = 0;
var mfld = "";
frappe.query_reports["Sales Invoice - DynaRep"] = {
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
    
    	//=================================================================================================
 
    	{
            fieldname: "filt_doc_type",
            label: "Select Doc Type",
            fieldtype: "Select",
            options: ["Sales Invoice","Sales Debit Note(Rate Adjustment)","Sales Credit Note (Sales Retrn)","Opening Sales Invoice Entry"],
            default: "Sales Invoice",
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
            fieldname: "filt_repo_choice",
            label: "Select Report Choice",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            reqd: 1,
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
            fieldname: "filt_debit_to",
            label: "Debit To",
            fieldtype: "MultiSelectList",
            options: "Account",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Account',txt,{is_group:0,account_type:"Receivable",company:frappe.query_report.get_filter_value("company")});
                },
            depends_on: 'eval:doc.show_add_filters==1 '  ,    
        },
         {
            fieldname: "show_hns_filters",
            label: "Show Hns Analytical Filters",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '  ,    
        },

         {
            fieldname: "filt_custom_hns_dim_account",
            label: "Account micro dimention",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Account Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Account Master',txt,{});
                },
            depends_on: 'eval:doc.show_hns_filters==1 '  ,    
        },
         {
            fieldname: "filt_custom_hns_dim_employee",
            label: "Employee micro dimention ",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Employee Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Employee Master',txt,{});
                },
            depends_on: 'eval:doc.show_hns_filters==1 '  ,    
        },    
         {
            fieldname: "filt_custom_hns_dim_premise",
            label: "Premise micro dimention",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Employee Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Premise Master',txt,{});
                },
            depends_on: 'eval:doc.show_hns_filters==1 '  ,    
        },  
         {
            fieldname: "filt_custom_hns_dim_vehicle",
            label: "Vehicle micro dimention",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Vehicle Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Vehicle Master',txt,{});
                },
            depends_on: 'eval:doc.show_hns_filters==1 '  ,    
        }, 
         {
            fieldname: "filt_custom_hns_dim_department",
            label: "Department micro dimention",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Department Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Department Master',txt,{});
                },
            depends_on: 'eval:doc.show_hns_filters==1 '  ,    
        },
        {
            fieldname: "filt_execute",
            label: "Execute Report",
            fieldtype: "Check",
            default: 0,
            reqd : 1,            
        },  
        //============================================================================================
/*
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
    	hns.report.add_marquee("=>Using Setting button we can add filter, field and many more controls over this report...!  \
    	<br>=>ATTENTION : 1] Always use Ctrl+F5 to refresh screen in case Report Type selection list does not open   ")
        const filters = [
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_mode', message: 'Filter Mode' },
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_doc_status', message:'Select Doc Status'},
            { fieldname: 'filt_custom_hns_dim_account', message:'Account micro Dimension'},
            { fieldname: 'filt_custom_hns_dim_employee', message:'Employee micro Dimension'},
            { fieldname: 'filt_custom_hns_dim_premise', message:'Premise micro Dimension'},
            { fieldname: 'filt_custom_hns_dim_vehicle', message:'Vehicle micro Dimension'},
            { fieldname: 'filt_custom_hns_dim_department', message:'Department micro Dimension'},
            { fieldname: 'filt_customer', message:'Customer'},
            { fieldname: 'filt_doc_type', message:'Select Doc Type'},
            { fieldname: 'filt_debit_to', message:'Debit To'},
            { fieldname: 'filt_custom_hns_dim_sales_order', message:'Sales Order No.'}, 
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









