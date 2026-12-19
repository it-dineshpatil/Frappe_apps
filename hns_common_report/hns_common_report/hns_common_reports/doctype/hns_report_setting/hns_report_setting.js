// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt
frappe.provide("frappe.query_reports");


frappe.ui.form.on("Hns Report Setting", {
	generate_default_template :function(frm){
        frappe.call({
			method: 'gen_html_text',			
			doc:frm.doc,
			callback: function(r) {				
                frm.set_value("report_html",r.message);
			}
		});
	},
	refresh: function(frm)
	{
		frm.add_custom_button(__('Show Report'), () => {
			frappe.open_in_new_tab = true;
			frappe.set_route("query-report", frm.doc.name);
			
		}).css({
			'background-color':'#000000','color':'white',
		});

		// Start -- Rinkita 23-12-25 -- Dev For Set Option in Condition Fieldtype Wise -- Aashish Sir
		(frm.doc.hns_report_custom_filters || []).forEach(row => {
			set_option(frm, row.doctype, row.name);
		});
		// End -- Rinkita 23-12-25 -- Dev For Set Option in Condition Fieldtype Wise -- Aashish Sir
	},
	onload:function(frm){
		get_repo(frm);
	},
	report:function(frm){
		get_repo(frm);
	},
	report_filter_field:function(frm)
	{
		$(document).on('keyup', '[data-fieldname="report_filter_field"]', function(e) {
			setTimeout(function() {
				if (e.ctrlKey && e.key === 'c') {
					if(frm.doc.report_filter_field){
						var select_field = frm.doc.report_filter_field;
						var str = select_field.split(" (");
						var final_str = str[0];
						frappe.utils.copy_to_clipboard(final_str);
						frm.doc.report_filter_field = '';
						refresh_field("report_filter_field");
					}
				}
			},1)
		})
	}
});

// Start -- Rinkita 23-12-25 -- Dev For Set Option in Condition Fieldtype Wise -- Aashish Sir
frappe.ui.form.on("Hns Report Custom Filters", {
	hns_report_custom_filters_add:function(frm, cdt, cdn){
		set_option(frm,cdt,cdn)
	},
	fieldtype: function(frm, cdt, cdn) {
		set_option(frm,cdt,cdn)
	}
});

function set_option(frm,cdt,cdn){
	let child = locals[cdt][cdn];

	let options_map = {
		"Link": "=\nlike\nnot like\n!=",
		"Select": "=\nlike\nnot like\n!=",
		"MultiSelectList": "in\nnot in",
		"Autocomplete": "=\nlike\nnot like\n!=",
		"Date": "=\n!=\n>\n<\n>=\n<=",
		"Check": "=\n!=",
		"Data": "=\nlike\nnot like\n!=",
		"Float": "=\n!=\n>\n<\n>=\n<=",
		"Int": "=\n!=\n>\n<\n>=\n<=",
		"Datetime": "=\n!=\n>\n<\n>=\n<=",
		"Time": "=\n!=\n>\n<\n>=\n<="
	};

	let options = options_map[child.fieldtype] || "=\nin\nnot in\nlike\nnot like\n!=\n>\n<\n>=\n<=";

	frm.fields_dict.hns_report_custom_filters.grid.update_docfield_property(
		'condition','options', options);

	frm.fields_dict.hns_report_custom_filters.grid.refresh();
}
// End -- Rinkita 23-12-25 -- Dev For Set Option in Condition Fieldtype Wise -- Aashish Sir

async function get_repo(frm){
	// console.log(frm.doc.report);	
	var report_type = ""
	var nreference_report = ""
	await frappe.model.get_value("Report", frm.doc.report, ["name","report_type","reference_report"], function (a) {
		if(a.report_type)
		{
			report_type = a.report_type;
		}
		if(a.reference_report)
		{
			nreference_report = a.reference_report;
		}
	});

	if (
		frm.doc.report &&
		report_type !== "Report Builder"
	) {

		frappe.report_utils.get_report_filters(frm.doc.report).then((filters) => {
			if (filters){
				let options = $.map(filters, function (d) {
					return d.fieldname+" ("+d.label+")";
				});
				frm.set_df_property('report_filter_field', 'options',options);									
			}
		})

		// frappe.call({
		// 	method: "frappe.desk.query_report.get_script",
		// 	args: {
		// 		report_name: frm.doc.report,
		// 	},
		// 	callback: async function (r) {
		// 		// console.log(r.message.script)
		// 		frappe.dom.eval(r.message.script || "");
				
		// 		let reference_report = frappe.query_reports[frm.doc.report];					
		// 		if (!reference_report || !reference_report.filters) {
		// 			reference_report = await frappe.model.with_doc("Report", frm.doc.report);
		// 		}
		// 		// console.log(reference_report.filters)
		// 		let options = $.map(reference_report.filters, function (d) {
		// 			return d.fieldname+" ("+d.label+")";
		// 			// return d.fieldname;
		// 		});
		// 		// console.log(options);
		// 		frm.set_df_property('report_filter_field', 'options',options);					
			
		// 		// console.log(frappe.dom.eval(r.message.script || ""))			
				
		// 	},
		// });
	}
	
}
