// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Shipping Port", {
	refresh(frm) {
        frm.set_query("address",function(){
			return{
				filters:{
					address_type:"Other"
				}
			}
		})
	},
});

