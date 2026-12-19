// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Purchase Invoice gDashboard - HnsRep"] = {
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
            fieldname: "filt_supplier",
            label: "Supplier",
            fieldtype: "MultiSelectList",
            options: "Supplier",    
               get_data: function(txt) {
                return frappe.db.get_link_options('Supplier',txt);
                }            
        }, 
        {
            fieldname: "filt_sup_group",
            label: "Supplier Group",
            fieldtype: "MultiSelectList",
            options: "Supplier Group",    
              get_data: function(txt) {
                return frappe.db.get_link_options('Supplier Group',txt);
                }
        },
 
        {
            fieldname: "filt_account",
            label: "Expense Account",
              "fieldtype": "MultiSelectList",
              "options": "Account",
              get_data: function(txt) {
                return frappe.db.get_link_options('Account', txt, {
                  company: frappe.query_report.get_filter_value("filt_company"),
                  is_group : 0 
                });
              }
        },
        {
            fieldname: "filt_status",
            label: "Payment Status",
            fieldtype: "Select",
            options: [" ","Paid","Unpaid","Overdue","Partly Paid","Cancelled","Return","Debit Note Issued","Draft","All"],    
            default: " "
        },
//====================================================================================================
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
            options: ["Total Amount","Quantity","Avg Rate"],
            reqd:1,
            default: "Total Amount",
        },  
        //==================================   

        {
            fieldname: "filt_repo_choice",
            label: "Select Chart Option",
            reqd:1,
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            default: "Month Wise Purchase",
        },
        
//========================================================================================================      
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
            label: "Top N Chart (Default : 5)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '         
        },
        {
            fieldname: "top_n_data",
            label: "Top N Data (Default : 10)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '         
        },
        {
            fieldname: "top_n_summary",
            label: "Top N Summary (Default : 5)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_additional_options=="1"  '         
        },
        //================================================================  
        {
            fieldname: "show_figure_factors",
            label: "Show Figure Factor Options",
            fieldtype: "Check",
            default: "0"
        },        
        {
            fieldname: "show_amount_in",
            label: "Show Amount In (Default : 10000000)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_figure_factors=="1"  '         
        },
        {
            fieldname: "show_qty_in",
            label: "Show Quantity In (Default : 1000)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_figure_factors=="1"  '         
        },

        {
            fieldname: "show_avg_in",
            label: "Show Avg In (Default : 1000)",
            fieldtype: "Int",
            depends_on: 'eval:doc.show_figure_factors=="1"  '         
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


*/

    ],    
	// onload: function (report) {
    // 	hns.report.report_choice(report,"filt_repo_type")
    // 	hns.report.add_marquee("ATTENTION :=>=>Based on Line Details \n =>Amount does not include taxes \n =>Includes Draft Entries \n =>Week 14 : April    ")
    // },
    onload: function (report) {
    	hns.report.add_marquee("ATTENTION : 1] This report is under development...! 2] Always use Ctrl+F5 to refresh screen in case Account And Report Type selection list does not open  ")
    
    	hns.report.report_choice(report,"filt_repo_type")
        const filters = [
            { fieldname: 'filt_company', message: 'Company' },
            { fieldname: 'filt_fdat', message: 'From Date' },
            { fieldname: 'filt_tdat', message: 'To date' },
            { fieldname: 'filt_period', message: 'Filter Period' },
            { fieldname: 'filt_account', message: 'Expense Account'},
            { fieldname: 'filt_repo_choice', message: 'Report Choice' },
            { fieldname: 'filt_status', message: 'Payment Status' },
            { fieldname: 'filt_supplier', message:'Select Supplier'},
            { fieldname: 'filt_sup_group', message:'Supplier Group'},
            { fieldname: 'top_n_chart', message:'Top N Chart (Default : 5)'},
            { fieldname: 'top_n_data', message:'Top N Data (Default : 10)'},
            { fieldname: 'top_n_summary', message:'Top N Summary (Default : 5)'},
            { fieldname: 'show_amount_in', message:'Show Amount In (Default : 10000000)'},
            { fieldname: 'show_qty_in', message:'Show Quantity In (Default : 1000)'},
            { fieldname: 'show_avg_in', message:'Show Avg In (Default : 1000)'},
            { fieldname: 'filt_graph_type', message:'Select Graph Type'},
            { fieldname: 'select_columns', message:'Select Graph Columns'},
          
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