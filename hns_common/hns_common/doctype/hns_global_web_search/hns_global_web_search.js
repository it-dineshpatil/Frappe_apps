// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Global Web Search", {
    refresh: function(frm,cdt,cdn){
        if(!frm.is_new()){
            frm.set_df_property("base_doctype", 'read_only', 1);
            frm.set_df_property("base_field", 'read_only', 1);
        }
        set_base_field(frm)
        set_link_doctypes(frm)
	},
    base_doctype: function(frm){
        set_base_field(frm)
        set_link_doctypes(frm)
    }
});

frappe.ui.form.on("Hns Global Web Search Item", {
    favicon: function(frm,cdt,cdn){
        let child = locals[cdt][cdn]
        if(child.favicon == "Google"){
            child.url = 'https://www.google.com/search?q='
        }
        else if(child.favicon == "Flipkart"){
            child.url = 'https://www.flipkart.com/search?q='
        }
        else if(child.favicon == "Amazon"){
            child.url = 'https://www.amazon.com/s?k='
        }
        else if(child.favicon == "JustDial"){
            child.url = 'https://www.justdial.com/india/'
        }
        else if(child.favicon == "IndiaMart"){
            child.url = 'https://dir.indiamart.com/search.mp?ss='
        }
        else{
            child.url = ''
        }
        frm.refresh_field("details")
    }
})

frappe.ui.form.on("Hns Global Web Search DocType", {
    apply_doctype: function(frm,cdt,cdn){
        set_event_field(frm,cdt,cdn,true)
    }
})

function set_base_field(frm){
    if(frm.doc.base_doctype){
        var field_list = [];
        frappe.model.with_doctype(frm.doc.base_doctype, function () {
            let meta = frappe.get_meta(frm.doc.base_doctype);
            $.map(meta.fields, function (d) {
                console.log("Line 31:",d)
                let field_label = d.label + " (" + d.fieldname +")"
                field_list.push({
                    "label" :field_label,
                    "value" :d.fieldname
                }
                    
                )
            })
            // var base_field = frappe.meta.get_docfield("Hns Global Web Search","base_field", cur_frm.doc.name);
            // base_field.options = field_list;
            frm.fields_dict.base_field.set_data(field_list)
            frm.refresh_field("base_field")
        });
    }
}

function set_link_doctypes(frm){    
    if(frm.doc.base_doctype){
        frm.set_query("apply_doctype", "doctypes",function(doc, cdt, cdn) {
            return {
                query: 'hns_common.hns_common.doctype.hns_global_web_search.hns_global_web_search.get_link_doctypes',
                filters: {
                    base_doctype: frm.doc.base_doctype
                }
            }
        })
    }
}

function set_event_field(frm,cdt,cdn,reset){
    let child = locals[cdt][cdn]
    child.insert_after_field = ""
    if(child.apply_doctype){
        var field_list = [];
        frappe.model.with_doctype(child.apply_doctype, function () {
            let meta = frappe.get_meta(child.apply_doctype);
            $.map(meta.fields, function (d) {
                if(d.options === frm.doc.base_doctype){
                    let field_label = d.label + " (" + d.fieldname + ")"
                    field_list.push({
                        "label" : field_label,
                        "value" : d.fieldname
                    })
                }
            })
            var insert_after_field = frappe.meta.get_docfield("Hns Global Web Search DocType","insert_after_field", cur_frm.doc.name);
            insert_after_field.options = field_list;
            if(reset){
                frm.fields_dict['doctypes'].grid.reset_grid();
            }
            else{
                frm.fields_dict['doctypes'].grid.refresh();
                frm.refresh_field("doctypes")
            }
        });
    }
}