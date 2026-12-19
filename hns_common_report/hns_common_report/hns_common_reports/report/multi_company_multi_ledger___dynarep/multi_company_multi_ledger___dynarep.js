// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Multi Company Multi Ledger - DynaRep"] = {
	"filters": [

    	     {
    		    fieldname: "filt_company",
        		    label: "Company",
    		    fieldtype: "MultiSelectList",
                options: "Company",   
                reqd: 0,
                get_data: function(txt) {
                    return frappe.db.get_link_options('Company',txt);
                    },
    		},

            {
                fieldname: "filt_mode",
                label: "Filter Mode",
                fieldtype: "Select",
                options: ["GL Account","Customer","Supplier","Employee"],
                default: "",
                reqd: 1,
                on_change: function() {
            
                    // MultiSelectList fields → MUST use []
                    frappe.query_report.set_filter_value("filt_account_grp", []);
                    frappe.query_report.set_filter_value("filt_account", []);
                    frappe.query_report.set_filter_value("filt_excl_account", []);
                    frappe.query_report.set_filter_value("filt_excl_acgrp", []);
                    frappe.query_report.set_filter_value("filt_customer_group", []);
                    frappe.query_report.set_filter_value("filt_hns_party_group", []);
                    frappe.query_report.set_filter_value("filt_cust", []);
                    frappe.query_report.set_filter_value("filt_excl_customer", []);
                    frappe.query_report.set_filter_value("filt_excl_customergroup", []);
            
                    // Link fields → use ""
                    frappe.query_report.set_filter_value("filt_cust", "");
                    frappe.query_report.set_filter_value("filt_supp", "");
                    frappe.query_report.set_filter_value("filt_emp", "");
            
                    // Optional: refresh report automatically
                    frappe.query_report.refresh();
                }
            },
    
    //--------  
            {
                fieldname: "filt_account_grp",
                label: "GL Account Group",
                fieldtype: "MultiSelectList",
                options: "Account",
                depends_on: 'eval:doc.filt_mode=="GL Account" ' ,
                get_data: function(txt) {
                    let companies = frappe.query_report.get_filter_value("filt_company");
            
                    return frappe.db.get_link_options("Account", txt, {
                        company: ["in", companies],
                        is_group: 1
                    });
                }
            }, 
            
            {
                fieldname: "filt_account",
                label: "GL Account",
                fieldtype: "MultiSelectList",
                options: "Account",
                depends_on: 'eval:doc.filt_mode=="GL Account" ' ,
                get_data: function(txt) {
                    let companies = frappe.query_report.get_filter_value("filt_company");
            
                    return frappe.db.get_link_options("Account", txt, {
                        company: ["in", companies],
                        is_group: 0
                    });
                }
            },    

       
            //-----------------------------------------------------------
    
            {
                fieldname: "filt_customer_group",
                label: "Customer Group",
                fieldtype: "MultiSelectList",
                options: "Customer Group",
                "get_data": function(txt) {
    				return frappe.db.get_link_options("Customer Group", txt,{})
    			},            
                depends_on: 'eval:doc.filt_mode=="Customer" '       
            },
/*
            {
                fieldname: "filt_hns_party_group",
                label: "Hns Party Group",
                "fieldtype": "MultiSelectList",
                options: "Hns Party Group",
    			"get_data": function(txt) {
    				return frappe.db.get_link_options("Hns Party Group", txt,{ is_customer:1})
    			},            
                depends_on: 'eval:doc.filt_mode == "Customer" | doc.filt_mode =="Supplier" ',       
            },         
*/
            {
                fieldname: "filt_hns_party_group",
                label: "Hns Party Group",
                fieldtype: "MultiSelectList",
                options: "Hns Party Group",
            
                get_data: function(txt) {
                    let mode = frappe.query_report.get_filter_value("filt_mode");
            
                    if (mode === "Customer") {
                        return frappe.db.get_link_options("Hns Party Group", txt, {
                            is_customer: 1
                        });
                    } else if (mode === "Supplier") {
                        return frappe.db.get_link_options("Hns Party Group", txt, {
                            is_supplier: 1
                        });
                    } else {
                        return [];
                    }
                },
            
                depends_on: 'eval:doc.filt_mode == "Customer" || doc.filt_mode == "Supplier"',
            },
    //===        
            {
                fieldname: "filt_cust",
                label: "Customer",
                fieldtype: "MultiSelectList",
                options: "Customer",
    			"get_data": function(txt) {
    				return frappe.db.get_link_options("Customer", txt,{})
    			},            
                depends_on: 'eval:doc.filt_mode=="Customer" ', 
                default: "",
            },
            //-----------------------------------------------------------
            {
                fieldname: "filt_supp_grp",
                label: "Supplier Group",
                fieldtype: "MultiSelectList",
                options: "Supplier Group",
                "get_data": function(txt) {
    				return frappe.db.get_link_options("Supplier Group", txt,{})
    			},    
                depends_on: 'eval:doc.filt_mode=="Supplier"',
                default: "",
            },              
            {
                fieldname: "filt_supp",
                label: "Supplier",
                fieldtype: "MultiSelectList",
                options: "Supplier",
                "get_data": function(txt) {
    				return frappe.db.get_link_options("Supplier", txt,{})
    			}, 
                depends_on: 'eval:doc.filt_mode=="Supplier"',
                default: "",
            },        
            {
    			"fieldname": "filt_party_account",
    			"label": __("Party GL Account"),
    			"fieldtype": "MultiSelectList",
    			depends_on: 'eval:doc.filt_mode != "GL Account" ' ,
    			options: "Account",
                get_data: function(txt) {
                    let companies = frappe.query_report.get_filter_value("filt_company");
                    return frappe.db.get_link_options("Account", txt, {
                        company: ["in", companies],
                        is_group: 0
                    });
                }
            },              
            //-----------------------------------------------------------
            
            {
                fieldname: "filt_emp",
                label: "Employee",
                fieldtype: "MultiSelectList",
                options: "Employee",
                "get_data": function(txt) {
    				return frappe.db.get_link_options("Employee", txt,{})
    			},    
                depends_on: 'eval:doc.filt_mode=="Employee"',
                default: "",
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
            default: "Account/Party Dynamic Ledger",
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
            "default": 1,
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
            "default": 1,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },    
        {
            fieldname: "show_currency",
            label: "Show Currency",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
 
//---29/05/2025
        {
            fieldname: "show_party_ac",
            label: "Show Party A/c",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 && doc.filt_mode != "GL Account" '        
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
			"label": "Exclude Account",
			"fieldtype": "MultiSelectList",
			depends_on: 'eval:doc.filt_mode=="GL Account" ' ,
			"options": "Account",
           get_data: function(txt) {
                    let companies = frappe.query_report.get_filter_value("filt_company");
                    return frappe.db.get_link_options("Account", txt, {
                        company: ["in", companies],
                        is_group: 0
                    });
                }
			 
	    },
	

//===	    
        {
			"fieldname": "filt_excl_customer",
			"label": __("Exclude Customer"),
			"fieldtype": "MultiSelectList",
			"options": "Customer",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Customer", txt)
			},
			depends_on: 'eval:doc.filt_mode=="Customer" '  
	    },

        {
			"fieldname": "filt_excl_supplier",
			"label": __("Exclude Supplier"),
			"fieldtype": "MultiSelectList",
			"options": "Supplier",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Supplier", txt)
			},
			depends_on: 'eval:doc.filt_mode=="Supplier" ',
			
	    },	 

        {
			"fieldname": "filt_excl_employee",
			"label": __("Exclude Employee"),
			"fieldtype": "MultiSelectList",
			"options": "Employee",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Employee", txt)
			},
			depends_on: 'eval:doc.filt_mode=="Employee" '  
	    },
