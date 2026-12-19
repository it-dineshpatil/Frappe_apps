frappe.ui.form.on("Request for Quotation", {
    custom_delivery_terms:function(frm){
        frm.clear_table("custom_delivery_terms_")
        if(frm.doc.custom_delivery_terms){
           frappe.db.get_doc("Hns Delivery Terms", frm.doc.custom_delivery_terms)
            .then(doc => {
                if (doc.terms) {
                    doc.terms.forEach(d => {
                        let row = frm.add_child("custom_delivery_terms_");
                        row.terms_type = d.terms_type;
                        row.terms_description = d.terms_description;
                    });
                    frm.refresh_field("custom_delivery_terms_");
                }
            });
        }
        else{
            frm.refresh_field("custom_delivery_terms_");
        }
    }
});