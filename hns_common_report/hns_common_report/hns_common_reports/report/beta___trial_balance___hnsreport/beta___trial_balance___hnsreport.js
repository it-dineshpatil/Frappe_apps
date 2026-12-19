// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Beta - Trial Balance - HnsReport"] = {
	"filters": [
        {
            fieldname: "filt_company",
            label: "Company",
            fieldtype: "Link",
            options: "Company",
            reqd: 1,
            default: frappe.defaults.get_user_default('company')
        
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
/*        
        {
            fieldname: "filt_account",
            label: "GL Account Group",
            fieldtype: "Link",
            options: "Account",
            depends_on: 'eval:doc.filt_mode=="GL Account"',
            default: "",
              "get_query": function() {
                //ac_grp: frappe.get_list("Account",fields=["distinct parent_account"],filters={"is_group=0"},pluck="parent_account")
                let ac_grp = [];
            	frappe.db
            		.get_list("Account", { filters: { is_group: 0 }, fields: ["distinct parent_account"] })
            		.then((res) => {
            			res.forEach((r) => {
            				ac_grp.push(r.parent_account);
            			});
            		return  {"filters" : {
                      "company"  : frappe.query_report.get_filter_value("filt_company"),
                      "is_group" : 1,
                      "name": ["in",ac_grp]
                    }
                    };
            	});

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
      "get_query": function() {
            return  {"filters" : {
              "company"  : frappe.query_report.get_filter_value("filt_company"),
              "is_group" : 1,
                                  
            }
        };
        }
}, 
        //-----------------------------------------------------------
        {
            fieldname: "filt_cust",
            label: "Customer",
            fieldtype: "Link",
            options: "Customer Group",
            depends_on: 'eval:doc.filt_mode=="Customer"',
            default: "",
        },
        //-----------------------------------------------------------
        {
            fieldname: "filt_supp",
            label: "Supplier",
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
			"default": frappe.defaults.get_user_default("year_start_date"),
        },
        {
            fieldname: "filt_tdat",
            label: "Upto Date",
            fieldtype: "Date",
            options: "",
            "default": frappe.datetime.get_today(),
        },
        
        {
            fieldname: "show_anote",
            label: "Show Account Details",
            fieldtype: "Check",
            "default": 0,
        },
        {
            fieldname: "show_add_filters",
            label: "Show Additional Options",
            fieldtype: "Check",
            "default": 0,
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
            depends_on: 'eval:doc.filt_mode=="GL Account"  '         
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
            depends_on: 'eval:doc.show_add_filters==1 '        
        },        
        {
            fieldname: "documentaion",
            label: '<h5><a href="https://hnsmerged.frappe.cloud/Trial_Balance_HnsRep" target="_blank"><u>Click for Documentation</u></a></h5> ',
            fieldtype: "Check",
            default: ""
        },
        {
            fieldname: "hide_zero_closing",
            label: "Hide Zero Closing",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        /*
        {
            fieldname: "billtran",
            label: 'Ignore Previous Year Transactions',
            fieldtype: "Check",
            default: "0"
        },
        */

    ],    




"formatter": function(value, row, column, data, default_formatter) {
	value = default_formatter(value, row, column, data);
	if (data &&  data.formatter !==  undefined && data.formatter.includes("bold") ) {
		value = value.bold();
	}
	if (data  &&  data.formatter !==  undefined  && data.formatter.includes("red") ) {
		value = '<span style="color:#D2042D;">' + value + '</span>';
	}

	if (data &&  data.formatter !==  undefined && data.formatter.includes("green") ) {
		value = '<span style="color:green;">' + value + '</span>';
	}

	if (data &&  data.formatter !==  undefined && data.formatter.includes("blue") ) {
		value = '<span style="color:blue;">' + value + '</span>';
	}

	if (data &&  data.formatter !==  undefined && data.formatter.includes("maroon") ) {
		value = '<span style="color:maroon;">' + value + '</span>';
	}

	if (data &&  data.formatter !==  undefined && data.formatter.includes("purple") ) {
		value = '<span style="color:purple;">' + value + '</span>';
	}

	if (data &&  data.formatter !==  undefined && data.formatter.includes("cyan") ) {
		value = '<span style="color:cyan;">' + value + '</span>';
	}

	if (data &&  data.formatter !==  undefined && data.formatter.includes("magenta") ) {
		value = '<span style="color:magenta;">' + value + '</span>';
	}

	if (data &&  data.formatter !==  undefined && data.formatter.includes("page_eject")  ) {
			value = '<div class="page-break">' + value + '</div>' ; 
	}

	 
	if (data &&  data.formatter !==  undefined  && data.formatter.includes("tiny")  ) {
		value = '<span style="font-size:8px;">' + value + '</span>';
	}
	
	if (data &&  data.formatter !==  undefined  && data.formatter.includes("small")  ) {
		value = '<span style="font-size:10px;">' + value + '</span>';
	}

	if (data &&  data.formatter !==  undefined  && data.formatter.includes("medium")  ) {
		value = '<span style="font-size:12px;">' + value + '</span>';
	}

	if (data &&  data.formatter !==  undefined  && data.formatter.includes("normal")  ) {
		value = '<span style="font-size:14px;">' + value + '</span>';
	}

	if (data &&  data.formatter !==  undefined  && data.formatter.includes("large")  ) {
		value = '<span style="font-size:16px;">' + value + '</span>';
	}



	return value;
    }

}