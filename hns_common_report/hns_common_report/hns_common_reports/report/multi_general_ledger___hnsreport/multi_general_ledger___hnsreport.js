// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt

if (!window.location.hash.includes('#reloaded')) {
    window.location.hash = 'reloaded';
    location.reload();
  }

frappe.query_reports["Multi General Ledger - HnsReport"] = {
	"filters": [
        {
            fieldname: "filt_company",
            label: "Company",
            fieldtype: "Link",
            options: "Company",
            //reqd: 1,
            default: frappe.defaults.get_user_default('company')
        },

//-----------------------------------------------------------------------------------------------
/*
   {
            fieldname: "filt_doctype",
            label: "Doc Type",
            fieldtype: "Link",
            options: "DocType", 
            reqd: 1,
            default: "Account",
            
            get_query : function() {
                return {
                    "filters" : [{
                        "name" : ["in", ["Account","Customer","Supplier","Employee"]] 
                        }]
                }
            
            }
            
            
        },
*/
//---21/05/2026
       {
            fieldname: "filt_doctype",
            label: "Doc Type",
            fieldtype: "Link",
            options: "DocType",
            reqd: 1,
            default: "Customer",

            get_query: function () {
                return {
                    filters: [
                        [
                            "DocType",
                            "name",
                            "in",
                            ["Account", "Customer", "Supplier", "Employee"]
                        ]
                    ]
                };
            },

            on_change: function () {

                // clear selected MSME values when doctype changes
                let msme_filter = frappe.query_report.get_filter("filt_msme_type");

                if (msme_filter) {
                    msme_filter.set_value([]);
                }
            }
        },

        {
            fieldname: "filt_msme_type",
            label: "Enterprise Type",
            fieldtype: "MultiSelectList",
            depends_on: 'eval:doc.filt_doctype=="Supplier" ', 

            get_data: async function (txt) {

                let doctype =
                    frappe.query_report.get_filter_value("filt_doctype");

                // allow only Customer or Supplier
                if (!["Customer", "Supplier"].includes(doctype)) {
                    return [];
                }

                let data = await frappe.db.get_list(doctype, {
                    fields: [
                        "distinct custom_enterprise_type as value"
                    ],
                    filters: {
                        custom_enterprise_type: ["is", "set"]
                    },
                    limit: 100
                });

                let values = data
                    .map(d => d.value)
                    .filter(v => v);

                // remove duplicates
                values = [...new Set(values)];

                // search filter
                if (txt) {
                    values = values.filter(v =>
                        v.toLowerCase().includes(txt.toLowerCase())
                    );
                }

                return values.map(v => ({
                    value: v,
                    description: v
                }));
            }
        },
//===End 21/05/2026
//============================================================================================
        {
			"fieldname": "filt_ac_grp",
			"label": __("Account Group"),
			"fieldtype": "MultiSelectList",
			"options": "Account",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Account",txt,{ "company"  : frappe.query_report.get_filter_value("filt_company"),is_group:1});
			},
			depends_on: 'eval:doc.filt_doctype=="Account" '  
	    },

        {
            fieldname: "filt_actype",
            label: "Account Type",
            fieldtype: "Select",
            options: ["","Asset","Liability","Expense","Income"],
            depends_on: 'eval:doc.filt_doctype=="Account" '       
        },

        //===============================================================
        {
			"fieldname": "filt_account",
			"label": __("Account"),
			"fieldtype": "MultiSelectList",
			"options": "Account",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Account",txt,{ "company"  : frappe.query_report.get_filter_value("filt_company"),is_group:0});
			},
			depends_on: 'eval:doc.filt_doctype=="Account" '  
	    },

        
        {
            fieldname: "filt_customer_group",
            label: "Customer Group",
            fieldtype: "Link",
            options: "Customer Group",
            depends_on: 'eval:doc.filt_doctype=="Customer" '       
        },
        {
            fieldname: "filt_hns_customer_group",
            label: "Hns Customer Group",
            "fieldtype": "MultiSelectList",
            options: "Hns Party Group",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Hns Party Group", txt,{ is_customer:1})
			},            
            depends_on: 'eval:doc.filt_doctype=="Customer" '       
        },        
        {
			"fieldname": "filt_customer",
			"label": __("Customer"),
			"fieldtype": "MultiSelectList",
			"options": "Customer",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Customer", txt)
			},
			depends_on: 'eval:doc.filt_doctype=="Customer" '  
	    },
        {
            fieldname: "filt_supplier_group",
            label: "Supplier Group",
            fieldtype: "Link",
            options: "Supplier Group",
            depends_on: 'eval:doc.filt_doctype=="Supplier" '       
        },
        {
            fieldname: "filt_hns_supplier_group",
            label: "Hns Supplier Group",
            "fieldtype": "MultiSelectList",
            options: "Hns Party Group",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Hns Party Group", txt,{ is_supplier:1})
			},            
            depends_on: 'eval:doc.filt_doctype=="Supplier" '       
        },         
        {
			"fieldname": "filt_supplier",
			"label": __("Supplier"),
			"fieldtype": "MultiSelectList",
			"options": "Supplier",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Supplier", txt)
			},
			depends_on: 'eval:doc.filt_doctype=="Supplier" ',
			
	    },
	    

        {
			"fieldname": "filt_employee",
			"label": __("Employee"),
			"fieldtype": "MultiSelectList",
			"options": "Employee",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Employee", txt)
			},
			depends_on: 'eval:doc.filt_doctype=="Employee" '  
	    },
	    
        {
			"fieldname": "filt_party_account",
			"label": __("Party GL Account"),
			"fieldtype": "MultiSelectList",
			"options": "Account",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Account",txt,{ "company"  : frappe.query_report.get_filter_value("filt_company"),is_group:0});
			},
			depends_on: 'eval:doc.filt_doctype!="Account" '  
	    },
