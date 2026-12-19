// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Data InterChange Tool", {
	refresh: function(frm) 
    {
        frm.disable_save();
        frm.add_custom_button(__("Post"), () => frm.trigger("posting")).css({
            'background-color':'#000000','color':'white',
        });
        frm.get_field('details').grid.cannot_add_rows = true;

        frappe.call({
            method: 'get_export_doctype',
            doc:frm.doc,
            callback: function (r) {
                if(r.message){
                    var final_data = r.message;
                    // console.log(final_data);
                    frm.set_query("export_doctype", function () {   
                         return {
                            filters: [
                                ["name","IN",final_data]
                            ]  
                         };
                    });
                }
            }
        });
	},
    get_details: function(frm)
    {
        frappe.call({
            method: 'get_export_details',
            doc:frm.doc,
            callback: function (r) {
                if(r.message)
                {
                    frm.set_value("details", r.message);
                    frm.refresh_fields("details");
                }
            }
        });
    },
    posting: function(frm) 
    {
        frappe.call({
            method: 'set_integration_request',
            doc:frm.doc,
            callback: function (r) {
                if(r.message)
                {
                    frm.set_value("details", r.message);
                    frm.refresh_fields("details");
                }
            }
        });
    }
});
