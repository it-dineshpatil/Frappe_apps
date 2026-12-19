// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Purchase Receipt Details gDashboard - HnsReport"] = {
	"filters": [
        {
            fieldname: "filt_company",
            label: "Filter Company",
            fieldtype: "Link",
            options: "Company",
            "default": frappe.defaults.get_user_default("Company"),
        },

        {
            fieldname: "filt_period",
            label: "Filter Period",
            fieldtype: "Link",
            options: "Hns Period Master",
            default: "YTD"
        },
        {
            fieldname: "filt_fdat",
            label: "Filter From Date",
            fieldtype: "Date",
			"default": frappe.defaults.get_user_default("year_start_date"),
            depends_on: 'eval:doc.filt_period==null  '         
        },
        {
            fieldname: "filt_tdat",
            label: "Filter Upto Date",
            fieldtype: "Date",
            "default": frappe.datetime.get_today(),
            depends_on: 'eval:doc.filt_period==null  '         
        },
        {
            fieldname: "filt_graph_type",
            label: "Select Graph Type",
            fieldtype: "Select",
            options: ["Bar","Pie","Line","Donut"],    
            default: "Bar",
        },
        //========================================================
        {
            fieldname: "select_columns",
            label: "Select Graph Columns",
            fieldtype: "MultiSelectList",
            options: ["Amt","Qty","Rate"],
            reqd:1,
            default: "Amt",
        },              
        //========================================================        
        {
            fieldname: "filt_supplier",
            label: "Supplier",
            fieldtype: "MultiSelectList",
            options: "Supplier",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Supplier',txt);
                }
        },        
        /*
         {
            fieldname: "filt_supplier_group",
            label: "Supplier Group",
            fieldtype: "MultiSelectList",
            options: "Supplier Group",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Supplier Group',txt,{is_group:0});
                }
        },
        */
        
        {
            fieldname: "filt_account",
            label: "Expense Account",
              "fieldtype": "MultiSelectList",
              "options": "Account",
              get_data: function(txt) {
                return frappe.db.get_link_options('Account', txt, {
                  company: frappe.query_report.get_filter_value("filt_company"),
                  is_group : 0 
                });
              }
        }, 
          {
            fieldname: "filt_item",
            label: "Item",
            fieldtype: "MultiSelectList",
            options: "Item",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Item',txt,{"is_purchase_item" : 1});
                }
        }, 
          {
            fieldname: "filt_item_group",
            label: "Item Group",
            fieldtype: "MultiSelectList",
            options: "Item Group",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Item Group',txt);
                }
        }, 

        //=================================================
        {
            fieldname: "filt_repo_choice",
            label: "Select Grouping For Chart",
            //reqd:1,
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
           
        },
        //=================================================

        {
            fieldname: "show_additional_options",
            label: "Show Additional Options",
            fieldtype: "Check",
            default: "0"
        },

//---
        {
            fieldname: "top_n",
            label: "Top N (Default : 5)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '         
        },
        
        {
            fieldname: "top_n_data",
            label: "Top N Data (Default : 10)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '         
        },
        {
            fieldname: "top_n_summary",
            label: "Top N Summary (Default : 5)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '         
        },        
