// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Default Data Generation - Hns Tool", {
	refresh: function(frm) {
        frm.disable_save();
	},
    generate_data: function(frm)
    {
        if(frm.doc.doc_type)
        {
            frappe.dom.freeze(__("Default Data Generation Wait..."));		
            frappe.call({
                method: 'get_detail',
                doc:frm.doc,
                callback: function (r) {
                    frappe.dom.unfreeze();
                    if(r.message)
                    {
                        frm.set_value("data", "["+r.message+"]");
                        frm.refresh_fields("data");
                        frappe.msgprint(__("Data Generation Successfully."))
                    }
                    else
                    {
                        frm.set_value("data", "");
                        frm.refresh_fields("data");
                        frappe.msgprint(__("Data Not Found."))
                    }
                }
            });
        }
        else
        {
            frappe.msgprint(__("Please Select Doctype."))
        }
    }
});
