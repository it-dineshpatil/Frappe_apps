// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Micro Dimension Updation Tool - Hns Tool", {
	refresh: function(frm) {
        frm.disable_save();
        frm.set_query("document_type", function () {
			return {
				filters: {
					name: ['IN',['Purchase Invoice','Sales Invoice']]
				}
			};
		});
	},
    document_type: function(frm)
    {
        frm.fields_dict['data_info'].html("");
        if(frm.doc.document_type == "Purchase Invoice")
        {
            frm.set_df_property("party", "options", "Supplier");
        }
        else if(frm.doc.document_type == "Sales Invoice")
        {
            frm.set_df_property("party", "options", "Customer");
        }
    },
    party: function(frm)
    {
        frm.fields_dict['data_info'].html("");
        if(frm.doc.document_type == "Purchase Invoice" && frm.doc.party)
        {
            frm.set_query("voucher_no", function () {
                return {
                    filters: {
                        supplier: frm.doc.party
                    }
                };
            });
        }
        else if(frm.doc.document_type == "Sales Invoice" && frm.doc.party)
        {
            frm.set_query("voucher_no", function () {
                return {
                    filters: {
                        customer: frm.doc.party
                    }
                };
            });
        }
    },
    voucher_no: function(frm)
    {
        frm.fields_dict['data_info'].html("");
    },
    update_detail: function(frm)
    {
        frappe.call({
            method:"update_detail",
            doc:frm.doc,
            callback:function(r){
                if(r.message)
                {
                    frm.fields_dict['data_info'].html(r.message);
                }
            }
        });	
    }
});