//---         
   
        {
            fieldname: "show_amount_in",
            label: "Amt In (Default : Lakhs)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '         
        },

        {
            fieldname: "show_qty_in",
            label: "Qty In (Default : Thousands)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '         
        },
        {
            fieldname: "show_rate_in",
            label: "Rate In (Default : 1 )",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '         
        },

        //=========================================================
        {
            fieldname: "hns_analytics_group",
            label: "Show Analytics Group",
            fieldtype: "Check",
            default: "0",
            depends_on: 'eval:doc.show_additional_options=="1"  ' ,
        },
        //==================================
            {
              "fieldname":"hns_group_wise",
              "label": __("Hns Group Wise"),
              "fieldtype": "MultiSelectList",
              "options": "Hns Analytics Master",
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Analytics Master', txt, {'fields': 'custom_hns_group'});
              },
            depends_on: 'eval:doc.hns_analytics_group=="1"  '
            },
            {
              "fieldname":"hns_category_wise",
              "label": __("Hns Category"),
              "fieldtype": "MultiSelectList",
              "options": "Hns Analytics Master",
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Analytics Master', txt, {'fields': 'custom_hns_category'});
              },
            depends_on: 'eval:doc.hns_analytics_group=="1"  '
            },
            {
              "fieldname":"hns_subgrp_wise",
              "label": __("Hns SubGroup"),
              "fieldtype": "MultiSelectList",
              "options": "Hns Analytics Master",
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Analytics Master', txt, {'fields': 'custom_hns_subgroup'});
              },
            depends_on: 'eval:doc.hns_analytics_group=="1"  '
            },
        //=============================
        /*
        {
            fieldname: "hns_subgrp_wise",
            label: "Hns SubGroup",
            fieldtype: "MultiSelectList",
            options: "Hns Item Analytics",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Item Analytics',txt);
              },
            depends_on: 'eval:doc.hns_analytics_group=="1"  '         
        },
        */
        //=========================================================

        {
            fieldname: "hns_other_group",
            label: "Show Other Groups",
            fieldtype: "Check",
            default: "0",
            depends_on: 'eval:doc.hns_analytics_group=="1"  ' ,
        },

        {
            fieldname: "filt_custom_hns_party_group",
            label: "Hns Supplier Group",
            fieldtype: "MultiSelectList",
            options: "Hns Party Group",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Party Group',txt);
                },
            depends_on: 'eval:doc.hns_other_group=="1"  ' 
        }, 

        {
            fieldname: "filt_custom_hns_dim_department",
            label: "Department Hns Dimension",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Department Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Department Master',txt);
                },
            depends_on: 'eval:doc.hns_other_group=="1"  ' 
        },

        {
            fieldname: "filt_custom_hns_dim_sales_order",
            label: "HNS Dim Sales Order",
            fieldtype: "MultiSelectList",
            options: "Sales Order",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Sales Order',txt);
                },
            depends_on: 'eval:doc.hns_other_group=="1"  ' 
        },   

/*
        {
            fieldname: "notes",
            label: "Notes",
            fieldtype: "Small Text",
            default: " =>Based on Line Details \n =>Amount does not include taxes \n =>Includes Draft Entries \n =>Week 14 : April  "
        },
        {
            fieldname: "notes1",
            label: "Alert !!!",
            fieldtype: "Small Text",
            default: " ALERT !!! \n =>If Select Grouping for Chart is not listing \n ->Please try again after \n ->Ctrl+F5 (refresh the screen)...</b>",
            //depends_on: 'eval:doc.filt_graph_type==None '
        }, 
*/       
    ],    

	onload: function (report) {
    	hns.report.report_choice(report,"filt_repo_type")
    	hns.report.add_marquee("=>Based on Line Details \n =>Amount does not include taxes \n =>Includes Draft Entries \n =>Week 14 : April <br>=> ALERT !!! \n =>If Select Grouping for Chart is not listing \n ->Please try again after \n ->Ctrl+F5 (refresh the screen)...</b>   ")
      const filters = [
            { fieldname: 'filt_company', message: 'Company' },
            { fieldname: 'filt_period', message: 'Period'},
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_graph_type', message: 'Select Graph Type'},
            { fieldname: 'select_columns', message: 'Select Graph Columns'},
            { fieldname: 'filt_account', message: 'Expense Account'},
            { fieldname: 'filt_item', message: 'Select Item'},
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_item_group', message: 'Item Group' },
            { fieldname: 'top_n', message: 'Top N (Default : 5)'},
            { fieldname: 'top_n_data', message: 'Top N Data (Default : 10)'},
            { fieldname: 'top_n_summary', message: 'Top N Summary (Default : 5)'},
            { fieldname: 'show_amount_in', message: 'Amt In (Default : Lakhs)'},
            { fieldname: 'show_qty_in', message: 'Qty In (Default : Thousands)'},
            { fieldname: 'show_rate_in', message: 'Rate In (Default : 1 )'},
            { fieldname: 'hns_group_wise', message: 'Hns Group Wise'},
            { fieldname: 'hns_category_wise', message: 'Hns Category'},
            { fieldname: 'hns_subgrp_wise', message: 'Hns SubGroup'},
            { fieldname: 'filt_custom_hns_party_group', message: 'Hns Supplier Group'},
            { fieldname: 'filt_custom_hns_dim_department', message: 'Department Hns Dimension'},
            { fieldname: 'filt_supplier', message:'Select Supplier'},  
            { fieldname: 'filt_custom_hns_dim_sales_order', message:'Sales Order No'},  
            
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

