// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Visit Type", {
	refresh: function(frm) {
		if (frm.doc.is_default) {
            frm.disable_form();
        }
	}
});
