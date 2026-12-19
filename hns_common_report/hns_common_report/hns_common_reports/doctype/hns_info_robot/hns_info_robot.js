// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Info Robot", {
	
	refresh: function (frm) 
	{
		frm.trigger("fetch_report_filters");

		
		if (!frm.is_new()) 
		{
			frm.add_custom_button(
				__("Test Recepients"),
				function () {
					const table_fields = [
						{
							fieldtype: 'Data',
							fieldname: 'customer',
							label: 'Customer',
							read_only:1,
							in_list_view: 1,
							in_standard_filter: 1
						},
						{
							fieldtype: 'Data',
							fieldname: 'email',
							label: frm.doc.format != "WhatsApp" ?"Email":"Whatsapp Number",
							read_only:1,
							in_list_view: 1,
							in_standard_filter: 1
						}
					];

					frappe.call({
						method: "get_recepients_detail",
						doc: frm.doc,
						callback: function (r) {
							// console.log(r.message);
							if(r.message)
							{
								var recDialog = new frappe.ui.Dialog({
									title: 'Recepients Detail',
									fields: [
										{
											fieldtype: 'Table',
											fieldname: 'rec_table',
											cannot_add_rows: 1,
											cannot_delete_rows: 1,
											fields: table_fields,
											data : r.message
										}
									],
									size: 'large'
								});
								recDialog.show();
							}
							else{
								frappe.msgprint(_("Data Not Found"))
							}
						},
					});
				},
				__("Testing")
			);

			frm.add_custom_button(
				__("Test Contents"),
				function () {
					var conDialog = new frappe.ui.Dialog({

						title: 'Test Mail',
						fields: [
							{
								fieldtype: 'Data',
								fieldname: 'email',
								label: frm.doc.format != "WhatsApp" ?"Email":"Whatsapp Number", 
								options: frm.doc.format != "WhatsApp" ?"Email":"", 
								reqd: 1,
							}
						],
						size: 'small',
						primary_action: function() {
							var email = conDialog.get_value('email');
							if(frm.doc.format != "WhatsApp" && !validate_email(email)) {
								frappe.msgprint(__("Please enter a valid email address"));
								return false;
							}
							else if(frm.doc.format == "WhatsApp" && !validate_phone(email)) {
								frappe.msgprint(__("Please enter a valid WhatsApp Number"));
								return false;
							}
							else{
								frappe.call({
									method: "hns_common_report.hns_common_reports.doctype.hns_info_robot.hns_info_robot.send_now",
									args: { name: frm.doc.name, test_email: email },
									callback: function () {
										frappe.msgprint(__("Scheduled to send"));
									},
								});
								conDialog.hide();
							}
						},
						primary_action_label: frm.doc.format != "WhatsApp" ?'Send Test Mail':'Send Test WhatsApp'
					});
					conDialog.show();
				},
				__("Testing")
			);

			frm.add_custom_button(__("Download"), function () {
				var w = window.open(
					frappe.urllib.get_full_url(
						"/api/method/hns_common_report.hns_common_reports.doctype.hns_info_robot.hns_info_robot.download?" +
							"name=" +
							encodeURIComponent(frm.doc.name)
					)
				);
				if (!w) {
					frappe.msgprint(__("Please enable pop-ups"));
					return;
				}
			});

			frm.add_custom_button(__("Send Now"), function () {
				frappe.call({
					method: "hns_common_report.hns_common_reports.doctype.hns_info_robot.hns_info_robot.send_now",
					args: { name: frm.doc.name },
					freeze: true,
					freeze_message: __("Please Wait..."),
					callback: function () {
						frappe.msgprint(__("Scheduled to send"));
					},
				});
			});
		} else {
			if (!frm.doc.user) {
				frm.set_value("user", frappe.session.user);
			}
			if (!frm.doc.email_to) {
				frm.set_value("email_to", frappe.session.user);
			}
		}

		frm.set_query("sender", function () {
			return {
				filters: {
					enable_outgoing: 1,
					awaiting_password: 0,
				},
			};
		});

		frm.set_query("print_format", function () {
			return {
				filters: {
					print_format_for: "Report",
					report: frm.doc.report,
					disabled:0,
					print_format_type:"JS"
				},
			};
		});

		frm.set_query("query_template", function () {
			return {
				filters: {
					disable: 0,
				},
			};
		});
		frm.trigger("cron_to_text")
		frm.fields_dict.cron_display.$wrapper.css({"color":"red"})
	},
	report_filter_filed_name:function(frm)
	{
		$(document).on('keyup', '[data-fieldname="report_filter_filed_name"]', function(e) {
			setTimeout(function() {
				if (e.ctrlKey && e.key === 'c') {
					if(frm.doc.report_filter_filed_name){
						var select_field = frm.doc.report_filter_filed_name;
						var str = select_field.split(" (");
						var final_str = str[0];
						frappe.utils.copy_to_clipboard(final_str);
						frm.doc.report_filter_filed_name = '';
						refresh_field("report_filter_filed_name");
					}
				}
			},1)
		})
	},
	report: function (frm) 
	{
		frm.set_value("subject", frm.doc.report);
		if(frm.doc.from_report == true){
			frm.set_value("filters", "");
		}
		frm.trigger("fetch_report_filters");
	},
	fetch_report_filters(frm) 
	{
		if (
			frm.doc.report &&
			frm.doc.report_type !== "Report Builder" &&
			frm.script_setup_for !== frm.doc.report
		) {
			frappe.report_utils.get_report_filters(frm.doc.report).then((filters) => {
				if (filters){
					let options = $.map(filters, function (d) {
						return d.fieldname+" ("+d.label+")";
					});
					frm.set_df_property('report_filter_filed_name', 'options',options);									
				}
			})

			frappe.call({
				method: "frappe.desk.query_report.get_script",
				args: {
					report_name: frm.doc.report,
				},
				callback: function (r) {
					frappe.dom.eval(r.message.script || "");
					frm.script_setup_for = frm.doc.report;
					frm.trigger("show_filters");
				},
			});
		} else {
			frm.trigger("show_filters");
		}
	},
	show_filters: async function (frm) {
		var wrapper = $(frm.get_field("filters_display").wrapper);
		wrapper.empty();
		let reference_report = frappe.query_reports[frm.doc.report];
		if (!reference_report || !reference_report.filters) {
			reference_report = await frappe.model.with_doc("Report", frm.doc.report);
		}
		if (
			frm.doc.report_type === "Custom Report" ||
			(frm.doc.report_type !== "Report Builder" &&
				reference_report &&
				reference_report.filters)
		) {
			// make a table to show filters
			var table = $(
				'<table class="table table-bordered" style="cursor:pointer; margin:0px;"><thead>\
				<tr><th style="width: 50%">' +
					__("Filter") +
					"</th><th>" +
					__("Value") +
					"</th></tr>\
				</thead><tbody></tbody></table>"
			).appendTo(wrapper);
			$('<p class="text-muted small">' + __("Click table to edit") + "</p>").appendTo(
				wrapper
			);

			var filters = {};

			let report_filters;

			if (
				frm.doc.report_type === "Custom Report" &&
				reference_report &&
				reference_report.filters
			) {
				if (frm.doc.filters) {
					filters = JSON.parse(frm.doc.filters);
				} else {
					frappe.db.get_value("Report", frm.doc.report, "json", (r) => {
						if (r && r.json) {
							filters = JSON.parse(r.json).filters || {};
						}
					});
				}

				report_filters = frappe.query_reports[frm.doc.reference_report].filters;
			} else {
				filters = JSON.parse(frm.doc.filters || "{}");
				report_filters = reference_report.filters;
			}

			if (report_filters && report_filters.length > 0) {
				report_filters.forEach(a => {
					if (a.fieldtype == "Date"){
						if (a.default){
							delete a.default
						}
					}
				})				
				frm.set_value("filter_meta", JSON.stringify(report_filters));
				if (frm.is_dirty()) {
					// frm.save();
				}
			}

			var report_filters_list = [];
			$.each(report_filters, function (key, val) {
				// Remove break fieldtype from the filters
				if (val.fieldtype != "Break") {
					report_filters_list.push(val);
				}
			});
			report_filters = report_filters_list;

			const mandatory_css = {
				"background-color": "var(--error-bg)",
				"font-weight": "bold",
			};

			report_filters.forEach((f) => {
				const css = f.reqd ? mandatory_css : {};
				const row = $("<tr></tr>").appendTo(table.find("tbody"));
				$("<td>" + f.label + "</td>").appendTo(row);
				$("<td>" + frappe.format(filters[f.fieldname], f) + "</td>")
					.css(css)
					.appendTo(row);
			});

			table.on("click", function () {
				var dialog = new frappe.ui.Dialog({
					fields: report_filters,
					primary_action: function () {
						var values = this.get_values();
						// console.log("line 341",values)
						if (values) {
							this.hide();
							frm.set_value("filters", JSON.stringify(values));
							// console.log("line 345",JSON.stringify(values))
							frm.trigger("show_filters");
						}
					},
				});
				dialog.show();
				dialog.set_values(filters);
				// console.log("line 352",filters)
			});

			// populate dynamic date field selection
			let date_fields = report_filters
				.filter((df) => df.fieldtype === "Date")
				.map((df) => ({ label: df.label, value: df.fieldname }));
			frm.set_df_property("from_date_field", "options", date_fields);
			frm.set_df_property("to_date_field", "options", date_fields);
			frm.toggle_display("dynamic_report_filters_section", date_fields.length > 0);
		}
	},
	query_template: function(frm){
		frappe.db.get_value('Hns Query Template Master', frm.doc.query_template, 'query')
		.then(r => {
			// console.log(r.message.query);
			if(r.message.query)
			{
				frm.set_value("mail_merge_query",r.message.query);
			}
		});
	},
	whatsapp_template: function(frm)
	{
		console.log(frm.doc.whatsapp_template);
	},
	cron_format: function(frm) {
		frm.trigger("cron_to_text")
	},
	frequency:function(frm){
		if (frm.doc.frequency == "Cron"){
			if(!frm.doc.cron_format){
				frm.doc.cron_format = "* * * * *";
				frm.refresh_field("cron_format");
				frm.trigger("cron_to_text");
			}
		}
	},
	cron_to_text:function(frm){
		if(frm.doc.cron_format){
			frappe.call({
				method: "hns_common_report.hns_common_reports.doctype.hns_info_robot.hns_info_robot.cron_to_text",
				args: {
					cron: frm.doc.cron_format
				},
				callback: function(r) {
					if(r.message) {
						frm.fields_dict.cron_display.$wrapper.html(r.message);
					}
				}
			});
		}
	}
});


