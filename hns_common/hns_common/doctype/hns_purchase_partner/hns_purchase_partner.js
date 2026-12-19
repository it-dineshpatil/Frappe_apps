// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Purchase Partner", {
	refresh(frm) {
        frm.set_query("partner_group",function(frm){
            return{
                filters:{
                    is_group : 1
                }
            }
        })
	},
});
