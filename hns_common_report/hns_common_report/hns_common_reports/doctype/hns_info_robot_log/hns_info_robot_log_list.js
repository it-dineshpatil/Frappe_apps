frappe.listview_settings["Hns Info Robot Log"] = {	
	order_by: "modified desc",
	onload: function (listview) {
		listview.page.add_menu_item(__("Clear Info Robot Logs"), function () {
			frappe.call({
				method: "hns_common_report.hns_common_reports.doctype.hns_info_robot_log.hns_info_robot_log.clear_info_logs",                
				callback: function () {
					listview.refresh();
				},
			});
		});

		frappe.require("logtypes.bundle.js", () => {
			frappe.utils.logtypes.show_log_retention_message(cur_list.doctype);
		});
	},
};
