// Copyright (c) 2026, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

// Copyright (c) 2026, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Qr Lens Multi Masters", {
	refresh(frm) {

	},
});

frappe.ui.form.on("Hns Qr Lens Multi Master Item", {
	refresh(frm) {

	},
    user: function(frm, cdt, cdn) {
        let child = locals[cdt][cdn];

        let current_user = child.user;
        let existing_users = child.user_list || "";

        if (current_user) {
            let users = existing_users
                ? existing_users.split(",").map(u => u.trim())
                : [];

            // Avoid adding the same user twice
            if (!users.includes(current_user)) {
                users.push(current_user);
            }

            frappe.model.set_value(
                cdt,
                cdn,
                "user_list",
                users.join(", ")
            );
        }
    },
    role: function(frm, cdt, cdn){
        let child = locals[cdt][cdn];

        let current_role = child.role;
        let existing_roles = child.role_list || "";

        if (current_role) {
            let users = existing_roles
                ? existing_roles.split(",").map(u => u.trim())
                : [];

            // Avoid adding the same user twice
            if (!users.includes(current_role)) {
                users.push(current_role);
            }

            frappe.model.set_value(
                cdt,
                cdn,
                "role_list",
                users.join(", ")
            );
        }
    },
});
