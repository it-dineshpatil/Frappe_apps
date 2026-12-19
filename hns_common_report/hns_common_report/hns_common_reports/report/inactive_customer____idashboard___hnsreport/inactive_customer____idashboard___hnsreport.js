// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt
frappe.query_reports["Inactive Customer  - iDashBoard - HnsReport"] = {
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
            label: "Select Report Choice",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            default: "Inactive by Sales Invoice",
        }, 

        {
            fieldname: "filt_inactive_days",
            label: "In-active Since (Default 90/ Blank 30)",
            fieldtype: "Int",
            default: 90,
        },        
	    
         {
            fieldname: "filt_city",
            label: "City",
            fieldtype: "MultiSelectList",
            options: get_party_city_options(),
        },

        {
            fieldname: "filt_state",
            label: "State",
            fieldtype: "MultiSelectList",
            options: get_party_state_options(),
        },        
/*	    
         {
            fieldname: "filt_customer",
            label: "Customer",
            fieldtype: "MultiSelectList",
            options: "Customer",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Customer',txt,{});
                },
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
    
    	//=================================================================================================
 
    	{
            fieldname: "filt_doc_type",
            label: "Select Doc Type",
            fieldtype: "Select",
            options: ["Sales Invoice","Sales Debit Note(Rate Adjustment)","Sales Credit Note (Sales Retrn)","Opening Sales Invoice Entry"],
            default: "Sales Invoice",
        },
    	{
            fieldname: "filt_doc_status",
            label: "Select Doc Status",
            fieldtype: "Select",
            options: ["Submitted + Draft","Only Submitted","Cancelled"],
            default: "Submitted + Draft",
        },


//===============================     
        {
			"fieldname": "filt_item",
			"label": __("Item"),
			"fieldtype": "MultiSelectList",
			"options": "Item",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Item", txt)
			}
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
            fieldname: "filt_income_account",
            label: "Income A/c",
            fieldtype: "MultiSelectList",
            options: "Account",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Account',txt,{is_group:0,account_type:"Income Account",company:frappe.query_report.get_filter_value("company")});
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
            label: "Account micro dimention",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Account Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Account Master',txt,{});
                },
            depends_on: 'eval:doc.show_analytical_filters==1 '  ,    
        },
         {
            fieldname: "filt_custom_hns_dim_employee",
            label: "Employee micro dimention ",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Employee Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Employee Master',txt,{});
                },
            depends_on: 'eval:doc.show_analytical_filters==1 '  ,    
        },    
         {
            fieldname: "filt_custom_hns_dim_premise",
            label: "Premise micro dimention",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Employee Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Premise Master',txt,{});
                },
            depends_on: 'eval:doc.show_analytical_filters==1 '  ,    
        },  
         {
            fieldname: "filt_custom_hns_dim_vehicle",
            label: "Vehicle micro dimention",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Vehicle Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Vehicle Master',txt,{});
                },
            depends_on: 'eval:doc.show_analytical_filters==1 '  ,    
        }, 
         {
            fieldname: "filt_custom_hns_dim_department",
            label: "Department micro dimention",
            fieldtype: "MultiSelectList",
            options: "Hns Dim Department Master",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Hns Dim Department Master',txt,{});
                },
            depends_on: 'eval:doc.show_analytical_filters==1 '  ,    
        },
 
*/
//===============================        
	],
	// onload: function (report) {
    // 	hns.report.report_choice(report,"filt_repo_choice")
   	//     hns.report.add_marquee("ATTENTION : 1] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open. 3] In-active Since :Default value = 90 days || in case Blank then auto provided value 30 days...  ")    	
    // },
    // formatter:function(value, row, column, data, default_formatter){
    //     return hns.report.default_formatter(value, row, column, data, default_formatter);
    // }
        onload: function (report) {
    	hns.report.add_marquee("ATTENTION : 1] This report is under development...! 2] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  ")
    

    	hns.report.report_choice(report,"filt_repo_type")
        const filters = [
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'filt_inactive_days', message: 'In-active Since ' },
            { fieldname: 'filt_city', message: 'City' },
            { fieldname: 'filt_state', message: 'Select State' },
            { fieldname: 'filt_repo_choice',message: 'Select Report Choice'}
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

function get_party_city_options() {
	let options = [];
	frappe.db
		.get_list("Address", { fields: ["distinct city"] ,limit:500})
		.then((res) => {
			res.forEach((r) => {
				options.push(r.city);
			});
		});
	return options;
}

function get_party_state_options() {
        let state_options = [];
        frappe.db
                .get_list("Address", { fields: ["distinct state"] ,limit:500})
                .then((res) => {
                        res.forEach((r) => {
                        const d_state = {
                            "label":r.state,
                            "value":r.state
                        };
                        state_options.push(d_state);
                        });
                });
                return state_options;    
        
}