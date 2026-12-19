// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Info Robot Log", {
	refresh(frm) {
        frm.disable_save()

		frm.add_custom_button(__('Show Report'), async () => {
			try {
				const report_name = frm.doc.hns_info_robot;

				if (!report_name) {
					frappe.msgprint(__('Report name is missing.'));
					return;
				}

				frappe.db.get_value("Hns Info Robot",{"name":report_name},["report"]).then(r => {
					if (!r.message || !r.message.report) {
						frappe.msgprint(__('Report is not configured.'));
						return;
					}

					let repo_name = r.message.report
					let filters = {};

					if (frm.doc.filter) {
						filters = JSON.parse(frm.doc.filter);
					}
					const route = `/app/query-report/${encodeURIComponent(repo_name)}`;

					const query = new URLSearchParams();

					Object.entries(filters).forEach(([key, value]) => {
						if (Array.isArray(value)) {
							query.set(key, JSON.stringify(value));
						} else {
							query.set(key, value ?? "");
						}
					});

					const url = `${route}?${query.toString()}`;

					window.open(url, "_blank");
				})
			} catch (e) {
				console.error(e);
				frappe.msgprint(__('Unable to open report.'));
			}
		});
	},
});