//---	    
        //===============================================================
        {
            fieldname: "filt_fdat",
            label: "From Date",
            fieldtype: "Date",
			//"default": frappe.defaults.get_user_default("year_start_date"),
		    //"default": erpnext.utils.get_fiscal_year(frappe.datetime.get_today(),true)[1]
        },
        {
            fieldname: "filt_tdat",
            label: "Upto Date",
            fieldtype: "Date",
            //"default": frappe.datetime.get_today(),
        },   

      //==================================================
        {
            fieldname: "filt_repo_type",
            label: "Select Report Type",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            default: "Account/Party Date wise",
            //reqd: 1,
        },      
  
        //==================================================
        
        {
            fieldname: "show_add_filters",
            label: "Show Additional Options",
            fieldtype: "Check",
            "default": 0,
        },
        
//==========================================================
//--- 13/03/2026
        {
            fieldname: "show_cost_center",
            label: "Show Cost Center",
            fieldtype: "Check",
            default: 0,
            depends_on: 'eval:doc.show_add_filters==1 '  
        },


        {
			"fieldname": "filt_cost_center",
			"label": "Cost Center",
			"fieldtype": "MultiSelectList",
			depends_on: 'eval:doc.show_cost_center == 1 ' , 
			"options": "Cost Center",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Cost Center", txt)
			},
	    },        
        
