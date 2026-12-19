// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Tool Item Template Clone", {
	refresh(frm) 
    {
        frm.set_query("old_template",function(){
			return{
				filters:{
					"has_variants":1
				}
			}
		});
        frm.set_query("new_template",function(){
			return{
				filters:{
					"has_variants":1
				}
			}
		});
	},
    new_template(frm)
    {
        if(frm.doc.old_template == frm.doc.new_template)
        {
            frappe.throw("Old Template and New Tempalte are Same.");
        }
        else
        {
            frappe.call({
                method: 'check_variant',
                doc:frm.doc,
                callback: function(r) {
                    if(r.message)
                    {
                        frm.set_value("items",r.message);
                        frm.refresh_fields("items");
                    }
                }
            });
        }
    },
    validate: function(frm)
    {
        if(frm.doc.old_template == frm.doc.new_template)
        {
            frappe.throw("Old Template and New Tempalte are Same.");
        }
    }
});
