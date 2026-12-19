// Copyright (c) 2026, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Voucher Re-Serialise", {
	refresh(frm) {
        frm.disable_save();
        frm.btn_hns("update_voucher");
        frm.set_query("doc_type",function(){
            return{
                filters: {
					name: ["in",["Journal Entry","Purchase Invoice"]]
				}
            };
        });
	},
    doc_type:function(frm){
        frappe.call({
			method: "get_naming_series_and_type",
            doc:frm.doc,
			callback: function(r){
				if(r.message) {
                    // console.log("line 22",r.message)
                    if (frm.doc.company){
                        let filtered = r.message.filter(series => series.includes("custom_hns_company_abbr"));
                        frm.set_df_property("series", "options", filtered);
                    }else{
                        frm.set_df_property("series", "options", r.message);
                    }
				}
			}
		});
    },
    update_voucher:function(frm){
        if(frm.doc.from_date && frm.doc.to_date){
            frappe.call({
                method: "get_doc_entry",
                doc:frm.doc,
                callback: function(r) {
                    if(r.message == "True") {
                        frappe.msgprint(__('Update Voucher No Successfully.'));
                    }
                }
            });
        }
        else{
            frappe.throw("From date And To date Are Required To Update.")
        }
    }
});