//===


        {
            fieldname: "show_cancelled",
            label: "Show Cancelled Entries",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        {
            fieldname: "show_anote",
            label: "Show Anote",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },      
        {
            fieldname: "show_system_jv",
            label: "Show System Journal Entry",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },   
        {
            fieldname: "repla_code_with_name",
            label: "Replace Code by Name",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },    
        {
            fieldname: "show_currency",
            label: "Show Currency",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        //{
        //    fieldname: "show_grp",
        //    label: "Show Group",
        //    fieldtype: "Check",
        //    "default": 0,
        //    depends_on: 'eval:doc.show_add_filters==1 '        
        //},  
//---29/05/2025
        {
            fieldname: "show_party_ac",
            label: "Show Party A/c",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },

        {
            fieldname: "show_zero_party_account",
            label: "Show No Tran.Ledger",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },  
//---19/01/2026
        {
            fieldname: "hide_zero_clbal_ledger",
            label: "Hide Zero CLosing Ledger",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },          
//---09/05/2025
        {
			"fieldname": "filt_excl_account",
			"label": __("Exclude Account"),
			"fieldtype": "MultiSelectList",
			"options": "Account",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Account",txt,{ "company"  : frappe.query_report.get_filter_value("filt_company"),is_group:0});
			},
			depends_on: 'eval:doc.filt_doctype=="Account" '  
	    },
	    
        {
			"fieldname": "filt_excl_customer",
			"label": __("Exclude Customer"),
			"fieldtype": "MultiSelectList",
			"options": "Customer",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Customer", txt)
			},
			depends_on: 'eval:doc.filt_doctype=="Customer" '  
	    },

        {
			"fieldname": "filt_excl_supplier",
			"label": __("Exclude Supplier"),
			"fieldtype": "MultiSelectList",
			"options": "Supplier",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Supplier", txt)
			},
			depends_on: 'eval:doc.filt_doctype=="Supplier" ',
			
	    },	 

        {
			"fieldname": "filt_excl_employee",
			"label": __("Exclude Employee"),
			"fieldtype": "MultiSelectList",
			"options": "Employee",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Employee", txt)
			},
			depends_on: 'eval:doc.filt_doctype=="Employee" '  
	    },
//-	    
	    
        {
			"fieldname": "filt_excl_acgrp",
			"label": __("Exclude Account Group"),
			"fieldtype": "MultiSelectList",
			"options": "Account",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Account",txt,{ "company"  : frappe.query_report.get_filter_value("filt_company"),is_group:1});
			},
			depends_on: 'eval:doc.filt_doctype=="Account" '  
	    },
		
        {
            fieldname: "filt_excl_customergroup",
            label: "Exclude Customer Group",
            fieldtype: "MultiSelectList",
            options: "Customer Group",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Customer Group",txt,{});
			},
            depends_on: 'eval:doc.filt_doctype=="Customer" '       
        },

        {
            fieldname: "filt_excl_suppliergroup",
            label: "Exclude Supplier Group",
            fieldtype: "MultiSelectList",
            options: "Supplier Group",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Supplier Group",txt,{});
			},
            depends_on: 'eval:doc.filt_doctype=="Supplier" '       
        },
        


