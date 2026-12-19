hns.extend_listview_event("File", "refresh", function (listview) {

    frappe.call({
        method: 'frappe.client.get_count',
        args: {
            doctype: 'File',
            filters: {
                file_url: ['like', '%//drive.google.com%']
            }
        },
        callback: function(r) {

            if (r.message > 0) {

                listview.page.add_inner_button(__("Make Files Private"), function () {

                    let d = new frappe.ui.Dialog({
                        title: __("Make Files Private"),
                        fields: [
                            {
                                label: 'No of Files',
                                fieldname: 'file_no',
                                fieldtype: 'Int',
                                reqd: 1
                            },
                            {
                                label: 'Pending Files',
                                fieldname: 'pending_files',
                                fieldtype: 'Int',
                                read_only: 1
                            }
                        ],

                        primary_action_label: __("Save"),

                        primary_action: (values) => {

                            if (!values.file_no || values.file_no <= 0) {
                                frappe.msgprint(__('Please enter a valid number of files.'));
                                return;
                            }

                            if (values.file_no > 5000) {
                                frappe.msgprint(__('No of Files cannot be greater than 5000.'));
                                return;
                            }

                            if (values.file_no > r.message) {
                                frappe.msgprint(__('No of Files cannot be greater than Pending Files.'));
                                return;
                            }

                            d.hide();

                            frappe.call({
                                method: 'hns_common.custom_file.make_google_drive_file_private',
                                args: {
                                    file_no: values.file_no
                                },
                                freeze: true,
                                freeze_message: __('Removing public access...'),

                                callback: function(r) {
                                    if (r.message && r.message.success) {
                                        frappe.msgprint({
                                            title: __('Success'),
                                            message: r.message.message,
                                            indicator: 'green'
                                        });
                                    }
                                }
                            });
                        }
                    });

                    d.set_value('pending_files', r.message);
                    d.show();

                }).css({
                    'background-color': '#000',
                    'color': 'white'
                });
            }
        }
    });

});