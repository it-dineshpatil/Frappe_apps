// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Url Sub Group Master", {
	onload(frm) {
        if (frm.is_new()){
            frappe.call({
                method: "get_max_sequence",
                doc : frm.doc,
                callback:function(response){
                    console.log("Line 10",response.message)
                    frm.set_value("sequence",response.message)
                }
            })
        }
	},
});
