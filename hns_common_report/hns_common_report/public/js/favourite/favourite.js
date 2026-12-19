frappe.provide("frappe.search");

frappe.ui.Favourite = class Favourite {
	constructor() {
		this.tabs = {};	
		// komal	-- 04-05-2026 -- nisha maam -- wiki button add -- start
		let help_html = `
			<li class="nav-item dropdown dropdown-help dropdown-mobile">
				<button
					class="btn-reset nav-link help-icon text-muted"
					title="Help"
				>
					<span class="fa fa-question" style="font-size:20px; color:#007cff;"></span>
				</button>
			</li>
			`;	
		// komal	-- 04-05-2026 -- nisha maam -- wiki button add -- end
		let fav_html = `<li class="nav-item dropdown dropdown-favourite dropdown-mobile hidden">
			<button
				class="btn-reset nav-link favourite-icon text-muted"
				data-toggle="dropdown"
				aria-haspopup="true"
				aria-expanded="false"
			>
				<span class="favourite-seen">
					<span class="sr-only">{{ __("No new favourite report") }}</span>
					<span class="fa fa-heart-o" style="font-size:17px;stroke:none;"></span>
				</span>
				<span class="favourite-unseen">
					<span class="sr-only">{{ __("You have unseen notifications") }}</span>
					<span class="fa fa-heart" style="font-size:17px;color:red"></span>
				</span>
			</button>
			<div class="dropdown-menu favourite-list dropdown-menu-right" role="menu">
				<div class="favourite-list-header">
					<div class="header-items"></div>
					<div class="header-actions"></div>
				</div>
				<div class="favourite-list-body">
					<div class="panel-favourite"></div>
				</div>
			</div>
		</li>`
		// $('header.navbar > .container > .navbar-collapse > ul').prepend(fav_html)

		// komal	-- 04-05-2026 -- nisha maam -- wiki button add -- start
		let navbar = $('header.navbar > .container > .navbar-collapse > ul');
		navbar.prepend(fav_html);
		navbar.find('.dropdown-favourite').after(help_html);
		// komal	-- 04-05-2026 -- nisha maam -- wiki button add -- end

		this.make();
		frappe.ui.favourite_instance = this;
		
	}

	make() {
		this.dropdown = $(".navbar").find(".dropdown-favourite").removeClass("hidden");
		this.dropdown_list = this.dropdown.find(".favourite-list");
		this.header_items = this.dropdown_list.find(".header-items");
		this.header_actions = this.dropdown_list.find(".header-actions");
		this.body = this.dropdown_list.find(".favourite-list-body");
		this.panel_changelog_feed = this.dropdown_list.find(".panel-favourite");

		this.user = frappe.session.user;

		this.setup_headers();
		this.setup_dropdown_events();
	}

	setup_headers() {
		// Add header actions
		// $(`<span class="favourite-settings pull-right" data-action="go_to_settings">
		// 	${frappe.utils.icon("setting-gear")}
		// </span>`)
		// 	.on("click", (e) => {
		// 		e.stopImmediatePropagation();
		// 		this.dropdown.dropdown("hide");
		// 		frappe.set_route("Form", "Notification Settings", frappe.session.user);
		// 	})
		// 	.appendTo(this.header_actions)
		// 	.attr("title", __("Notification Settings"))
		// 	.tooltip({ delay: { show: 600, hide: 100 }, trigger: "hover" });


		this.categories = [
			{
				label: __("Favourite Report"),
				id: "changelog_feed",
				view: FavouriteView,
				el: this.panel_changelog_feed,
			},
		];

		let get_headers_html = (item) => {
			let active = item.id == "changelog_feed" ? "active" : "";

			return `<li class="favourite-category ${active}"
   					id="${item.id}"
					style="display:none"
   					data-toggle="collapse"
   				>${item.label}</li>`;
		};

		let navitem = $(`<ul class="favourite-item-tabs nav nav-tabs" role="tablist"></ul>`);
		this.categories = this.categories.map((item) => {
			item.$tab = $(get_headers_html(item));
			item.$tab.on("click", (e) => {
				e.stopImmediatePropagation();
				this.switch_tab(item);
			});
			navitem.append(item.$tab);

			return item;
		});
		navitem.appendTo(this.header_items);
		this.categories.forEach((category) => {
			this.make_tab_view(category);
		});
		this.switch_tab(this.categories[0]);
	}

	switch_tab(item) {
		// Set active tab
		this.categories.forEach((item) => {
			item.$tab.removeClass("active");
		});

		item.$tab.addClass("active");

		// Hide other tabs
		Object.keys(this.tabs).forEach((tab_name) => this.tabs[tab_name].hide());
		this.tabs[item.id].show();
	}

	make_tab_view(item) {
		let tabView = new item.view(item.el, this.dropdown);
		this.tabs[item.id] = tabView;
	}

	setup_dropdown_events() {
		this.dropdown.on("hide.bs.dropdown", (e) => {
			let hide = $(e.currentTarget).data("closable");
			$(e.currentTarget).data("closable", true);
			return hide;
		});

		this.dropdown.on("click", (e) => {
			$(e.currentTarget).data("closable", true);
		});
	}
};

