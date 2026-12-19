frappe.provide("hns");
const BACKGROUND_PRINT_THRESHOLD = 25;
$.extend(hns, {
    party_wise_print: function (listview,ref_field = "") {
        // console.log("line 5",ref_field)
        let doctype = listview.doctype;
        let actual_field = get_party_field(doctype, ref_field);
        // console.log("line 8",actual_field)
        if (!actual_field) {
            frappe.msgprint({
                title: __("Missing Field"),
                message: __(`Please provide reference field for <b>${doctype}</b>`),
                indicator: "red"
            });
            return;
        }

        let meta = frappe.get_meta(doctype);
        let field = meta.fields.find(f => f.fieldname === actual_field);

        if (!field) {
            frappe.msgprint({
                title: __("Invalid Field"),
                message: __(`Field <b>${actual_field}</b> does not exist in <b>${doctype}</b>`),
                indicator: "red"
            });
            return;
        }

        let field_label = field.label || "Party";
        listview.page.add_actions_menu_item(__(`${field_label} Wise Print`), function () {
            
            let checked_items = listview.get_checked_items();
            // console.log("line 34",checked_items)
            if (!checked_items.length) {
                frappe.msgprint("Select Records to Generate PDF Print");
                return;
            }
            let d = new frappe.ui.Dialog({
                title: `${field_label} Wise Print Preview`,
                size: 'large',
                fields: [
                    {
                        fieldtype: "Link",
                        fieldname: "print_format",
                        options: "Print Format",
                        label: __("Print Format"),
                        reqd: 1,
                        default: frappe.get_meta(doctype).default_print_format,
                        get_query: () => ({
                            filters: {
                                doc_type: doctype,
                                disabled: 0
                            }
                        }),
                        onchange: () => render_table()
                    },
                    { fieldtype: 'Section Break' },

                    { fieldtype: 'HTML', fieldname: 'download_all' },
                    { fieldtype: 'Column Break' },
                    { fieldtype: 'HTML', fieldname: 'preview_all' },

                    { fieldtype: 'Section Break' },
                    { fieldtype: 'HTML', fieldname: 'html_table' }
                ],
                primary_action_label: 'Close',
                primary_action() {
                    d.hide();
                }
            });

            d.show();
            d.get_field("html_table").$wrapper.on("click", ".hns-bg-download", function () {

                let docs = JSON.parse($(this).attr("data-docs"));
                let print_format = d.get_value("print_format");

                let json_string = JSON.stringify(docs);
                frappe.show_alert({
                    message: __("Generating {0} PDFs in background...", [docs.length]),
                    indicator: "blue"
                });
                d.hide();
                frappe.call("frappe.utils.print_format.download_multi_pdf_async", {
                    doctype: doctype,
                    name: json_string,
                    format: print_format,
                }).then((response) => {

                    let task_id = response.message.task_id;

                    frappe.realtime.task_subscribe(task_id);

                    frappe.realtime.on(`task_complete:${task_id}`, (data) => {

                        frappe.msgprint({
                            title: __("Bulk PDF Export"),
                            message: __("Your PDF is ready for download"),
                            primary_action: {
                                label: __("Download PDF"),
                                client_action: "window.open",
                                args: data.file_url,
                            },
                        });

                        frappe.realtime.task_unsubscribe(task_id);
                        frappe.realtime.off(`task_complete:${task_id}`);
                    });
                });
            });
            d.get_field("download_all").$wrapper.html(`
                <button class="btn btn-default">
                    <i class="fa fa-download"></i> Download All
                </button>
            `);

            d.get_field("preview_all").$wrapper.html(`
                <button class="btn btn-default">
                    <i class="fa fa-eye"></i> Preview All
                </button>
            `);

            d.get_field("preview_all").$wrapper.on('click', () => trigger_all(d, ".hns-open"));
            d.get_field("download_all").$wrapper.off('click').on('click', function () {

                d.fields_dict["html_table"].$wrapper.find(".hns-download").each(function (i) {
                    let btn = $(this);

                    setTimeout(() => {
                        btn.click();
                    }, i * 1200);
                });

                d.fields_dict["html_table"].$wrapper.find(".hns-bg-download").each(function (i) {
                    let btn = $(this);

                    setTimeout(() => {
                        btn.click();
                    }, i * 1500);
                });
            });
            d.get_field("html_table").$wrapper.on("click", ".hns-download", function () {
                let url = $(this).attr("data-url");
                let party = $(this).attr("data-party") || "document";

                // clean filename (remove spaces & special chars)
                party = party.replace(/[^a-z0-9]/gi, "_").toLowerCase();

                fetch(url, {
                    method: "GET",
                    headers: {
                        "X-Frappe-CSRF-Token": frappe.csrf_token
                    }
                })
                .then(res => res.blob())
                .then(blob => {
                    let link = document.createElement("a");
                    link.href = window.URL.createObjectURL(blob);
                    link.download = party + ".pdf";
                    document.body.appendChild(link);
                    link.click();
                    document.body.removeChild(link);
                });
            });
            d.get_field("html_table").$wrapper.on("click", ".hns-open", function () {
                let url = $(this).attr("data-url");
                window.open(url, "_blank");
            });
            render_table();

            function render_table() {
                let print_format = d.get_value("print_format");
                // console.log("line 135",checked_items)
                let html = get_party_wise_table(
                    doctype,
                    checked_items,
                    print_format,
                    ref_field
                );

                d.get_field("html_table").$wrapper.html(html);
            }

        });
    }
});
// komal -helper function for party wise print - start - 22-05-2026 
function get_party_field(doctype, ref_field) {
    const map = {
        "Sales Invoice": "customer",
        "Delivery Note": "customer",
        "Quotation": "party_name",
        "Sales Order": "customer",
        "Purchase Order": "supplier",
        "Purchase Invoice": "supplier",
        "Purchase Receipt": "supplier",
    };

    // if (map[doctype]) {
    //     return map[doctype];
    // }

    if (ref_field) {
        return ref_field;
    }else{
        return map[doctype];
    }

    return null; 
}

