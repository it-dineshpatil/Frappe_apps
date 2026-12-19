frappe.listview_settings["Hns Site Controller"] = {
	onload: function (listview) {
		listview.page.add_inner_button(__("Disable User"), function () {

            let site_lists = listview.get_checked_items();

			if (!site_lists || site_lists.length === 0) {
				frappe.msgprint("Please select an entry.");
				return;
			}			
			const site_list_id = site_lists.map((site_list) => site_list.name);		
			
            let dialog = new frappe.ui.Dialog({
				title: 'Disable User',
				fields: [
					{
						label: 'User',
						fieldname: 'user',
						fieldtype: 'Data',
						reqd: 1,                        
					}
				],
				primary_action_label: 'Disable',
				primary_action(values) {
                    frappe.call({
                        method: "hns_common.hns_common.doctype.hns_site_controller.hns_site_controller.disabled_user",
                        args: {
                            site_list:site_list_id,
							user:values.user
                        },
                        // freeze: true,
                        // async: true,
                        callback: function(r) {
                            if(r.message) {
                                frappe.msgprint(r.message);
                            }
                        }
                    });
				}
			});
			dialog.show();
		});
	},
};
