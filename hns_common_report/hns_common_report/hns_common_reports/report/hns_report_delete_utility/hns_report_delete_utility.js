// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Hns Report Delete Utility"] = {
    "filters": [
        {
            fieldname: "filt_report_status",
            label: "Report Status",
            fieldtype: "Select",
            options: ["Pending","Success","Failed"],
            default: "Pending",
            on_change: function(report) {
                toggle_delete_button(report);
                frappe.query_report.refresh();
            }
        },
        {
            fieldname: "filt_repo_choice",
            label: "Select Report Choice",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
        },       
    ],
    onload: function(report) {
        hns.report.report_choice(report,"filt_repo_choice")
        toggle_delete_button(report);
    }
}


function toggle_delete_button(report) {
    report.page.remove_inner_button("Delete");

    if (report.get_filter_value("filt_report_status") === "Success") {
        return;
    }

    report.page.add_inner_button(__("Delete"), function() {

        let checked_rows = report.datatable?.rowmanager?.getCheckedRows() || [];
        if (!checked_rows.length) {
            frappe.msgprint("Please select rows first.");
            return;
        }

        let data = report.data;
        let check_data = [];

        $.each(checked_rows, function(i, d) {
            let row = data[d];
            // console.log("Selected Report ID:", row.name);
            check_data.push(row.name);
        });

        let report_list = check_data.join(",");
        frappe.call({
            method: "hns_common_report.hns_common_reports.doctype.hns_report_delete.hns_report_delete.bulk_report_delete",
            args: {
                report_list: report_list
            },
            callback: function(r) {
                frappe.msgprint("Deleted Successfully.");
                report.refresh();
            }
        });

    })
    .css({
        'background-color': '#f1270a',
        'color': 'white',
    })
    .prepend('<i class="fa fa-trash mr-1"></i> ');
}