frappe.ui.favourite = {
	get_notification_config() {
		return frappe.xcall("frappe.desk.notifications.get_notification_info").then((r) => {
			frappe.ui.favourite.config = r;
			return r;
		});
	},

	show_open_count_list(doctype) {
		if (!frappe.ui.favourite.config) {
			this.get_notification_config().then(() => {
				this.route_to_list_with_filters(doctype);
			});
		} else {
			this.route_to_list_with_filters(doctype);
		}
	},

	route_to_list_with_filters(doctype) {
		let filters = frappe.ui.favourite.config["conditions"][doctype];
		if (filters && $.isPlainObject(filters)) {
			if (!frappe.route_options) {
				frappe.route_options = {};
			}
			$.extend(frappe.route_options, filters);
		}
		frappe.set_route("List", doctype);
	},
};

class BaseFavourite {
	constructor(wrapper, parent) {
		// wrapper, max_length
		this.wrapper = wrapper;
		this.parent = parent;
		this.max_length = 20;
		this.container = $(`<div></div>`).appendTo(this.wrapper);
		this.make();
	}

	show() {
		this.container.show();
	}

	hide() {
		this.container.hide();
	}
}

class FavouriteView extends BaseFavourite {
	make() {		
		this.favourite_icon = this.parent.find(".favourite-icon");
		this.favourite_icon
			.attr("title", __("Favourite Report"))
			.tooltip({ delay: { show: 600, hide: 100 }, trigger: "hover" });		
		this.reload()
	}

	toggle_notification_icon(seen) {
		this.favourite_icon.find(".favourite-seen").toggle(seen);
		this.favourite_icon.find(".favourite-unseen").toggle(!seen);
	}

	reload() {
		frappe.xcall("hns_common_report.hns_common_reports.doctype.hns_fav_report_config.hns_fav_report_config.get_fav_report_items").then((r) => {
			this.render_changelog_feed_html(r || []);			
			if (r.length>0){
				this.toggle_notification_icon(false);
			}
			else{
				this.toggle_notification_icon(true);
			}

		});		
		// this.render_changelog_feed_html(frappe.boot.fav_report || []);
		// if (frappe.boot.fav_report.length>0){
		// 	this.toggle_notification_icon(false);
		// }
		// else{
		// 	this.toggle_notification_icon(true);
		// }

	}

	render_changelog_feed_html(fav_report) {
		this.main_html(fav_report);
	}
	
