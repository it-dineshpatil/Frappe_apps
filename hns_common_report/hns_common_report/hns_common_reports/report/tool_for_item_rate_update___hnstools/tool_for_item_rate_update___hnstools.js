// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Tool for Item Rate update - HnsTools"] = {
	"filters": [
        {
            fieldname: "filt_company",
            label: "Filter Company",
            fieldtype: "Link",
            options: "Company",
            "default": frappe.defaults.get_user_default("Company"),
        },

        {
            fieldname: "filt_fdat",
            label: "Filter From Date",
            fieldtype: "Date",
			"default": frappe.defaults.get_user_default("year_start_date"),
            depends_on: 'eval:doc.filt_period==null  '         
        },
        {
            fieldname: "filt_tdat",
            label: "Filter Upto Date",
            fieldtype: "Date",
            "default": frappe.datetime.get_today(),
            depends_on: 'eval:doc.filt_period==null  '         
        },
        {
			"fieldname": "item_group",
			label: "Item Group",
			"fieldtype": "MultiSelectList",
			"options": "Item Group",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Item Group", txt)
			}
	    },   
//---11/05/26
        {
			"fieldname": "hns_group",
			label: "Hns Group",
			"fieldtype": "MultiSelectList",
			"options": "Hns Item Group",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Hns Item Group", txt)
			}
	    },
        {
			"fieldname": "hns_subgroup",
			label: "Hns Sub-Group",
			"fieldtype": "MultiSelectList",
			"options": "Hns Item Subgroup",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Hns Item Subgroup", txt)
			}
	    },	  
        {
			"fieldname": "hns_category",
			label: "Hns Category",
			"fieldtype": "MultiSelectList",
			"options": "Hns Item Category",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Hns Item Category", txt)
			}
	    },
	    
//===
	    
	    
/*
        {
            fieldname: "filt_chart_group_by",
            label: "Select Type",
            fieldtype: "Autocomplete",
            //reqd:1,
            options: hns.report.get_report_choice_options()
        },

//--- START 08/09/2025
        {
            fieldname: "filt_hns_group",
            label: "Hns Group",
            fieldtype: "Link",
            options: "Hns Item Group",
            //default: "",
            depends_on: 'eval:doc.filt_chart_group_by =="B - Tool to Mark-up the Rate"',
        },
         
        {
            fieldname: "filt_hns_subgroup",
            label: "Hns SubGroup",
            fieldtype: "Link",
            options: "Hns Item Subgroup",
            default: "",
            depends_on: 'eval:doc.filt_chart_group_by =="B - Tool to Mark-up the Rate"',
        },    
        {
            fieldname: "filt_hns_itemcategory",
            label: "Hns Item Category",
            fieldtype: "Link",
            options: "Hns Item Category",
            default: "",
            depends_on: 'eval:doc.filt_chart_group_by =="B - Tool to Mark-up the Rate"',
        }, 
*/
        {
            fieldname: "filt_chart_group_by",
            label: "Select Type",
            fieldtype: "Select",
            options: ["Step-1 Update Avg - Purchase Rate and Net Purchase Rate",
                        "Step-2 Update Avg - Sale Rate and Net Sale Rate",
                    "___________________________________",
                    "Step-3 Upate Avg - Cost and Net Cost",
                    "====================================",
                    "B - Tool to Mark-up the Rate",
                    ],
            default: ""
        },        
    	{
            fieldname: "filt_markup_percent",
            label: "Markup % ",
            fieldtype: "Float",
            //default: '0.01',
            depends_on: 'eval:doc.filt_chart_group_by =="B - Tool to Mark-up the Rate"',
            
        },  
    	{
            fieldname: "filt_markup_field",
            label: "Markup Rate Field ",
            fieldtype: "Select",
            depends_on: 'eval:doc.filt_chart_group_by =="B - Tool to Mark-up the Rate"',
            options : ["Hns Avg Net Sale Rate","Hns Avg Sale Rate","Hns Avg Net Purchase Rate",
                        "Hns Avg Purchase Rate","Hns Avg Cost","Hns Avg Net Cost"],
            default: "0.00",
        },  
        
//--- END 08/09/2025    
        {
			"fieldname": "exclude_item",
			label: "Exclude Item",
			"fieldtype": "MultiSelectList",
			"options": "Item",
			depends_on: 'eval:doc.filt_chart_group_by =="B - Tool to Mark-up the Rate"',
			"get_data": function(txt) {
				return frappe.db.get_link_options("Item", txt)
			}
	    },

        {
            fieldname: "only_zero_rate",
            label: "Only Zero Rate to update",
            fieldtype: "Check",
            default: 0,
            depends_on: 'eval:doc.filt_chart_group_by != "B - Tool to Mark-up the Rate"',
        },
        {
            fieldname: "only_from_purchase",
            label: "From purchase only rates",
            fieldtype: "Check",
            default: 1,
            depends_on: 'eval:doc.filt_chart_group_by == "Step-1 Update Avg - Purchase Rate and Net Purchase Rate"',
        },         
        {
            fieldname: "save_data",
            label: "Update Rates in Item Master",
            fieldtype: "Check",
            default: 0,
        },
        {
            fieldname: "filt_execute",
            label: "Execute Report",
            fieldtype: "Check",
            default: 0,
            reqd : 1,
            //depends_on: 'eval:doc.new_value||doc.new_value_user_defined ' ,
        },

    ],    

	onload: function (report) {
    	hns.report.report_choice(report,"filt_repo_choice")
    	hns.report.add_marquee("ATTENTION : => Just Developped Report...It lists only those fields which are already used atleast in \
    	    one record of Doctype to Update...in case yet not used then add one record manually... then using this tool do auto for rermaining.   ")
    	
        const filters = [
            { fieldname: 'filt_company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'Upto Date' },
            { fieldname: 'item_group', message: 'Item Group' },
            { fieldname: 'hns_group', message: 'Hns Group'},
            { fieldname: 'hns_subgroup', message: 'Hns Sub-Group'},
            { fieldname: 'hns_category', message: 'Hns Category' },
            { fieldname: 'filt_chart_group_by', message: 'Report choice' },
            
            { fieldname: 'filt_markup_percent', message: 'Markup %' },
            { fieldname: 'filt_markup_field', message: 'Markup Rate Field' },
            { fieldname: 'exclude_item', message: 'Exclude Item' },
            
        ];
        
        filters.forEach(filter => {
            let f = report.get_filter(filter.fieldname);
            if (f && f.$wrapper) {
                f.$wrapper.find('.custom-label').remove();
                $('<div class="custom-label" style="font-size:11px;">' + filter.message + '</div>').appendTo(f.$wrapper);
            }
        });
    },


}


function ar_option() {
	let options = [];
	frappe.db
		.get_list("Hns Report Choice Details", { filters:{"report_name":frappe.query_report.report_doc.name} , fields: ["report_name","report_choice"] })
		.then((result) => {
			result.forEach((row) => {
				options.push(row.report_choice);
			});
		});
	console.log(options)
	return options;
}
