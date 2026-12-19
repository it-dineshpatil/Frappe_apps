// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Alter View and SP', {
    refresh(frm) {
        if (frm.is_new()) return;

        frm.clear_custom_buttons();

        if (frm.doc.mode === "View" || frm.doc.mode === "Browse") {
            frm.add_custom_button(__('Test View'), () => {
                frappe.call({
                    method: "run_view",
                    doc:frm.doc,
                    args: {
                        docname: frm.doc.name
                    },
                    callback(r) {
                        if (r.message) {
                            frappe.msgprint(r.message);
                        }
                    }
                });
            });
            frm.btn_hns("Test View");
        } else {
            frm.add_custom_button(__('Test SP'), () => {
                let d = new frappe.ui.Dialog({
                    title: 'SP Parameter Info',
                    fields: [
                        {
                            label: 'SP Name',
                            fieldname: 'sp_name',
                            fieldtype: 'Data',
                            default: frm.doc.name,
                            read_only: 1
                        },
                        {
                            label: 'Parameter Table',
                            fieldname: 'p_table',
                            fieldtype: 'Table',
                            in_place_edit: true,
                            fields: [
                                {
                                    label: 'Parameter Name',
                                    fieldname: 'p_name',
                                    fieldtype: 'Data',
                                    in_list_view: 1
                                },
                                {
                                    label: 'Parameter Value',
                                    fieldname: 'p_value',
                                    fieldtype: 'Data',
                                    in_list_view: 1
                                }
                            ]
                        }
                    ],
                    primary_action_label: 'Submit',
                    primary_action(values) {
                        frappe.call({
                            method: "run_sp",
                            doc:frm.doc,
                            // args: {
                            //     docname: frm.doc.name,
                            //     // parameters:values.p_table
                            // },
                            callback(r) {
                                if (r.message) {
                                    frappe.msgprint(r.message);
                                }
                            }
                        });
                        d.hide();
                    }
                });
                d.show();
            });
            frm.btn_hns("Test SP");
        }
    }
});