	main_html(fav_report) {
		this.container.html("");
		// this.panel-favourite.html("");
		// this.panel_changelog_feed.html("");
		if (fav_report && fav_report.length) {

			const groupedReports = fav_report.reduce((acc, report) => {
				(acc[report.report_group] ||= []).push(report);
				return acc;
			}, {});

			frappe.db.get_list("Hns Fav Reports Group Master", {
				fields: ["name", "master_mode"]
			}).then(group_master_data => {

				const module_groups = group_master_data.filter(g => g.master_mode === "Module Master");
				const normal_groups = group_master_data.filter(g => g.master_mode === "Group Master");

				const module_html = this.render_master_html(module_groups, groupedReports);
				const group_html = this.render_group_html(normal_groups, groupedReports);

				const final_html = `
					<div class="tree-container">
						<ul id="myUL">
							${module_html}
							${group_html}
						</ul>
					</div>
				`;

				this.container.html(final_html);

				$(".navbar").find(".dropdown-favourite").find(".favourite-list").off("click", ".edit-fav, .delete-fav")
					.on("click", ".edit-fav", e => this.handle_edit_click(e, fav_report))
					.on("click", ".delete-fav", async e => await this.handle_delete_click(e, fav_report));


				this.container.find(".caret").each(function () {
				$(this).on("click", function (e) {
					e.stopPropagation();
					const nested = $(this).siblings(".nested").first();
					nested.toggleClass("active");
					$(this).toggleClass("caret-down");
				});
				});

				// this.container.off("click", ".favourite-item .favourite-body").on("click", ".favourite-item .favourite-body", function (e) {
				// e.preventDefault();
				// e.stopPropagation();
				// const $item = $(this).closest(".favourite-item");
				// const report_name = $item.data("report");
				// const filters = JSON.parse($item.data("filters") || "{}");

				// if (report_name) {
				// 	frappe.set_route("query-report", report_name, filters);
				// }
				// });

			});

		} else {
			const html = `
				<div class="favourite-null-state">
					<div class="text-center">
						<img src="/assets/frappe/images/ui-states/notification-empty-state.svg" 
							alt="Generic Empty State" 
							class="null-state">
						<div class="subtitle">
							${__("There is nothing favourite report to show you right now.")}
						</div>
					</div>
				</div>`;
			this.container.html(html);
		}
	}



	render_group_html(normal_groups, groupedReports) {
		if (!normal_groups || !normal_groups.length) return "";

		let group_items = "";

		normal_groups.forEach(group => {
			const reports = groupedReports[group.name];
			if (!reports || !reports.length) return; 

			const reportNames = [...new Set(reports.map(r => r.name.split("~")[0].trim()))];
			let group_html = "";

			reportNames.forEach(reportName => {
				const favReports = reports.filter(r => r.name.startsWith(reportName));

				let fav_html = "";
				favReports.forEach(fav => {
					fav_html += `<li>${this.item_html(fav)}</li>`;
				});

				group_html += `
					<li>
						<span class="caret">${reportName}</span>
						<ul class="nested">${fav_html}</ul>
					</li>
				`;
			});

			group_items += `
				<li>
					<span class="caret">${group.name}</span>
					<ul class="nested">${group_html}</ul>
				</li>
			`;
		});

		if (group_items.trim() === "") return "";

		return `
			<li><span class="caret">Group Master</span>
				<ul class="nested">
					${group_items}
				</ul>
			</li>
		`;
	}


	render_master_html(module_groups, groupedReports) {
		if (!module_groups || !module_groups.length) return "";

		let group_items = "";

		module_groups.forEach(group => {
			const reports = groupedReports[group.name];
			if (!reports || !reports.length) return; 

			const reportNames = [...new Set(reports.map(r => r.name.split("~")[0].trim()))];
			let group_html = "";

			reportNames.forEach(reportName => {
				const favReports = reports.filter(r => r.name.startsWith(reportName));

				let fav_html = "";
				favReports.forEach(fav => {
					fav_html += `<li>${this.item_html(fav)}</li>`;
				});

				group_html += `
					<li>
						<span class="caret">${reportName}</span>
						<ul class="nested">${fav_html}</ul>
					</li>
				`;
			});

			group_items += `
				<li>
					<span class="caret">${group.name}</span>
					<ul class="nested">${group_html}</ul>
				</li>
			`;
		});

		if (group_items.trim() === "") return "";

		return `
			<li><span class="caret">Module Master</span>
				<ul class="nested">
					${group_items}
				</ul>
			</li>
		`;
	}


