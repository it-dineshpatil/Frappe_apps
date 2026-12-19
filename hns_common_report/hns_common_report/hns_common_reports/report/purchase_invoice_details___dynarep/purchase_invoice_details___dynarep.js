// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt
var mcol = 0;
var mfld = "";
frappe.query_reports["Purchase Invoice Details - DynaRep"] = {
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

    	//=================================================================================================
 
    	{
            fieldname: "filt_doc_type",
            label: "Select Doc Type",
            fieldtype: "Select",
            options: ["","Purchase Invoice","Purchase Debit Note","Purchase Credit Note","Opening Purchase Invoice Entry"],
            default: "Purchase Invoice",
        },
    	{
            fieldname: "filt_doc_status",
            label: "Select Doc Status",
            fieldtype: "Select",
            options: ["","Submitted + Draft","Only Submitted","Cancelled"],
            default: "Submitted + Draft",
        },


//===============================     
        {
			"fieldname": "filt_item",
			"label": __("Item"),
			"fieldtype": "MultiSelectList",
			"options": "Item",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Item", txt)
			}
	    },
          {
            fieldname: "filt_repo_choice",
            label: "Select Report Choice",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            //reqd: 1,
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
            fieldname: "filt_custom_hns_dim_purchase_order",
            label: "Purchase Order No.",
            fieldtype: "MultiSelectList",
            options: "Purchase Order",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Purchase Order',txt,{});
                },
            depends_on: 'eval:doc.show_add_filters==1 '  ,    
        },

       {
            fieldname: "filt_expense_account",
            label: "Expense A/c",
            fieldtype: "MultiSelectList",
            options: "Account",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Account',txt,{is_group:0,root_type:"Liability",company:frappe.query_report.get_filter_value("company")});
                },
            depends_on: 'eval:doc.show_add_filters==1 '  ,    
        },
        {
            fieldname: "show_analytical_filters",
            label: "Show Analytical Filters",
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
            depends_on: 'eval:doc.show_analytical_filters==1 '  ,    
        },
         {
            fieldname: "filt_custom_hns_dim_employee",
            label: "Employee micro dimention ",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Employee Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Employee Master',txt,{});
                },
            depends_on: 'eval:doc.show_analytical_filters==1 '  ,    
        },    
         {
            fieldname: "filt_custom_hns_dim_premise",
            label: "Premise micro dimention",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Employee Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Premise Master',txt,{});
                },
            depends_on: 'eval:doc.show_analytical_filters==1 '  ,    
        },  
         {
            fieldname: "filt_custom_hns_dim_vehicle",
            label: "Vehicle micro dimention",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Vehicle Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Vehicle Master',txt,{});
                },
            depends_on: 'eval:doc.show_analytical_filters==1 '  ,    
        }, 
         {
            fieldname: "filt_custom_hns_dim_department",
            label: "Department micro dimention",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Department Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Department Master',txt,{});
                },
            depends_on: 'eval:doc.show_analytical_filters==1 '  ,    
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
    // 	hns.report.add_marquee("=>Using Setting button we can add filter, field and many more controls over this report...!  \
    // 	<br>=>ATTENTION : 1] Always use Ctrl+F5 to refresh screen in case Report Type selection list does not open   ")
    // },
   
    onload: function (report) {
    	hns.report.add_marquee("=>Using Setting button we can add filter, field and many more controls over this report...!  \
    	<br>=>ATTENTION : 1] Always use Ctrl+F5 to refresh screen in case Report Type selection list does not open   ")
    
    	hns.report.report_choice(report,"filt_repo_choice")
        const filters = [
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_supplier', message: 'Select Supplier' },
            { fieldname: 'filt_item', message: 'Select Item'},
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_repo_type', message: 'Select Report Type' },
            { fieldname: 'filt_supp', message:'Select Supplier'},
            { fieldname: 'filt_doc_status', message:'Select Doc Status'},
            { fieldname: 'filt_doc_type', message:'Select Doc Type'},
            { fieldname: 'filt_custom_hns_dim_sales_order', message:'Sales Order No.'},
            { fieldname: 'filt_custom_hns_dim_purchase_order', message:'purchase Order No.'},
            { fieldname: 'filt_custom_hns_dim_account', message:'Account micro Dimension'},
            { fieldname: 'filt_expense_account', message:'Expense A/c'},
            { fieldname: 'filt_custom_hns_dim_employee', message:'Employee micro Dimension'},
            { fieldname: 'filt_custom_hns_dim_premise', message:'Premise micro Dimension'},
            { fieldname: 'filt_custom_hns_dim_vehicle', message:'Vehicle micro Dimension'},
            { fieldname: 'filt_custom_hns_dim_department', message:'Department micro Dimension'},
          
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


