// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Role Parameter", {
	refresh(frm) {
        frm.set_query("doc_type", function () {
            return {
                filters: {
                    issingle:0,
                    istable:0
                },
            };
        });
        frm.set_query("role", function () {
            return {
                filters: {
                    disabled:0
                },
            };
        });
        get_meta_fields(frm)
        toggle_fields(frm)
	},
    doc_type(frm) {
        get_meta_fields(frm)
    },
    child_doc_type(frm) {
        frm.set_value("field_name", '')
        frm.refresh_field("field_name")
        get_meta_fields(frm)
    },
    apply_on_child(frm) {
        frm.set_value("field_name", '')
        frm.refresh_field("field_name")
        if(!frm.doc.apply_on_child){
            frm.set_value("child_doc_type", '')
            frm.refresh_field("child_doc_type")            
        }
        get_meta_fields(frm)
    },
    field_name(frm) {
        if(frm.doc.doc_type && frm.doc.field_name && !frm.doc.apply_on_child){
            frappe.model.with_doctype(frm.doc.doc_type, function () {
                let meta = frappe.get_meta(frm.doc.doc_type);
                $.map(meta.fields, function (d) {
                    if (d.fieldname == frm.doc.field_name){
                        frm.set_value("field_type",d.fieldtype)
                        frm.refresh_field("field_type")
                        toggle_fields(frm)
                    }
                })
            });
        }
        else if(frm.doc.doc_type && frm.doc.field_name && frm.doc.apply_on_child){
            frappe.model.with_doctype(frm.doc.doc_type, function () {
                let meta = frappe.get_meta(frm.doc.doc_type);
                $.map(meta.fields, function (d) {
                    if (d.fieldname == frm.doc.child_doc_type){
                        frappe.model.with_doctype(d.options, function () {
                            let child_meta = frappe.get_meta(d.options);
                            $.map(child_meta.fields, function (c) {
                                if (c.fieldname == frm.doc.field_name){
                                    frm.set_value("field_type",c.fieldtype)
                                    frm.refresh_field("field_type")
                                    toggle_fields(frm)
                                }
                            })
                        });
                    }
                })
            });
        }
    }
});

function get_meta_fields(frm){
    if(frm.doc.doc_type){
        var field_list = [];
        var child_doctypes = [];
        var child_field_list = [];
        frappe.model.with_doctype(frm.doc.doc_type, function () {
            let meta = frappe.get_meta(frm.doc.doc_type);
            $.map(meta.fields, function (d) {
                if (["Data", "Link", "Check", "Select"].includes(d.fieldtype) && d.hidden === 0 && d.read_only === 0){
                    let field_label = d.label + " (" + d.fieldname +")"
                    field_list.push({
                        "label" :field_label,
                        "value" :d.fieldname
                    })
                }
                if (["Table"].includes(d.fieldtype)){
                    let field_label = d.options + " (" + d.fieldname +")"
                    child_doctypes.push({
                        "label" :field_label,
                        "value" :d.fieldname
                    })
                }
            })

            frm.fields_dict.child_doc_type.set_data(child_doctypes)
            frm.refresh_field("child_doc_type")

            if(!frm.doc.apply_on_child){
                frm.fields_dict.field_name.set_data(field_list)
                frm.refresh_field("field_name")
            }
            else if(frm.doc.apply_on_child && frm.doc.child_doc_type){
                frappe.model.with_doctype(frm.doc.doc_type, function () {
                    let meta = frappe.get_meta(frm.doc.doc_type);
                    $.map(meta.fields, function (d) {
                        if (d.fieldname == frm.doc.child_doc_type){
                            frappe.model.with_doctype(d.options, function () {
                                let child_meta = frappe.get_meta(d.options);
                                $.map(child_meta.fields, function (d) {
                                    if (["Data", "Link", "Check", "Select"].includes(d.fieldtype) && d.hidden === 0 && d.read_only === 0){
                                        let field_label = d.label + " (" + d.fieldname +")"
                                        child_field_list.push({
                                            "label" :field_label,
                                            "value" :d.fieldname
                                        })
                                    }
                                })
                            });
                        }
                    })
                });
                frm.fields_dict.field_name.set_data(child_field_list)
                frm.refresh_field("field_name")
            }
        });
        
    }
}

function toggle_fields(frm){
    if(["Data", "Check"].includes(frm.doc.field_type)){
        frm.toggle_display("set_value", false);
    }
    else if(["Link", "Select"].includes(frm.doc.field_type)){
        frm.toggle_display("set_value", true);
    }
}