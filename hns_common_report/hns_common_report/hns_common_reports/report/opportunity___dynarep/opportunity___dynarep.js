// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt
var mcol = 0;
var mfld = "";
frappe.query_reports["Opportunity - DynaRep"] = {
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
            default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
        },
        {
            fieldname: "filt_tdat",
            label: "To Date",
            fieldtype: "Date",
            default: frappe.datetime.get_today(),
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
            "default": 0
        },
         {
            fieldname: "filt_opportunity_from",
            label: "Opportunity From",
            fieldtype: "MultiSelectList",
            options: "DocType",    
              get_data: function(txt) {
                return frappe.db.get_link_options('DocType',txt);
                },
             depends_on: 'eval:doc.show_add_filters==1 '               
        },  
        
        {
            fieldname: "filt_opportunity_type",
            label: "Opportunity Type",
            fieldtype: "MultiSelectList",
            options: "Opportunity Type",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Opportunity Type',txt);
                },
             depends_on: 'eval:doc.show_add_filters==1 '               
        },        

           {
            fieldname: "filt_source",
            label: "Lead Source",
            fieldtype: "MultiSelectList",
            options: "Lead Source",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Lead Source',txt);
                },
             depends_on: 'eval:doc.show_add_filters==1 '               
        },        
           {
            fieldname: "filt_opportunity_owner",
            label: "Opportunity Owner",
            fieldtype: "MultiSelectList",
            options: "User",    
              get_data: function(txt) {
                return frappe.db.get_link_options('User',txt);
                },
             depends_on: 'eval:doc.show_add_filters==1 '               
        },        
        {
            fieldname: "filt_sales_stage",
            label: "Sales Stage",
            fieldtype: "MultiSelectList",
            options: "Sales Stage",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Sales Stage',txt);
                },
             depends_on: 'eval:doc.show_add_filters==1 '               
        },        
           {
            fieldname: "filt_industry",
            label: "Industry Type",
            fieldtype: "MultiSelectList",
            options: "Industry Type",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Industry Type',txt);
                },
             depends_on: 'eval:doc.show_add_filters==1 '               
        },        

           {
            fieldname: "filt_territory",
            label: "Territory",
            fieldtype: "MultiSelectList",
            options: "Territory",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Territory',txt);
                },
             depends_on: 'eval:doc.show_add_filters==1 '               
        },        
           {
            fieldname: "filt_market_segment",
            label: "Market Segment",
            fieldtype: "MultiSelectList",
            options: "Market Segment",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Market Segment',txt);
                },
             depends_on: 'eval:doc.show_add_filters==1 '               
        },        
        
		{
            fieldname: "filt_status",
            label: "Status",
            fieldtype: "Select",
            options : ["","Open","Quotation","Converted","Lost","Replied","Closed"],
            depends_on: 'eval:doc.show_add_filters==1 '        
        },  
		{
            fieldname: "filt_no_of_employees",
            label: "No of Eployees",
            fieldtype: "Select",
            options : ["","1-10","11-50","51-200","201-500","501-1000","1000+"],
            depends_on: 'eval:doc.show_add_filters==1 '        
        },  
 		{
            fieldname: "filt_city",
            label: "city",
            fieldtype: "Data",
            depends_on: 'eval:doc.show_add_filters==1 '        
        },         
 		{
            fieldname: "filt_state",
            label: "State",
            fieldtype: "Data",
            depends_on: 'eval:doc.show_add_filters==1 '        
        },               
//===
        {
            fieldname: "filt_execute",
            label: "Execute Report",
            fieldtype: "Check",
            default: 0,
            reqd : 1,
            //depends_on: 'eval:doc.new_value||doc.new_value_user_defined ' ,
        }, 
        //========================================================================================        
//===
	],
    onload: function (report) {

    	hns.report.report_choice(report,"filt_repo_choice")
        const filters = [
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_opportunity_from', message: 'Opportunity From' },
            { fieldname: 'filt_opportunity_type', message: 'Opportunity Type'},
            { fieldname: 'filt_source', message: 'Lead Source'},
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_repo_type', message: 'Select Report Type' },
            { fieldname: 'filt_opportunity_owner', message:'Opportunity Owner'},
            { fieldname: 'filt_sales_stage', message:'Sales Stage'},
            { fieldname: 'filt_industry', message:'Industry Type'},
            { fieldname: 'filt_territory', message:'Territory'},
            { fieldname: 'filt_market_segment', message:'Market Segment'},
            { fieldname: 'filt_status', message:'Status'},
            { fieldname: 'filt_no_of_employees', message:'No of Eployees'},
            { fieldname: 'filt_city', message:'city'},
            { fieldname: 'filt_state', message:'State'},
           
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

