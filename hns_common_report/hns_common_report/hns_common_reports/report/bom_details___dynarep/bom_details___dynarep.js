// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt
var mcol = 0;
var mfld = "";
frappe.query_reports["BOM Details - DynaRep"] = {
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
			"label": __("Item Group"),
			"fieldtype": "MultiSelectList",
			"options": "Item Group",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Item Group", txt)
			},
	    },


    	{
            fieldname: "filt_doc_status",
            label: "Select Doc Status",
            fieldtype: "Select",
            options: ["","Active+Default","Default","Active","Non Active and Non Default","Non Active but Default"],
            default: "Active+Default",
        },



//===============================     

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
  
        //-----------------------------------------------------------
        {
			"fieldname": "filt_item",
			"label": __("Header Item"),
			"fieldtype": "MultiSelectList",
			"options": "Item",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Item", txt)
			},
            depends_on: 'eval:doc.show_add_filters==1 '  , 
	    },
	    
        {
			"fieldname": "filt_ingradient_group",
			"label": __("Ingradient Item Group"),
			"fieldtype": "MultiSelectList",
			"options": "Item Group",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Item Group", txt)
			},
            depends_on: 'eval:doc.show_add_filters==1 '  , 
	    },
        {
			"fieldname": "filt_ingradient_item",
			"label": __("Ingradient Item"),
			"fieldtype": "MultiSelectList",
			"options": "Item",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Item", txt)
			},
            depends_on: 'eval:doc.show_add_filters==1 '  , 
	    },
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
        {
            fieldname: "Info",
            label: "Notes",
            fieldtype: "Small Text",
            default: "Using Setting button we can add filter, field and many more controls over this report...!  ",
            depends_on: 'eval:doc.show_add_filters==1 '  , 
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
            { fieldname: 'filt_mode', message: 'Select Item Group' },
            { fieldname: 'filt_doc_status', message: 'select Doc Status' },
            { fieldname: 'filt_item', message: 'Select Header Item' },
            { fieldname: 'filt_ingradient_group', message: 'Select Ingradient Group' },
            { fieldname: 'filt_ingradient_item', message: 'Select Ingradient Item' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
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



