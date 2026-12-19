// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Machine Master", {
	refresh: function(frm) 
    {
		frm.set_query("department",function(){
            return{
                filters: {
					disable: 0
				}
            }
        })
        frm.set_query("custom_warehouse",function(){
            return{
                filters: {
					company: frm.doc.company
				}
            }
        })
	}
});
