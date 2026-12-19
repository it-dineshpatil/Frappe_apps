// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Doctype Wise Data Entry Monitoring - HnsTools"] = {
	"filters": [
    	    {
    			"fieldname": "company",
    			"label": __("Company"),
    			"fieldtype": "Link",
    			"options": "Company",
    			"default": frappe.defaults.get_user_default("Company")
    	    },
    	{
                fieldname: "filt_repo_choice",
                label: "Select Report",
                fieldtype: "Autocomplete",
                options: hns.report.get_report_choice_options(),
                default: "Creation Date"
        },
/*
            {
                "fieldname": "filt_fdat",
                "label": __("From Date"),
                "fieldtype": "Date",
                 "default": erpnext.utils.get_fiscal_year(frappe.datetime.get_today(),true)[1]
                //"hidden":1
            },
            {
                "fieldname": "filt_tdat",
                "label": __("To Date"),
                "fieldtype": "Date",
                default : frappe.datetime.get_today(),
               // "hidden":1
            },
//---

        {
            fieldname: "filt_mode",
            label: "Filter Mode",
            fieldtype: "Select",
            options: ["GL Account","Customer","Supplier","Employee"],
            default: "Customer"
        },


        {
            fieldname: "filt_gl_account",
            label: "Account",
            fieldtype: "Link",
            options: "Account",
            depends_on: 'eval:doc.filt_repo_choice =="GL Account"',
            default: "",
              "get_query": function() {
                    return  {"filters" : {
                      "company"  : frappe.query_report.get_filter_value("company"),
                      "is_group" : 0,
                                          
                    }
                };
                }
            
        }, 

        {
            fieldname: "filt_cust",
            label: "Customer",
            fieldtype: "Link",
            options: "Customer",
            depends_on: 'eval:doc.filt_repo_choice=="Customer"',
            default: "",
        },

        {
            fieldname: "filt_supp",
            label: "Supplier",
            fieldtype: "Link",
            options: "Supplier",
            depends_on: 'eval:doc.filt_repo_choice=="Supplier"',
            default: "",
        },        

        {
            fieldname: "filt_emp",
            label: "Employee",
            fieldtype: "Link",
            options: "Employee",
            depends_on: 'eval:doc.filt_repo_choice=="Employee"'        
        },

//---   
        {
            fieldname: "filt_rate",
            label: "Interest Rate",
            fieldtype: "Float",
            reqd : 1,
        },
        {
            fieldname: "filt_days",
            label: "Days",
            fieldtype: "Int",
            options: 0,
            reqd: 1,
        },    	

//===================================================================================================================
    	{
            fieldname: "filt_grt_les",
            label: "Greater / Less",
            fieldtype: "Select",
            options : ["Greater","Less"],
            default: "",
        },      
    	{
            fieldname: "filt_limit",
            label: "Limit",
            fieldtype: "Int",
            default: 1,
        },   


//=======================================================================================================================        
*/
	],
    onload: function (report) {
    	hns.report.add_marquee("ATTENTION : 1] If you do not see the list of Select Report then type either <b>Creation Date </b>or <b>Journal Entry Analysis</b>   ...! \
    	    <br> 2] <b> 7days(%)/15days(%)/Total [Draft]</b> base <b>Creation date</b>,<b>Last 5 dates of Entry</b> base <b>Posting/Transaction date</b> \
    	     3] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  ")
    

    	hns.report.report_choice(report,"filt_repo_type")
        const filters = [
            { fieldname: 'company', message: 'Company' },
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



