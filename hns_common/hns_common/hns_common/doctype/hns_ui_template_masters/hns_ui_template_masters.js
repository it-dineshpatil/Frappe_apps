// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns UI Template Masters", {
    refresh: function (frm) {
        if (!frm.is_new()) {
            frm.add_custom_button(__("Open UI Template"), function () {
                const doctype = "HNS UI Template";
                const route = `/app/${frappe.router.slug(doctype)}/new`;
                window.open(route, "_blank");
            });
            frm.btn_hns("Open UI Template");
        }
        if (frm.doc.reference_doctype) {
            frappe.db.count("Hns UI Template Masters", {
                filters: { reference_doctype: frm.doc.reference_doctype }
            }).then(function(count) {
                frm.set_df_property('insert_after', 'hidden', count >= 1 ? 1 : 0);
            });
        }
    },
	allow_user: function(frm){
        var hns_d = '';
        var select_field = frm.doc.allow_user;
        for (let key in select_field) {
            hns_d+=select_field[key]['user_name']+','
        }
        frm.set_value('allow_user_list',hns_d);
    },
    allow_role: function(frm){
        var hns_d = '';
        var select_field = frm.doc.allow_role;
        for (let key in select_field) {
            hns_d+=select_field[key]['role']+','
        }
        frm.set_value('allow_role_list',hns_d);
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
            frm.fields_dict.insert_after.set_data(options);
        });
    },

    onload: function (frm) {
        frm.trigger('setup_fieldname_select');
    },

   reference_doctype: function (frm) {
        frm.set_value('insert_after', ''); 
        frm.trigger('setup_fieldname_select');

        if (frm.doc.reference_doctype) {
            frappe.db.count("Hns UI Template Masters", {
                filters: { reference_doctype: frm.doc.reference_doctype }
            }).then(function(count) {
                frm.set_df_property('insert_after', 'hidden', count >= 1 ? 1 : 0);
            });
        }
    }

});
