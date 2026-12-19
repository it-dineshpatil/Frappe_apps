// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Field Visit Mapping', {
	refresh: function(frm) {
        frm.disable_save();
	},
	generate: function(frm){
		frappe.call({
			method: 'getDataOfTheEmployee',
			doc:frm.doc,
			args: {
				employee: frm.doc.employee,
				date: frm.doc.date
			},
			callback:function(r){
				if (r.message) {
					
					frm.refresh_field('location');
				}
			}
		});
	}
});
