// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Item Subgroup", {
	subgroup: function(frm) {
        if(frm.doc.subgroup)
        {
            var abbr = frm.doc.subgroup.substring(0, 5);
            frm.set_value("abbr", abbr);
            frm.refresh_field("abbr");
        }
	},
});
