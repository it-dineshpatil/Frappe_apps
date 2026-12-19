frappe.provide("hns_common.hns_add_less");

Validate_GST("Sales Order");
// setup_addless_actions("Sales Order");
frappe.ui.form.on('Sales Order', {
    onload_post_render: function (frm) {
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
    },
    refresh(frm){
        frm.set_query("custom_hns_domain", function () {
            return {
                query: "hns_common.custom_sales_order.user_string",
                // filters: {
                //     doc_type: frm.doctype,
                //     // user_string: ['like', '%' + frappe.session.user + '%']
                // }
            }
        });
    },
    
});

frappe.ui.form.on('Sales Order Item', {
    gst_hsn_code:function(frm, cdt, cdn){
        item_tex_temp_from_gst_hsn(frm,cdt,cdn)
    },
    custom_hns_plan_qty:function(frm, cdt, cdn)
    {
        var child = locals[cdt][cdn];
        if(child.custom_hns_plan_rate)
        {
            var amount = child.custom_hns_plan_rate * child.custom_hns_plan_qty;
            frappe.model.set_value(child.doctype, child.name, 'custom_hns_plan_amount', amount);
        }
    },
    custom_hns_plan_rate:function(frm, cdt, cdn)
    {
        var child = locals[cdt][cdn];
        // console.log("qty",child.custom_hns_plan_qty);
        // console.log("rate",child.custom_hns_plan_rate);
        var amount = child.custom_hns_plan_rate * child.custom_hns_plan_qty;
        // console.log("amount",amount);
        frappe.model.set_value(child.doctype, child.name, 'custom_hns_plan_amount', amount);
    }
});