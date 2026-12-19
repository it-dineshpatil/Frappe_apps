// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Site Controller", {
	refresh:async function(frm) {
        let grid = frm.get_field('module_controller').grid;
        grid.cannot_add_rows = true;
        grid.cannot_delete_rows = true;
        frm.refresh_field('module_controller');
        
        $(frm.fields_dict.module_controller.wrapper)
            .find('.grid-remove-rows')
            .hide();
        
        var murl = cur_frm.doc.site_url.replace("https://","")

        if (frm.doc.site_url.startsWith("https://")){
            murl = cur_frm.doc.site_url.replace("https://","")
        }

        if (frm.doc.site_url.startsWith("http://")){
            murl = cur_frm.doc.site_url.replace("http://","")
        }

        frappe.boot.site_status = false
        await frappe.call({
            method: "hns_common.hns_common.doctype.hns_site_controller.hns_site_controller.check_active_site",
            args : {"site_url":murl},
            callback: function(r) {
                if (r.message) {
                    frappe.boot.site_status = r.message
                }
            }
        });

        if (!frappe.boot.site_status) {
            frm.add_custom_button(__('Active'), function() {                
                frappe.call({
                    method: "hns_common.hns_common.doctype.hns_site_controller.hns_site_controller.action_site",
                    args : {
                        "method":"Activate",
                        "site_url":murl
                    },
                    callback: function(r) {
                        if (r.message) {
                            frm.reload_doc()
                        }
                    }             
                });                
            }, __("Actions"));                        
        }
        if (frappe.boot.site_status) {
            frm.add_custom_button(__('Deactive'), function() {
                frappe.call({
                    method: "hns_common.hns_common.doctype.hns_site_controller.hns_site_controller.action_site",
                    args : {
                        "method":"Deactivate",
                        "site_url":murl
                    },
                    callback: function(r) {
                        if (r.message) {
                            frm.reload_doc()
                        }
                    }
                });                
            }, __("Actions"));
        }

        frm.add_custom_button(__('Disable'), function() { 
            frappe.call({
                method: "hns_common.hns_common.doctype.hns_site_controller.hns_site_controller.action_site",
                args : {
                    "method":"Archive",
                    "site_url":murl
                },
                callback: function(r) {
                    if (r.message) {
                        frm.reload_doc()
                    }
                }
            });                       
        }, __("Actions"));
    },
    // add:function(frm) {
    //     if(frm.doc.total_license){
    //         let total = frm.doc.total_license;
    //         let existing_rows = frm.doc.module_controller ? frm.doc.module_controller.length : 0;
    //         // frm.clear_table('module_controller');

    //         if (existing_rows >= total) {
    //             frappe.msgprint(__('You have already assigned {0} users. Total Licenses must be greater than this number.', [existing_rows]));
    //         }

    //         let rows_to_add = total - existing_rows;

    //         for (let i = 1; i <= rows_to_add; i++) {
    //             let row = frm.add_child('module_controller');
    //             row.module = frm.doc.module
    //             row.start_date = frm.doc.start_date
    //             row.end_date = frm.doc.end_date
    //             row.licence_no = 1000 + existing_rows + i;
    //         }

    //         frm.refresh_field('module_controller');
    //     }
    // }
});
frappe.ui.form.on('Hns Module Purchase', {
    module: function(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        let duplicate = (frm.doc.hns_module_purchase || []).some(d =>
            d.name !== row.name && d.module === row.module
        );
        console.log("line 114",duplicate)
        if (duplicate) {
            frappe.msgprint("This module is already selected in another row.");
            frappe.model.set_value(cdt, cdn, "module", "");
        }
    },
    add: function(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        let module_rows = (frm.doc.module_controller || []).filter(d =>
            d.module === row.module
        );
        let existing_count = module_rows.length;
        let start_no = 1001;
        if (row.nos > existing_count) {
            let to_add = row.nos - existing_count;
            for (let i = 0; i < to_add; i++) {
                let new_row = frm.add_child('module_controller');
                new_row.module = row.module;
                new_row.start_date = row.start_date;
                new_row.end_date = row.end_date;
                new_row.licence_no = start_no + existing_count + i;
            }
        }
        if (row.nos < existing_count) {
            let to_remove = existing_count - row.nos;
            for (let i = 0; i < to_remove; i++) {
                let last_row = module_rows.pop();
                frappe.model.remove_from_locals(last_row.doctype, last_row.name);
            }
        }
        frm.refresh_field('module_controller');
    },
    delete: function(frm,cdt,cdn){
        let row = locals[cdt][cdn];  
        frm.doc.module_controller = (frm.doc.module_controller || []).filter(d =>
            !(d.module === row.module && d.start_date === row.start_date && d.end_date === row.end_date));
        frm.refresh_field('module_controller');
    },
    edit: function(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        (frm.doc.module_controller || []).forEach(d => {
            if (d.module === row.module) {
                d.start_date = row.start_date;
                d.end_date = row.end_date;
            }
        });
        frm.refresh_field('module_controller');
    }
});