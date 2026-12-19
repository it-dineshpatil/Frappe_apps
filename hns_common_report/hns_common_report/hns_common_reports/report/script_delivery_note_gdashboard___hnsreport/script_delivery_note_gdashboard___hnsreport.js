// Copyright (c) 2016, Frappe Technologies and contributors
// For license information, please see license.txt

frappe.ui.form.on("Script Delivery Note gDashboard - HnsReport", {

    // 🔹 Toggle this to true/false
    debug: true,

    // 🔹 Helper function
    dbg: function(msg, obj = null) {
        if (!this.debug) return;

        if (obj) {
            try {
                msg += "<br><pre>" + JSON.stringify(obj, null, 2) + "</pre>";
            } catch (e) {}
        }

        frappe.msgprint(msg);
        console.log("DEBUG:", msg, obj || "");
    },

    refresh: function (frm) {
        this.dbg("Refresh triggered", frm.doc);

        frm.set_query("document_type", function () {
            return {
                filters: [
                    ["DocType", "issingle", "=", 0],
                    ["DocType", "name", "not in", frappe.model.core_doctypes_list],
                ],
            };
        });

        frm.trigger("set_field_options");

        frm.page.set_primary_action(__("Update"), () => {

            this.dbg("Update button clicked", frm.doc);

            if (!frm.doc.update_value) {
                frappe.throw(__('Field "value" is mandatory.'));
            } else {

                this.dbg("Calling bulk_update");

                frm.call("bulk_update").then((r) => {

                    this.dbg("Server response", r);

                    let failed = r.message || [];

                    this.dbg("Failed list", failed);

                    if (failed.length && !r._server_messages) {
                        frappe.throw(
                            __("Cannot update {0}", [
                                failed.map((f) => (f.bold ? f.bold() : f)).join(", "),
                            ])
                        );
                    } else {
                        frappe.msgprint({
                            title: __("Success"),
                            message: __("Updated Successfully"),
                            indicator: "green",
                        });
                    }

                    frappe.hide_progress();
                    frm.save();
                });
            }
        });
    },

    document_type: function (frm) {
        this.dbg("DocType changed: " + frm.doc.document_type);
        frm.trigger("set_field_options");
    },

    set_field_options(frm) {

        this.dbg("Entered set_field_options");

        if (!frm.doc.document_type) {
            this.dbg("No document_type selected");
            return;
        }

        this.dbg("Selected DocType", frm.doc.document_type);

        frappe.model.with_doctype(frm.doc.document_type, () => {

            let meta = frappe.get_meta(frm.doc.document_type);

            this.dbg("Meta loaded, total fields: " + meta.fields.length);

            let debug_list = [];

            var options = $.map(meta.fields, function (d) {

                debug_list.push(d.fieldname + " (" + d.fieldtype + ")");

                if (d.fieldname && frappe.model.no_value_type.indexOf(d.fieldtype) === -1) {
                    return d.fieldname;
                }
                return null;
            });

            this.dbg("All fields", debug_list);
            this.dbg("Final options", options);

            frm.set_df_property("field", "options", options);
        });
    },
});