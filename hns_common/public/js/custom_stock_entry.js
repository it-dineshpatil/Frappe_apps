frappe.ui.form.on("Stock Entry", {
    onload_post_render:function(frm){
        if(frm.is_new() && frm.doc.items.length > 0){
            total_qty_cal(frm)
        }
    },
    custom_fg_returned_qty:function (frm) {
        if(frm.doc.custom_fg_returned_qty > 0 && frm.doc.bom_no && frm.doc.work_order){
            frappe.call({
                freeze: true,
                method: 'hns_common.custom_stock_entry.get_items',
                args: {                            
                    work_order:frm.doc.work_order,
                    bom:frm.doc.bom_no,
                    fg_qty: frm.doc.custom_fg_returned_qty
                },
                callback: function(r) {
                    if (r.message){
                        frm.clear_table("items")
                        frm.set_value("items", r.message)
                        frm.refresh_field("items")
                    }
                }
            })            
        }
    },
    work_order:function (frm) {
        if(frm.doc.work_order && frm.doc.pupose === "Material Transfer"){
            frm.set_value("is_return", 1)
            frm.refresh_field("is_return")
        }
        else if(!frm.doc.work_order && frm.doc.pupose != "Material Transfer"){
            frm.set_value("is_return", 0)
            frm.refresh_field("is_return")            
        }
    },
    stock_entry_type:function (frm) {
        if(frm.doc.work_order && frm.doc.pupose === "Material Transfer"){
            frm.set_value("is_return", 1)
            frm.refresh_field("is_return")
        }
        else if(!frm.doc.work_order && frm.doc.pupose != "Material Transfer"){
            frm.set_value("is_return", 0)
            frm.refresh_field("is_return")            
        }
    },
    before_cancel:function(frm){
        if(frm.doc.custom_is_system_generated == 1){
            frappe.throw("System-generated Stock Entries cannot be cancelled manually.")
        }
    }
})

frappe.ui.form.on("Stock Entry Detail", {
    qty:function (frm) {
        total_qty_cal(frm)
    },
    items_remove:function (frm) {
        total_qty_cal(frm)
    }
})

function total_qty_cal(frm){
    let purpose = frm.doc.purpose
    let non_finish_type = [
        "Material Issue",
        "Material Receipt",
        "Material Transfer",
        "Material Transfer for Manufacture",
        "Send to Subcontractor",
    ];
    let finish_type = [
        "Manufacture",
        "Repack"
    ];

    if (non_finish_type.includes(purpose)) {
        let total_qty = frm.doc.items.reduce((total, item) => total + (item.qty || 0), 0);
        frm.set_value("custom_total_qty", total_qty);
        frm.refresh_field("custom_total_qty");
    }
    else if (finish_type.includes(purpose)) {
        let total_qty = frm.doc.items.reduce((total, item) => {
            return total + ((item.qty) ? item.is_finished_item : 0);
        }, 0);
        frm.set_value("custom_total_qty", total_qty);
        frm.refresh_field("custom_total_qty");        
    }
}