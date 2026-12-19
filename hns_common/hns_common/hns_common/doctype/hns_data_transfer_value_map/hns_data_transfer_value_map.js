// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Data Transfer Value Map", {
	refresh(frm) {
        set_source_field(frm);
        set_source_value(frm);
	},
    doc_type: function(frm)
    {
        set_source_field(frm);
    },
    // is_child: function(frm)
    // {
    //     if(frm.doc.is_child == 1)
    //     {
    //         frm.set_df_property("source_field", "options", "");
    //     }
    //     else
    //     {
    //         frm.set_value("child_doctype", "");
    //         var src_field = []
    //         frappe.model.with_doctype(frm.doc.doc_type, function () {
    //             let meta = frappe.get_meta(frm.doc.doc_type);
    //             $.map(meta.fields, function (d) {
    //                 if (!["Section Break", "Column Break", "Table", "Tab Break", "HTML"].includes(d.fieldtype)) 
    //                 {
    //                     src_field.push(d.fieldname);
    //                 }
    //             });
    //             frm.set_df_property("source_field", "options", src_field);
    //         });
    //     }
    // },
    // child_doctype: function(frm)
    // {
    //     if(frm.doc.child_doctype)
    //     {
    //         var items = [];
    //         frappe.model.with_doctype(frm.doc.child_doctype, function () {
    //             let meta = frappe.get_meta(frm.doc.child_doctype);
    //             $.map(meta.fields, function (d) {
    //                 if (!["Section Break", "Column Break", "Table", "Tab Break"].includes(d.fieldtype)) 
    //                 {
    //                     items.push(d.fieldname);
    //                 }
    //             });
    //             frm.set_df_property("source_field", "options", items);
    //         });
    //     }
    // },
    source_field: function(frm)
    {
        set_source_value(frm);
    }
});

function set_source_field(frm)
{
    if(frm.doc.doc_type)
    {
        // var child_items =[];
        var src_field = [];
        frappe.model.with_doctype(frm.doc.doc_type, function () {
            let meta = frappe.get_meta(frm.doc.doc_type);
            $.map(meta.fields, function (d) {
                // if (["Table"].includes(d.fieldtype)) {
                //     child_items.push(d.options);
                // }
                if (!["Section Break", "Column Break", "Table", "Tab Break", "HTML"].includes(d.fieldtype)) 
                {
                    src_field.push(d.fieldname);
                }
            });
            frm.set_df_property("source_field", "options", ['name'].concat(src_field));
        });
        // if(child_items.length > 0)
        // {
        //     frm.set_df_property("is_child", "hidden", 0);
        //     frm.set_query("child_doctype", function () {
        //         return {
        //             filters: {
        //                 name: ["in", child_items],
        //             },
        //         };
        //     });
        // }
        // else
        // {
        //     frm.set_df_property("is_child", "hidden", 1);
        // }
    }
}

function set_source_value(frm)
{
    if(frm.doc.doc_type && frm.doc.source_field)
    {
        frappe.call({
            method: 'frappe.client.get_list',
            args: {
                doctype: frm.doc.doc_type,
                fields: ['distinct ' + frm.doc.source_field],
                limit_page_length: 0
            }
        }).then(r => {
            if (r.message && r.message.length > 0) {
                let options = r.message.map(record => ({
                    "label": record[frm.doc.source_field],
                    "value": record[frm.doc.source_field]
                }));
                
                frm.fields_dict.source_value.set_data(options);
                frm.refresh_field('source_value');
            } else {
                frappe.msgprint('Records not found');
            }
        });
    }
}
