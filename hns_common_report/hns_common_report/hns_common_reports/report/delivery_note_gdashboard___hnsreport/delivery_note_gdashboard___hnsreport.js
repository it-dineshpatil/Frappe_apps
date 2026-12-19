// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Delivery Note gDashboard - HnsReport"] = {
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
            fieldname: "filt_customer",
            label: "Customer",
            fieldtype: "MultiSelectList",
            options: "Customer",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Customer',txt);
                }
        },        
        
         {
            fieldname: "filt_customer_group",
            label: "Customer Group",
            fieldtype: "MultiSelectList",
            options: "Customer Group",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Customer Group',txt,{is_group:0});
                }
        },
        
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
            fieldname: "filt_dept",
            label: "Department",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Department Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Department Master',txt);
                }
        }, 
          {
            fieldname: "filt_div",
            label: "Division",
            fieldtype: "MultiSelectList",
            options: "Hns Misc Master Details",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Misc Master Details', txt, {
                  misc_master_name : 'pur_div'
                });
              }
        }, 
        {
            fieldname: "filt_status",
            label: "Payment Status",
            fieldtype: "Select",
            options: [" ","Paid","Unpaid","Overdue","Partly Paid","Cancelled","Return","Debit Note Issued","Draft","All"],    
            default: " "
        },
        //==================================
        {
            fieldname: "filt_repo_choice",
            label: "Select Grouping For Chart",
            //reqd:1,
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
           
        },
        
        //==================================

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
            label: "Top N Summary (Default : 5))",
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
       
       
       
       
        {
            fieldname: "show_advance_hns_options",
            label: "Show Advance Dimensions",
            fieldtype: "Check",
            default: "0"
        },
        {
            fieldname: "filt_custom_hns_dim_account",
            label: "Account Hns Dimension",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Account Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Account Master',txt);
                },
            depends_on: 'eval:doc.show_advance_hns_options=="1"  ' 
        },          
        {
            fieldname: "filt_custom_hns_dim_employee",
            label: "Employee Hns Dimension",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Employee Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Employee Master',txt);
                },
            depends_on: 'eval:doc.show_advance_hns_options=="1"  ' 
        },            
        {
            fieldname: "filt_custom_hns_dim_department",
            label: "Department Hns Dimension",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Department Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Department Master',txt);
                },
            depends_on: 'eval:doc.show_advance_hns_options=="1"  ' 
        },        
        {
            fieldname: "filt_custom_hns_dim_sales_order",
            label: "HNS Dim Sales Order",
            fieldtype: "MultiSelectList",
            options: "Sales Order",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Sales Order',txt);
                },
            depends_on: 'eval:doc.show_advance_hns_options=="1"  ' 
        },         
        {
            fieldname: "filt_custom_hns_dim_vehicle",
            label: "Vehicle Hns Dimension",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Vehicle Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Vehicle Master',txt);
                },
            depends_on: 'eval:doc.show_advance_hns_options=="1"  ' 
        },              
        {
            fieldname: "filt_custom_hns_dim_premise",
            label: "Premise Hns Dimension",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Premise Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Premise Master',txt);
                },
            depends_on: 'eval:doc.show_advance_hns_options=="1" '
        },             
        
        
        
        
        {
            fieldname: "show_advance_customer_options",
            label: "Show Customer Dimensions",
            fieldtype: "Check",
            default: "0"
        },
        {
            fieldname: "filt_custom_hns_party_group",
            label: "Hns Party Group",
            fieldtype: "MultiSelectList",
            options: "Hns Party Group",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Party Group',txt);
                },
            depends_on: 'eval:doc.show_advance_customer_options=="1"  ' 
        },           
        {
            fieldname: "filt_custom_hns_activity_level",
            label: "HNS Activity Level",
            fieldtype: "MultiSelectList",
            options: "Hns Activity Status",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Activity Status',txt);
                },
            depends_on: 'eval:doc.show_advance_customer_options=="1"  ' 
        },     
        {
            fieldname: "filt_custom_hns_priority_rating",
            label: "Hns Priority Rating",
            fieldtype: "MultiSelectList",
            options: "Hns Priority Rating",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Priority Rating',txt);
                },
            depends_on: 'eval:doc.show_advance_customer_options=="1"  ' 
        },         
        {
            fieldname: "filt_custom_hns_party_size",
            label: "Hns Party Size",
            fieldtype: "MultiSelectList",
            options: "Hns Party Size",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Party Size',txt);
                },
            depends_on: 'eval:doc.show_advance_customer_options=="1"  ' 
        },           
        {
            fieldname: "filt_custom_hns_state",
            label: "Hns State",
            fieldtype: "MultiSelectList",
            options: "Hns State Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns State Master',txt);
                },
            depends_on: 'eval:doc.show_advance_customer_options=="1"  ' 
        },             
        {
            fieldname: "filt_custom_hns_city",
            label: "Hns City",
            fieldtype: "MultiSelectList",
            options: "City Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('City Master',txt);
                },
            depends_on: 'eval:doc.show_advance_customer_options=="1"  ' 
        },       
        {
            fieldname: "filt_custom_hns_locality",
            label: "Hns Locality",
            fieldtype: "MultiSelectList",
            options: "Hns Locality Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Locality Master',txt);
                },
            depends_on: 'eval:doc.show_advance_customer_options=="1"  ' 
        },         
        {
            fieldname: "filt_custom_hns_account_size",
            label: "Hns Account Size",
            fieldtype: "MultiSelectList",
            options: "Hns Account Size",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Account Size',txt);
                },
            depends_on: 'eval:doc.show_advance_customer_options=="1"  ' 
        },   
        {
            fieldname: "filt_custom_market_segment",
            label: "Market Segment",
            fieldtype: "MultiSelectList",
            options: "Market Segment",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Market Segment',txt);
                },
            depends_on: 'eval:doc.show_advance_customer_options=="1"  ' 
        },  
        {
            fieldname: "filt_custom_industry",
            label: "Industry",
            fieldtype: "MultiSelectList",
            options: "Industry Type",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Industry Type',txt);
                },
            depends_on: 'eval:doc.show_advance_customer_options=="1"  ' 
        }, 

    ],    

	// onload: function (report) {
    // 	hns.report.report_choice(report,"filt_repo_type")
    // 	hns.report.add_marquee("=>Based on Line Details \n =>Amount does not include taxes \n =>Includes Draft Entries \n =>Week 14 : April <br>=> ALERT !!! \n =>If Select Grouping for Chart is not listing \n ->Please try again after \n ->Ctrl+F5 (refresh the screen)...</b>   ")
    // },
	// formatter:function(value, row, column, data, default_formatter){
    //     return hns.report.default_formatter(value, row, column, data, default_formatter);
    // }
    onload: function (report) {
    	hns.report.add_marquee("ATTENTION : 1] This report is under development...! 2] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  ")
    

    	hns.report.report_choice(report,"filt_repo_type")
        const filters = [
            { fieldname: 'filt_company', message: 'Company' },
            { fieldname: 'filt_period', message: 'Period' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_customer', message: 'Select Customer' },
            { fieldname: 'filt_graph_type', message: 'Select Graph Type'},
            { fieldname: 'select_columns', message: 'Select Graph Columns'},
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_customer_group', message: 'Customer Group' },
            { fieldname: 'filt_account', message: 'Expense Account' },
            { fieldname: 'filt_dept', message: 'Department' },
            { fieldname: 'filt_div', message: 'Division' },
            { fieldname: 'filt_status', message: 'Payment Status' },
            { fieldname: 'top_n', message: 'Top N (Default : 5)' },
            { fieldname: 'top_n_data', message: 'Top N Data (Default : 10)' },
            { fieldname: 'top_n_summary', message: 'Top N Summary (Default : 5)' },
            { fieldname: 'show_amount_in', message: 'Amt In (Default : Lakhs)' },
            { fieldname: 'show_qty_in', message: 'Qty In (Default : Thousands)' },
            { fieldname: 'show_rate_in', message: 'Rate In (Default : 1 )' },
            { fieldname: 'filt_custom_hns_dim_employee', message: 'Employee Hns Dimension' },
            { fieldname: 'filt_custom_hns_dim_account', message: 'Account Hns Dimension' },
            { fieldname: 'filt_custom_hns_dim_department', message: 'Department Hns Dimension' },
            { fieldname: 'filt_custom_hns_dim_sales_order', message: 'HNS Dim Sales Order' },
            { fieldname: 'filt_custom_hns_dim_vehicle', message: 'Vehicle Hns Dimension' },
            { fieldname: 'filt_custom_hns_dim_premise', message: 'Premise Hns Dimension' },
            { fieldname: 'filt_custom_hns_party_group', message: 'Hns Party Group' },
            { fieldname: 'filt_custom_hns_activity_level', message: 'HNS Activity Level' },
            { fieldname: 'filt_custom_hns_priority_rating', message: 'Hns Priority Rating' },
            { fieldname: 'filt_custom_hns_party_size', message: 'Hns Party Size' },
            { fieldname: 'filt_custom_market_segment', message: 'Market Segment' },
            { fieldname: 'filt_custom_industry', message: 'Industry' },
            { fieldname: 'filt_custom_hns_state', message: 'Hns State' },
            { fieldname: 'filt_custom_hns_city', message: 'Hns City' },
            { fieldname: 'filt_custom_hns_locality', message: 'Hns Locality' },
            { fieldname: 'filt_custom_hns_account_size', message: 'Hns Account Size' },
            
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


// { filters: "report_name": "Sales Invoice gDashboard - HnsReport"}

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
