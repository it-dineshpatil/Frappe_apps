function gen_report_pdf() {
    const d = new frappe.ui.Dialog({
        title: 'Add Report to Merge',
        fields: [
            {
                label: 'PDF Name',
                fieldname: 'pdf_name',
                fieldtype: 'Data',
                reqd: 1
            },
            {
                label: 'Orientation',
                fieldname: 'orientation',
                fieldtype: 'Select',
                options:"Portrait\nLandscape",
                reqd: 1,
                default:frappe.query_report.get_columns_for_print().length<=8 ? "Portrait" : "Landscape"
            }
        ],
        primary_action_label: 'Generate PDF',
        primary_action(values) {
            frappe.call({
            method: "hns_common_report.utils.report.pdf_report",
            args: {
                report : frappe.query_report.report_name,
                columns : frappe.query_report.get_columns_for_print(),
                data : frappe.query_report.get_data_for_print(),
                filters : frappe.query_report.get_filter_values(),
                filter_meta : frappe.query_reports[frappe.query_report.report_name],
                print_preview : values.orientation
            },
            callback(r) {
                if (r.message) {
                    const list = JSON.parse(localStorage.getItem("merge_pdf_report") || "[]");
                    list.push({
                        name: r.message.name,
                        display_name: values.pdf_name,
                        content: r.message
                    });
                    localStorage.setItem("merge_pdf_report", JSON.stringify(list));
                    frappe.msgprint("PDF Generated...");
                } else {
                    frappe.msgprint("PDF Generation Failed.");
                }
            }
            });
            d.hide();
        }
    });

    d.show();
}
window.gen_report_pdf = gen_report_pdf;

function merge_report_pdf() {
    const stored = JSON.parse(localStorage.getItem("merge_pdf_report") || "[]");
            
    if (!stored.length) {
        frappe.msgprint("No reports available to merge");
        return;
    }

    const d = new frappe.ui.Dialog({
        title: "Select PDFs to Merge",
        fields: [
            {
                label: "Select PDFs",
                fieldname: "selected_pdfs",
                fieldtype: "MultiCheck",
                options: stored.map((p, i) => ({
                    label: `${p.display_name || "Untitled"}`,
                    value: p.display_name
                })),
                reqd: 1
            }
        ],
        primary_action_label: "Merge and Open",
        primary_action(values) {
            const selectedNames = Array.isArray(values.selected_pdfs) ? values.selected_pdfs : [];

            if (!selectedNames.length) {
                frappe.msgprint("No PDF selected.");
                return;
            }

            // Match selected names to content
            const selected = stored.filter(p => selectedNames.includes(p.display_name));
            const base64_list = selected.map(p => p.content);

            frappe.call({
                method: "hns_common_report.utils.report.merge_pdf_base64",
                args: { pdfs: JSON.stringify(base64_list) },
                callback(r) {
                    if (!r.message) {
                        frappe.msgprint("PDF Merge Failed.");
                        return;
                    }

                    // Convert base64 to blob and open in new tab
                    const blob = new Blob(
                        [Uint8Array.from(atob(r.message), c => c.charCodeAt(0))],
                        { type: "application/pdf" }
                    );
                    window.open(URL.createObjectURL(blob), "_blank");
                }
            });

            // Remove merged PDFs from localStorage
            const remaining = stored.filter(p => !selectedNames.includes(p.display_name));
            if (remaining.length) {
                localStorage.setItem("merge_pdf_report", JSON.stringify(remaining));
            } else {
                localStorage.removeItem("merge_pdf_report");
            }

            d.hide();
        }
    });

    d.show();    

}
window.merge_report_pdf = merge_report_pdf