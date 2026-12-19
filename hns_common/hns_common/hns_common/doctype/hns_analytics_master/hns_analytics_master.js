// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Analytics Master", {
	refresh: function(frm) {
        set_doctype_field_filter(frm);
        if(frm.doc.doc_type)
        {
            set_field_auto_options(frm);
            check_child_item(frm);
        }
        set_child_filter(frm);
        if(frm.doc.child_doctype)
        {
            set_child_field_option(frm);
        }
        if(!frm.is_new())
        {
            frm.set_df_property("display_mode","read_only",1);
            frm.set_df_property("doc_type","read_only",1);
        }
	},
    display_mode: function(frm)
    {
        set_doctype_field_filter(frm);
        if(frm.doc.doc_type)
        {
            set_field_auto_options(frm);
        }
    },
    doc_type: function(frm)
    {
        set_field_auto_options(frm);
        check_child_item(frm);
        if(frm.is_new())
        {
            frappe.call({
                method: "get_insert_after",
                doc:frm.doc,
                callback: function (r) {
                    if(r.message)
                    {
                        var data = r.message;
                        frm.set_value("insert_after", data);
                        frm.set_df_property("insert_after","read_only",1);
                    }
                }
            });
        }
    },
    is_child: function(frm)
    {
        set_child_filter(frm);
    },
    child_doctype: function(frm)
    {
        set_child_field_option(frm);
        var child_field;
        frappe.model.with_doctype(frm.doc.doc_type, function () {
            let meta = frappe.get_meta(frm.doc.doc_type);
            $.map(meta.fields, function (d) {
                if (["Table"].includes(d.fieldtype))
                    if(d.options == frm.doc.child_doctype)
                    {
                        child_field = d.fieldname;
                    }
            });
            frm.set_value("child_fieldname", child_field);
            frm.refresh_field("child_fieldname");
        });
    }
});

function set_doctype_field_filter(frm)
{
    if(frm.doc.display_mode == "Popup")
    {
        frm.set_query("doc_type", function () {
            return {
                filters: {
                    is_submittable:1
                },
            };
        });
    }
    else
    {
        frm.set_query("doc_type", function () {
            return {
                filters: {
                    istable:0
                },
            };
        });
    }
}

function set_field_auto_options(frm)
{
    if(frm.doc.doc_type)
    {
        var items = [];
        var options = [];
        frappe.model.with_doctype(frm.doc.doc_type, function () {
            let meta = frappe.get_meta(frm.doc.doc_type);
            $.map(meta.fields, function (d) {
                if (!["Section Break", "Column Break", "Table", "Tab Break", "HTML"].includes(d.fieldtype)) 
                {
                    items.push({
                        "label" : d.label+" ("+d.fieldname+ ")",
                        "value" : d.fieldname
                    });
                }
                if (["Link"].includes(d.fieldtype))
                    if(d.options == "Hns Analytics Master")
                    {
                        options.push({
                            "label" : d.label+" ("+d.fieldname+ ")",
                            "value" : d.fieldname
                        });
                    }
            });
            frm.fields_dict.fields.set_data(options);
            frm.fields_dict.insert_after.set_data(items);
        });
    }
}

function check_child_item(frm)
{
    if(frm.doc.doc_type)
        child = []
        frappe.model.with_doctype(frm.doc.doc_type, function () {
            let meta = frappe.get_meta(frm.doc.doc_type);
            $.map(meta.fields, function (d) {
                if (["Table"].includes(d.fieldtype))
                {
                    child.push(d.fieldname);
                }
            });
        });
        if(child.length > 0)
            frm.set_df_property("is_child","hidden",0);
}

function set_child_filter(frm)
{
    if(frm.doc.is_child == 1)
    {
        var child_items =[];
        frappe.model.with_doctype(frm.doc.doc_type, function () {
            let meta = frappe.get_meta(frm.doc.doc_type);
            $.map(meta.fields, function (d) {
                if (["Table"].includes(d.fieldtype)) {
                    child_items.push(d.options);
                }
            });
            frm.set_query("child_doctype", function () {
                return {
                    filters: {
                        name: ['In', child_items]
                    },
                };
            });
        });
    }
}

function set_child_field_option(frm)
{
    var options = [];
    frappe.model.with_doctype(frm.doc.child_doctype, function () {
        let meta = frappe.get_meta(frm.doc.child_doctype);
        $.map(meta.fields, function (d) {
            if (["Link"].includes(d.fieldtype))
                if(d.options == "Hns Analytics Master")
                {
                    options.push({
                        "label" : d.label+" ("+d.fieldname+ ")",
                        "value" : d.fieldname
                    });
                }
        });
        frm.fields_dict.fields.set_data(options);
    });
}