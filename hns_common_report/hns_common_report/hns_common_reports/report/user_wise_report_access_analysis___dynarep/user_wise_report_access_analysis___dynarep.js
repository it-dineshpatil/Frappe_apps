// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt
var mcol = 0;
var mfld = "";
frappe.realtime.on("show_report_query", ({ report_query }) => {
    console.log(report_query)
});

frappe.query_reports["User wise Report Access Analysis - DynaRep"] = {
	"filters": [
	     {
			"fieldname": "filt_company",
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

         {
			"fieldname": "user_name",
			"label": __("User"),
			"fieldtype": "MultiSelectList",
			"options": "User",
			"get_data": function(txt) {
				return frappe.db.get_link_options("User", txt)
			}
	    },

	    {
			"fieldname": "report_name",
			"label": __("Report Name"),
			"fieldtype": "MultiSelectList",
			"options": "Report",
			"get_data": function(txt) {
				return frappe.db.get_link_options("Report", txt)
			}
	    },	    

        // {
        //     fieldname: "filt_ftotal_row",
        //     label: "From Total Row",
        //     fieldtype: "Data",

        // },
        // {
        //     fieldname: "filt_ttotal_row",
        //     label: "upto Total Row",
        //     fieldtype: "Data",
        // },

        {
            fieldname: "show_add_filters",
            label: "Show Additional Options",
            fieldtype: "Check",
            "default": 0,
        },
     
        {
            fieldname: "rounding",
            label: "Decimal Places",
            fieldtype: "Data",
            "default": "2",
            depends_on: 'eval:doc.show_add_filters==1 ' , 
        },

        {
            fieldname: "time_taken_greater",
            label: "Time Elapsed more than",
            fieldtype: "Data",
            "default": "0",
            depends_on: 'eval:doc.show_add_filters==1 ' , 
        },        
        {
            fieldname: "time_taken_less",
            label: "Time Elapsed less than",
            fieldtype: "Data",
            "default": "99",
            depends_on: 'eval:doc.show_add_filters==1 ' , 
        },   

{
    fieldname: "filt_session_milestone",
    label: "Mile Stone",
    fieldtype: "MultiSelectList",
    get_data: function(txt) {
        return frappe.db.get_list('Hns System Performance Log', {
            fields: ['DISTINCT session_milestone AS value'],
            filters: txt ? { session_milestone: ['like', '%' + txt + '%'] } : {},
            limit: 50
        }).then(results => {
            // Map results to proper format and remove null/undefined values
            return results
                .filter(r => r.value) // remove null or empty voucher_types
                .map(r => ({
                    value: r.value,
                    description: "" // prevent 'undefined' from showing
                }));
        });
    }
},


        
        {
            fieldname: "filt_repo_choice",
            label: "Select Report Choice",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            reqd: 1,
            default : "User and Report wise"
        },
        {
            fieldname: "filt_execute",
            label: "Execute Report",
            fieldtype: "Check",
            default: 0,
            reqd : 1,            
        },          
       
	],onload: function (report) {
	    frappe.realtime.on("show_report_query", ({ report_query }) => {
	        console.log(report_query)
		});
	
	    hns.report.report_choice(report,"filt_repo_choice")
	    //hns.report.add_marquee("test","'color: green;'")
	    hns.report.add_marquee("ATTENTION : 1] This report is under development...! 2] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open <br> 3] All numeric columns provided with Average as summary  ")
        

	},
    get_datatable_options(switchColumn) {				
		return Object.assign(switchColumn, {
			events: {
				onSwitchColumn: function (column1,column2) {
				    frappe.query_report.datatable.columnmanager.switchColumn(5,2)
				},
			},
		});
	},
	formatter:function(value, row, column, data, default_formatter){
        return hns.report.default_formatter(value, row, column, data, default_formatter);
    }
};


