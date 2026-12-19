frappe.ui.form.on("Work Order", {
    refresh: function(frm){
        if(frm.doc.docstatus === 1){
            frm.add_custom_button(__('Return of Components'), () =>
                frm.trigger("Create_Stock_Entry")
            )
            .css({
                'background-color': '#000000','color': 'white',
            })
        }
    },
    Create_Stock_Entry(frm){
        frappe.model.open_mapped_doc({
            method: "hns_common.custom_work_order.map_work_order_to_stock_entry",
            frm: cur_frm,
        });
    }
})