//-	    
	    
        {
			"fieldname": "filt_excl_acgrp",
			"label": __("Exclude Account Group"),
			"fieldtype": "MultiSelectList",
			depends_on: 'eval:doc.filt_mode=="GL Account" ',
			"options": "Account",
           get_data: function(txt) {
                    let companies = frappe.query_report.get_filter_value("filt_company");
                    return frappe.db.get_link_options("Account", txt, {
                        company: ["in", companies],
                        is_group: 1
                    });
                }
			  
	    },
		
        {
            fieldname: "filt_excl_customergroup",
            label: "Exclude Customer Group",
            fieldtype: "MultiSelectList",
            options: "Customer Group",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Customer Group",txt,{});
			},
            depends_on: 'eval:doc.filt_mode=="Customer" '       
        },

        {
            fieldname: "filt_excl_suppliergroup",
            label: "Exclude Supplier Group",
            fieldtype: "MultiSelectList",
            options: "Supplier Group",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Supplier Group",txt,{});
			},
            depends_on: 'eval:doc.filt_mode=="Supplier" '       
        },
        //============================================================         
//---13/05/2026
        {
            fieldname: "show_vno_in_anote",
            label: "Show Voucher No. in Anote",
            fieldtype: "Check",
            "default": 1,
            depends_on: 'eval:doc.show_add_filters==1 '        
        }, 
        {
            fieldname: "show_tds_in_anote",
            label: "Show TDS in Anote",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },        
        {
            fieldname: "show_item_dtl_anote",
            label: "Show Invoice Items in Anote",
            fieldtype: "Check",
            "default": 1,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },       
        {
            fieldname: "show_tax_dtl_anote",
            label: "Show Invoice Taxes in Anote",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },   
        {
            fieldname: "show_hns_notes_anote",
            label: "Show Hns Notes in Anote",
            fieldtype: "Check",
            "default": 1,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },       
        {
            fieldname: "show_remark_anote",
            label: "Show remark in Anote",
            fieldtype: "Check",
            "default": 1,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },          
        {
            fieldname: "show_gl_posting_dtl",
            label: "Show GL Posting for Journal in Anote",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },   

        {
            fieldname: "show_referance",
            label: "Show Referance in Anote",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        }, 

        {
            fieldname: "show_address",
            label: "Show Address",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        }, 
    
        {
            fieldname: "page_eject",
            label: "Account wise page eject",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },    

        {
            fieldname: "with_summary",
            label: "With Summary",
            fieldtype: "Check",
            "default": 1,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },   
        {
            fieldname: "with_company",
            label: "With Company",
            fieldtype: "Check",
            "default": 1,
            depends_on: 'eval:doc.show_add_filters==1 '        
        },          
        
