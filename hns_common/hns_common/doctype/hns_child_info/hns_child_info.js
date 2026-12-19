// Copyright (c) 2026, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Child Info", {
	onload: function (frm) {
        frm.trigger('setup_fieldname_select');
    },
    doctype_name: function (frm) {
        frm.set_value('applied_field', ''); 
        frm.trigger('setup_fieldname_select');
    },
    setup_fieldname_select: function (frm) {    ///function 
        if (!frm.doc.doctype_name) return;

        frappe.model.with_doctype(frm.doc.doctype_name, function () {
            let fields = frappe.get_doc('DocType', frm.doc.doctype_name).fields;

            let options = fields.map(d => {
                return {
                    label: `${d.label} (${d.fieldname})`,
                    value: d.fieldname
                };
            });
            frm.fields_dict.applied_field.set_data(options);
        });
    },
});
