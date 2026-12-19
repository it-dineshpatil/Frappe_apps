// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Depreciation posting Tool", {
    posting:function(frm){
        frappe.call({
            method: "hns_post_depreciation_entries",
            doc:frm.doc,
            callback: function(r) {
                if(r.message) {
                }
            }
        });
    }
});
