// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Payment Updation", {
    refresh: function(frm)
    {
        frm.disable_save();

        
        frm.add_custom_button(__('Save'), () => {
            if(frm.doc.items.length > 0)
            {
                frappe.call({
                    method: 'save_detail',
                    doc:frm.doc,
                    callback: function(r) {
                        if(r.message == true)
                        {
                            frappe.msgprint("Payment Detail Updated Successfully.");
                            frm.set_value("items","");
                        }
                    }
                });
            }
            else
            {
                frappe.msgprint("First Get Payment Detail.");
            }
        }).css({
            'background-color':'#000000','color':'#fff',
        });
    },
    onload: function(frm)
    {
        frm.set_value("items","");
    },
    btnok:function(frm){        
        frappe.call({
            method:'add_items',
            doc:frm.doc,
            callback:function(r){
                frm.refresh_fields('items')
            }
        })
    }
});
