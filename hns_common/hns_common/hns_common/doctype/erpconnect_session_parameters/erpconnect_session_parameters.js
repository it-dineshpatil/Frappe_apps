// Copyright (c) 2026, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("ERPConnect Session Parameters", {
	refresh(frm){
        frm.set_query("session_parameter", function() {
          return {
            filters: {
              module: frm.doc.module_name
            }
          };
        });
    },
	user: function(frm){
        var hns_d = '';
        var select_field = frm.doc.user;
        for (let key in select_field) {
            hns_d+=select_field[key]['user_name']+','
        }
        frm.set_value('user_list',hns_d);
    },
    role: function(frm){
        var hns_d = '';
        var select_field = frm.doc.role;
        for (let key in select_field) {
            hns_d+=select_field[key]['role']+','
        }
        frm.set_value('role_list',hns_d);
    }
});
