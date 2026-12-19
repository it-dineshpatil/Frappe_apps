// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt
var mcol = 0;
var mfld = "";
frappe.query_reports["Customer - DynaRep"] = {
	"filters": [
	     {
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": frappe.defaults.get_user_default("Company")
	    },

        {
			"fieldname": "filt_mode",
			"label": __("Customer Group"),
			"fieldtype": "MultiSelectList",
			"options": "Customer Group",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Customer Group", txt)
			},
	    },

 
    	{
            fieldname: "filt_doc_status",
            label: "Select Doc Status",
            fieldtype: "Select",
            options: ["","Is Frozen","Disabled"],
            default: "",
        },



//===============================     

        {
            fieldname: "filt_repo_choice",
            label: "Select Report Choice",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            default : "Customer List"
        },  
        {
            fieldname: "show_add_filters",
            label: "Show Additional Filters",
            fieldtype: "Check",
            "default": 0,
        },
	    //====================================================================================================
	    {
            fieldname: "filt_fdat",
            label: "From Date",
            fieldtype: "Date",
            options: "",
            default: "2000-01-01",
            depends_on: 'eval:doc.show_add_filters==1 '  , 
        },
        {
            fieldname: "filt_tdat",
            label: "To Date",
            fieldtype: "Date",
            options: "",
            default: frappe.datetime.get_today(),
            depends_on: 'eval:doc.show_add_filters==1 '  , 
        },	 
        //============================================================================================
	    //====================================================================================================        
         {
            fieldname: "show_hns_filters",
            label: "Show Hns Analytical Filters",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '  , 
        },
        {
			"fieldname": "filt_hns_party_group",
			"label": __("Hns Party Group"),
			"fieldtype": "MultiSelectList",
			"options": "Hns Party Group",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Hns Party Group", txt,{'disable':0,'is_customer':1})
			},
            depends_on: 'eval:doc.show_hns_filters==1 '  , 
	    },
        /*
        {
			"fieldname": "filt_hns_activity_level",
			"label": __("Hns Activity Level"),
			"fieldtype": "MultiSelectList",
			"options": "HNS Activity Level",
			"get_data": function(txt) {
				return frappe.db.get_link_options("HNS Activity Level", txt)
			},
            depends_on: 'eval:doc.show_hns_filters==1 '  , 
	    },
        {
			"fieldname": "filt_hns_priority_rating",
			"label": __("Hns Priority Rating"),
			"fieldtype": "MultiSelectList",
			"options": "Hns Priority Rating",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Hns Priority Rating", txt)
			},
            depends_on: 'eval:doc.show_hns_filters==1 '  , 
	    },
	    */
        {
			"fieldname": "filt_hns_party_size",
			"label": __("Hns Party Size"),
			"fieldtype": "MultiSelectList",
			"options": "Hns Party Size",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Hns Party Size", txt,{'disable':0})
			},
            depends_on: 'eval:doc.show_hns_filters==1 '  , 
	    },
        {
			"fieldname": "filt_hns_state",
			"label": __("Hns State"),
			"fieldtype": "MultiSelectList",
			"options": "Hns State Master",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Hns State Master", txt,{'disable':0})
			},
            depends_on: 'eval:doc.show_hns_filters==1 '  , 
	    },
        {
			"fieldname": "filt_hns_city",
			"label": __("Hns City"),
			"fieldtype": "MultiSelectList",
			"options": "City Master",
			"get_data": function(txt) {
			    const stat_filt=frappe.query_report.get_filter_value('filt_hns_state')
				return frappe.db.get_link_options("City Master", txt,{'state':["in",stat_filt]})
			},
            depends_on: 'eval:doc.show_hns_filters==1 '  , 
	    },
        {
			"fieldname": "filt_hns_account_size",
			"label": __("Hns Account Size"),
			"fieldtype": "MultiSelectList",
			"options": "Hns Account Size",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Hns Account Size", txt,{'disable':0})
			},
            depends_on: 'eval:doc.show_hns_filters==1 '  , 
	    },
	    /*
        {
			"fieldname": "filt_market_segment",
			"label": __("Hns Market Segment"),
			"fieldtype": "MultiSelectList",
			"options": "Market Segment",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Market Segment", txt)
			},
            depends_on: 'eval:doc.show_hns_filters==1 '  , 
	    },
        {
			"fieldname": "filt_industry",
			"label": __("Hns Industry"),
			"fieldtype": "MultiSelectList",
			"options": "Industry Type",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Industry Type", txt)
			},
            depends_on: 'eval:doc.show_hns_filters==1 '  , 
	    },
	    */
        {
			"fieldname": "filt_hns_dim_account",
			"label": __("Hns Account Dimension"),
			"fieldtype": "MultiSelectList",
			"options": "Hns Dim Account Master",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Hns Dim Account Master", txt,{'disable':0})
			},
            depends_on: 'eval:doc.show_hns_filters==1 '  , 
	    },
        {
			"fieldname": "filt_hns_dim_employee",
			"label": __("Hns Employee Dimension"),
			"fieldtype": "MultiSelectList",
			"options": "Hns Dim Employee Master",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Hns Dim Employee Master", txt,{'disable':0})
			},
            depends_on: 'eval:doc.show_hns_filters==1 '  , 
	    },
        {
			"fieldname": "filt_hns_dim_department",
			"label": __("Hns Department Dimension"),
			"fieldtype": "MultiSelectList",
			"options": "Hns Dim Department Master",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Hns Dim Department Master", txt,{'disable':0})
			},
            depends_on: 'eval:doc.show_hns_filters==1 '  , 
	    },
        {
			"fieldname": "filt_hns_dim_vehicle",
			"label": __("Hns Vehicle Dimension"),
			"fieldtype": "MultiSelectList",
			"options": "Hns Dim Vehicle Master",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Hns Dim Vehicle Master", txt,{'disable':0})
			},
            depends_on: 'eval:doc.show_hns_filters==1 '  , 
	    }, 
        {
			"fieldname": "filt_hns_dim_premise",
			"label": __("Hns Premise Dimension"),
			"fieldtype": "MultiSelectList",
			"options": "Hns Dim Premise Master",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Hns Dim Premise Master", txt,{'disable':0})
			},
            depends_on: 'eval:doc.show_hns_filters==1 '  , 
	    }, 
  