function group_by_party(data, doctype,ref_field) {
    let party_map = {};
    let party_field = get_party_field(doctype,ref_field);
    // console.log("line 175",data)
    data.forEach(d => {
        let party = d[party_field] || "Unknown";

        if (!party_map[party]) {
            party_map[party] = [];
        }

        party_map[party].push(d.name);
    });

    return party_map;
}

function get_party_wise_table(doctype, selected_data, print_format,ref_field) {
    // console.log("line 190",selected_data)
    let grouped = group_by_party(selected_data, doctype,ref_field);
    let actual_field = get_party_field(doctype, ref_field);
    let field_label = frappe.get_meta(doctype).fields.find(f => f.fieldname === actual_field)?.label || "Party";
    let table = `
        <table class="table table-bordered">
            <thead>
                <tr>
                    <th>${field_label}</th>
                    <th>Documents</th>
                    <th>Download</th>
                    <th>Preview</th>
                </tr>
            </thead>
            <tbody>
    `;

    Object.keys(grouped).forEach(party => {

        let docs = grouped[party];
        docs.sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));
        let json_string = JSON.stringify(docs);

        let is_background = docs.length > BACKGROUND_PRINT_THRESHOLD;

        let download_action = "";
        let preview_action = "";

        if (is_background) {
           
            download_action = `
                <a class="btn btn-xs btn-primary hns-bg-download"
                    data-docs='${json_string}'
                    data-party="${party}">
                    <i class="fa fa-download"></i>
                </a>
            `;

            preview_action = `<span class="text-muted">Not Available</span>`;
        } else {
          
            let base = "/api/method/frappe.utils.print_format.download_multi_pdf?" +
                "doctype=" + encodeURIComponent(doctype) +
                "&name=" + encodeURIComponent(json_string) +
                "&format=" + encodeURIComponent(print_format);

            download_action = `
                <a class="btn btn-default hns-download"
                    data-url="${base}&preview=0"
                    data-party="${party}">
                    <i class="fa fa-download"></i>
                </a>
            `;

            preview_action = `
                <a class="btn btn-xs btn-default hns-open"
                    data-url="${base}&preview=1">
                    <i class="fa fa-eye"></i>
                </a>
            `;
        }

        table += `
            <tr>
                <td>${party}</td>
                <td>${docs.join(", ")}</td>
                <td>${download_action}</td>
                <td>${preview_action}</td>
            </tr>
        `;
    });

    table += `</tbody></table>`;

    return table;
}

function trigger_all(dialog, selector) {
    let elements = dialog.fields_dict["html_table"].$wrapper.find(selector);

    if (!elements.length) {
        // console.log("No elements found for:", selector);
        return;
    }

    elements.each(function (i, el) {
        setTimeout(() => {
            el.click();
        }, i * 1500);
    });
}
// komal -helper function for party wise print - end - 22-05-2026
