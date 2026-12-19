// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Item Group", {
	group: function(frm) {
        if(frm.doc.group)
        {
            var abbr = frm.doc.group.substring(0, 5);
            frm.set_value("abbr", abbr);
            frm.refresh_field("abbr");
        }
	},
});
