// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns UI Template", {
	refresh: function(frm) {
        frm.set_df_property("show_when_list","hidden",true)
        if (frm.is_new()) {
                frm.set_df_property('update', 'hidden', true);
        } else {
            frm.set_df_property('update', 'hidden', false);
        }
        frm.set_query("show_when", function () {
            return {
                filters: {								
                    "reference_doctype" : frm.doc.reference_doctype
                },							
            };
        });
    },

    show_when: function(frm){
        var hns_d = '';
        var select_field = frm.doc.show_when;
        for (let key in select_field) {
            hns_d+=select_field[key]['ui_template']+','
        }
        frm.set_value('show_when_list',hns_d);
    },
    setup_fieldname_select: function (frm) {    ///function 
        if (!frm.doc.reference_doctype) return;

        frappe.model.with_doctype(frm.doc.reference_doctype, function () {
            let fields = frappe.get_doc('DocType', frm.doc.reference_doctype).fields;

            let options = fields.map(d => {
                return {
                    label: `${d.label} (${d.fieldname})`,
                    value: d.fieldname
                };
            });
            frm.fields_dict.field.set_data(options);
        });
    },

    onload: function (frm) {
        frm.trigger('setup_fieldname_select');
    },

    reference_doctype: function (frm) {
        frm.set_value('field', ''); 
        frm.trigger('setup_fieldname_select');
    }
    // ,
    // update: function(frm) {
    //     frappe.call({
    //         method: "set_property_setter",
    //         doc:frm.doc,
    //         args: {
    //             field: frm.doc.field,
    //             ref_doc: frm.doc.reference_doctype,
    //             show_when_list: frm.doc.show_when_list,
    //             ref_doctype: frm.doc.ref_doctype || null
    //         },
    //         callback: function(r) {
    //             if (r.message.status === "updated") {
    //                 frappe.msgprint("Property Setter updated successfully");
    //             } else if (r.message.status === "created") {
    //                 frm.set_value("ref_doctype", r.message.name);
    //                 frappe.msgprint("Property Setter created successfully");
    //                 frm.save();
    //             } else {
    //                 frappe.msgprint("Unexpected response");
    //             }
    //         }
    //     });
    // }
});
