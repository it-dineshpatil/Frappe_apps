// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt
var mcol = 0;
var mfld = "";
frappe.query_reports["Lead - DynaRep"] = {
	"filters": [
        {
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": frappe.defaults.get_user_default("Company")
	    },
	    {
            fieldname: "filt_fdat",
            label: "From Date",
            fieldtype: "Date",
            options: "",
            default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
        },
        {
            fieldname: "filt_tdat",
            label: "To Date",
            fieldtype: "Date",
            options: "",
            default: frappe.datetime.get_today()
        },	 
    
	    //=======================================================================================
	    /*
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
            default: frappe.datetime.get_today()
        },
        {
			"fieldname": "customer",
			"label": __("Customer"),
			"fieldtype": "MultiSelectList",
			"options": "Customer",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Customer", txt)
			}
	    },
	    {
			"fieldname": "quality",
			"label": __("Quality"),
			"fieldtype": "MultiSelectList",
			"options": "Quality Master",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Quality Master", txt)
			}
	    },
	   
	    {
			"fieldname": "master",
			"label": __("Master"),
			"fieldtype": "MultiSelectList",
			"options": "Employee",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Employee", txt)
			}
	    },
	    {
            fieldname: "lotstatus",
            label: "LotStatus",
            fieldtype: "Select",
            options: ["","Pending","Completed"],
            default: ""
            
        },
        {
            fieldname: "pending",
            label: "Sales Order Pending",
            fieldtype: "Select",
            options: ["","Pending","Completed"],
            default: ""
            
        },
        {
            fieldname: "balpcs",
            label: "BalPcs",
            fieldtype: "Data"

        },
        {
            fieldname: "days",
            label: "From_Days",
            fieldtype: "Data"

        },
        {
            fieldname: "days1",
            label: "To_Days",
            fieldtype: "Data"

        },
        {
            fieldname: "lotstage",
            label: "LotStage",
            fieldtype: "Select",
            options:["","Part","Full"],
            default: " "

        },
        {
            fieldname: "show_add_filters",
            label: "Show Additional Options",
            fieldtype: "Check",
            "default": 0,
        },
    	{
			"fieldname": "document_no",
			"label": __("Document No"),
			"fieldtype": "Data"
			
    	},
    	*/
    	//=================================================================================================
    	{
            fieldname: "filt_repo_type",
            label: "Select Report Type",
            fieldtype: "Select",
            options: ["Date Wise"],
            default: "Date Wise",
        },
        {
            fieldname: "filt_repo_choice",
            label: "Select Report Choice",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            //reqd: 1,
        },
        //===NEW
        {
            fieldname: "show_add_filters",
            label: "Show Additional Options",
            fieldtype: "Check",
            "default": 0,
        },
		{
            fieldname: "filt_status",
            label: "Status",
            fieldtype: "Select",
            "default": "Lead",
            options : ["","Lead","Open","Replied","Opportunity","Quotation","Lost Quotation","Interested","Converted","Do Not Contact","Client","Channel Partner","Consultant"],
            depends_on: 'eval:doc.show_add_filters==1 '        
        },        
		{
            fieldname: "filt_request_type",
            label: "Request Type",
            fieldtype: "Select",
            "default": "",
            options : ["","Product Enquiry","Request for Information","Suggestions","Other"],
            depends_on: 'eval:doc.show_add_filters==1 '        
        },  
		{
            fieldname: "filt_no_of_employees",
            label: "Employee Strength",
            fieldtype: "Select",
            "default": "",
            options : ["","1-10","11-50","51-200","201-500","501-1000","1000+"],
            depends_on: 'eval:doc.show_add_filters==1 '        
        }, 
        //===
        {
			"fieldname": "filt_territory",
			"label": __("Territory"),
			"fieldtype": "MultiSelectList",
			"options": "Territory",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Territory", txt)
			},
			depends_on: 'eval:doc.show_add_filters==1 '    
	    },        
        {
			"fieldname": "filt_country",
			"label": __("Country"),
			"fieldtype": "MultiSelectList",
			"options": "Country",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Country", txt)
			},
			depends_on: 'eval:doc.show_add_filters==1 '    
	    },        
        {
			"fieldname": "filt_campaign_name",
			"label": __("Campaign Name"),
			"fieldtype": "MultiSelectList",
			"options": "Campaign",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Campaign", txt)
			},
			depends_on: 'eval:doc.show_add_filters==1 '    
	    },        
        {
			"fieldname": "filt_industry",
			"label": __("Industry Type"),
			"fieldtype": "MultiSelectList",
			"options": "Industry Type",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Industry Type", txt)
			},
			depends_on: 'eval:doc.show_add_filters==1 '    
	    },        
        {
			"fieldname": "filt_source",
			"label": __("Lead Source"),
			"fieldtype": "MultiSelectList",
			"options": "Lead Source",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Lead Source", txt)
			},
			depends_on: 'eval:doc.show_add_filters==1 '    
	    },        
        //===
 		{
            fieldname: "filt_job_title",
            label: "Job Title",
            fieldtype: "Data",
            depends_on: 'eval:doc.show_add_filters==1 '        
        },
 		{
            fieldname: "filt_city",
            label: "City",
            fieldtype: "Data",
            depends_on: 'eval:doc.show_add_filters==1 '        
        },    
 		{
            fieldname: "filt_state",
            label: "State",
            fieldtype: "Data",
            depends_on: 'eval:doc.show_add_filters==1 '        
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
*/         
        //========================================================================================        
        //===
        
	],
	// onload: function (report) {
    // 	hns.report.report_choice(report,"filt_repo_choice")
    // 	hns.report.add_marquee("=>Using Setting button we can add filter, field and many more controls over this report...!  \
    // 	<br>=>ATTENTION : 1] Always use Ctrl+F5 to refresh screen in case Report Type selection list does not open   ")
    // }, 
    // formatter:function(value, row, column, data, default_formatter){
    //     return hns.report.default_formatter(value, row, column, data, default_formatter);
    // }
    onload: function (report) {
    	hns.report.add_marquee("ATTENTION : 1] This report is under development...! 2] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  ")
    

    	hns.report.report_choice(report,"filt_repo_type")
        const filters = [
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_status', message: 'Select Status' },
            { fieldname: 'filt_request_type', message: 'Select Request Type'},
            { fieldname: 'filt_no_of_employees', message: 'Select Employee Strength'},
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_repo_type', message: 'Select Report Type' },
            { fieldname: 'filt_territory', message:'Select Territory'},
            { fieldname: 'filt_country', message:'Select Country'},
            { fieldname: 'filt_campaign_name', message:'Select Campaign Name'},
            { fieldname: 'filt_industry', message:'Industry Type'},
            { fieldname: 'filt_source', message:'Lead Source'},
            { fieldname: 'filt_job_title', message:'Job Title'},
            { fieldname: 'filt_city', message:'Select City'},
            { fieldname: 'filt_state', message:'Select state'},
          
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



