// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Financial Reporting iDashboard - HnsReport"] = {
	"filters": [
        {
            fieldname: "filt_company",
            label: "Company",
            fieldtype: "Link",
            options: "Company",
            reqd: 1,
            default: frappe.defaults.get_user_default('company')
        },
        {
            fieldname: "select_report",
            label: "Select Report",
            fieldtype: "Select",
            options: ["Trial Balance","Pnl & Balance Sheet","Gross/Net PnL","Trial Balance with Gross/Net Profit","T Format Trial Balance",
            "Compare Trial Balance",
            /*"T Format PnL and Balance Sheet",*/ "T Format Trading","T Format PnL","T Format Balance Sheet","T Format Trading and PnL"],
            default: "Trial Balance"
        },
        {
            fieldname: "select_compare_mode",
            label: "Select Compare Mode",
            fieldtype: "Select",
            options: ["Closing Balance","Period Net Amount"],
            depends_on: 'eval:doc.select_report=="Compare Trial Balance" ',
            default: "Period Net Amount",
        },
        {
            fieldname: "select_base_trbal",
            label: "Select Base Trial Balance",
            fieldtype: "Link",
            options: "Hns Trial Balance",
            reqd: 1,
            default: "",
              "get_query": function() {
                return  {"filters" : {
                  "company"  : frappe.query_report.get_filter_value("filt_company"),
                //   "include_provisional" : frappe.query_report.get_filter_value("include_provisional"),
                  "inactive" :  0,
                  }
                };
              }
        },
        {
            fieldname: "select_cmp_trbal",
            label: "Select Compare Trial Balance",
            fieldtype: "Link",
            options: "Hns Trial Balance",
              "get_query": function() {
                return  {"filters" : {
                  "inactive" :  0,
                  }
                };
            },
            //reqd: 1,
             
            default: "",
        },
        /*
        {
            fieldname: "include_provisional",
            label: "Include Provisional Entries",
            fieldtype: "Check",
            "default": 0,
        },
        
        {
            fieldname: "show_add_filters",
            label: "Show Additional Options",
            fieldtype: "Check",
            "default": 0,
        },
        */
        //-------------- Trial Balance
        {
            fieldname: "show_separate_grp_subgrp",
            label: "Show Separate Group/Sub Group Columns",
            fieldtype: "Check",
            depends_on: 'eval:doc.select_report=="Trial Balance" || doc.select_report == "Trial Balance with Gross/Net Profit"  '         
        },
        //{
        //    fieldname: "show_grp_subgrp_summary",
        //    label: "Show Group/Sub Group Summary",
        //    fieldtype: "Check",
        //    "default": 1,
        //    depends_on: 'eval:doc.select_report=="Trial Balance" || doc.select_report == "Trial Balance with Gross/Net Profit"  '         
        //},
        {
            fieldname: "show_income",
            label: "Show Income",
            fieldtype: "Check",
            "default": " ",
            depends_on: 'eval:doc.select_report=="Trial Balance" || doc.select_report == "Trial Balance with Gross/Net Profit"  '         
        },
        {
            fieldname: "show_expenses",
            label: "Show Expenses",
            fieldtype: "Check",
            depends_on: 'eval:doc.select_report=="Trial Balance" || doc.select_report == "Trial Balance with Gross/Net Profit"  '         
        },
        {
            fieldname: "show_assets",
            label: "Show Assets",
            fieldtype: "Check",
            depends_on: 'eval:doc.select_report=="Trial Balance" || doc.select_report == "Trial Balance with Gross/Net Profit"  '         
        },
        {
            fieldname: "show_liabilities",
            label: "Show Liabilities",
            fieldtype: "Check",
            depends_on: 'eval:doc.select_report=="Trial Balance" || doc.select_report == "Trial Balance with Gross/Net Profit"  '         
        },
        {
            fieldname: "show_compact",
            label: "Show Compact Balances",
            fieldtype: "Check",
            //"default": 1,
           depends_on: 'eval:["T Format Trial Balance","T Format Trading","T Format PnL","T Format Balance Sheet","T Format Trading and PnL","Pnl & Balance Sheet","Gross/Net PnL"].indexOf(doc.select_report)===-1'      
        },
        {
            fieldname: "show_misc_cols",
            label: "Show Misc Columns",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==9 '        
        },
        {
            fieldname: "for_data_export",
            label: "For Data Export",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        // {
        //     fieldname: "filt_prev_yr_closed",
        //     label: "Is Previous Year Closed",
        //     fieldtype: "Check",
        //     "default": 0,
        //     depends_on: 'eval:doc.show_add_filters==1 '        
        // },            
 //=======================================================

         {
            fieldname: "tformat_options",
            label: "T Format Options",
            fieldtype: "Check",
            "default": 1,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        {
            fieldname: "include_ac_with_group",
            label: "Add A/c with A/c Group",
            fieldtype: "Check",
            "default": 1,
            depends_on: 'eval:doc.tformat_options==1 '        
        },
          {
            fieldname: "filt_profit_share",
            label: "Show Profit Sharing",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.include_ac_with_group==1 '        
        },        
        {
            fieldname: "tformat_dr_cr",
            label: "T Format Dr/Cr Bifurcation",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.tformat_options==1 '        
        },
        {
            fieldname: "tformat_hide_drcr",
            label: "Hide Dr/Cr ",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.tformat_options==1 '        
        },      

//---22/12/2025        
        {
            fieldname: "decimal_on_float_precision",
            label: "Float Precision base decimal ",
            fieldtype: "Check",
            "default": 1,
            depends_on: 'eval:doc.tformat_options==1 '        
        },            
        {
            fieldname: "number_of_decimals",
            label: "Number after decimal ",
            fieldtype: "Select",
            options : [0,1,2,3,4,5,6,7,8,9],
            depends_on: 'eval:doc.tformat_options==1 & doc.decimal_on_float_precision!=1'   ,
            "default": "2",
        },            
//===        
        {
            fieldname: "tformat_page_orientation",
            label: "Page Orientation ",
            fieldtype: "Select",
            options : ["Potrait","Landscap"],
            depends_on: 'eval:doc.tformat_options==1 '   ,
            "default": "Potrait",
        },    
//---22/04/26
        {
            fieldname: "link_to_ledger",
            label: "Link to Ledger",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.tformat_options==1 '        
        },
        // {
        //     fieldname: "filt_execute",
        //     label: "Execute Report",
        //     fieldtype: "Check",
        //     default: 0,
        //     reqd : 1,
        //     //depends_on: 'eval:doc.new_value||doc.new_value_user_defined ' ,
        // },
//===
//===

        {
            fieldname: "col_size_left",
            label: "Left Account Size",
            fieldtype: "Int",
            "default": 350,
            //depends_on: 'eval:doc.show_add_filters==1 '        
        },

        {
            fieldname: "col_size_rite",
            label: "Left Account Size",
            fieldtype: "Int",
            "default": 350,
            //depends_on: 'eval:doc.show_add_filters==1 '        
        },    
//---
        {
            fieldname: "btn_execute",
            label: "<b>Execute</b>",
            fieldtype: "Button",
            click: async function() {
                frappe.query_report.refresh();
            },
            hidden : frappe.query_report.report_doc.prepared_report,
        },
//=======================================================       
        /*
        {
            fieldname: "documentaion",
            label: '<h5><a href="https://hnsmerged.frappe.cloud/financial-reporting-idashboard-hnsreport" target="_blank"><u>Click for Documentation</u></a></h5> ',
            fieldtype: "Check",
            default: ""
        },        
        */
        

    ],    



	// onload: function (report) {
   	//     hns.report.add_marquee("ATTENTION : 1] This report is under development...! 2] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  \
   	//             3] You can change overall fornt size using hns Parameter : Report-Financial Reporting iDashboard - HnsReport ...")    	
    // },
    
    // formatter:function(value, row, column, data, default_formatter){
        //For implementation of Formatter on Column :
    //if (column.fieldname == "closing_bal2_2"){
    //    value = '<span style="font-weight:bold;">' + value + '</span>';
    //    return value
    //}
    //     return hns.report.default_formatter(value, row, column, data, default_formatter);
    // }
    onload: function (report) {

        // =====================================================
        // DO NOT AUTO-REFRESH REPORT WHEN ANY FILTER CHANGES
        // =====================================================
        report.filters.forEach(function (filter) {
            if (filter.fieldname != "btn_execute"){
                filter.on_change = function () {
                    // Intentionally blank.
                    // Filter changes do NOT execute the report.
                };
            }            
        });

        // =====================================================
        // EXISTING CODE...
        // =====================================================  


    	hns.report.add_marquee("ATTENTION : 1] This report is under development...! 2] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  ")
    
    	hns.report.report_choice(report,"filt_repo_type")
        const filters = [
            { fieldname: 'filt_company', message: 'Company' },
            { fieldname: 'number_of_decimals', message: 'Number after decimal' },
            { fieldname: 'tformat_page_orientation', message: 'Page Orientation' },
            { fieldname: 'select_report', message: 'Select Report' },
            { fieldname: 'select_compare_mode', message: 'Select Compare Mode'},
            { fieldname: 'select_base_trbal', message: 'Select Base Trial Balance'},
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            
            { fieldname: 'col_size_rite', message: 'Right side account width'},
            { fieldname: 'col_size_left', message: 'Left side account width'},            
            
            { fieldname: 'select_cmp_trbal', message: 'Select Compare Trial Balance' },
            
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
    
    
    
    