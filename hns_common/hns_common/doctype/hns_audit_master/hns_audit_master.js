// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Audit Master', {
    create_allowed_user: function(frm){
        var user_data = '';
        var select_field = frm.doc.create_allowed_user;
        for (let key in select_field) {
            user_data+=select_field[key]['user']+','
        }
        frm.set_value('create_allowed_user_list',user_data);
    },
    show_allowed_user: function(frm){
        var user_data = '';
        var select_field = frm.doc.show_allowed_user;
        for (let key in select_field) {
            user_data+=select_field[key]['user']+','
        }
        frm.set_value('show_allowed_user_list',user_data);
    },
    action_allowed_user: function(frm){
        var user_data = '';
        var select_field = frm.doc.action_allowed_user;
        for (let key in select_field) {
            user_data+=select_field[key]['user']+','
        }
        frm.set_value('action_allowed_user_list',user_data);
    },	
    status_allowed_user: function(frm){
        var user_data = '';
        var select_field = frm.doc.status_allowed_user;
        for (let key in select_field) {
            user_data+=select_field[key]['user']+','
        }
        frm.set_value('status_allowed_user_list',user_data);
    }	
})