//---
        {
            fieldname: "show_report",
            label: "<b>Show Report</b>",
            fieldtype: "Check",
            reqd : 1,      
        },          
        
//===



],    
	onload: function (report) {
    	hns.report.report_choice(report,"filt_repo_type")
    	hns.report.add_marquee("ATTENTION : 1] Always use Ctrl+F5 to refresh screen in case First time using report ...")
        const filters = [
            { fieldname: 'filt_company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_mode', message: 'Mode' },
            { fieldname: 'filt_account_grp', message: 'Account Group' },
            //{ fieldname: 'filt_actype', message: 'Account Type' },
            { fieldname: 'filt_account', message: 'Account'},
            { fieldname: 'filt_customer_group', message: 'Customer Group'},
            { fieldname: 'filt_hns_party_group', message: 'Hns Party Group' },
            { fieldname: 'filt_repo_type', message: 'Select Report Type' },
            { fieldname: 'filt_cust', message:'Customer'},
            { fieldname: 'filt_supp_grp', message:'Supplier Group'},
            { fieldname: 'filt_supp', message:'Supplier'},
            { fieldname: 'filt_emp', message:'Employee'},
            { fieldname: 'filt_excl_account', message:'Exclude Account'},
            { fieldname: 'filt_excl_customer', message:'Exclude Customer'},
            { fieldname: 'filt_excl_supplier', message:'Exclude Supplier'},
            { fieldname: 'filt_excl_employee', message:'Exclude Employee'},
            { fieldname: 'filt_excl_acgrp', message:'Exclude Account Group'},
            { fieldname: 'filt_excl_customergroup', message:'Exclude Customer Group'},
            { fieldname: 'filt_excl_suppliergroup', message:'Exclude Supplier Group'},
            { fieldname: 'filt_party_account', message:'Party Account'},
           
        ];
        
        filters.forEach(filter => {
            let f = report.get_filter(filter.fieldname);
            if (f && f.$wrapper) {
                f.$wrapper.find('.custom-label').remove();
                $('<div class="custom-label" style="font-size:11px;">' + filter.message + '</div>').appendTo(f.$wrapper);
            }
        });
        
        if (!report.__refresh_fixed) {
            report.__refresh_fixed = true;
        
            const original_refresh = report.refresh.bind(report);
        
            report.refresh = function () {
        
                original_refresh();
        
                if (this.last_ajax) {
                    this.last_ajax.done(() => {
                        if (this.datatable && this.data) {
                            console.log("Refreshing DataTable after AJAX");
                            this.datatable.refresh(this.data);
                        }
                    });
                }
            };
        }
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