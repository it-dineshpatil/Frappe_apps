
class hnsCustomQueryReport extends frappe.views.QueryReport {

	// add_chart_buttons_to_toolbar(show) {
	// 	super.add_chart_buttons_to_toolbar(show);
	// 	this.page.add_inner_button(__('<i class="fa fa-question" style="font-size:20px; color:#007cff;"></i>'), function () {
    //         let base_url = frappe.boot["Doctype~Hns Url Master~Wiki Url"];
    //         if (frappe.boot["report_wiki"] && frappe.boot.report_wiki[frappe.query_report.report_name] && base_url){
    //             let report_wiki = frappe.boot.report_wiki[frappe.query_report.report_name]
	// 			let report_wiki_url = "";
    //             if (base_url.endsWith("/")){
    //                 if (report_wiki.startsWith("/")){
    //                     report_wiki_url = base_url + report_wiki.substring(1);
    //                 }
    //                 else{
    //                     report_wiki_url = base_url + report_wiki;
    //                 }
    //             }
    //             else{
    //                 if (report_wiki.startsWith("/")){
    //                     report_wiki_url = base_url + report_wiki;
    //                 }
    //                 else{
    //                     report_wiki_url = base_url + "/" + report_wiki;
    //                 }
    //             }
	// 			if (report_wiki_url){
	// 				window.open(report_wiki_url, '_blank')
	// 			}
    //         }
    //         else{
    //             frappe.msgprint(__('No wiki link found for this report'))
    //         }
    //     })				
	// }
	
	
	load_report(route_options) {
		super.load_report(route_options);
		// console.log("line 40",frappe.query_report)
		// console.log("line 41",frappe.query_report.report_doc)
		let items = [
			{
				label: __("Add Favourite"),
				action: () => {					
					showFavouriteDialog('add')
				},
				standard: true,
			},
			{
				label: __("Add Report to Merge"),
				action: () => {					
					gen_report_pdf()
				},
				standard: true,
			},
			{
				label: __("Merge PDF"),
				action: () => {					
					merge_report_pdf()
				},
				standard: true,
			},
			{
				label: __("Hns Export"),
				action: () => {					
					get_selected_row_export_report(this)
				},
				standard: true,
			},
			{
				label: __("Setup Info Robot"),
				action: () => {					
					set_filters()
				},
				standard: true,
			},
			{
				label: __("Clone Report"),
				action: () => {					
					standard_clone()
				},
				standard: true,
			}
		]
		if (frappe.boot.setup_wizard_not_required_apps.includes("hns_whatsapp")){
			items.push(
				{
					label: __("Send Report via WhatsApp"),
					action: () => {					
						activity_and_report_send_whatsapp("report");
					},
					standard: true,
				}
			)
		}		

		items.forEach(a => {			
			this.menu_items.push(a)
		})				
		
	}
	async setup_filters() {
		super.setup_filters();
		const report = this;		
		let filter_area = this.page.page_form;
		await frappe.call({
			method: "hns_common_report.hns_common_reports.doctype.hns_report_setting.hns_report_setting.get_custom_filters",
			args: {
				report_name: this.report_name
			},
			callback: async function (r) {
				if (r.message && r.message.length>0){					
					const flt = r.message.map((df) => {
						if (!df.default){
							delete df.default
						}
						if (!df.options){
							delete df.options
						}
						if (!df.get_data){
							delete df.get_data
						}
						if (!df.on_change){
							delete df.on_change
						}	
						if (!df.width){
							delete df.width
						}					
						if (df.fieldtype == "MultiSelectList" && df.options && !df.get_data){
                            let get_data = `return frappe.db.get_link_options("${df.options}", txt)`;
                            df.get_data = new Function("txt", get_data);
							df.options = ""
                        }
						else if (df.get_data){
                            df.get_data = new Function("txt", df.get_data);							
						}							

						let f = report.page.add_field(df, filter_area);
						if (df.default) {
							f.set_input(df.default);
						}
  											
						if (df.get_query) f.get_query = df.get_query;
						if (df.on_change) f.on_change = new Function(df.on_change);

						df.onchange = () => {
							report.refresh_filters_dependency();

							let current_filters = report.get_filter_values();
							if (
								report.previous_filters &&
								JSON.stringify(report.previous_filters) === JSON.stringify(current_filters)
							) {
								// filter values have not changed
								return;
							}
							// clear previous_filters after 10 seconds, to allow refresh for new data
							report.previous_filters = current_filters;
							setTimeout(() => (report.previous_filters = null), 10000);

							if (f.on_change) {
								if (typeof f.on_change === "string") {
									f.on_change = new Function(f.on_change);
								}
								f.on_change(report);
							}
							else if (!report._no_refresh) {
								report.refresh(true);
							}
						};

						f = Object.assign(f, df);

						return f;
											
					})
					.filter(Boolean);
					flt.forEach(f => report.filters.push(f))
					report.refresh_filters_dependency();
				}
			}
		})			
	}

