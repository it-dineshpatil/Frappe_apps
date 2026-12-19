frappe.ui.form.on('Material Request', {
    onload_post_render:function(frm){
        if(frm.is_new() && frm.doc.items.length > 0){
            total_qty_cal(frm)
        }
    }
})

frappe.ui.form.on('Material Request Item', {
    qty:function(frm,cdt,cdn){
        total_qty_cal(frm)
    },
    items_remove(frm,cdt,cdn){
        total_qty_cal(frm)
    }
});

function total_qty_cal(frm){
    let total_qty = frm.doc.items.reduce((total, item) => total + (item.qty || 0), 0);
    frm.set_value("custom_total_quantity", total_qty);
    frm.refresh_field("custom_total_quantity");
}