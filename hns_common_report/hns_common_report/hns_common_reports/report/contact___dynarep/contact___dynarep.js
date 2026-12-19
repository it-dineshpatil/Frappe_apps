// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt
var mcol = 0;
var mfld = "";
frappe.query_reports["Contact - DynaRep"] = {
	"filters": [
	    {
            fieldname: "filt_fdat",
            label: "From Date",
            fieldtype: "Date",
            
        },
        {
            fieldname: "filt_tdat",
            label: "To Date",
            fieldtype: "Date",
            
        },	 
    
	    //=======================================================================================
	    /*
	    {
            fieldname: "from_date",
            label: "From Date",
            fieldtype: "Date",
            
        },
        {
            fieldname: "to_date",
            label: "To Date",
            fieldtype: "Date",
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
            options: ["","Passive","Open","Replied"],
            depends_on: 'eval:doc.show_add_filters==1 ' 
        },       
        //============================================================================================
        
        {
            fieldname: "filt_execute",
            label: "Execute Report",
            fieldtype: "Check",
            default: 0,
            reqd : 1,
            //depends_on: 'eval:doc.new_value||doc.new_value_user_defined ' ,
        },   
        //========================================================================================        
	],
    onload: function (report) {
    	hns.report.add_marquee("ATTENTION : 1] This report is under development...! 2] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  ")
    

    	hns.report.report_choice(report,"filt_repo_type")
        const filters = [
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_status', message: 'Select Status' },
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_repo_type', message: 'Report Type' },
            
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






