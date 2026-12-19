function hns_setup_broadcast_listeners() {
    // booted in another tab -> refresh csrf to avoid invalid requests.
    frappe.broadcast.on("company_change", ({ company }) => {

		const current_company = frappe.defaults.get_default("company");

		if (company !== current_company) {
			if (frappe.boot["Global~Company Changed after Auto Refresh Tab~company_changed_after_auto_refresh_tab"] && frappe.boot["Global~Company Changed after Auto Refresh Tab~company_changed_after_auto_refresh_tab"].toLowerCase() == "true") {
				window.location.reload();
			}
			else{
				frappe.msgprint({
					title: __("Company Changed"),
					message: __(
						"Company was changed in another tab. Please refresh to continue with the updated company."
					),
					primary_action: {
						label: __("Refresh"),					
						action: () => window.location.reload(),
					},
				});
			}
		}
	});
}

class hns_application extends frappe.Application {      
	startup() {
        frappe.broadcast.emit("company_change", {
			company: frappe.defaults.get_default("company")
		});

		frappe.ui.keys.add_shortcut({
			shortcut: "alt+shift+s",
			description: __("Session Defaults"),
			action: () => {				
					hns.df_session.show_df_session_dialog_box()
			},
		});

		frappe.ui.keys.add_shortcut({
			shortcut: "alt+shift+f",
			description: __("Session Defaults Focus Direct on Fiscal Year"),
			action: () => {				
					hns.df_session.show_df_session_dialog_box(false,true)
			},
		});

		super.startup();
	}
    setup_broadcast_listeners(){
        super.setup_broadcast_listeners();
        hns_setup_broadcast_listeners();
    }
}

frappe.Application = hns_application;