/*
        {
            fieldname: "access_report_choice",
            label: "Access Report Choice",
            fieldtype: "Button",
            "onclick": () =>{
                const doctypeName = 'Hns Report Choice Details'; 
                const mvarnt = 'Multi Compact';
                const tmp = frappe.query_report.get_filter_value("filt_repo_type")
                frappe.model.get_value(doctypeName, {'variant': tmp }, ['name'],function(xyz){
                console.log(xyz.name);
                });
                
                //console.log(xyz.name)
                
                //frappe.set_route('Form', doctypeName, '');
                frappe.set_route('Form', doctypeName,xyz.name);
                }
                
        },
        
        

        {
            fieldname: "show_voucher_breakup",
            label: "Show Voucher Breakup",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        {
            fieldname: "show_posting_details",
            label: "Show GL Posting Details",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        {
            fieldname: "show_item_details",
            label: "Show Invoice Item Details in A.Notes",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        {
            fieldname: "show_taxes_details",
            label: "Show Taxes Details in A.Notes",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        {
            fieldname: "show_tds",
            label: "Show TDS Columns",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        {
            fieldname: "show_run_bal",
            label: "Show Running Balance ",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        {
            fieldname: "show_interest",
            label: "Show Interest Columns",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        {
            fieldname: "interest_rate",
            label: "Interest Rate",
            fieldtype: "Data",
            "default": 12.00,
            depends_on: 'eval:doc.show_interest==1 '        
        },
        
        {
            fieldname: "show_data_audit",
            label: "Show Data Audit Columns",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        {
            fieldname: "show_remarks",
            label: "Show Remarks Columns",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
        {
            fieldname: "show_add_cols",
            label: "Show Misc Columns",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
     

        {
            fieldname: "for_data_export",
            label: "For Data Export",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },


       {
            fieldname: "documentaion",
            label: '<h5><a href="https://hnsmerged.frappe.cloud/new-general-ledger-hnsrep" target="_blank"><u>Click for Documentation</u></a></h5> ',
            fieldtype: "Check",
            depends_on: 'eval:doc.show_add_filters==1 ',        
            default: ""
        },


        {
            fieldname: "repeated_account_party",
            label: "Repeate Account or Party Name on each entry",
            fieldtype: "Check",
            default: "",
            depends_on: 'eval:doc.show_add_filters==1 '        
        },


        //============================================================       
        {
            fieldname: "filt_clear",
            label: "Clear",
            fieldtype: "Check",
            default: "",
            hidden : 1
        },
        {
            fieldname: "filt_save",
            label: "Save",
            fieldtype: "Check",
            default: "",
            //depends_on: 'eval:doc.filt_clear==0 '
            hidden : 1
        },
        {
            fieldname: "filt_recall",
            label: "Recall",
            fieldtype: "Check",
            default: "",
            //depends_on: 'eval:doc.filt_clear==0 ',
            hidden : 1
        },
        {
            fieldname: "filt_execute",
            label: "Execute Report",
            fieldtype: "Check",
            default: 0,
            reqd : 1,
            //depends_on: 'eval:doc.new_value||doc.new_value_user_defined ' ,
        },
*/
        //============================================================        
        {
            fieldname: "filt_execute",
            label: "Execute Report",
            fieldtype: "Check",
            default: 0,
            reqd : 1,            
        },           

],    
	onload: function (report) {
    	hns.report.report_choice(report,"filt_repo_type")
    	hns.report.add_marquee("ATTENTION : 1] Always use Ctrl+F5 to refresh screen in case First time using report and facing error... ")
        const filters = [
            { fieldname: 'filt_company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_doctype', message: 'Select Doc Type' },
            { fieldname: 'filt_ac_grp', message: 'Account Group' },
            { fieldname: 'filt_actype', message: 'Account Type' },
            { fieldname: 'filt_account', message: 'Account'},
            { fieldname: 'filt_customer_group', message: 'Customer Group'},
            //{ fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_repo_type', message: 'Select Report Type' },
            { fieldname: 'filt_customer', message:'Customer'},
            { fieldname: 'filt_supplier_group', message:'Supplier Group'},
            { fieldname: 'filt_supplier', message:'Supplier'},
            { fieldname: 'filt_employee', message:'Employee'},
            { fieldname: 'filt_excl_account', message:'Exclude Account'},
            { fieldname: 'filt_excl_customer', message:'Exclude Customer'},
            { fieldname: 'filt_excl_supplier', message:'Exclude Supplier'},
            { fieldname: 'filt_excl_employee', message:'Exclude Employee'},
            { fieldname: 'filt_excl_acgrp', message:'Exclude Account Group'},
            { fieldname: 'filt_excl_customergroup', message:'Exclude Customer Group'},
            { fieldname: 'filt_excl_suppliergroup', message:'Exclude Supplier Group'},
            { fieldname: 'filt_party_account', message:'Party Account'},
            { fieldname: 'filt_msme_type', message:'MSME Type'},
            
           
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

console.log("Initial value:", value);
console.log("Row:", row);
console.log("Column:", column);
console.log("Data:", data);
console.log("Default Formatter:", default_formatter);
    
        value = hns.report.default_formatter(value, row, column, data, default_formatter);
        if (data && data.formatter){
            var grp_for = data.formatter.split('~')
            if (grp_for.length>1){
                if (grp_for[1].split("-").length>1){
                    if (!["parent_account","against","party_ac","account_index_no"].includes(column.fieldname)){
                        value = `<span class="hns_grp_hdr" style="color:bold;font-weight:bold;content-visibility:hidden; ">${value}</span>`;
                    }
                }
            }
        }
        return value
        
    }

//---

//===
   
};








