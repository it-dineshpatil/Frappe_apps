// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt
var mcol = 0;
var mfld = "";
frappe.query_reports["Payment Entry - DynaRep"] = {
	"filters": [
	     {
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": frappe.defaults.get_user_default("Company")
	    },
        {
            fieldname: "filt_mode",
            label: "Filter Mode",
            fieldtype: "Select",
            options: ["Bank Account","Customer","Supplier","Employee"],
            default: "Bank Account"
        },
        /*
        {
            fieldname: "filt_Account_Type",
            label: "GL Account Type",
            fieldtype: "MultiSelectList",
            options: ["ASSET","EXPENSE","INCOME","LIABILITY"],    
            depends_on: 'eval:doc.filt_mode=="GL Account"',
        },          
        
        {
            fieldname: "filt_account",
            label: "GL Account",
            fieldtype: "Link",
            options: "Account",
            depends_on: 'eval:doc.filt_mode=="GL Account"',
            default: "",
              "get_query": function() {
                //ac_grp: frappe.get_list("Account",fields=["distinct parent_account"],filters={"is_group=0"},pluck="parent_account")
                let ac_grp = [];
            	frappe.db
            		.get_list("Account", { filters: { is_group: 0 }, fields: ["distinct parent_account"] })
            		.then((res) => {
            			res.forEach((r) => {
            				ac_grp.push(r.parent_account);
            			});
            		return  {"filters" : {
                      "company"  : frappe.query_report.get_filter_value("company"),
                      "is_group" : 1,
                      "name": ["in",ac_grp]
                    }
                    };
            	});
            	
                
              }
        },
 */
 
        {
            fieldname: "filt_account",
            label: "Cash/Bank Account",
            fieldtype: "Link",
            options: "Account",
            depends_on: 'eval:doc.filt_mode=="Bank Account"',
            default: "",
              "get_query": function() {
            		return  {"filters" : {
                      "company"  : frappe.query_report.get_filter_value("company"),
                      "is_group" : 0,"account_type":["in",["Bank","Cash"]],
                                          
                    }
            	};
            	}
            	
                
              
        },
        //-----------------------------------------------------------
        {
            fieldname: "filt_cust",
            label: "Customer",
            fieldtype: "Link",
            options: "Customer",
            depends_on: 'eval:doc.filt_mode=="Customer"',
            default: "",
        },
        //-----------------------------------------------------------
        {
            fieldname: "filt_supp",
            label: "Supplier",
            fieldtype: "Link",
            options: "Supplier",
            depends_on: 'eval:doc.filt_mode=="Supplier"',
            default: "",
        },        
        //-----------------------------------------------------------
        {
            fieldname: "filt_emp",
            label: "Employee",
            fieldtype: "Link",
            options: "Employee",
            depends_on: 'eval:doc.filt_mode=="Employee"'        
        },
        //-----------------------------------------------------------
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
        
    	{
            fieldname: "filt_doc_status",
            label: "Select Doc Status",
            fieldtype: "Select",
            options: ["Submitted+Draft","Submitted","Cancelled"],
            default: "Submitted",
        },



//===============================     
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
        {
            fieldname: "filt_repo_choice",
            label: "Select Report Choice",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            //reqd: 1,
        },    
        {
            fieldname: "show_add_filters",
            label: "Show Additional Filters",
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
            fieldname: "show_analytical_filters",
            label: "Show Analytical Filters",
            fieldtype: "Check",
            "default": 0,
            depends_on: 'eval:doc.show_add_filters==1 '  ,    
        },
         {
            fieldname: "filt_custom_hns_dim_account",
            label: "Account micro Dimension",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Account Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Account Master',txt,{});
                },
            depends_on: 'eval:doc.show_analytical_filters==1 '  ,    
        },
         {
            fieldname: "filt_custom_hns_dim_employee",
            label: "Employee micro Dimension ",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Employee Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Employee Master',txt,{});
                },
            depends_on: 'eval:doc.show_analytical_filters==1 '  ,    
        },    
         {
            fieldname: "filt_custom_hns_dim_premise",
            label: "Premise micro Dimension",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Premise Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Premise Master',txt,{});
                },
            depends_on: 'eval:doc.show_analytical_filters==1 '  ,    
        }, 
        
         {
            fieldname: "filt_custom_hns_dim_vehicle",
            label: "Vehicle micro Dimension",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Vehicle Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Vehicle Master',txt,{});
                },
            depends_on: 'eval:doc.show_analytical_filters==1 '  ,    
        }, 
        
         {
            fieldname: "filt_custom_hns_dim_department",
            label: "Department micro Dimension",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Department Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Department Master',txt,{});
                },
            depends_on: 'eval:doc.show_analytical_filters==1 '  ,    
        },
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
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_mode', message: 'Filter Mode' },
            { fieldname: 'filt_account', message: 'Select Bank Account'},
            { fieldname: 'filt_cust', message: 'Select Customer'},
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_repo_type', message: 'Select Report Type' },
            { fieldname: 'filt_supp', message:'Select Supplier'},
            { fieldname: 'filt_emp', message:'Select Country'},
            { fieldname: 'filt_doc_status', message:'Select Doc Status'},
            { fieldname: 'filt_item', message:'Item'},
            { fieldname: 'filt_custom_hns_dim_sales_order', message:'Sales Order No.'},
            { fieldname: 'filt_custom_hns_dim_account', message:'Account micro Dimension'},
            { fieldname: 'filt_custom_hns_dim_employee', message:'Employee micro Dimension'},
            { fieldname: 'filt_custom_hns_dim_premise', message:'Premise micro Dimension'},
            { fieldname: 'filt_custom_hns_dim_vehicle', message:'Vehicle micro Dimension'},
            { fieldname: 'filt_custom_hns_dim_department', message:'Department micro Dimension'},
            { fieldname: 'Info', message:'Notes'},
          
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

