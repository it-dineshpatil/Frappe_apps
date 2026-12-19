// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Data Transfer Setting", {
	before_save:function(frm)
    {
        if(frm.doc.is_intercompany_transfer == 1)
        {
            if(frm.doc.to_company && frm.doc.from_company)
            {
                frappe.model.get_value("Company",frm.doc.from_company,["abbr"],function(a){
                    if(a.abbr)
                    {
                        frappe.model.get_value("Company",frm.doc.to_company,["abbr"],function(b){
                            if(b.abbr)
                            {
                                var sort_name = a.abbr.toString() + "~" + b.abbr.toString();
                                frm.set_value("sort_name", sort_name);
                                frm.refresh_field("sort_name");
                            }
                        });
                    }
                });
            }
        }
        else
        {
            if(frm.doc.website && frm.doc.company)
            {
                var sort_name = frm.doc.website.toString() + "~" + frm.doc.company.toString();
                frm.set_value("sort_name", sort_name);
                frm.refresh_field("sort_name");
            }
        }
    }
});
