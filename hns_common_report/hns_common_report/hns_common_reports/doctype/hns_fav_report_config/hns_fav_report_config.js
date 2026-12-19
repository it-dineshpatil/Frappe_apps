// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Fav Report Config", {
    refresh: function(frm) {
        if (frm.doc.report) {
            frm.trigger("render_filters_table");
            // render_filters_table(frm);
            frm.add_custom_button(__('Open Report'), function() {
                frappe.call({
                    method: "hns_common_report.hns_common_reports.doctype.hns_fav_report_config.hns_fav_report_config.get_fav_link",
                    args: {
                        fv_name: frm.doc.name
                    },
                    callback: function(r) {
                        if (r.message) {
                            window.open(r.message, "_blank");
                        } 
                    }
                });
            });
        }
    },
    report: function(frm) {
        frm.trigger("render_filters_table");
        // render_filters_table(frm);
    },

    before_save: function(frm) {
        if (frm._report_filter_values) {
            frm.set_value("filter", JSON.stringify(frm._report_filter_values));
        }
    },
    favourite_report_name: function(frm) {
        set_fav_report(frm);
    },
    user: function(frm) {
        set_fav_report(frm);
    },
    render_filters_table: async function(frm) {
        const wrapper_field = frm.get_field("filter_display");
        if (!wrapper_field) return;

        let wrapper = $(wrapper_field.wrapper);
        wrapper.empty();

        if (!frm.doc.report) return;

        frappe.call({
            method: "frappe.desk.query_report.get_script",
            args: { report_name: frm.doc.report },
            callback: async function(r) {
                frappe.dom.eval(r.message.script || "");

                const reference_report = frappe.query_reports[frm.doc.report];
                // console.log("line 56", reference_report);

                if (reference_report && reference_report.filters) {
                    const report_filters = reference_report.filters.filter(df => df.fieldtype !== "Break");
                    // console.log("line 62", report_filters);

                    build_report_filter_ui(frm, wrapper, report_filters);
                    return;
                }

                frappe.db.get_value("Report", frm.doc.report, "json", (r) => {
                    if (!r || !r.json) return;

                    let parsed = JSON.parse(r.json);
                    let filters = parsed.filters || {};
                    // console.log("line 61 filters", filters);

                    const report_filters = Object.keys(filters).map(key => ({
                        fieldname: key,
                        label: key.replace(/_/g, " ").replace(/\b\w/g, s => s.toUpperCase()),
                        fieldtype: key.toLowerCase().includes("date") ? "Date" : "Data"
                    }));

                    // console.log("report_filters from JSON:", report_filters);

                    build_report_filter_ui(frm, wrapper, report_filters, filters);
                });
            }
        });
    }


});

function set_fav_report(frm) {
    if(frm.doc.favourite_report_name && frm.doc.user) {
        frm.set_value('fav_report', `${frm.doc.favourite_report_name}~${frm.doc.user}`);
    } else {
        frm.set_value('fav_report', '');
    }
}
function build_report_filter_ui(frm, wrapper, report_filters, source_filters = {}) {
    let saved_filters = {};
    try {
        saved_filters = frm.doc.filter ? JSON.parse(frm.doc.filter) : {};
    } catch (e) {
        saved_filters = {};
    }

    frm._report_filter_values = {};

    report_filters.forEach(f => {
        let value = saved_filters[f.fieldname];

        if (value === undefined || value === null || value === "") {
            value = source_filters[f.fieldname];
        }

        if (Array.isArray(value) && value.length === 0) return;
        if (value === null || value === undefined) return;
        if (typeof value === "string" && value.trim() === "") return;
        if (typeof value === "object" && Object.keys(value).length === 0) return;

        frm._report_filter_values[f.fieldname] = value;
    });

    let table = $(`<table class="table table-bordered" style="margin:0px;">
        <thead>
            <tr>
                <th style="width:50%">${__("Filter")}</th>
                <th>${__("Value")}</th>
            </tr>
        </thead>
        <tbody></tbody>
    </table>`).appendTo(wrapper);

    $('<p class="text-muted small">' + __("Click table to edit") + '</p>').appendTo(wrapper);

    report_filters.forEach(f => {
        const row = $("<tr></tr>").appendTo(table.find("tbody"));
        $("<td>" + f.label + "</td>").appendTo(row);

        let value = frm._report_filter_values[f.fieldname] || "";
        $("<td>" + frappe.format(value, f) + "</td>").appendTo(row);
    });

    table.on("click", function() {
        const dialog = new frappe.ui.Dialog({
            title: __("Set Report Filters"),
            fields: report_filters,
            primary_action: function() {
                const values = this.get_values();
                if (!values) return;
                this.hide();

                let cleaned = {};
                Object.entries(values).forEach(([key, value]) => {
                    if (Array.isArray(value) && value.length === 0) return;
                    if (value === null || value === undefined) return;
                    if (typeof value === "string" && value.trim() === "") return;
                    if (typeof value === "object" && Object.keys(value).length === 0) return;
                    cleaned[key] = value;
                });

                frm._report_filter_values = cleaned;

                table.find("tbody").empty();
                report_filters.forEach(f => {
                    const row = $("<tr></tr>").appendTo(table.find("tbody"));
                    $("<td>" + f.label + "</td>").appendTo(row);

                    let value = frm._report_filter_values[f.fieldname] || "";
                    $("<td>" + frappe.format(value, f) + "</td>").appendTo(row);
                });

                frm.set_value("filter", JSON.stringify(frm._report_filter_values));
            }
        });

        dialog.set_values(frm._report_filter_values);
        dialog.show();
    });

    let date_fields = report_filters
        .filter(df => df.fieldtype === "Date")
        .map(df => ({ label: df.label, value: df.fieldname }));

    frm.set_df_property("from_date_field", "options", date_fields);
    frm.set_df_property("to_date_field", "options", date_fields);

    frm.toggle_display("dynamic_report_filters_section", date_fields.length > 0);
}





