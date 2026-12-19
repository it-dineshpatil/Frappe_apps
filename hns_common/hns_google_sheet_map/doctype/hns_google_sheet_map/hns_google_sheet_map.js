(() => {
	const MODE_ACTION_CONFIG = {
		Read: {
			method: "hns_common.hns_google_sheet_map.doctype.hns_google_sheet_map.hns_google_sheet_map.read_from_google_sheet",
			freeze_message: "Pulling from Google Sheet...",
			success_message: "Data pulled successfully",
			reload: true,
		},
		Write: {
			method: "hns_common.hns_google_sheet_map.doctype.hns_google_sheet_map.hns_google_sheet_map.write_to_google_sheet",
			freeze_message: "Pushing to Google Sheet...",
			success_message: "Data pushed successfully",
			reload: false,
		},
	};

	frappe.ui.form.on("Hns Google Sheet Map", {
		refresh(frm) {
			setup_form_buttons(frm);
		},
	});

	function setup_form_buttons(frm) {
		add_fetch_erp_button(frm);
		add_push_pull_button(frm);
	}

	function add_fetch_erp_button(frm) {
		frm.add_custom_button(__("Fetch Data From ERP"), function () {
			const has_queries = (frm.doc.google_sheet_cell_settings || []).some((row) => row.query);
			if (!has_queries) {
				frappe.msgprint(__("No queries defined in Google Sheet Cell Settings."));
				return;
			}

			frm.dirty();
			frm.save("Save", function (r) {
				if (!r.exc) {
					frappe.show_alert({
						message: __("ERP data fetched and updated successfully"),
						indicator: "green",
					});
				}
			});
		});
	}

	function add_push_pull_button(frm) {
		frm.add_custom_button(__("Push / Pull"), function () {
			const config = validate_push_pull(frm);
			if (!config) {
				return;
			}
			execute_sheet_action(frm, config);
		});
	}

	function validate_push_pull(frm) {
		if (frm.is_new() || frm.is_dirty()) {
			frappe.msgprint(__("Please save the document before performing Push / Pull."));
			return null;
		}

		const config = MODE_ACTION_CONFIG[frm.doc.mode];
		if (!config) {
			frappe.throw(__("Please select Mode (Read or Write) to perform Push / Pull."));
			return null;
		}

		return config;
	}

	function execute_sheet_action(frm, config) {
		frappe.call({
			method: config.method,
			args: {
				docname: frm.doc.name,
			},
			freeze: true,
			freeze_message: __(config.freeze_message),
			callback: function (r) {
				if (r.exc) {
					return;
				}

				if (r.message && r.message !== "Success") {
					frappe.show_alert({ message: __(r.message), indicator: "orange" });
					return;
				}

				if (config.reload) {
					frm.reload_doc();
				}
				frappe.show_alert({ message: __(config.success_message), indicator: "green" });
			},
		});
	}
})();
