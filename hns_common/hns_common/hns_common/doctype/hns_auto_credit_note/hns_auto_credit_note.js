// Copyright (c) 2026, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Auto Credit Note", {
	onload: function(frm) 
    {
        Set_naming_series(frm);
    },
    refresh: function(frm) 
    {
        Set_naming_series(frm);

        frm.set_query("account",function(){
            return{
                filters:{
                    "company":frm.doc.company
                }
            };
        });
    },
    ok:function(frm)
    {
        if(frm.doc.percentage > 0)
        {
            frappe.call({
                method:"add_items"
                ,doc:frm.doc
                ,callback:function(){
                    frm.refresh_fields("items");
                }
            });
        }
        else
        {
            frappe.msgprint("Please Select Percentage");
        }        
    }
});

frappe.ui.form.on("Hns Auto Credit Note Item", {
    before_items_remove:function(frm, cdt, cdn)
    {
        let child=locals[cdt][cdn];
        frm.set_value("total", frm.doc.total-child.creditnote_amount);
    }
})

function Set_naming_series(frm)
{
    frappe.model.with_doctype('Sales Invoice', function() {
        let options = frappe.meta.get_docfield('Sales Invoice', 'naming_series').options;
        if (options) 
        {
            frm.set_df_property('posting_series', 'options', options);
        }
    });
}