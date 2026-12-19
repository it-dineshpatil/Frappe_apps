// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt

if (!window.location.hash.includes('#reloaded')) {
  window.location.hash = 'reloaded';
  location.reload();
}

var mcol = 0;
var mfld = "";

frappe.query_reports["Account Monthly Breakup Summary - DynaRep"] = {
	"filters": [
	     {
			"fieldname": "filt_company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": frappe.defaults.get_user_default("Company")
	    },
//---
        {
            fieldname: "filt_period",
            label: "Filter Period",
            fieldtype: "Link",
            options: "Hns Period Master", 
            default : "ytd",
              get_query: function(txt) {
                return frappe.db.get_link_options('Hns Period Master',txt,{name: ['Like','%FY%']});
                //return frappe.db.get_link_options('Hns Period Master',txt,{name: 'FY 25-26'});
                }
        }, 
//---	    
	    {
            fieldname: "filt_fdat",
            label: "From Date",
            fieldtype: "Date",
            options: "",
            "default": erpnext.utils.get_fiscal_year(frappe.datetime.get_today(),true)[1],
            depends_on: 'eval:doc.filt_period==null  ' ,
        },
        {
            fieldname: "filt_tdat",
            label: "To Date",
            fieldtype: "Date",
            options: "",
            default: frappe.datetime.get_today(),
            depends_on: 'eval:doc.filt_period==null  ' ,
        },	

        {
            fieldname: "filt_doctype",
            label: "GL Type",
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
            label: "Account/Party",
            fieldtype: "Dynamic Link",
            options: "filt_doctype" , 
            //reqd: 1,
            "get_query": function() {
                var party_type = frappe.query_report.get_filter_value('filt_doctype');
                if (party_type == 'Account') {
                    return  {"filters" : {
                            "company"  : frappe.query_report.get_filter_value("filt_company"),
                            "is_group" : 0
                        }
                    };
                }
            },
        },

        {
            fieldname: "filt_repo_choice",
            label: "Select Report Choice",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            default: "Account-Party Monthly",
        }, 



//===============================        
	],
	// onload: function (report) {
    // 	hns.report.report_choice(report,"filt_repo_choice")
   	//     hns.report.add_marquee("ATTENTION : 1] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  \
	// 		<br> => If default report group is not visible please got to Setting and just save the report choice...")    	
    // },
    // formatter:function(value, row, column, data, default_formatter){
    //     return hns.report.default_formatter(value, row, column, data, default_formatter);
    // }
    onload: function (report) {
    	hns.report.add_marquee("ATTENTION : 1] In case Pivot then remove tick from a) Remove Zero Row Total b) Remove Zero Column Total     *** 2] This report is under development...!   *** 3] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  ")    

    	hns.report.report_choice(report,"filt_repo_choice")
        const filters = [
            { fieldname: 'filt_company', message: 'Company' },
            { fieldname: 'filt_period', message: 'Select Period' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_doctype', message: 'Select Doctype' },
            { fieldname: 'filt_value', message: 'select Value' },
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            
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

   
};
