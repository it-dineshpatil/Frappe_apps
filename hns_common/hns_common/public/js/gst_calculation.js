function Get_Item_Tax_Temp(frm) {
    if(child.item_code && frm.doc.custom_tax_category){
        base_amt = (child.qty * child.basic_rate)
        frappe.call({
            method: 'hns_common.custom_stock_entry.Get_Item_Tax_Temp',
            args: {
                company: frm.doc.company,
                tax_category: frm.doc.custom_tax_category,
                item_code: child.item_code,
                item_total_amount: base_amt
            },
            callback: function (r) {
                if (r.message){
                    tax_data = r.message

                    if(tax_data.responce_message){
                        frappe.msgprint({
                            title: __('Message'),
                            indicator: 'blue',
                            message: __(tax_data.responce_message)
                        });
                    }

                    child.custom_cgst_rate = tax_data.cgst_tax_rate
                    child.custom_cgst_amount = tax_data.cgst_tax_amount

                    child.custom_sgst_rate = tax_data.sgst_tax_rate
                    child.custom_sgst_amount = tax_data.sgst_tax_amount

                    child.custom_igst_rate = tax_data.igst_tax_rate
                    child.custom_igst_amount = tax_data.igst_tax_amount

                    frm.refresh_field("items")
                }
            }
        })
    }
}