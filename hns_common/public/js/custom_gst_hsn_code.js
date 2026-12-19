frappe.ui.form.on('GST HSN Code', {
    refresh: function(frm) {
        if(frm.doc.hsn_code && frm.doc.taxes.length > 0){
            frm.add_custom_button(__('Generate Tax Template for All Companies'), () =>
                frappe.call({
                    method: 'hns_common.custom_gst_hsn_code.get_tax_template',
                    args:{
                        'child':frm.doc.taxes
                    },
                    callback: function (r) {
                        if(r.message){
                            frm.set_value("taxes",r.message)
                            frm.refresh_field("taxes")
                        }
                    }
                })
            ).css({
                'background-color': 'black','color': 'white',
            })
        }
    }
})