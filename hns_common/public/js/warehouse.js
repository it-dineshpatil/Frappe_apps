frappe.ui.form.on('Warehouse', {
    refresh(frm) {
        frm.set_query('custom_default_bin', () => {
            return {
                filters: {
                    warehouse: frm.doc.name
                }
            };
        });
        if (!frm.is_new()) {
            frm.add_custom_button('Create Bins', () => {
                let d = new frappe.ui.Dialog({
                    title: __('Create Bins'),
                    fields: [
                        {
                            label: 'Bin Suffix',
                            fieldname: 'bin_suffix',
                            fieldtype: 'Data',
                            length:4,
                            reqd: 1
                        },
                        {
                            label: 'Bin Number',
                            fieldname: 'bin_no',
                            fieldtype: 'Int',
                            length:3,
                            reqd: 1
                        }
                    ],
                    primary_action_label: 'Create',
                    primary_action(values) {
                        let suffix = (values.bin_suffix || '').trim().toUpperCase();
                        let count = parseInt(values.bin_no);

                        if (!suffix || !count || count <= 0 || count >= 1000) {
                            frappe.msgprint(__('Please enter a valid suffix and a number between 1 and 999'));
                            return;
                        }

                        frappe.call({
                            method: "hns_common.warehouse.create_bins",
                            args: {
                                warehouse: frm.doc.name,
                                suffix: suffix,
                                count: count
                            },
                            freeze: true,
                            freeze_message: __("Creating bins..."),
                            callback: function(r) {
                                if (!r.exc) {
                                    frappe.show_alert({
                                        message: __(`Created ${r.message || count} bins successfully`),
                                        indicator: 'green'
                                    });
                                    d.hide();
                                    frm.reload_doc();
                                }
                            }
                        });
                    }
                });

                d.show();
            });
            frm.btn_hns("Create Bins")
        }
    }
});
