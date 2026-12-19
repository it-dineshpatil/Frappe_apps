// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt
var mcol = 0;
var mfld = "";
frappe.query_reports["Account - DynaRep"] = {
	"filters": [
	     {
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": frappe.defaults.get_user_default("Company"),
			reqd : 1,
	    },
        {
            fieldname: "filt_mode",
            label: "Report Type",
            fieldtype: "Select",
            options: ["","Balance Sheet","Trading","Profit and Loss"],
            default: "Balance Sheet"
        },


    	//=================================================================================================
        
    	{
            fieldname: "filt_status",
            label: "Select Status",
            fieldtype: "Select",
            options: ["Active","Frozen","Disabled"],
            default: "Active",
        },

        {
            fieldname: "filt_repo_choice",
            label: "Select Report Choice",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            default : "Account List",
        },  

        {
            fieldname: "show_add_filters",
            label: "Show Additional Filters",
            fieldtype: "Check",
            "default": 0,
        },
 	    {
            fieldname: "filt_fdat",
            label: "Create From Date",
            fieldtype: "Date",
            options: "",
            //default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
            default: "2000-01-01",
            depends_on: 'eval:doc.show_add_filters==1 '  , 
        },
 	    {
            fieldname: "filt_tdat",
            label: "Create To Date",
            fieldtype: "Date",
            options: "",
            default: frappe.datetime.get_today(),
            depends_on: 'eval:doc.show_add_filters==1 '  , 
        },
        
    //======================================================
        {
        fieldname: "filt_root_type",
        label: "Group Type",
        fieldtype: "MultiSelectList",
        options: ["ASSET","EXPENSE","INCOME","LIABILITY"],    
        //depends_on: 'eval:doc.filt_mode=="GL Account"',
        depends_on: 'eval:doc.show_add_filters==1 '  , 
        }, 

        {
            fieldname: "filt_parent_account",
            label: "Group Type",
            fieldtype: "Link",
            options: "Account",
            depends_on: 'eval:doc.show_add_filters==1 '  , 
            default: "",
              "get_query": function() {
            		return  {"filters" : {
                      "company"  : frappe.query_report.get_filter_value("company"),
                      "is_group" : 1,
                                          
                    }
            	};
            	}
        },
        {
            fieldname: "filt_execute",
            label: "Execute Report",
            fieldtype: "Check",
            default: 0,
            reqd : 1,
            //depends_on: 'eval:doc.new_value||doc.new_value_user_defined ' ,
        },         
        //============================================================================================
/*        
        {
            fieldname: "Info",
            label: "Notes",
            fieldtype: "Small Text",
            default: "Using Setting button we can add filter, field and many more controls over this report...!  ",
            depends_on: 'eval:doc.show_add_filters==1 '  , 
        }, 
        
		{
            fieldname: "Info1",
            label: "Notes-A",
            fieldtype: "Small Text",
            default: "ATTENTION : 1] This report is under development...! 2] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  ",
        },   
*/        
        //========================================================================================
//===============================        
	],
    onload: function (report) {
    	hns.report.add_marquee("ATTENTION : 1] This report is under development...! 2] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  ")
    
    	hns.report.report_choice(report,"filt_repo_choice")
        const filters = [
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'filt_mode', message: 'Report Type' },
            { fieldname: 'filt_status', message: 'Select Status' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_tdat', message: 'Group Date' },
            { fieldname: 'filt_parent_account', message: 'Group Type' },
            { fieldname: 'Info', message: 'Notes' },
            { fieldname: 'filt_tdat', message :'Create To Date'},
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

