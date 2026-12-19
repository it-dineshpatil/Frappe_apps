// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Trial Balance - HnsReport"] = {
	"filters": [
        {
            fieldname: "filt_company",
            label: "Company",
            fieldtype: "Link",
            options: "Company",
            //reqd: 1,
            default: frappe.defaults.get_user_default('company'),
        },
         
        
/*
        {
            fieldname: "xfilt_tdat",
            label: "Testing",
            fieldtype: "Select",
            options: [frappe.boot["Global~Group Subgroup Totals Format~default_grand_total_format"]],
            "default": '',
        },
*/
        {
            fieldname: "filt_mode",
            label: "Filter Mode",
            fieldtype: "Select",
            options: ["GL Account","Customer","Supplier","Employee"],
            default: "Customer"
        },
        
        {
            fieldname: "filt_Account_Type",
            label: "GL Account Type",
            fieldtype: "MultiSelectList",
            options: ["ASSET","EXPENSE","INCOME","LIABILITY"],    
            depends_on: 'eval:doc.filt_mode=="GL Account"',
        },  



//--- START 03/11/2025 ========================================================        
/*
{
    fieldname: "filt_account",
    label: "GL Account",
    fieldtype: "Link",
    options: "Account",
    depends_on: 'eval:doc.filt_mode=="GL Account"',
    default: "",
      "get_query": function() {
            return  {"filters" : {
              "company"  : frappe.query_report.get_filter_value("filt_company"),
              "is_group" : 1,
                                  
            }
        };
        }
    
}, 
*/

    {
        fieldname: "filt_account",
        label: "GL Account",
        fieldtype: "Link",
        options: "Account",
        depends_on: 'eval:doc.filt_mode=="GL Account"',
        default: "",
        get_query: function() {
            var company = frappe.query_report.get_filter_value("filt_company");
            var filters = { "is_group": 1 };
    
            if (company) {
                filters["company"] = company;
            }
    
            return {
                filters: filters
            };
        }
    },

/*
{
    fieldname: "filt_gl_account",
    label: "Account",
    fieldtype: "Link",
    options: "Account",
    depends_on: 'eval:doc.filt_mode !="GL Account"',
    default: "",
      "get_query": function() {
            return  {"filters" : {
              "company"  : frappe.query_report.get_filter_value("filt_company"),
              "is_group" : 0,
                                  
            }
        };
        }
    
},    
*/  

    {
        fieldname: "filt_gl_account",
        label: "Account",
        fieldtype: "Link",
        options: "Account",
        depends_on: 'eval:doc.filt_mode != "GL Account"',
        default: "",
        get_query: function() {
            var company = frappe.query_report.get_filter_value("filt_company");
            var filters = { "is_group": 0 };
    
            if (company) {
                filters["company"] = company;
            }
    
            return {
                filters: filters
            };
        }
    },    


//--- END 03/11/2025 ========================================================  






        //-----------------------------------------------------------
        {
            fieldname: "filt_cust",
            label: "Customer Group",
            fieldtype: "Link",
            options: "Customer Group",
            depends_on: 'eval:doc.filt_mode=="Customer"',
            default: "",
        },
        //-----------------------------------------------------------
        {
            fieldname: "filt_supp",
            label: "Supplier Group",
            fieldtype: "Link",
            options: "Supplier Group",
            depends_on: 'eval:doc.filt_mode=="Supplier"',
            default: "",
        },        
        //-----------------------------------------------------------
        {
            fieldname: "filt_emp",
            label: "Employee",
            fieldtype: "Link",
            options: "Employee",
            depends_on: 'eval:doc.filt_mode=="xEmployee"'        
        },
        //-----------------------------------------------------------
    	{
            fieldname: "filt_sort",
            label: "Report Sorting",
            fieldtype: "Select",
            options: ["Alphabetical Wise","Group Wise"],
            default: "Group Wise",
            reqd : 1
        },     
        
        //-----------------------------------------------------------
        {
            fieldname: "filt_fdat",
            label: "From Date",
            fieldtype: "Date",
            options: "",
			//"default": frappe.defaults.get_user_default("year_start_date"),
			"default": erpnext.utils.get_fiscal_year(frappe.datetime.get_today(),true)[1]
        },
        {
            fieldname: "filt_tdat",
            label: "Upto Date",
            fieldtype: "Date",
            options: "",
            "default": frappe.datetime.get_today(),
        },
        
        //{
        //    fieldname: "show_anote",
        //    label: "Show Account Details",
        //    fieldtype: "Check",
        //    "default": 0,
        //},
        {
            fieldname: "show_add_filters",
            label: "Show Additional Options",
            fieldtype: "Check",
            "default": 0,
        },
        {
            fieldname: "filt_prevyr_pnl_closed",
            label: "Previous year PnL closed",
            fieldtype: "Check",
            "default": 1,
            hidden: 1,
            //depends_on: 'eval:doc.show_add_filters == 1 '                    
        },

        //-------------- CUSTOMER
        {
            fieldname: "show_voucher_type",
            label: "Show Voucher Type",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1|doc.filt_mode=="GL Account" '
            //depends_on: 'eval:doc.filt_mode=="GL Account"  '         
        },
        //-------------- GL ACCOUNT
        /*
        {
            fieldname: "include_provisional_transactions",
            label: "Include Provisional Transactions",
            fieldtype: "Check",
            "default": 0,
            //depends_on: 'eval:doc.filt_mode=="GL Account"  '         
        },
       */
        {
            fieldname: "show_separate_grp_subgrp",
            label: "Show Separate Group/Sub Group Columns",
            fieldtype: "Check",
            "default": 1,
            //depends_on: 'eval:doc.filt_mode=="GL Account"  '         
        },
        {
            fieldname: "show_grp_subgrp_summary",
            label: "Show Trial Balance Summary",
            fieldtype: "Check",
            "default": 1,
            depends_on: 'eval:doc.filt_mode=="GL Account"  '         
        },
        //-----------------------------------------------------------------------
        {
            fieldname: "show_group",
            label: "Show Group",
            fieldtype: "Check",
            "default": 1,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        //-----------------------------------------------------------------------------------------------
        {
            fieldname: "show_opbal",
            label: "Show Opn Bal Columns",
            fieldtype: "Check",
            "default": 1,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        {
            fieldname: "show_compact",
            label: "Show Compact Balances",
            fieldtype: "Check",
            "default": 1,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        {
            fieldname: "show_misc_cols",
            label: "Show Misc Columns",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==9 '        
        },
        {
            fieldname: "save_trbal_data",
            label: "Save Trial Balance Data",
            fieldtype: "Check",
            "default": 0,
            //depends_on: 'eval:doc.filt_mode=="GL Account" && doc.show_assets =="1" && doc.show_liabilities =="1" && doc.show_income =="1" && doc.show_expenses =="1"  '         
            depends_on: 'eval:doc.filt_mode=="GL Account" '
        },
        /*
        {
            fieldname: "for_data_export",
            label: "For Excel Export",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        */
        {
            fieldname: "clos_stk_val",
            label: "Closing Stock Value",
            fieldtype: "Data",
            "default": 0,
            //depends_on: 'eval:doc.show_add_filters==1 '        
        },        
        // {
        //     fieldname: "documentaion",
        //     label: '<h5><a href="https://hnsmerged.frappe.cloud/Trial_Balance_HnsRep" target="_blank"><u>Click for Documentation</u></a></h5> ',
        //     fieldtype: "Check",
        //     default: ""
        // },
        {
            fieldname: "hide_zero_closing",
            label: "Hide Zero Closing",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        
        {
            fieldname: "hide_year_closing_entry",
            label: "Hide Year Closing Entry",
            fieldtype: "Check",
            "default": 1,
            hidden: 1,
            //depends_on: 'eval:doc.show_add_filters==1 '        
        },
        
        {
            fieldname: "with_cost_center",
            label: "Show Cost Center",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 ' ,       
        },    

        
        {
            fieldname: "filt_cost_center",
            label: "Cost Center",
            fieldtype: "MultiSelectList",
            depends_on: 'eval:doc.with_cost_center==1 ' , 
            "default": '',
            options: "Cost Center",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Cost Center',txt);
                }
        }, 

        {
            fieldname: "with_account_no",
            label: "Show A/C No.",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 && doc.filt_mode=="GL Account"' ,       
        },          

        /*
        {
            fieldname: "billtran",
            label: 'Ignore Previous Year Transactions',
            fieldtype: "Check",
            default: "0"
        },
        */
  
        {
            fieldname: "akb",
            label: 'Test',
            fieldtype: "Data",
            default: "",
            hidden : 1,
        }, 
           
    ],  


   
   
    	onload: function (report) {
    	// hns.report.report_choice(report,"filt_repo_type")
    	hns.report.add_marquee("[1a] In case previous year Proft and Loss not closed : \
            There is a option in trial balance generation => \
            i.e. Previous year PnL closed by default it is unchecked. => \
            If actually previou A/C year is closed then checkmark it. => \
            [1b] It is important to maintain 2 new accounts for \
            previous year Profit or Loss amounts :\
            => Provisional Profit ... and  => Provisional Loss ... \
            [1c] Maintain Parent and account sort order field properly to get provisional profit or loss to get at TOP \
            <br>[2]<b>Always use Ctrl+F5 </b> to refresh screen in case Account And Report Type selection list does not open...!!! </b>  ")},    
    
    
	formatter:function(value, row, column, data, default_formatter){
        return hns.report.default_formatter(value, row, column, data, default_formatter);
    },
    
//Note : Following function call is happens only from STANDARD report script even in case ofnon standard script report like this one can call the STANDARD report    
    onload(report) {
            // Clear the 'clos_stk_val' field on report load
            frappe.query_report.set_filter_value("clos_stk_val", "");
        const filters = [
            { fieldname: 'filt_company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_account', message:'GL Account'},
            { fieldname: 'filt_gl_account', message: 'Account'},
            { fieldname: 'filt_Account_Type',message:'GL Account Type'},
            { fieldname: 'filt_mode',message: 'Filter Mode'},
            { fieldname: 'filt_cust', message: 'Customer Group'},
            { fieldname: 'filt_supp', message: 'Supplier Group'},
            { fieldname:'filt_emp', message: 'Employee'},
            { fieldname: 'filt_sort', message: 'Report Sorting'},
            { fieldname: 'clos_stk_val', message: 'Closing Stock Value'},
            { fieldname: 'filt_cost_center', message: 'Cost Center'},
        ];
        
        filters.forEach(filter => {
            let f = report.get_filter(filter.fieldname);
            if (f && f.$wrapper) {
                f.$wrapper.find('.custom-label').remove();
                $('<div class="custom-label" style="font-size:11px;">' + filter.message + '</div>').appendTo(f.$wrapper);
            }
        });
    	report.page.add_inner_button(__("Get Auto Stock Balance"), () => {
            frappe.call({
                method: "hns_common_report.hns_common_reports.report.trial_balance___hnsreport.trial_balance___hnsreport.stk_bal",
                freeze: true,
                args:{
                    mcompany:frappe.query_report.get_filter_value("filt_company"),
                    mfrom_date:frappe.query_report.get_filter_value("filt_fdat"),
                    mto_date : frappe.query_report.get_filter_value("filt_tdat"),
                },                    
                callback: function (r) {
                    frappe.query_report.set_filter_value("clos_stk_val", r.message ? roundNumber(r.message,2) : 0)
                    frappe.query_report.refresh();
                },
            });
    	});
//==============================================================================================================
  
    },

   
}  


 


