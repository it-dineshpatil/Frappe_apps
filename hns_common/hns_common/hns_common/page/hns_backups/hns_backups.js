frappe.pages["hns_backups"].on_page_load = function (wrapper) {
	var page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Hns Download Backups"),
		single_column: true,
	});

	page.add_inner_button(__("Clear All User Session"), function () {

		frappe.confirm(
			"Are you sure you want to log out all users?",
			() => {				

				frappe.call({
					method: "hns_common.hns_common.page.hns_backups.hns_backups.logout_all_users",
					freeze: true,
					freeze_message: "Logging out all users...",

					callback: function(r) {

						if (r.exc) {
							return;
						}

						let data = r.message;

						let user_list = "";

						if (data.users && data.users.length) {
							user_list = `
								<div style="margin-top: 15px;">
									<b>Users logged out:</b>
									<ul style="margin-top: 8px;">
										${data.users.map(user => `<li>${frappe.utils.escape_html(user)}</li>`).join("")}
									</ul>
								</div>
							`;
						}

						frappe.msgprint({
							title: "Logout Complete",
							indicator: "green",
							message: `
								<div>
									<b>Logged out ${data.logged_out} user(s).</b>
									${user_list}
								</div>
							`
						});
					}
				});				
			}
		);		
	});

	page.add_inner_button(__("Set Number of Backups"), function () {
		frappe.set_route("Form", "System Settings").then(() => {
			cur_frm.scroll_to_field("backup_limit");
		});
	});

	page.add_inner_button(__("Download Files Backup"), function () {
		frappe.call({
			method: "frappe.desk.page.backups.backups.schedule_files_backup",
			args: { user_email: frappe.session.user_email },
		});
	});

	page.add_inner_button(__("Get Backup Encryption Key"), function () {
		if (frappe.user.has_role("System Manager")) {
			frappe.verify_password(function () {
				frappe.call({
					method: "frappe.utils.backups.get_backup_encryption_key",
					callback: function (r) {
						frappe.msgprint({
							title: __("Backup Encryption Key"),
							message: __(r.message),
							indicator: "blue",
						});
					},
				});
			});
		} else {
			frappe.msgprint({
				title: __("Error"),
				message: __("System Manager privileges required."),
				indicator: "red",
			});
		}
	});

	frappe.breadcrumbs.add("Setup");

	$(frappe.render_template("hns_backups")).appendTo(page.body.addClass("no-border"));
};
