// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Customer Timeline Report - DynaRep"] = {
	"filters": [
    	     {
    		    fieldname: "company",
        		    label: "Company",
    		    fieldtype: "MultiSelectList",
                options: "Company",
                get_data: function(txt) {
                    return frappe.db.get_link_options('Company',txt);
                    },
    		},
      
            {
                fieldname: "filt_cust",
                label: "Customer",
                //fieldtype: "MultiSelectList",
                fieldtype: "Link",
                options: "Customer",
    			//"get_data": function(txt) {
    			//	return frappe.db.get_link_options("Customer", txt,{})
    			//},            
                //depends_on: 'eval:doc.filt_mode=="Customer" ', 
                default: "",
            },
            {
                fieldname: "filt_hns_party_grp",
                label: "Hns Customer Group",
                fieldtype: "Link",
                options: "Hns Party Group",
                default: "",
            },            
            //-----------------------------------------------------------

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
    
        	//=================================================================================================
        	/*
        	{
                fieldname: "filt_doc_status",
                label: "Select Doc Status",
                fieldtype: "Select",
                options: ["","Submitted","Cancelled"],
                default: "Submitted",
            },
            */
    
    
    //===============================    
    /*
            {
    			"fieldname": "filt_item",
    			"label": __("Item"),
    			"fieldtype": "MultiSelectList",
    			"options": "Item",
    			"get_data": function(txt) {
    				return frappe.db.get_link_options("Item", txt)
    			},
    			hidden:1,
    	    },
    	*/    
            {
                fieldname: "filt_repo_choice",
                label: "Select Report Choice",
                fieldtype: "Autocomplete",
                default: "Customer Timeline",
                options: hns.report.get_report_choice_options(),
                reqd: 1,
            }, 
            
        {
            fieldname: "filt_view_qry",
            label: "View Query",
            fieldtype: "Check",
            default: "0",
            hidden: !frappe.user.has_role("System Manager")
        },            
    //-------------------------------------------------------------------------------------
    /*
            {
                fieldname: "show_add_oth_filters",
                label: "Show Additional Filters",
                fieldtype: "Check",
                "default": 0,
            },
    //===
            {
                fieldname: "show_add_filters",
                label: "Show Hns Dim Filters",
                fieldtype: "Check",
                "default": 0,
            },
      
            {
                fieldname: "filt_custom_hns_dim_sales_order",
                label: "Sales Order No.",
                fieldtype: "MultiSelectList",
                options: "Sales Order",    
                  get_data: function(txt) {
                    return frappe.db.get_link_options('Sales Order',txt,{});
                    },
                depends_on: 'eval:doc.show_add_filters==1 '  ,    
            },
    
             {
                fieldname: "filt_custom_hns_dim_account",
                label: "Account micro Dimension",
                fieldtype: "MultiSelectList",
                options: "Hns Dim Account Master",    
                  get_data: function(txt) {
                    return frappe.db.get_link_options('Hns Dim Account Master',txt,{'disable':0});
                    },
                depends_on: 'eval:doc.show_add_filters==1 '  ,    
            },
             {
                fieldname: "filt_custom_hns_dim_employee",
                label: "Employee micro Dimension ",
                fieldtype: "MultiSelectList",
                options: "Hns Dim Employee Master",    
                  get_data: function(txt) {
                    return frappe.db.get_link_options('Hns Dim Employee Master',txt,{'disable':0});
                    },
                depends_on: 'eval:doc.show_add_filters==1 '  ,    
            },    
             {
                fieldname: "filt_custom_hns_dim_premise",
                label: "Premise micro Dimension",
                fieldtype: "MultiSelectList",
                options: "Hns Dim Premise Master",    
                  get_data: function(txt) {
                    return frappe.db.get_link_options('Hns Dim Premise Master',txt,{'disable':0});
                    },
                depends_on: 'eval:doc.show_add_filters==1 '  ,    
            },  
             {
                fieldname: "filt_custom_hns_dim_vehicle",
                label: "Vehicle micro Dimension",
                fieldtype: "MultiSelectList",
                options: "Hns Dim Vehicle Master",    
                  get_data: function(txt) {
                    return frappe.db.get_link_options('Hns Dim Vehicle Master',txt,{'disable':0});
                    },
                depends_on: 'eval:doc.show_add_filters==1 '  ,    
            }, 
             {
                fieldname: "filt_custom_hns_dim_department",
                label: "Department micro Dimension",
                fieldtype: "MultiSelectList",
                options: "Hns Dim Department Master",    
                  get_data: function(txt) {
                    return frappe.db.get_link_options('Hns Dim Department Master',txt,{'disable':0});
                    },
                depends_on: 'eval:doc.show_add_filters==1 '  ,    
            },
        */    

    //===============================        
    	],
    	onload: function (report) {
        	hns.report.report_choice(report,"filt_repo_choice")
        	hns.report.add_marquee("ATTENTION : In case no report choice in Select Report choice then use : \
        	    <b> Date Wise Timeline </b> or <b> Customer Timeline </b> Document Wise Timeline </b> or <b> Item Wise Timeline </b> or <b> Item  Wise Date Wise Timeline </b> \
        	<br>2] Always use Ctrl+F5 to refresh screen in case Report filter option selection list does not open  \
    		3] Admin User Alert...<b>View Query</b> option provided to get info on doctype alias name and other debug works.... 			 ")    	
        
        //---
            let company = frappe.defaults.get_user_default("company");
                if (company) {
                    report.set_filter_value("company", [company]);
                }
        //===
        
        const filters = [
                    { fieldname: 'company', message: 'Company' },
                    { fieldname: 'filt_cust', message: 'Customer' },
                    { fieldname: 'filt_hns_party_grp', message: 'Hns Party Group' },
                    
                    { fieldname: 'filt_fdat', message: 'From Datee' },
                    { fieldname: 'filt_tdat', message: 'To Date' },
                    { fieldname: 'filt_doc_status', message:'Select Doc Status'},
                    { fieldname: 'filt_repo_choice', message:'Select Report Choice'},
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
    
    
    