	item_html(fav_report_item) {
		const favName = fav_report_item.title || "Unnamed Fav Report";

		const message_html = `
			<div class="message favourite-item"
				title="${favName}"
				data-toggle="tooltip"
				data-placement="top">
				${favName}
			</div>
		`;

		const item_html = `
			<a class="recent-item favourite-item"
				href="${fav_report_item.link}"
				data-name="${fav_report_item.title}"
				target="_blank" 
				rel="noopener noreferrer">
				
				<div class="favourite-body">
					${message_html}
				</div>
				
				<div class="favourite-actions">
					<span class="btn-edit edit-fav" title="Edit" data-toggle="tooltip">
						<i class="fa fa-edit"></i>
					</span>
					<span class="btn-delete delete-fav" title="Delete" data-toggle="tooltip">
						<i class="fa fa-trash-o"></i>
					</span>
				</div>
			</a>
		`;

	
		setTimeout(() => {
			if (typeof $ === 'function' && $.fn.tooltip) {
				$('[data-toggle="tooltip"]').tooltip();
			}
		}, 100);

		return item_html;
	}

    // delete_fav_report(fav_report_item) {
    //     // frappe.db.get_value('Hns Fav Report Config', { favourite_report_name: fav_report_item.title, user: frappe.session.user }, 'name')
    //     // .then(r => {
    //     //     if (!r.message) return frappe.msgprint(__('Favourite report not found'));
			
    //         frappe.db.delete_doc('Hns Fav Report Config', fav_report_item.name)
    //         .then(() => {
    //             frappe.msgprint(__('Favourite report deleted successfully'));
    //             frappe.boot.fav_report = frappe.boot.fav_report.filter(r => r.title !== fav_report_item.title);
	// 			this.reload();
	// 			// this.make();
	// 			// frappe.ui.toolbar.clear_cache();
	// 			// frappe.ui.toolbar.reload();
	// 			// frappe.ui.tooltip.clear_cache();
    //             // this.render_changelog_feed_html(frappe.boot.fav_report);
    //         })
    //     // });	
    // }

	// handle_delete_click(e, fav_report) {
	// 	e.preventDefault();
	// 	e.stopPropagation();

	// 	const $item = $(e.currentTarget).closest(".favourite-item");
	// 	const title = $item.data("name");
	// 	const fav_report_item = fav_report.find(r => r.title === title);

	// 	if (fav_report_item) {
	// 		if (frappe.db.exists("Hns Fav Report Config", fav_report_item.name)){
	// 			this.delete_fav_report(fav_report_item);
	// 		}
	// 	}
	// }

	async handle_delete_click(e, fav_report) {
		e.preventDefault();
		e.stopPropagation();

		const $item = $(e.currentTarget).closest(".favourite-item");
		const title = $item.data("name");
		const fav_report_item = fav_report.find(r => r.title === title);

		if (fav_report_item) {
			const exists = await frappe.db.exists("Hns Fav Report Config", fav_report_item.name);
			if (exists) {
				await this.delete_fav_report(fav_report_item);
			}
		}
	}

	async delete_fav_report(fav_report_item) 
	{
		if (this.deleting) return;
		this.deleting = true;

		try 
		{
			await frappe.db.delete_doc('Hns Fav Report Config', fav_report_item.name);

			frappe.boot.fav_report = (frappe.boot.fav_report || []).filter(
				r => r.name !== fav_report_item.name
			);

			this.reload();

			frappe.show_alert({
				message: __("Favourite report deleted successfully"),
				indicator: "green"
			});
		} 
		catch (error) 
		{
			console.error("Error deleting favourite report:", error);
			frappe.msgprint({
				title: __("Error"),
				message: __("Unable to delete favourite report. Check console for details."),
				indicator: "red"
			});
		} 
		finally 
		{
			this.deleting = false;
		}
	}

