frappe.ui.form.on('Subcontracting Receipt', {
    refresh:function (frm) {
        var mode_html = frm.get_field("custom_bom_item_details");
        if (!frm.is_new()){
            // console.log("Line 4")            
            frappe.call({
                method: 'hns_common.custom_subcontracting_receipt.bom_detail_html_set',            
                args: {
                    name: frm.doc.name,
                },
                callback: function (r) {
                    if (r.message){
                        // console.log("Line 13",r.message)
                        mode_html.set_value(r.message)
                    }
                }
            })            
        }
    },
})