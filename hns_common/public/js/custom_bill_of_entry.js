frappe.ui.form.on('Bill of Entry', {
	// onload: function(frm) {
    //     if(frm.is_new()){
    //         frappe.call({
    //             "method": "kr.custom_bill_of_entry.get_tax_template",
    //             "args":
    //             {
    //                 "items":frm.doc.items
    //             },
    //             callback:(r) => {
    //                 if(r.message) {
    //                     frm.set_value('items',r.message)
    //                     refresh_field('items')
    //                 }
    //             }
    //         })
    //     }
    // },
    total_amount_payable: function(frm) {
        rounded_total_cal(frm)
    },
    custom_disable_rounded_total: function(frm) {
        rounded_total_cal(frm)
    }
})

function rounded_total_cal(frm){
    let rounded_total = frm.doc.total_amount_payable
    let rounding_adjustment = 0
    if(frm.doc.custom_disable_rounded_total != 1){
        rounded_total = Math.round(frm.doc.total_amount_payable)
        frm.set_value("custom_rounded_total", rounded_total)
        frm.refresh_field("custom_rounded_total")

        rounding_adjustment = rounded_total - frm.doc.total_amount_payable
        frm.set_value("custom_rounding_adjustment", rounding_adjustment)
        frm.refresh_field("custom_rounding_adjustment")
    }
    else{
        frm.set_value("custom_rounding_adjustment", rounding_adjustment)
        frm.refresh_field("custom_rounding_adjustment")
        frm.set_value("custom_rounded_total", rounded_total)
        frm.refresh_field("custom_rounded_total")
    }
}