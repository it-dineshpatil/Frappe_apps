// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt

if (!window.location.hash.includes('#reloaded')) {
    window.location.hash = 'reloaded';
    location.reload();
  }

var mcol = 0;
var mfld = "";
frappe.query_reports["Account Confirmation - DynaRep Dom Tex Trade"] = {
	"filters": [
	    {
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			 reqd: 1,
             default: frappe.defaults.get_user_default('company')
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
            default: new Date()
        },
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
                        "name" : ["in", ["Account","Customer","Supplier"]] 
                        }]
                }
            
            }
            
            
        },
        {
            fieldname: "filt_value",
            label: "Filter Value",
            fieldtype: "Dynamic Link",
            options: "filt_doctype" , 
            reqd: 1,

              "get_query": function() {
                var party_type = frappe.query_report.get_filter_value('filt_doctype');
                if (party_type == 'Account') {
                return  {"filters" : {
                  "company"  : frappe.query_report.get_filter_value("company"),
                  "is_group" : 0
                  }
                };
                }
              }
        },
        
        {
            fieldname: "filt_balance_in_separate_line",
            label: "Closing balance in separate line",
            fieldtype: "Check",
            "default": 1,
            //depends_on: 'eval:doc.show_add_filters==1 '        
        },        
        
        {
            fieldname: "filt_repo_choice",
            label: "Select Grouping For Chart",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            default : "Register Report",
           
        },
        {
            fieldname: "filt_execute",
            label: "Execute Report",
            fieldtype: "Check",
            default: 0,
            reqd : 1,
            //depends_on: 'eval:doc.new_value||doc.new_value_user_defined ' ,
        },        
	],
	onload: function (report) {
    	hns.report.report_choice(report,"filt_repo_choice")
    },
    formatter:function(value, row, column, data, default_formatter){
        return hns.report.default_formatter(value, row, column, data, default_formatter);
    }

};