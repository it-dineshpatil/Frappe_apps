// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt
if (!window.location.hash.includes('#reloaded')) {
  window.location.hash = 'reloaded';
  location.reload();
}
var mcol = 0;
var mfld = "";
frappe.query_reports["Average Payment Days  - iDashBoard - HnsReport"] = {
	"filters": [
	     {
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": frappe.defaults.get_user_default("Company")
	    },

	    {
            fieldname: "filt_fdat",
            label: "From Date",
            fieldtype: "Date",
            options: "",
            "default": erpnext.utils.get_fiscal_year(frappe.datetime.get_today(),true)[1]
        },
        {
            fieldname: "filt_tdat",
            label: "To Date",
            fieldtype: "Date",
            options: "",
            default: frappe.datetime.get_today()
        },	
/*
        {
            fieldname: "filt_repo_choice",
            label: "Select Report Choice",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            //reqd: 1,
        },     
*/
//---

{
    fieldname: "filt_repo_choice",
    label: "Select Report Choice",
    fieldtype: "Link",
    options: "DocType", 
    reqd: 1,
    default: "",
    get_query: function() {
        return {
            filters: {
                name: ["in", ["Customer", "Supplier"]]
            }
        };
    },
    on_change: function() {
        let party_type = frappe.query_report.get_filter_value('filt_repo_choice');
        let field = frappe.query_report.get_filter('filt_value');

        if (party_type === "Customer") {
            field.df.options = "Customer Group";
        } else if (party_type === "Supplier") {
            field.df.options = "Supplier Group";
        } else {
            field.df.options = "";
        }

        field.refresh();
    }
},

{
    fieldname: "filt_value",
    label: "Select Group",
    fieldtype: "Link",
    options: "", // We'll set it dynamically
    get_query: function() {
        let party_type = frappe.query_report.get_filter_value('filt_repo_choice');

        if (party_type === "Customer") {
            return {
                doctype: "Customer Group",
                filters: {}
            };
        } else if (party_type === "Supplier") {
            return {
                doctype: "Supplier Group",
                filters: {}
            };
        } else {
            return {
                filters: {}
            };
        }
    },
    onchange: function() {
        // Optional: react to changes if needed
    }
}  ,   

        
//---
//======================================================================================
/*
         {
            fieldname: "filt_account",
            label: "Account",
            fieldtype: "MultiSelectList",
            options: "Account",  
                "get_data": function(txt) {
				return frappe.db.get_link_options("Account", txt, {
                            "company"  : frappe.query_report.get_filter_value("company"),
                            "is_group" : 0
                        })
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
            fieldname: "filt_customer",
            label: "Customer",
            fieldtype: "MultiSelectList",
            options: "Customer",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Customer',txt,{});
                },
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
			"fieldname": "filt_item",
			"label": __("Item"),
			"fieldtype": "MultiSelectList",
			"options": "Item",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Item", txt)
			}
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
            fieldname: "filt_income_account",
            label: "Income A/c",
            fieldtype: "MultiSelectList",
            options: "Account",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Account',txt,{is_group:0,account_type:"Income Account",company:frappe.query_report.get_filter_value("company")});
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
 
*/
//===============================        
	],
	// onload: function (report) {
    // 	hns.report.report_choice(report,"filt_repo_choice")
   	//     hns.report.add_marquee("ATTENTION : 1] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open...  ")    	
    // },
    // formatter:function(value, row, column, data, default_formatter){
    //     return hns.report.default_formatter(value, row, column, data, default_formatter);
    // }
    onload: function (report) {
    	hns.report.add_marquee("ATTENTION : 1] This report is under development...! 2] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  ")
    

    	hns.report.report_choice(report,"filt_repo_type")
        const filters = [
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_value', message: 'Select Doctype' },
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

   
};
