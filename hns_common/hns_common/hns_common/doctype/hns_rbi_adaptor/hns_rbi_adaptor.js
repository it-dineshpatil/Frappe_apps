// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns RBI Adaptor", {
    refresh:function(frm){
        frm.set_df_property("items","cannot_add_rows",1)
    }
	,ok:function(frm){
        if(!frm.doc.bank){
            frappe.msgprint("Please Select Bank")
            this.bank.set_focus();
        }
        else{
            frappe.call({
                method:'add_items',
                doc:frm.doc,
                callback:function(r){
                    frm.refresh_fields("items")                
                }                    
            })
        }        
    }
})
frappe.ui.form.on("Hns RBI Adaptor Details", {
    before_items_remove:function(frm,cdt,cdn){
        let child=locals[cdt][cdn]
        frm.set_value("total_amount",frm.doc.total_amount-child.instrument_amt)
    }
})