	open_edit_dialog(fav_report_item) {
		frappe.db.get_value('Hns Fav Report Config', 
			{ favourite_report_name: fav_report_item.title, user: frappe.session.user }, '*')
		.then(r => {
			if (!r.message) return frappe.msgprint(__('Favourite report not found'));
			const fav_report = r.message;
			showFavouriteDialog('edit', fav_report);
		})
	}

	handle_edit_click(e, fav_report) {
		e.preventDefault();
		e.stopPropagation();

		const $item = $(e.currentTarget).closest(".favourite-item");
		const title = $item.data("name");
		const fav_report_item = fav_report.find(r => r.title === title);

		if (fav_report_item) {
			if (frappe.db.exists("Hns Fav Report Config", fav_report_item.name)){
				this.open_edit_dialog(fav_report_item);
			}
		}
	}


	
	
}
function showFavouriteDialog(mode, fav_report_item = null) {
	const me = frappe.ui.favourite_instance;
    let filters = frappe.query_report && frappe.query_report.filters ? frappe.query_report.filters : [];
    let date_fields = filters
        .filter(df => df.fieldtype === "Date")
        .map(df => ({ label: df.label, value: df.fieldname }));

    if (mode === "edit" && date_fields.length === 0) {
        if (fav_report_item.from_date_field) {
            date_fields.push({ label: fav_report_item.from_date_field, value: fav_report_item.from_date_field });
        }
        if (fav_report_item.to_date_field) {
            date_fields.push({ label: fav_report_item.to_date_field, value: fav_report_item.to_date_field });
        }
    }

    // let select_options = date_fields.map(df => ({
    //     label: df.label,
    //     value: df.value
    // }));
	let select_options = [{ label: __(""), value: "" }, ...date_fields.map(df => ({
        label: df.label,
        value: df.value
    }))];

    const isEdit = mode === "edit";
    const title = isEdit ? "Edit Favourite Report" : "Add Favourite Report";

    let fields = [];

    if (!isEdit) {
        fields.push({
            label: 'Favourite Name',
            fieldname: 'fav_name',
            fieldtype: 'Data',
            default: '',
            reqd: 1
        });
    }

    fields.push(
        {
            label: 'Report Group',
            fieldname: 'report_group',
            fieldtype: 'Link',
            options: 'Hns Fav Reports Group Master',
            default: isEdit ? fav_report_item.report_group : '',
            reqd: 1
        },
        {
            label: 'From Date Field',
            fieldname: 'from_date',
            fieldtype: 'Select',
            options: select_options,
			default: isEdit ? fav_report_item.from_date_field : '',
            // default: isEdit ? fav_report_item.from_date_field : (date_fields[0]?.value || frappe.query_report?.get_filter('from_date')?.df.fieldname || ''),
        },
        {
            label: 'To Date Field',
            fieldname: 'to_date',
            fieldtype: 'Select',
            options: select_options,
			default: isEdit ? fav_report_item.to_date_field : '',
            // default: isEdit ? fav_report_item.to_date_field : (date_fields[1]?.value || frappe.query_report?.get_filter('to_date')?.df.fieldname || ''),
        },
        {
            label: 'Period',
            fieldname: 'period',
            fieldtype: 'Link',
            options: 'Hns Period Master',
            default: isEdit ? fav_report_item.period : ''
        }
    );

    const d = new frappe.ui.Dialog({
        title: title,
        fields: fields,
        primary_action_label: isEdit ? 'Update' : 'Save',
        primary_action: function(values) {
			if (values.from_date || values.to_date || values.period) {
				let missing_fields = [];

				if (!values.from_date) missing_fields.push("From Date");
				if (!values.to_date) missing_fields.push("To Date");
				if (!values.period) missing_fields.push("Period");

				if (missing_fields.length > 0) {
					frappe.throw(`<b>${missing_fields.join(", ")} ${missing_fields.length > 1 ? "are" : "is"} mandatory.</b>`);
				}
			}
            let from_date_field = values.from_date;
            let to_date_field = values.to_date;
			
            let filtersValues = frappe.query_report?.get_filter_values(true) || {};
            let nonEmptyFilters = {};
            Object.entries(filtersValues).forEach(([key, value]) => {
                if (Array.isArray(value) && value.length === 0) return;
                if (value === null || value === undefined || value === '') return;
                nonEmptyFilters[key] = value;
            });

            if (!isEdit && Object.keys(nonEmptyFilters).length === 0) {
                frappe.msgprint(__("No report filters detected to save."));
                return;
            }

            if (isEdit) {
                frappe.db.set_value('Hns Fav Report Config', fav_report_item.name, {
                    report_group: values.report_group,
                    from_date_field: from_date_field,
                    to_date_field: to_date_field,
                    period: values.period
                }).then(() => {
                    frappe.msgprint(__('Favourite report updated successfully'));
                    d.hide();
					me.tabs['changelog_feed'].reload();
					// frappe.ui.tooltip.clear_cache();
					// this.make();
					// frappe.ui.toolbar.clear_cache();
					// frappe.ui.toolbar.reload();
                });
            } else {
                const fav_report_value = `${frappe.query_report.report_name}~${frappe.session.user}~${values.fav_name}`;
                frappe.db.insert({
                    doctype: 'Hns Fav Report Config',
                    favourite_report_name: values.fav_name,
                    user: frappe.session.user,
                    fav_report: fav_report_value,
                    report_group: values.report_group,
                    report: frappe.query_report.report_name,
                    from_date_field: from_date_field,
                    to_date_field: to_date_field,
                    period: values.period,
                    filter: JSON.stringify(nonEmptyFilters),
                    filters_with_values: JSON.stringify(nonEmptyFilters),
                    enabled: 1
                }).then(() => {
                    frappe.msgprint(__("Favourite Report saved successfully."));
                    d.hide();
					me.tabs['changelog_feed'].reload();
					// this.make();
					// frappe.ui.toolbar.clear_cache();
					// frappe.ui.toolbar.setup_awesomebar_help();
					// frappe.ui.toolbar.add_user_details(); 
					// frappe.ui.toolbar.reload();
					// frappe.ui.tooltip.clear_cache();
					// location.reload()
					// setTimeout(() => {
					// 	location.reload();
					// }, 500);
					// window.location.reload();
					
                })
            }
        }
    });

    d.show();
}
window.showFavouriteDialog = showFavouriteDialog;

