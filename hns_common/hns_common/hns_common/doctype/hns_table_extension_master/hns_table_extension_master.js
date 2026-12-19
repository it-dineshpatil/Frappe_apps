// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Table Extension Master", {
    after_save:function(){		
		frappe.ui.toolbar.clear_cache()
	},
    refresh: function (frm) {
        if(frm.doc.doc_type){
            const ext_name = `Hns ${frm.doc.doc_type} Ext`;
            frappe.db.exists("DocType", ext_name)
                .then(exists => {
                    if (exists) {
                        frappe.model.with_doctype(frm.doc.doc_type, () => {
                            frappe.model.with_doctype(ext_name, () => {
                                const meta = frappe.get_meta(frm.doc.doc_type);
                                const ext_meta = frappe.get_meta(ext_name);

                                const fieldnames = meta.fields
                                    .filter(df => df.is_virtual === 1)
                                    .map(df => df.fieldname);

                                frm.fields_dict["fields"].grid.update_docfield_property(
                                    "field_name","options",fieldnames.join("\n"));

                                const ext_fieldnames = ext_meta.fields
                                    .filter(df => !["Section Break", "Column Break", "Table"].includes(df.fieldtype) &&
                                    df.fieldname !== "ref_voucher")
                                    .map(df => df.fieldname);

                                frm.fields_dict["fields"].grid.update_docfield_property(
                                    "extend_field_name","options",ext_fieldnames.join("\n"));
                            });
                        });
                    } else {
                        frm.set_value('doc_type', '')
                        frappe.throw(`DocType <b>${ext_name}</b> not found.`);
                    }
                });
        }
    },
	doc_type:function(frm) {
        if(frm.doc.doc_type){
            const ext_name = `Hns ${frm.doc.doc_type} Ext`;
            frappe.db.exists("DocType", ext_name)
                .then(exists => {
                    if (exists) {
                        frappe.model.with_doctype(frm.doc.doc_type, () => {
                            frappe.model.with_doctype(ext_name, () => {
                                const meta = frappe.get_meta(frm.doc.doc_type);
                                const ext_meta = frappe.get_meta(ext_name);

                                const fieldnames = meta.fields
                                    .filter(df => df.is_virtual === 1)
                                    .map(df => df.fieldname);

                                frm.fields_dict["fields"].grid.update_docfield_property(
                                    "field_name","options",fieldnames.join("\n"));

                                const ext_fieldnames = ext_meta.fields
                                    .filter(df => !["Section Break", "Column Break", "Table"].includes(df.fieldtype) &&
                                    df.fieldname !== "ref_voucher")
                                    .map(df => df.fieldname);

                                console.log("line 63",ext_fieldnames)

                                frm.fields_dict["fields"].grid.update_docfield_property(
                                    "extend_field_name","options",ext_fieldnames.join("\n"));
                            });
                        });
                    } else {
                        frm.set_value('doc_type', '')
                        frappe.throw(`DocType <b>${ext_name}</b> not found.`);
                    }
                });
        }
	},
});
frappe.ui.form.on("Hns Table Extension Master Item", {
    field_name:function(frm,cdt,cdn){
        let child = locals[cdt][cdn]

        let duplicate_found = false;

        (frm.doc.fields).forEach(d => {
            if (d.name !== child.name && d.field_name === child.field_name) {
                duplicate_found = true;
            }
        });

        if (duplicate_found) {
            frappe.model.set_value(cdt, cdn, "field_name", "");
            frappe.msgprint(`Field <b>${child.field_name}</b> is already selected.`);
        }
    },
    extend_field_name:function(frm,cdt,cdn){
        let child = locals[cdt][cdn]

        let duplicate_found = false;

        (frm.doc.fields).forEach(d => {
            if (d.name !== child.name && d.extend_field_name === child.extend_field_name) {
                duplicate_found = true;
            }
        });

        if (duplicate_found) {
            frappe.model.set_value(cdt, cdn, "extend_field_name", "");
            frappe.msgprint(`Field <b>${child.extend_field_name}</b> is already selected.`);
        }
    }
});
