// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Print Format Map", {
	refresh: function(frm) {
        frm.set_query("doc_type",function(){
			return {
                query: "hns_common.utils.utils.set_doctype_filter",
            }
		});
	},
    doc_type: function(frm) {
        frm.set_query("print_format",function(){
			return{
				filters:{
                    "doc_type": frm.doc.doc_type
				}
			}
		});
    },
    multi_company: function(frm)
    {
        let fCompany = frm.doc.multi_company.map(row => row.company).join(', ');
        frm.set_value('hns_company', fCompany);
        frm.refresh_field('hns_company');
    }
});