	render_datatable(){
		super.render_datatable();
		// if (typeof frappe.query_report?.report_settings?.get_datatable_options !== "function") {
		// 	frappe.query_report.report_settings.get_datatable_options = function (options) {
		// 		return merge_datatable_options(options);				
		// 	};
		// }	
		// else
		// {
		// 	if (this?.datatable?.options){
		// 		if (typeof frappe?.query_report?.datatable?.events?.onCheckRow === "function"){
		// 			const old_onCheckRow = frappe.query_report.datatable.events.onCheckRow;
		// 			frappe.query_report.datatable.events.onCheckRow = function (data) {
		// 				old_onCheckRow.call(this, data);
		// 				hns_onCheckRow.call(this, data);
		// 				// if (!data) return;

		// 				// let aClass = ".dt-row.dt-row-" + data[0].rowIndex;

		// 				// let indexes = frappe.query_report.datatable.rowmanager.getCheckedRows();

		// 				// if (indexes.includes(data[0].rowIndex.toString())) {
		// 				// 	frappe.query_report.$report.find(aClass)
		// 				// 		.find(".dt-cell")
		// 				// 		.addClass("report-chk");
		// 				// } else {
		// 				// 	frappe.query_report.$report.find(aClass)
		// 				// 		.find(".dt-cell")
		// 				// 		.removeClass("report-chk");
		// 				// }
		// 			}					
		// 		}
		// 		if (typeof frappe?.query_report?.datatable?.events?.getRowHTML === "function"){
		// 			const old_getRowHTML = frappe.query_report.datatable.events.getRowHTML;					
		// 			frappe.query_report.datatable.events.getRowHTML = function (row, rowIndex) {
		// 				let html = old_getRowHTML
		// 					? old_getRowHTML.call(this, row, rowIndex)
		// 					: frappe.DataTable.prototype.getRowHTML.call(this, row, rowIndex);
		// 				hns_getRowHTML.call(this, row, rowIndex);
		// 				// if (rowIndex % 2 === 0) {
		// 				// 	html = html.replace(
		// 				// 		"<tr",
		// 				// 		'<tr style="background-color:#f0f0f0;"'
		// 				// 	);
		// 				// }

		// 				return html;
		// 			}
		// 		}

		// 	}
		// }
		
		
		this.datatable.rowmanager.checkMap = []
		this.datatable.rowmanager.refreshRows()
		this.$page.find(".dt-toast").addClass("hide")
	}

	
	refresh() {
		

		if (typeof frappe.query_report?.report_settings?.get_datatable_options !== "function") {
			frappe.query_report.report_settings.get_datatable_options = function (options) {
				return merge_datatable_options(options);				
			};
		}	
		else
		{
			if (this?.datatable?.options){
				if (typeof frappe?.query_report?.datatable?.events?.onCheckRow === "function"){
					const old_onCheckRow = frappe.query_report.datatable.events.onCheckRow;
					frappe.query_report.datatable.events.onCheckRow = function (data) {
						old_onCheckRow.call(this, data);
						hns_onCheckRow.call(this, data);
						// if (!data) return;

						// let aClass = ".dt-row.dt-row-" + data[0].rowIndex;

						// let indexes = frappe.query_report.datatable.rowmanager.getCheckedRows();

						// if (indexes.includes(data[0].rowIndex.toString())) {
						// 	frappe.query_report.$report.find(aClass)
						// 		.find(".dt-cell")
						// 		.addClass("report-chk");
						// } else {
						// 	frappe.query_report.$report.find(aClass)
						// 		.find(".dt-cell")
						// 		.removeClass("report-chk");
						// }
					}					
				}
				if (typeof frappe?.query_report?.datatable?.events?.getRowHTML === "function"){
					const old_getRowHTML = frappe.query_report.datatable.events.getRowHTML;					
					frappe.query_report.datatable.events.getRowHTML = function (row, rowIndex) {
						let html = old_getRowHTML
							? old_getRowHTML.call(this, row, rowIndex)
							: frappe.DataTable.prototype.getRowHTML.call(this, row, rowIndex);
						hns_getRowHTML.call(this, row, rowIndex);
						// if (rowIndex % 2 === 0) {
						// 	html = html.replace(
						// 		"<tr",
						// 		'<tr style="background-color:#f0f0f0;"'
						// 	);
						// }

						return html;
					}
				}

			}
		}		
		super.refresh();

				
		frappe.query_report.$page.find(".report-footer.hns-footer").remove();
		var $report_footer = $(`<div class="report-footer hns-footer"></div>`).appendTo(
					frappe.query_report.page.main
				);
		var $tree_footer = $(`
			<div style='display: flex;'>
			<div class='checkbox' style='margin-right: 10px;margin-left: 10px;'><label><input type='checkbox' data-action="checkbox">${__("Report Check")}</input></label></div>			
			</div>
		`);
		// <div class='checkExtendColumn'><label><input type='checkbox' data-action="extendcolumn">${__("Extend Column Height")}</input></label></div>
		$($report_footer).append($tree_footer);
		$tree_footer.find(".checkbox").find("[type=checkbox]")[0].checked = true		
		
	}

