// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Data Operator Productivity gDashboard - HnsReport"] = {
	"filters": [
        {
            fieldname: "filt_company",
            label: "Filter Company",
            fieldtype: "Link",
            options: "Company",
            "default": frappe.defaults.get_user_default("Company"),
        },

        {
            fieldname: "filt_period",
            label: "Filter Period",
            fieldtype: "Link",
            options: "Hns Period Master",
            default: "YTD"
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
            fieldname: "filt_doctype",
            label: "DocType",
            fieldtype: "MultiSelectList",
            options: ["","Delivery Note","Sales Invoice","Purchase Receipt","Purchase Invoice"],    
             
        }, 
        {
            fieldname: "filt_user",
            label: "User",
            fieldtype: "MultiSelectList",
            options: "User",    
              get_data: function(txt) {
                return frappe.db.get_link_options('User',txt);
                }
        },
/*
         {
            fieldname: "filt_master",
            label: "Master",
            fieldtype: "MultiSelectList",
            options: "Employee",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Employee',txt);
                }
        }, 
        */
        {
            fieldname: "filt_graph_type",
            label: "Select Graph Type",
            fieldtype: "Select",
            options: ["Bar","Pie","Line","Donut"],    
            default: "Bar",
        },
       {
            fieldname: "select_columns",
            label: "Select Graph Columns",
            fieldtype: "MultiSelectList",
            options: ["Total Count","Average Time","Total Chield Count"],
            reqd:1,
            default: "Item Total",
        },  
        //==================================   

        {
            fieldname: "filt_repo_choice",
            label: "Select Grouping For Chart",
            reqd:1,
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
           
        },
        
        //==================================        
/*        
        {
            fieldname: "notes",
            label: "Notes",
            fieldtype: "Small Text",
            default: " =>Based on Header Table \n =>Rate excluding Taxes \n =>Default Top N Chart : 5 \n =>Default Top N Data : 10 \n =>Includes Draft Entries \n =>Week 14 : April   "
        },
*/
        {
            fieldname: "show_additional_options",
            label: "Show Additional Options",
            fieldtype: "Check",
            default: "0"
        },
        {
            fieldname: "top_n_chart",
            label: "Top N Chart(Def:5)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '         
        },
        {
            fieldname: "top_n_data",
            label: "Top N Data(Def:10)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '         
        },
        {
            fieldname: "top_n_summary",
            label: "Top N Summ.(Def:5)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '         
        },
        //================================================================  
/*        
        {
            fieldname: "show_figure_factors",
            label: "Show Figure Factior Options",
            fieldtype: "Check",
            default: "0"
        }, 
*/
        {
            fieldname: "show_count_in",
            label: "Count In (Def:100)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '       
        },
        {
            fieldname: "show_time_in",
            label: "Time In(Def:Seconds)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '         
        },
/*
        {
            fieldname: "show_chield_count_in",
            label: "Show Chield Count In (Default : 1)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_figure_factors=="1"  '         
        },

        {
            fieldname: "show_rate_in",
            label: "Show Rate In (Default : 1 )",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '         
        },

        {
            fieldname: "show_all_data_columns",
            label: "Show All Data Columns",
            fieldtype: "Check",
            default: "0"
        },
        {
            fieldname: "filt_city",
            label: "Select City",
            fieldtype: "MultiSelectList",
            options: get_party_city_options()
        }, 

*/

    ],    
	// onload: function (report) {
    // 	hns.report.report_choice(report,"filt_repo_type")
    // 	hns.report.add_marquee("ATTENTION :=>Based on Hns Table =>Hns Data Entry Timing Log =>Default Top N Chart : 7 =>Default Top N Data : 10 =>Includes Draft Entries =>Week 14 : April => Show Time In (Default : Seconds=1, Minute=60 and Hour=3600)...  ")
    // },
	// formatter:function(value, row, column, data, default_formatter){
    //     return hns.report.default_formatter(value, row, column, data, default_formatter);
    // }
    onload: function (report) {
    	hns.report.add_marquee("ATTENTION : 1] This report is under development...! 2] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  ")
    

    	hns.report.report_choice(report,"filt_repo_type")
        const filters = [
            { fieldname: 'filt_company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_doctype', message: 'Select Doctype' },
            { fieldname: 'filt_user', message: 'Select User' },
            { fieldname: 'filt_period', message: 'Select Period' },
            { fieldname: 'filt_graph_type', message: 'Select Graph Type' },
            { fieldname: 'select_columns', message: 'Select Graph Columns' },
            { fieldname: 'top_n_chart', message: 'Top N Chart (Def:5)' },
            { fieldname: 'top_n_data', message: 'Top N Data (Def:10)' },
            { fieldname: 'top_n_summary', message: 'Top N Summ(Def:5)' },
            { fieldname: 'show_count_in', message: 'Count In (Def:100)' },
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'show_time_in', message: 'Time In (Def:Seconds)' },
            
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
}

function get_report_choice_options(mreport_name=frappe.query_report.report_doc.name) {
	let options = [];
	frappe.db
		.get_list("Hns Report Choice Details", { filters:{"report_name":mreport_name,"allowed_user_list":["like", "%" + frappe.session.user + "%"]} , fields: ["report_name","report_choice"] })
		.then((result) => {
			result.forEach((row) => {
			    const ar_dict = {
                    "label": row.report_choice,
                    "value": row.report_choice
			    };
				options.push(ar_dict);
			});
		});
	console.log(options)
	return options;
}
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
