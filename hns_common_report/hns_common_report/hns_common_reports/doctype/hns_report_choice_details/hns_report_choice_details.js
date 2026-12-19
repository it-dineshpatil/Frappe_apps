// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Report Choice Details', {    
    refresh:function(frm){
        frm.btn_hns("get_base_query");
    },
    select_allowed_user: function(frm){
        var user_list_string = '';
        var select_field = frm.doc.select_allowed_user;
        for (let key in select_field) {
            user_list_string+=select_field[key]['user_name']+','
        }
        frm.set_value('allowed_user_list',user_list_string);
    },
    select_allowed_role: function(frm){
        var user_list_string = '';
        var select_field = frm.doc.select_allowed_role;
        for (let key in select_field) {
            user_list_string+=select_field[key]['role']+','
        }
        frm.set_value('allowed_role_list',user_list_string);
    },
    get_base_query: function (frm) {
        const report_name = frm.doc.report_name;

        if (!report_name) {
            frappe.msgprint(__("Please select Report Name"));
            return;
        }

        const report_queries = frappe.boot.report_queries || {};

        if (report_queries[report_name]) {
            frappe.msgprint({
                title: __("Base Query"),
                message: report_queries[report_name],
                indicator: "green"
            });
        } else {
            frappe.msgprint({
                message: __("No query found for this report"),
                indicator: "orange"
            });
        }
    },
    show_columns: function(frm) {
        if (!frm.doc.items || frm.doc.items.length === 0) return;

        frm.doc.items.forEach(function(row) {
            row.show_column = frm.doc.show_columns ? 1 : 0;
        });

        frm.refresh_field('items');
    }

})