	get_columns_for_print(print_settings, custom_format) {
		let columns = [];

		if (print_settings && print_settings.columns) {
			columns = this.get_visible_columns().filter((column) =>
				print_settings.columns.includes(column.fieldname)
			);
		} else {
			columns = "" ? this.columns : this.get_visible_columns();
		}

		return columns;
	}

	get_print_template(print_settings, custom_format) {
		return !custom_format ? "print_grid" : custom_format;
	}

	checkbox(){
		if (frappe.query_report.datatable.options.checkboxColumn){
				frappe.query_report.datatable.options.checkboxColumn = false;
			}
		else{
			frappe.query_report.datatable.options.checkboxColumn = true;
		}
		frappe.query_report.render_datatable();
	}
	extendcolumn(){
		const scrollable = document.querySelector(".dt-scrollable");
		if (scrollable) {
			var mapply_css = frappe.query_report.$page.find(".report-footer.hns-footer").find(".checkExtendColumn").find("[type=checkbox]")[0].checked //? false : true
			const observer = new MutationObserver(() => {
				adjustRowHeightsAndScrollbars();
			});

			if (mapply_css){
				observer.observe(scrollable, {
					childList: true,
					subtree: true,
				});
			}
			else{
				adjustRowHeightsAndScrollbars();
			}
		
		}						
	}
}

