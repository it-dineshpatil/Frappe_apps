// setup_addless_actions("Delivery Note");

frappe.ui.form.on('Delivery Note', {
    refresh(frm){
        frm.set_query("custom_hns_domain", function () {
            return {
                query: "hns_common.custom_sales_order.user_string",
                // filters: {                    
                //     // user_string: ['like', '%' + frappe.session.user + '%']
                // }
            }
        });

        frappe.call({
            method: 'hns_common.custom_delivery_note.get_series_option',
            callback: function(r) {
                if(r.message)
                {
                    // console.log(r.message)
                    var series = r.message;
                    frm.set_df_property('custom_sales_invoice_series', 'options', series);
                }
            }
        });
    },
    onload_post_render: function(frm)
    {
        hns.master_search("customer_address", function () {
            return {
                filters: {
                    "link_doctype": ["=", "Customer"],
                    "link_name": ["=", frm.doc.customer]
                }
            }
        });
        hns.master_search("shipping_address_name", function () {
            return {
                filters: {
                    "link_doctype": ["=", "Customer"],
                    "link_name": ["=", frm.doc.customer]
                }
            }
        });

        if (frm.is_new() && frm.doc.items) {
            let toRemove = [];
            let promises = [];
        
            frm.doc.items.forEach((d, i) => {
                if (d.so_detail && d.against_sales_order) {
                    let promise = frappe.db.get_doc('Sales Order', d.against_sales_order)
                        .then(doc => {
                            doc.items.forEach(k => {
                                if (d.so_detail === k.name && (k.custom_item_status === "Close" || k.custom_item_status === "Hold")) {
                                    toRemove.push(i);
                                }
                            });
                        });
                    promises.push(promise);
                }
            });
        
            Promise.all(promises).then(() => {
                console.log("Indexes to remove:", toRemove);
        
                toRemove.sort((a, b) => b - a);
        
                toRemove.forEach(index => {
                    frm.doc.items.splice(index, 1);
                });
        
                frm.refresh_field("items");
            });
        }
    }
});

frappe.ui.form.on('Delivery Note Item', {
    gst_hsn_code:function(frm, cdt, cdn){
        item_tex_temp_from_gst_hsn(frm,cdt,cdn)
    }
})