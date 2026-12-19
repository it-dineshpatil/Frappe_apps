// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Profit Share", {
    refresh:function(frm){
        if (frm.doc.company) {
			frm.fields_dict['share_details'].grid.get_field('gl_account').get_query = function(doc, cdt, cdn) {
                return {
                    filters: {
                        company: frm.doc.company,
                        is_group:0
                    }
                };
            };
        } 
    }
});

frappe.ui.form.on("Hns Profit Share Item", {
    share_details_remove(frm) {
        update_total_share(frm);
    },
    share(frm) {
        update_total_share(frm);
    },
    gl_account:function(frm,cdt,cdn){
        let current_row = locals[cdt][cdn];
        let current_gl = current_row.gl_account;

        if (!current_gl) return;

        let duplicates = frm.doc.share_details.filter(row => row.gl_account === current_gl);

        if (duplicates.length > 1) {
            frappe.msgprint(__('GL Account "{0}" is already selected in another row.', [current_gl]));
            frappe.model.set_value(cdt, cdn, 'gl_account', null);
        }
    }
});


function update_total_share(frm) {
    let total = 0;
    if (frm.doc.share_details) {
        total = frm.doc.share_details.reduce((sum, row) => sum + (row.share || 0), 0);
    }
    frm.set_value("total_share", total);
    frm.refresh_field("total_share");
}
