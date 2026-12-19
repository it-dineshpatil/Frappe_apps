frappe.after_ajax(() => {
    if (!frappe.views || !frappe.views.ListView) return;

    const original_get_actions_menu_items = frappe.views.ListView.prototype.get_actions_menu_items;

    frappe.views.ListView.prototype.get_actions_menu_items = function() {
        const doctype = this.doctype;
        const listview = this;

        let actions = [];
        if (original_get_actions_menu_items) {
            actions = original_get_actions_menu_items.call(this);
        }

        // Custom BulkOperations clone
        const bulk_operations = {
            get_letterhead_options: function() {
                const letterhead_options = [__("No Letterhead")];
                frappe.call({
                    method: "frappe.client.get_list",
                    args: {
                        doctype: "Letter Head",
                        fields: ["name", "is_default"],
                        filters: { disabled: 0 },
                        limit_page_length: 0,
                    },
                    async: false,
                    callback(r) {
                        if (r.message) {
                            r.message.forEach((letterhead) => {
                                if (letterhead.is_default) {
                                    letterhead_options.unshift(letterhead.name);
                                } else {
                                    letterhead_options.push(letterhead.name);
                                }
                            });
                        }
                    },
                });
                return letterhead_options;
            },

            print: function(docs) {
                const letterheads = this.get_letterhead_options();
                const print_settings = frappe.model.get_doc(":Print Settings", "Print Settings") || {};
                const allow_print_for_draft = cint(print_settings.allow_print_for_draft || 0);
                const allow_print_for_cancelled = cint(print_settings.allow_print_for_cancelled || 0);
                const is_submittable = frappe.model.is_submittable(doctype);
                const MAX_PRINT_LIMIT = 500;
                const BACKGROUND_PRINT_THRESHOLD = 25;

                if (!docs || docs.length === 0) {
                    frappe.msgprint(__("Select at least 1 record for printing"));
                    return;
                }

                // Filter valid docs
                const valid_docs = docs.filter(doc => {
                    return (!is_submittable
                        || doc.docstatus === 1
                        || (allow_print_for_cancelled && doc.docstatus == 2)
                        || (allow_print_for_draft && doc.docstatus == 0)
                        || frappe.user.has_role("Administrator"));
                });

                if (valid_docs.length === 0) {
                    frappe.msgprint(__("You selected Draft or Cancelled documents"));
                    return;
                }

                if (valid_docs.length > MAX_PRINT_LIMIT) {
                    frappe.msgprint(
                        __("You can only print upto {0} documents at a time", [MAX_PRINT_LIMIT])
                    );
                    return;
                }
                // start -- komal - parameter wise print copy - 26-02-2026
                let print_copy_options = [];
                
                if (frappe.boot["Global~Get Print Copy~Print Copy"]) {
                    let values = frappe.boot["Global~Get Print Copy~Print Copy"];
                    
                    print_copy_options = values.split(",").map(v => {
                        v = v.trim();
                        return {
                            value: v,
                            label: __(v)
                        };
                    });
                }
                // end -- komal - parameter wise print copy - 26-02-2026
                // Build dialog
                const dialog = new frappe.ui.Dialog({
                    title: __("Print Documents"),
                    fields: [
                        {
                            fieldtype: "Select",
                            label: __("Letter Head"),
                            fieldname: "letter_sel",
                            options: letterheads,
                            default: letterheads[0] || __("No Letterhead"),
                        },
                        {
                            fieldtype: "Select",
                            label: __("Print Format"),
                            fieldname: "print_sel",
                            options: frappe.meta.get_print_formats(doctype),
                            default: frappe.get_meta(doctype).default_print_format,
                        },
                        {
                            fieldtype: "Select",
                            label: __("Page Size"),
                            fieldname: "page_size",
                            options: frappe.meta.get_print_sizes(),
                            default: print_settings.pdf_page_size || "A4",
                        },
                        {
                            fieldtype: "Select",
                            label: __("Orientation"),
                            fieldname: "orientation",
                            options: "Portrait\nLandscape",
                            default: "Portrait",
                        },
                        {
                            fieldtype: "Check",
                            label: __("Background Print (required for >25 documents)"),
                            fieldname: "background_print",
                            default: valid_docs.length > BACKGROUND_PRINT_THRESHOLD,
                            read_only: valid_docs.length > BACKGROUND_PRINT_THRESHOLD,
                        },
                        ...(print_copy_options.length ? [{
                            fieldtype: "MultiSelectPills",
                            label: __("Print Copy"),
                            fieldname: "print_copy",
                            options: print_copy_options                            
                        },
                        ] : [])
                    ]
                });

                dialog.set_primary_action(__("Print"), (args) => {
                    if (!args) return;
                    // console.log("line 144",args)
                    const default_print_format = frappe.get_meta(doctype)?.default_print_format || "Standard";
                    const with_letterhead = args.letter_sel == __("No Letterhead") ? 0 : 1;
                    const print_format = args.print_sel ? args.print_sel : default_print_format;
                    const json_string = JSON.stringify(valid_docs.map(d => d.name));;
                    const letterhead = args.letter_sel;

                    let pdf_options;
                    if (args.page_size === "Custom") {
                        if (args.page_height === 0 || args.page_width === 0) {
                            frappe.throw(__("Page height and width cannot be zero"));
                        }
                        pdf_options = JSON.stringify({
                            "page-height": args.page_height,
                            "page-width": args.page_width,
                            "orientation":args.orientation
                        });

                    } else {
                        // ,"print-copy":args.print_copy
                        pdf_options = JSON.stringify({ "page-size": args.page_size, "orientation":args.orientation });
                    }
                    // console.log("line 164",pdf_options)
                    // if (args.print_copy_data) {
                    //     let options_obj = JSON.parse(pdf_options || "{}");
                    //     options_obj.print_copy = args.print_copy_data;
                    //     pdf_options = JSON.stringify(options_obj);
                    // }
                    // console.log("line 169",pdf_options)
                    let print_copy = ""
                    if (args.print_copy){
                        print_copy = args.print_copy.join(", ")
                    }
                    if (args.background_print) {
                        frappe
                            .call("frappe.utils.print_format.download_multi_pdf_async", {
                                doctype: doctype,
                                name: json_string,
                                format: print_format,
                                no_letterhead: with_letterhead ? "0" : "1",
                                letterhead: letterhead,
                                options: pdf_options,
                                print_copy: print_copy
                            })
                            .then((response) => {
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
                    } else {
                        const w = window.open(
                           "/api/method/frappe.utils.print_format.download_multi_pdf?" +
                                "doctype=" +
                                encodeURIComponent(doctype) +
                                "&name=" +
                                encodeURIComponent(json_string) +
                                "&format=" +
                                encodeURIComponent(print_format) +
                                "&no_letterhead=" +
                                (with_letterhead ? "0" : "1") +
                                "&letterhead=" +
                                encodeURIComponent(letterhead) +
                                "&options=" +
                                encodeURIComponent(pdf_options)+
                                "&print_copy=" +
                                encodeURIComponent(print_copy)
                        );

                        if (!w) {
                            frappe.msgprint(__("Please enable pop-ups"));
                        }
                    }
                    dialog.hide();
                });
                // start -- jagruti - parameter wise default print copy - 24-08-2026 - Bhomik sir
                let default_print_copy_options = [];

                if (frappe.boot["Global~Print Copy Default~Print Copy Default"]) {
                    let values = frappe.boot["Global~Print Copy Default~Print Copy Default"];

                    default_print_copy_options = values.split(",").map(v => {
                        return v.trim();
                    }).filter(Boolean);
                }

                dialog.set_value("print_copy", default_print_copy_options);
                // end -- jagruti - parameter wise default print copy - 24-08-2026 - Bhomik sir
                dialog.show();
            }
        };

        const printIndex = actions.findIndex(a => a.label === __("Print"));
        if (printIndex !== -1) {
            actions[printIndex].action = () => bulk_operations.print(listview.get_checked_items());
        } else {
            actions.push({
                label: __("Print"),
                action: () => bulk_operations.print(listview.get_checked_items()),
                standard: true,
            });
        }

        return actions;
    };
});