//===============================  
        {
            fieldname: "filt_execute",
            label: "Execute Report",
            fieldtype: "Check",
            default: 0,
            reqd : 1,
            //depends_on: 'eval:doc.new_value||doc.new_value_user_defined ' ,
        }, 
//===============================        
	],
	onload: function (report) {
    	hns.report.add_marquee("ATTENTION : 1] This report is under development...! 2] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  ")
    
    	hns.report.report_choice(report,"filt_repo_choice")
        const filters = [
            { fieldname: 'company', message: 'Company' },
			{ fieldname: 'filt_mode', message: 'Select Mode' },
			{ fieldname: 'filt_doc_status', message: 'Select Doc Status' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_hns_party_group', message: 'Hns Party Group' },
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_hns_party_size', message: 'Hns Party Size' },
			{ fieldname: 'filt_hns_state', message: 'Hns State' },
			{ fieldname: 'filt_hns_city', message: 'Hns City' },
			{ fieldname: 'filt_hns_account_size', message: 'Hns Account Size' },
			{ fieldname: 'filt_hns_dim_account', message: 'Hns Account Dimension' },
			{ fieldname: 'filt_hns_dim_employee', message: 'Hns Employee Dimension' },
			{ fieldname: 'filt_hns_dim_department', message: 'Hns Department Dimension' },
			{ fieldname: 'filt_hns_dim_vehicle', message: 'Hns Vehicle Dimension' },
			{ fieldname: 'filt_hns_dim_premise', message: 'Hns Premise Dimension' },
            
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






