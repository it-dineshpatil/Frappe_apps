// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txta

frappe.ui.form.on('Hns Parameters', {
	// refresh: function(frm) {
	// }
	after_save:function(){		
		frappe.ui.toolbar.clear_cache()
	}
});

frappe.ui.form.on('Hns Parameters Item', {
	company: function(frm, cdt, cdn)
	{
		var child = locals[cdt][cdn];
		var fcompany = child.company.map(item => String(item['company'])).join(", ");
		// console.log("Line no 17 : ", fcompany);
		frappe.model.set_value(child.doctype, child.name, "allow_company", fcompany);
	}
});
