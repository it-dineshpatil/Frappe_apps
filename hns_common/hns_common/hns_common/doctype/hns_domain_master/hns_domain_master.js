// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Domain Master", {
	refresh: function(frm) {
        frm.set_query("doc_type", function () {
			return {
				filters: {
					istable: 0,
                    issingle: 0
				}
			}
		});
		frm.set_query("print_format", function () {
			return {
				filters: {
					doc_type: frm.doc.doc_type,
                    disabled: 0
				}
			}
		});
	},
	doc_type:function(frm){
		frm.set_query("print_format", function () {
			return {
				filters: {
					doc_type: frm.doc.doc_type,
                    disabled: 0
				}
			}
		});
	}
});
