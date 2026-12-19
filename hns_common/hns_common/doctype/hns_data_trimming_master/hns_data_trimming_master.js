// Copyright (c) 2026, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Data Trimming Master", {
	onload: function (frm) {
        frm.trigger('setup_fieldname_select');
    },
    ref_doctype: function (frm) {
        frm.set_value('date_field', ''); 
        frm.trigger('setup_fieldname_select');
    },
    setup_fieldname_select: function (frm) {    
        if (!frm.doc.ref_doctype) return;

        frappe.model.with_doctype(frm.doc.ref_doctype, function () {
            let fields = frappe.get_doc('DocType', frm.doc.ref_doctype).fields;

            let options = fields.filter(d => d.fieldtype === "Date").map(d => {
                return {
                    label: `${d.label} (${d.fieldname})`,
                    value: d.fieldname
                };
            });
            frm.fields_dict.date_field.set_data(options);
        });
    },
});
