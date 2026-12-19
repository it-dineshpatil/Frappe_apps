// Copyright (c) 2026, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Portal Configuration", {
    refresh(frm) {
        frm.btn_hns("add");
        if (frm.is_new() && frm.doc.mode) {
            frm.set_value("doc_id", frm.doc.mode);
        }
    },
    mode(frm) {
        if (frm.is_new()) {
            frm.set_value("doc_id", frm.doc.mode);
        }
    },

    add(frm) {
        if (!frm.doc.document_referance) {
            frappe.throw(__("Please select Document Reference."));
        }

        const users = (frm.doc.user || []).map(r => r.user_name);
        const roles = (frm.doc.role || []).map(r => r.role);

        if (!users.length && !roles.length) {
            frappe.throw(__("Please select at least one User or Role."));
        }

        const user_str = users.join(", ");
        const role_str = roles.join(", ");

        const exists = (frm.doc.details || []).some(row =>
            row.document_name === frm.doc.document_referance &&
            (row.user || "") === user_str &&
            (row.role || "") === role_str
        );

        if (exists) {
            frappe.throw(__("This combination is already added."));
        }

        frm.add_child("details", {
            document_name: frm.doc.document_referance,
            user: user_str,
            role: role_str,
        });

        frm.refresh_field("details");

        frm.set_value({
            document_referance: "",
            user: [],
            role: [],
        });
    },

    before_save(frm) {
        frm.set_value({
            document_referance: "",
            user: [],
            role: [],
        });
    },
});