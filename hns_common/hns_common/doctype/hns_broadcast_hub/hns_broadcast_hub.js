// Copyright (c) 2026, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("HNS Broadcast Hub", {
	// refresh: function(frm) {

    //     console.log("HNS Broadcast Hub Client Script Loaded");

    //     set_to_field_options(frm);
        
    //     if (frm.is_new()) {
    //         frm.remove_custom_button("Get Recipients");
    //         return;
    //     }


    //     frm.add_custom_button(__("Get Recipients"), function () {

    //         if (!frm.doc.base_doctype) {
    //             frappe.msgprint("Please select Base Doctype.");
    //             return;
    //         }

    //         if (!frm.doc.to_field) {
    //             frappe.msgprint("Please select To Field.");
    //             return;
    //         }

    //         frappe.call({
    //             method: "get_recipients",
    //             doc:frm.doc,
    //             freeze: true,
    //             freeze_message: __("Getting Recipients..."),
    //             callback: function(r) {

    //                 if (!r.message) {
    //                     frappe.msgprint("No recipients found.");
    //                     return;
    //                 }

    //                 frm.set_value(
    //                     "email_ids",
    //                     (r.message.email_ids || []).join("\n")
    //                 );

    //                 frm.set_value(
    //                     "total_recipients",
    //                     r.message.total_recipients || 0
    //                 );

    //                 frappe.show_alert({
    //                     message: __("Recipients Loaded"),
    //                     indicator: "green"
    //                 });

    //             }
    //         });

    //     });
        
        
        
    //     if (frm.fields_dict.send && frm.fields_dict.send.$input) {

    //         frm.fields_dict.send.$input .off("click") .on("click", function () {
        
    //                 if (frm.is_dirty()) {
    //                     frappe.msgprint("Please save the document first.");
    //                     return;
    //                 }
        
    //                 if (!frm.doc.email_ids) {
    //                     frappe.msgprint("Please click 'Get Recipients' first.");
    //                     return;
    //                 }
        
    //                 if (!frm.doc.subject) {
    //                     frappe.msgprint("Please enter Subject.");
    //                     return;
    //                 }
        
    //                 if (!frm.doc.body_message) {
    //                     frappe.msgprint("Please enter Body Message.");
    //                     return;
    //                 }
        
    //                 if (!frm.doc.sender_configuration) {
    //                     frappe.msgprint("Please select Sender Configuration.");
    //                     return;
    //                 }
        
    //                 frappe.call({
    //                     method: "send_broadcast_mail",
    //                     doc:frm.doc,
    //                     freeze: true,
    //                     freeze_message: __("Sending Emails..."),
    //                     callback: function (r) {
        
    //                         if (r.message) {
        
    //                             frappe.show_alert({
    //                                 message: __("Emails Sent Successfully"),
    //                                 indicator: "green"
    //                             });
        
    //                         }
        
    //                     }
    //                 });
        
    //             });
        
    //     }

    // },

    // base_doctype: function(frm) {
    //     set_to_field_options(frm);
    // }
    refresh: function(frm) {

        if (frm.is_new()) {
            return;
        }

        frm.remove_custom_button("Get Recipients");

        frm.add_custom_button(__("Get Recipients"), function() {

            if (frm.is_dirty()) {
                frappe.msgprint("Please save the document before getting recipients.");
                return;
            }

            if (!frm.doc.base_doctype) {
                frappe.msgprint("Please select Base Doctype.");
                return;
            }

            if (!frm.doc.communication_mode) {
                frappe.msgprint("Please select Communication Mode.");
                return;
            }

            frappe.call({
                method: "get_recipients",
                doc:frm.doc,
                // args: {
                //     docname: frm.doc.name
                // },
                freeze: true,
                freeze_message: __("Getting Recipients..."),

                callback: async function(r) {

                    if (!r.message) {
                        frappe.msgprint("No recipients found.");
                        return;
                    }

                    let data = r.message;

                    if (frm.doc.communication_mode === "E-mail") {

                        await frm.set_value(
                            "email_ids",
                            (data.email_ids || []).join("\n")
                        );

                        await frm.set_value("mobile_numbers", "");

                    } else if (frm.doc.communication_mode === "WhatsApp") {

                        await frm.set_value(
                            "mobile_numbers",
                            (data.mobile_numbers || []).join("\n")
                        );

                        await frm.set_value("email_ids", "");
                    }

                    await frm.set_value(
                        "total_recipients",
                        data.total_recipients || 0
                    );

                    frappe.show_alert({
                        message: __(
                            "Recipients Loaded: {0}",
                            [data.total_recipients || 0]
                        ),
                        indicator: "green"
                    });
                }
            });
        });

        frm.btn_hns("Get Recipients");

        if (frm.fields_dict.send && frm.fields_dict.send.$input) {

            frm.fields_dict.send.$input
                .off("click")
                .on("click", function() {

                    if (frm.doc.communication_mode !== "E-mail") {
                        frappe.msgprint("Please select E-mail Communication Mode.");
                        return;
                    }

                    if (frm.is_dirty()) {
                        frappe.msgprint("Please save the document first.");
                        return;
                    }

                    if (!frm.doc.email_ids) {
                        frappe.msgprint("Please click 'Get Recipients' first.");
                        return;
                    }

                    if (!frm.doc.subject) {
                        frappe.msgprint("Please enter Subject.");
                        return;
                    }

                    if (!frm.doc.body_message) {
                        frappe.msgprint("Please enter Body Message.");
                        return;
                    }

                    if (!frm.doc.sender_configuration) {
                        frappe.msgprint("Please select Sender Configuration.");
                        return;
                    }

                    frappe.call({
                        method: "send_broadcast_mail",
                        doc:frm.doc,
                        // args: {
                        //     docname: frm.doc.name
                        // },
                        freeze: true,
                        freeze_message: __("Sending Emails..."),

                        callback: function(r) {

                            if (r.message === "Success") {

                                frappe.show_alert({
                                    message: __("Emails Queued Successfully"),
                                    indicator: "green"
                                });

                            }
                        }
                    });
                });
        }
    },

    base_doctype: function(frm) {
        clear_broadcast_recipients(frm);
        frm.set_value("condition_template", "");
    },

    communication_mode: function(frm) {
        clear_broadcast_recipients(frm);
    },

    condition: function(frm) {
        clear_broadcast_recipients(frm);
    },
    setup(frm) {

        frm.set_query("condition_template", function() {
            return {
                filters: {
                    mode: "Condition Template Master",
                    condition_doctype: frm.doc.base_doctype
                }
            };
        });

    },

});

function clear_broadcast_recipients(frm) {

    frm.set_value("email_ids", "");
    frm.set_value("mobile_numbers", "");
    frm.set_value("total_recipients", 0);

}
// function set_to_field_options(frm) {

//     const field_map = {

//         "Customer": [
//             "email_id"
//         ],

//         "Contact": [
//             "email_ids"
//         ]
//     };

//     let options = field_map[frm.doc.base_doctype] || [];

//     frm.set_df_property(
//         "to_field",
//         "options",
//         options.join("\n")
//     );

//     if (!options.includes(frm.doc.to_field)) {
//         frm.set_value("to_field", "");
//     }

//     frm.refresh_field("to_field");
// }