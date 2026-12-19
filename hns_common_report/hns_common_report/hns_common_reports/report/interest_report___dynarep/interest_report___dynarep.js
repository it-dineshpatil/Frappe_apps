// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Interest Report - DynaRep"] = {
	"filters": [
    	    {
    			"fieldname": "company",
    			"label": __("Company"),
    			"fieldtype": "Link",
    			"options": "Company",
    			"default": frappe.defaults.get_user_default("Company"),
    	    },
    	    {
                fieldname: "from_date",
                label: "From Date",
                fieldtype: "Date",
                options: "",
                default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
            },
            {
                fieldname: "to_date",
                label: "To Date",
                fieldtype: "Date",
                options: "",
                default: frappe.datetime.get_today(),
            },


	        {
                fieldname: "paidrate",
                label: "Interest Rate Paid",
                fieldtype: "Float",
                default: "18",
                reqd: 1,
            },
           
            {
                fieldname: "recrate",
                label: "Interest Rate Receive",
                fieldtype: "Float",
                default: "18",
                hidden:1,
    
            },
            {
    			"fieldname": "rate_from_master",
    			"label": __("Rate From Master"),
    			"fieldtype": "Check",
    			default : 0,
	        }, 
//---28/02/2026
            {
    			"fieldname": "days_incl_ldt",
    			"label": "Days Include last date",
    			"fieldtype": "Check",
    			default : 1,
	        },
//===
            {
                fieldname: "year_days",
                label: "Year Days",
                fieldtype: "Select",
                options: ["360", "365"],
                default: "360",
            },

 
 //--- START 05/09/2025 
     {
        fieldname: "filt_type",
        label: "Type",
        fieldtype: "Select",
        options: ["GL Account", "Customer", "Supplier", "Employee"],
        default: "",
        reqd: 1,
        onchange: function() {
            // Reset filters when type changes
            frappe.query_report.set_filter_value("account_grp", []);
            frappe.query_report.set_filter_value("filt_account", []);
        }
    },
    {
        fieldname: "account_grp",
        label: "Group",
        fieldtype: "MultiSelectList",
        depends_on: "eval:doc.filt_type == 'GL Account' || doc.filt_type == 'Customer' || doc.filt_type == 'Supplier'",
        get_data: function(txt) {
            let filt_type = frappe.query_report.get_filter_value("filt_type");
            let doctype_map = {
                "GL Account": "Account",
                "Customer": "Customer Group",
                "Supplier": "Supplier Group"
            };
            let doctype = doctype_map[filt_type];
            if (!doctype) return [];

            let filters = {};
            if (doctype === "Account") {
                filters = {
                    "company": frappe.query_report.get_filter_value("company"),
                    "is_group": 1
                };
            }

            return frappe.db.get_link_options(doctype, txt, filters);
        }
    },
    {
        fieldname: "filt_account",
        label: "Account/ Party/ Employee",
        fieldtype: "MultiSelectList",
        depends_on: "eval:doc.filt_type",
        reqd: 1,
        get_data: function(txt) {
            let filt_type = frappe.query_report.get_filter_value("filt_type");
            let selected_grps = frappe.query_report.get_filter_value("account_grp") || [];

            let doctype_map = {
                "GL Account": "Account",
                "Customer": "Customer",
                "Supplier": "Supplier",
                "Employee": "Employee"
            };

            let group_field_map = {
                "GL Account": "parent_account",
                "Customer": "customer_group",
                "Supplier": "supplier_group"
            };

            let doctype = doctype_map[filt_type];
            let group_field = group_field_map[filt_type];

            if (!doctype) return [];

            let filters = {};
            if (filt_type === "GL Account") {
                filters = {
                    "is_group": 0,
                    "company": frappe.query_report.get_filter_value("company")
                };
                if (selected_grps.length) {
                    filters["parent_account"] = ["in", selected_grps];
                }
            } else if (filt_type === "Customer" || filt_type === "Supplier") {
                if (selected_grps.length && group_field) {
                    filters[group_field] = ["in", selected_grps];
                }
            }

            return frappe.db.get_link_options(doctype, txt, filters);
        }
    },

//--- END 05/09/2025
         {
            fieldname: "filt_against_account",
            label: "Exclude Against A/c",
            fieldtype: "MultiSelectList",
            options: "Account",    
              get_data: function(txt) {
                let comp = frappe.query_report.get_filter_value("company");
                return frappe.db.get_link_options('Account',txt,{"company":comp});
                },
        },




    	    {
                fieldname: "filt_repo_choice",
                label: "Select Reports",
                fieldtype: "Autocomplete",
                options: hns.report.get_report_choice_options(),
                default : "Interest Register Report"
            },
//---27/04/2025
            {
    			"fieldname": "post_to_journal_options",
    			"label": __("Post to Journal Options"),
    			"fieldtype": "Check",
    			default : 0,
	        }, 

//--- END 02/02/2026
            {
                fieldname: "int_account",
                label: "Provide Interest Account",
                fieldtype: "Link",
                options: "Account",
                depends_on: 'eval:doc.post_to_journal_options == "1"',
                get_query: function () {
                    return {
                        filters: {
                            is_group: 0,
                            company: frappe.query_report.get_filter_value("company")
                        }
                    };
                }
            },

            {
                fieldname: "post_type",
                label: "Type",
                fieldtype: "Select",
    			"depends_on": 'eval:doc.post_to_journal_options == "1"  '  ,
                options: ["Journal Entry"],
                default: "",
            },
    	    {
                fieldname: "posting_date",
                label: "Posting Date",
                fieldtype: "Date",
    			"depends_on": 'eval:doc.post_to_journal_options == "1"  '  ,
            },
            {
    			"fieldname": "posting_doctype",
    			"label": __("Posting Doctype"),
    			"fieldtype": "Select",
    			"depends_on": 'eval:doc.post_to_journal == "1"  '  ,
    			options: ["Hns Provisional Entry","Journal Entry"],
    			default : "",
	        },
//===================================================================================================
//--
/*
 
*/
/*
{
          "fieldname": "posting_series",
          "label": ("Posting Voucher Seriesś"),
          "fieldtype": "Autocomplete",
          "get_data": function(txt) {
            var doc_type = "Journal Entry";
                    if (doc_type) {
                        frappe.model.with_doctype(doc_type, function () {
                            let meta = frappe.get_meta(doc_type);
                            for (let field of meta.fields){
                                if(field.fieldname == 'naming_series'){
                                    let options = []
                                    let newOptionsArray = field.options.split('\n');
                                    for (let option of newOptionsArray){
                                        options.push({
                                            "value": option,
                                            "label": (option)
                                        })
                                    }
                                    frappe.boot.globalOptionsArray = options
                                }
                            }
                        });
                    }
                    return frappe.boot.globalOptionsArray
          }
          },
          */
//---        
    
//===================================================================================================
            {
    			"fieldname": "post_to_journal",
    			"label": __("Post to Journal"),
    			"fieldtype": "Check",
    			"depends_on": 'eval:doc.post_to_journal_options == "1"  '  ,
    			default : 0,
	        }, 
        {
            fieldname: "posting_series",
            label: "Posting Voucher Seriesś",
            fieldtype: "Select",
            "depends_on": 'eval:doc.posting_doctype == "Journal Entry"  '  ,
            options: get_naming_series_options()
        },

        {
            fieldname: "posting_series_a",
            label: "Voucher Seriesś",
            fieldtype: "Select",
            "depends_on": 'eval:doc.posting_doctype == "Hns Provisional Entry"  '  ,
            options: get_naming_series_options_a()
        },     

        
            {
    			"fieldname": "final_posting_conf",
    			label: "YES : for Final Posting Confirmation",
    			"fieldtype": "Data",
    			"depends_on": 'eval:doc.post_to_journal == "1"  '  ,
    			default : "",
	        }, 

        {
            fieldname: "btn_execute",
            label: "<b>Execute</b>",
            fieldtype: "Button",
            click: async function() {
                frappe.query_report.refresh();
            },
            hidden : frappe.query_report.report_doc.prepared_report,
        }, 

	        
//---
            
            
	],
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


    	hns.report.report_choice(report,"filt_repo_choice")
    	hns.report.add_marquee("ATTENTION : Note: If you see no data in Last screen i.e. before Final YES then remove this report entry in Hns Report Choice and when it re-generated you will see the data \
    	    <br> => Posting check is provided for Journal Entry only. \
    	    <br> => Provisional entry will not block repeated posting. \
    	    <br> => Supplier TDS Posting against interest incorporated. \
    	    <br> => custom_int_rate field must be avalable in Customer,Supplier,Employe or Account master if we select Rate from master, please check. \
    	    ")  
    	hns.report.report_choice(report,"filt_repo_type")
        const filters = [
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'from_date', message: 'From Date' },
            { fieldname: 'to_date', message: 'To date' },
            { fieldname: 'paidrate', message: 'Interest Rate Paid' },
            { fieldname: 'recrate', message: 'Interest Rate Receive'},
            { fieldname: 'rate_from_master', message: 'Rate From Master'},
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'days_incl_ldt', message: 'Days Include last date' },
            { fieldname: 'year_days', message:'Year Days'},
            { fieldname: 'filt_type', message:'Type'},
            { fieldname: 'account_grp', message:'Group'},
            { fieldname: 'filt_account', message:'Account/ Party/ Employee'},
            { fieldname: 'filt_against_account', message:'Exclude Against A/c'},
            { fieldname: 'post_to_journal_options', message:'Post to Journal Options'},
            { fieldname: 'int_account', message:'Provide Interest Account'},
            { fieldname: 'post_type', message:'Type'},
            { fieldname: 'posting_date', message:'Posting Date'},
            { fieldname: 'posting_doctype', message:'Posting Doctype'},
            { fieldname: 'posting_series', message:'Posting Voucher Seriesś'},
            { fieldname: 'posting_series_a', message:'Voucher Seriesś'},
            { fieldname: 'Voucher Seriesś', message:'final_posting_conf'},
            { fieldname: 'final_posting_conf', message:'YES : for Final Posting Confirmation'},    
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
    },
    };    
        
        function get_naming_series_options() {
                let options = [];
                frappe.db
                        .get_list("Journal Entry", { fields: ["distinct naming_series"] ,limit:500})
                        .then((res) => {
                                res.forEach((r) => {
                                        options.push(r.naming_series);
                                });
                        });
                return options;
        }
        function get_naming_series_options_a() {
                let options_a = [];
                frappe.db
                        .get_list("Hns Provisional Entry", { fields: ["distinct naming_series"] ,limit:500})
                        .then((res) => {
                                res.forEach((r) => {
                                        options_a.push(r.naming_series);
                                });
                        });
                return options_a;
        }


