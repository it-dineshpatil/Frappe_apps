frappe.ui.form.on("Supplier Quotation", {
    onload_post_render: function (frm) {
        if (frm.doc.docstatus !== 0) {
            return;
        }
        if(frm.doc.items && frm.doc.items.length > 0){
            let req_quotation = frm.doc.items[0].request_for_quotation
            if(req_quotation){
                frappe.db.get_doc("Request for Quotation",req_quotation).then(r=>{
                    if(r){
                        if(r.custom_delivery_terms){
                            frm.clear_table("custom_terms_detail");
                            frm.set_value("custom_delivery_terms",r.custom_delivery_terms)
                            r.custom_delivery_terms_.forEach(d => {
                                let row = frm.add_child("custom_terms_detail");
                                row.terms_type = d.terms_type;
                                row.terms_description = d.terms_description;
                            });
                            frm.refresh_field("custom_terms_detail");
                        }
                    }
                })
            }
        }
       
    },
    custom_delivery_terms:function(frm){
        frm.clear_table("custom_terms_detail")
        if(frm.doc.custom_delivery_terms){
           frappe.db.get_doc("Hns Delivery Terms", frm.doc.custom_delivery_terms)
            .then(doc => {
                if (doc.terms) {
                    doc.terms.forEach(d => {
                        let row = frm.add_child("custom_terms_detail");
                        row.terms_type = d.terms_type;
                        row.terms_description = d.terms_description;
                    });
                    frm.refresh_field("custom_terms_detail");
                }
            });
        }
        else{
            frm.refresh_field("custom_terms_detail");
        }
    }
});