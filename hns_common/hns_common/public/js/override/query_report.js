
class CustomQueryReport extends frappe.views.QueryReport {	
	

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


	// async print_report(print_settings) {
	// 	const filters_html = this.get_filters_html_for_print();
	// 	const landscape = print_settings.orientation == "Landscape";
	// 	// let custom_format = this.report_settings.html_format || null;
	// 	// let print_custom_format = ""
	// 	// if (print_settings.print_format) {
	// 	// 	print_custom_format = await this.get_report_print_format(print_settings.print_format);
	// 	// }
	// 	// custom_format = print_custom_format ? print_custom_format : custom_format
	// 	const custom_format = await this.get_custom_format(print_settings);				

	// 	this.make_access_log("Print", "PDF");

	// 	frappe.render_grid({
	// 		template: this.get_print_template(print_settings, custom_format), //custom_format? custom_format : "print_grid", 
	// 		title: __(this.report_name),
	// 		subtitle: print_settings?.include_filters ? filters_html : null,
	// 		print_settings: print_settings,
	// 		landscape: landscape,
	// 		filters: this.get_filter_values(),
	// 		data: this.get_data_for_print(),
	// 		columns: this.get_columns_for_print(print_settings, custom_format),
	// 		original_data: this.data,
	// 		report: this,
	// 		can_use_smaller_font: this.report_doc.is_standard === "Yes" && custom_format ? 0 : 1,
	// 	});
	// }
}

// frappe.views.QueryReport = CustomQueryReport;