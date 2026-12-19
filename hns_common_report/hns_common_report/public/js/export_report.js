function get_selected_row_export_report(report) {
    let visible_idx = report.datatable.rowmanager.getCheckedRows();
        
    if (!visible_idx.length) {
        frappe.msgprint(__("Please select rows."));
        return;
    }

    visible_idx = visible_idx.map(d => parseInt(d));

    let export_dialog = frappe.report_utils.get_export_dialog(
        report.report_name,
        [],
        ({
            file_format,
            export_in_background,
            csv_delimiter,
            csv_quoting
        }) => {

            let args = {
                cmd: "frappe.desk.query_report.export_query",
                report_name: report.report_name,
                file_format_type: file_format,
                filters: report.get_filter_values(true),
                applied_filters: {},
                visible_idx: visible_idx,
                csv_delimiter: csv_delimiter,
                csv_quoting: csv_quoting,
                include_indentation: 0,
                include_filters: 0,
                export_in_background: export_in_background,
                include_hidden_columns: 0,
                custom_columns: report.custom_columns || []
            };

            if (export_in_background) {
                frappe.call({
                    method: args.cmd,
                    args: args
                });
            } else {
                open_url_post(frappe.request.url, args);
            }

            export_dialog.hide();
        }
    );

    export_dialog.show();
}
window.get_selected_row_export_report = get_selected_row_export_report;
