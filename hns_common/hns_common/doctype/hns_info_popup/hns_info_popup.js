// Copyright (c) 2026, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Info Popup", {
	refresh(frm) {
        frappe.call({
            method: "get_doctype_without_company",
            doc:frm.doc,
            callback(r) {
                if (r.message) {
                    frm.set_query("doc_type", function () {
                        return {
                            filters: [
                                ["name", "in", r.message]
                            ]
                        };
                    });
                }
            }
        });

        if (frappe.session.user != "Administrator") {
            $("a.dropdown-item:contains('Delete')").closest('li').hide();
            frappe.ui.keys.add_shortcut({
                shortcut: "shift+ctrl+d",
                action: () => frappe.msgprint("You Don't Delete Document"),
                description: __("Delete Document"),
            });
        }

        
        if (!frappe.user.has_role("System Manager")) {
            frm.set_read_only();
        }
	},
    after_save:function(){		
		frappe.ui.toolbar.clear_cache()
	}
});