// komal	-- 04-05-2026 -- nisha maam -- wiki button add -- start
$(document).on("click", ".help-icon", function () {
    let base_url = frappe.boot["Doctype~Hns Url Master~Wiki Url"];
    let final_url = "";

    if (!base_url) {
        frappe.msgprint(__('Base wiki URL not configured'));
        return;
    }

    function build_url(path) {
        return base_url.replace(/\/$/, "") + "/" + path.replace(/^\/+/, "");
    }

    // 1. Report
    if (frappe.query_report && frappe.boot.wiki_map) {
        let key = "Report:-" + frappe.query_report.report_name;
        if (frappe.boot.wiki_map[key]) {
            final_url = build_url(frappe.boot.wiki_map[key]);
        }
    }

    // 2. Doctype
    if (!final_url) {
        let route = frappe.get_route();

        if (route && (route[0] === "List" || route[0] === "Form")) {
            let key = "DocType:-" + route[1];
            if (frappe.boot.wiki_map && frappe.boot.wiki_map[key]) {
                final_url = build_url(frappe.boot.wiki_map[key]);
            }
        }
    }

    if (final_url) {
        window.open(final_url, "_blank");
    } else {
        frappe.msgprint(__('No wiki link found for this page'));
    }
});
// komal	-- 04-05-2026 -- nisha maam -- wiki button add -- end