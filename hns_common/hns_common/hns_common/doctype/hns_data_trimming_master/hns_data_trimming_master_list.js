hns.extend_listview_event("Hns Data Trimming Master", "onload", function (listview) {    
     listview.page.add_inner_button(__("Trimming Data"), function () {
            frappe.prompt([
                {
                    fieldtype: "HTML",
                    options: "<p style='font-size:16px; font-weight:bold;'>Who are you?</p>"
                },
                {
                    label: 'Password',
                    fieldname: 'password',
                    fieldtype: 'Password',
                    reqd: 1
                }
            ], (values) => {

                frappe.call({
                    method: "hns_common_report.utils.utils.data_trim_password",
                    async: false,
                    callback: function (r) {
                        if (r.message) {
                            console.log(r.message);
                            if (values.password === r.message) 
                            {
                                let d = new frappe.ui.Dialog({
                                    title: 'Enter details',
                                    fields: [
                                        {
                                            label: 'Date',
                                            fieldname: 'date',
                                            fieldtype: 'Date',
                                            description: '<p style="color:red;">Data trimming equal to(<=) this date</p>'
                                        }
                                    ],
                                    size: 'small', // small, large, extra-large 
                                    primary_action_label: 'Submit',
                                    primary_action(values) {
                                        console.log(values);

                                        frappe.call({
                                            method: "hns_common.hns_common.doctype.hns_data_trimming_master.hns_data_trimming_master.all_trimming_data",
                                            args: {
                                                "date": values.date
                                            },
                                            freeze: true,
                                            async: true,
                                            callback: function(r) {
                                                if(r.message) {
                                                    frappe.msgprint(__('Message'));
                                                }
                                            }
                                        });

                                        d.hide();
                                    }
                                });

                                d.show();
                            } 
                            else 
                            {
                                frappe.msgprint({
                                    title: __(""),
                                    message: __("Incorrect Password"),
                                    indicator: "red"
                                });
                            }
                        }
                    }
                });
            }, __("Authentication Required"), __("Submit"));
        }).css({
            'background-color': '#000','color': 'white',
        });
})