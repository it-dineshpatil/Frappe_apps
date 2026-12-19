frappe.listview_settings["Hns Printer Job"] = {	
	order_by: "modified desc",
	onload: function (listview) {
		listview.page.add_menu_item(__("Clear Printer Job Logs"), function () {
			frappe.call({
				method: "hns_common.hns_common.doctype.hns_printer_job.hns_printer_job.clear_printer_job_logs",                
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
