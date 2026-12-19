// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Packing List Format', {
	refresh: function(frm) {
		frm.add_custom_button(__('Open Form'), () => {
			frappe.set_route('Form', frm.doc.doc_type, frm.doc.voucher,false);
		}).css({
			'background-color':'black','color':'white',
		});
	}
});
