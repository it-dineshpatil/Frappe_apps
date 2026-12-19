// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Attachment Master Items", {
	refresh:function(frm){
		if(frm.doc.doc_type)
		{
			frappe.call({
				method: "hns_common.hns_common.doctype.hns_attachment_master_items.hns_attachment_master_items.get_naming_series_and_company",
				args: {
					doctype_name: frm.doc.doc_type
				},
				callback: function(r){
					// console.log("line 10",r.message)
					if(r.message) {
						if (r.message.series) {
							frm.set_df_property("series", "options", r.message.series);
						}
						if (r.message.company) {
							frm.set_value("company", r.message.company);
							frm.set_df_property("company", "hidden", 0);
						}
						else{
							frm.set_df_property("company", "hidden", 1);
						}
					}
				}
			});
		}
	},
	doc_type:function(frm) {
        frappe.call({
			method: "hns_common.hns_common.doctype.hns_attachment_master_items.hns_attachment_master_items.get_naming_series_and_company",
			args: {
				doctype_name: frm.doc.doc_type
			},
			callback: function(r){
                // console.log("line 10",r.message)
				if(r.message) {
					if (r.message.series) {
						frm.set_df_property("series", "options", r.message.series);
					}
					if (r.message.company) {
						frm.set_value("company", r.message.company);
						frm.set_df_property("company", "hidden", 0);
					}
					else{
						frm.set_df_property("company", "hidden", 1);
					}
				}
			}
		});
	},
});
