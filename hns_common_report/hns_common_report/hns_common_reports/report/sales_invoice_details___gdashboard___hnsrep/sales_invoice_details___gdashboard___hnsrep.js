// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Sales Invoice Details - gDashboard - HnsRep"] = {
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
            fieldname: "filt_customer",
            label: "Customer",
            fieldtype: "MultiSelectList",
            options: "Customer",    
               get_data: function(txt) {
                return frappe.db.get_link_options('Customer',txt);
                }            
        }, 
        {
            fieldname: "filt_item",
            label: "Item",
            fieldtype: "MultiSelectList",
            options: "Item",    
               get_data: function(txt) {
                return frappe.db.get_link_options('Item',txt);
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

/*
        {
            fieldname: "filt_item",
            label: "Item",
            fieldtype: "MultiSelectList",
            options: "Item",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Item',txt);
                }
        },
        {
            fieldname: "filt_watt",
            label: "Watt (e.g. 540 or 535,540)",
            fieldtype: "Data",
            options: 0,    
        }, 
*/
        {
            fieldname: "filt_graph_type",
            label: "Select Graph Type",
            fieldtype: "Select",
            options: ["Bar","Pie","Line","Donut"],    
            default: "Bar",
        },
       {
            fieldname: "select_columns",
            label: "Select Graph Columns",
            fieldtype: "MultiSelectList",
            options: ["Total Amount","Quantity","Avg Rate"],
            reqd:1,
            default: "Item Total",
        },  
        //==================================   

        {
            fieldname: "filt_repo_choice",
            label: "Select Chart Option",
            reqd:1,
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
           
        },
        
//========================================================================================================      
/*        
        {
            fieldname: "notes",
            label: "Notes",
            fieldtype: "Small Text",
            default: " =>Based on Header Table \n =>Rate excluding Taxes \n =>Default Top N Chart : 5 \n =>Default Top N Data : 10 \n =>Includes Draft Entries \n =>Week 14 : April   "
        },
*/
        {
            fieldname: "show_additional_options",
            label: "Show Additional Options",
            fieldtype: "Check",
            default: "0"
        },
        {
            fieldname: "filt_cndn_included_chart",
            label: "CN/DN Included in Chart",
            fieldtype: "Check",
            default: "0",
            depends_on: 'eval:doc.show_additional_options=="1"  '         
        },

        {
            fieldname: "top_n_chart",
            label: "Top N Chart (Default : 5)",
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
        //================================================================  
/*
        {
            fieldname: "show_figure_factors",
            label: "Show Figure Factor Options",
            fieldtype: "Check",
            default: "0"
        },
*/
        {
            fieldname: "show_amount_in",
            label: "Show Amount In (Default : 10000000)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '         
        },
        {
            fieldname: "show_qty_in",
            label: "Show Quantity In (Default : 1000)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '         
        },

        {
            fieldname: "show_avg_in",
            label: "Show Avg In (Default : 1000)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '       
        },        

//=========================================================
        {
            fieldname: "hns_analytics_group",
            label: "Show Analytics Group",
            fieldtype: "Check",
            default: "0"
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


        {
            fieldname: "hns_other_group",
            label: "Show Other Groups",
            fieldtype: "Check",
            default: "0"
        },

        {
            fieldname: "filt_custom_hns_party_group",
            label: "Hns Customer Group",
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
        {
            fieldname: "help_link",
            label: '<h5><a href="https://support.hnscloud.in/common_report_help/sales-invoice-details-gdashboard-hnsrep" target="_blank"><u>Click for Functional Documentation</u></a></h5> ',
            fieldtype: "Check",
            default : "" 
        }, 
//==========================================================================================
        
/*
        {
            fieldname: "show_chield_count_in",
            label: "Show Chield Count In (Default : 1)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_figure_factors=="1"  '         
        },

        {
            fieldname: "show_rate_in",
            label: "Show Rate In (Default : 1 )",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '         
        },

        {
            fieldname: "show_all_data_columns",
            label: "Show All Data Columns",
            fieldtype: "Check",
            default: "0"
        },


*/

    ],    
	onload: function (report) {
    	hns.report.report_choice(report,"filt_repo_type")
    	hns.report.add_marquee("ATTENTION :=>=>Based on Header Table  =>Rate excluding Taxes  =>Default Top N Chart : 7  =>Default Top N Data : 10  =>Includes Draft Entries  =>Week 14 : April     ")
        const filters = [
            { fieldname: 'filt_company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_period', message: 'Filter Period' },
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_item', message:'Item'},
            { fieldname: 'filt_item_group', message:'Item Group'},
            { fieldname: 'select_columns', message:'Select Graph Columns'},
            { fieldname: 'hns_group_wise', message:'Hns Group Wise'},
            { fieldname: 'filt_custom_hns_dim_premise', message:'Premise micro Dimension'},
            { fieldname: 'filt_custom_hns_dim_vehicle', message:'Vehicle micro Dimension'},
            { fieldname: 'filt_custom_hns_dim_department', message:'Department micro Dimension'},
            { fieldname: 'filt_customer', message:'Customer'},
            { fieldname: 'hns_category_wise', message:'Hns Category'},
            { fieldname: 'hns_subgrp_wise', message:'Hns SubGroup'},
            { fieldname: 'filt_custom_hns_dim_sales_order', message:'Sales Order No.'},
            { fieldname: 'filt_graph_type', message:'Select Graph Type'},
            { fieldname: 'top_n_chart', message:'Top N Chart (Default : 5)'},
            { fieldname: 'top_n_data', message:'Top N Data (Default : 10)'},
            { fieldname: 'top_n_summary', message:'Top N Summary (Default : 5)'},
            { fieldname: 'show_amount_in', message:'Show Amount In (Default : 10000000)'},
            { fieldname: 'show_qty_in', message:'Show Quantity In (Default : 1000)'},
            { fieldname: 'show_avg_in', message:'Show Avg In (Default : 1000)'},
            { fieldname: 'filt_custom_hns_party_group',message: 'Hns Customer Group'}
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

function get_report_choice_options(mreport_name=frappe.query_report.report_doc.name) {
	let options = [];
	frappe.db
		.get_list("Hns Report Choice Details", { filters:{"report_name":mreport_name,"allowed_user_list":["like", "%" + frappe.session.user + "%"]} , fields: ["report_name","report_choice"] })
		.then((result) => {
			result.forEach((row) => {
			    const ar_dict = {
                    "label": row.report_choice,
                    "value": row.report_choice
			    };
				options.push(ar_dict);
			});
		});
	console.log(options)
	return options;
}
function get_party_city_options() {
	let options = [];
	frappe.db
		.get_list("Address", { fields: ["distinct city"] ,limit:500})
		.then((res) => {
			res.forEach((r) => {
				options.push(r.city);
			});
		});
	return options;
}