function adjustRowHeightsAndScrollbars() {
	var apply_css = frappe.query_report.$page.find(".report-footer.hns-footer").find(".checkExtendColumn").find("[type=checkbox]")[0].checked //? false : true
    const minRowHeight = '';
    const maxRowHeight = 200;
    const rows = document.querySelectorAll(".dt-row");

    rows.forEach(row => {
   
        if (row.classList.contains("dt-header")) return;

        row.style.height = "";
        row.style.position = "";
        row.style.top = "";

        const cells = row.querySelectorAll(".dt-cell__content");
        let tallest = minRowHeight;

        cells.forEach(cell => {			
            cell.style.height = apply_css ? "auto":"";
            cell.style.maxHeight = "";
            cell.style.overflowX = apply_css ? "hidden" : "";
            cell.style.whiteSpace = apply_css ? "normal" : "";
            cell.style.wordBreak = apply_css ? "break-word" : "";
            cell.style.display = apply_css ? "block" : "";

            const cellHeight = cell.scrollHeight;
            if (cellHeight > tallest) tallest = Math.min(cellHeight, maxRowHeight);
        });

        row.style.height = apply_css ? `${tallest}px` : "''px";
        cells.forEach(cell => {
            cell.style.height = apply_css ? `${tallest}px` : "''px";
            cell.style.overflowY = tallest === maxRowHeight ? "auto" : "hidden";
			cell.style.overflowY = apply_css ? cell.style.overflowY : "hidden"
        });
    });
}

frappe.views.QueryReport = hnsCustomQueryReport;

function merge_datatable_options(options) {

    const oldEvents = options.events || {};
    const oldGetRowHTML = options.getRowHTML;

    return Object.assign(options, {

        checkboxColumn: true,

        getRowHTML(row, rowIndex) {

            let html = oldGetRowHTML
                ? oldGetRowHTML.call(this, row, rowIndex)
                : frappe.DataTable.prototype.getRowHTML.call(this, row, rowIndex);

			html = hns_getRowHTML.call(this, row, rowIndex);
			
            // if (rowIndex % 2 === 0) {
            //     html = html.replace(
            //         "<tr",
            //         '<tr style="background-color:#f0f0f0;"'
            //     );
            // }

            return html;
        },

        events: Object.assign({}, oldEvents, {

            onCheckRow(data) {

                if (oldEvents.onCheckRow) {
                    oldEvents.onCheckRow.call(this, data);
                }

				hns_onCheckRow.call(this, data);
				
                // // HNS Code
                // if (data && data.length) {

                //     let aClass = ".dt-row.dt-row-" + data[0].rowIndex;

                //     let indexes = frappe.query_report.datatable.rowmanager.getCheckedRows();

                //     if (indexes.includes(data[0].rowIndex.toString())) {
                //         frappe.query_report.$report.find(aClass)
                //             .find(".dt-cell")
                //             .addClass("report-chk");
                //     } else {
                //         frappe.query_report.$report.find(aClass)
                //             .find(".dt-cell")
                //             .removeClass("report-chk");
                //     }
                // }
            }

        })

    });

}


function hns_getRowHTML(row, rowIndex) {
	let html = frappe.DataTable.prototype.getRowHTML.call(this, row, rowIndex);
	if (rowIndex % 2 === 0) {
		html = html.replace(
			"<tr",
			'<tr style="background-color:#f0f0f0;"'
		);
	}

	return html;
}

function hns_onCheckRow(data) {	

	if (data && data.length) {

		let aClass = ".dt-row.dt-row-" + data[0].rowIndex;

		let indexes = frappe.query_report.datatable.rowmanager.getCheckedRows();

		if (indexes.includes(data[0].rowIndex.toString())) {
			frappe.query_report.$report.find(aClass)
				.find(".dt-cell")
				.addClass("report-chk");
		} else {
			frappe.query_report.$report.find(aClass)
				.find(".dt-cell")
				.removeClass("report-chk");
		}
	}
}

function set_filters(){
	frappe.route_options = {
		report: frappe.query_report.report_name,
		subject: frappe.query_report.report_name,
		user: frappe.session.user,
		filters: JSON.stringify(frappe.query_report.get_filter_values()),
		from_report: false
	};

	frappe.new_doc("Hns Info Robot");
}