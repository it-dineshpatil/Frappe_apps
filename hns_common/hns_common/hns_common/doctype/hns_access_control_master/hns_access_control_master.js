// Copyright (c) 2026, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Access Control Master", {
    refresh: function(frm) {
        set_insert_after_options(frm);
    },
	doc_type: function(frm) {
        set_insert_after_options(frm);
	},
});

function set_insert_after_options(frm)
{
    if(frm.doc.doc_type)
    {
        frappe.model.with_doctype(frm.doc.doc_type).then(() => {
            const meta = frappe.get_meta(frm.doc.doc_type);

            const options = meta.fields
                .filter(df => !["Section Break", "Column Break", "Tab Break", "Table"].includes(df.fieldtype))
                .map(df => ({
                    label: `${df.label} (${df.fieldname})`,
                    value: df.fieldname
                }));

            frm.refresh_field("insert_after");

            let control = frm.get_field("insert_after");
            control.set_data(options);
        });
    }
}
