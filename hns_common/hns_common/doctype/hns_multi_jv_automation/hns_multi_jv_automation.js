// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Multi JV Automation", {
	onload(frm) {
        frappe.call({
			method: "hns_common.hns_common.doctype.hns_multi_jv_automation.hns_multi_jv_automation.get_naming_series_and_type",
			callback: function(r){
				if(r.message) {
					frm.set_df_property("jv_series", "options", r.message.series);
                    frm.set_df_property("entry_type", "options", r.message.type);
				}
			}
		});
	},
    refresh:function(frm){
        frappe.call({
			method: "hns_common.hns_common.doctype.hns_multi_jv_automation.hns_multi_jv_automation.get_naming_series_and_type",
			callback: function(r){
				if(r.message) {
					frm.set_df_property("jv_series", "options", r.message.series);
                    frm.set_df_property("entry_type", "options", r.message.type);
				}
			}
		});
        // console.log("line 29",frm.doc.company)
        frm.set_query("account", function () {
			return {
				filters: {
                    is_group:0,
                    company:frm.doc.company
				}
			}
		});
        frm.set_query("account","items", function () {
			return {
				filters: {
                    is_group:0,
                    company:frm.doc.company,
                    account_currency:['in',['INR']]
				}
			}
		});
    },
	party_type:function(frm){
		let child = frm.add_child("items");
		child.party_type = frm.doc.party_type;
		frm.refresh_field("items");
	},
});
frappe.ui.form.on('Hns Multi JV Automation Items', {
    party:function(frm, cdt, cdn) {
        let row = locals[cdt][cdn];

        if (row.party_type && row.party && frm.doc.company) {
            frappe.call({
                method: "hns_common.hns_common.doctype.hns_multi_jv_automation.hns_multi_jv_automation.fetch_party_account",
                args: {
                    party_type: row.party_type,
                    party: row.party,
                    company: frm.doc.company
                },
                callback: function(r) {
                    if (r.message) {
						console.log("line 65",r.message)
                        frappe.model.set_value(cdt, cdn, "account", r.message);
                    }
                }
            });
        }
    },
	account: function(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        if (row.party_type && row.party && frm.doc.company) {
            frappe.call({
                method: "hns_common.hns_common.doctype.hns_multi_jv_automation.hns_multi_jv_automation.fetch_party_account",
                args: {
                    party_type: row.party_type,
                    party: row.party,
                    company: frm.doc.company
                },
                callback: function(r) {
                    if (r.message && row.account !== r.message) {
                        frappe.model.set_value(cdt, cdn, "party_type", "");
                        frappe.model.set_value(cdt, cdn, "party", "");
                    }
                }
            });
        }
    },
    amount:function(frm){
        update_total_amount(frm)
    },
    items_remove(frm) {
        update_total_amount(frm)
    },
	
});

function update_total_amount(frm) {
     let total = 0;
        if (frm.doc.items) {
            total = frm.doc.items.reduce((sum, row) => sum + (row.amount || 0), 0);
        }
        frm.set_value("total_amount", total);
        frm.refresh_field("total_amount");
}
