function dynamic_info(DocType) {
    frappe.ui.form.on(DocType, {
        onload: function(frm){
            // Common Fields Added in Item
            if (frappe.meta.has_field(DocType, "custom_hns_purchase_info")) {
                Last_Invoices(frm,"custom_hns_purchase_info")                
            }
            if (frappe.meta.has_field(DocType, "custom_hns_sales_info")) {
                Last_Invoices(frm,"custom_hns_sales_info")                
            }

            // Common Fields Added in Customer
            if (frappe.meta.has_field(DocType, "custom_hns_sales_order_info")) {
                Last_Documents(frm,"custom_hns_sales_order_info")                
            }
            if (frappe.meta.has_field(DocType, "custom_hns_delivery_note_info")) {
                Last_Documents(frm,"custom_hns_delivery_note_info")                
            }
            if (frappe.meta.has_field(DocType, "custom_hns_sales_invoice_info")) {
                Last_Documents(frm,"custom_hns_sales_invoice_info")                
            }

            // Common Fields Added in Supplier
            if (frappe.meta.has_field(DocType, "custom_hns_purchase_order_info")) {
                Last_Documents(frm,"custom_hns_purchase_order_info")                
            }
            if (frappe.meta.has_field(DocType, "custom_hns_purchase_receipt_info")) {
                Last_Documents(frm,"custom_hns_purchase_receipt_info")                
            }
            if (frappe.meta.has_field(DocType, "custom_hns_purchase_invoice_info")) {
                Last_Documents(frm,"custom_hns_purchase_invoice_info")                
            }
        }
    })
}

function Last_Invoices(frm,trigger_field){
    var doc = frm.doc;
    var output_filed = trigger_field
    if(trigger_field === 'custom_hns_purchase_info'){
        var doctype = 'Purchase Invoice'
        var party_name = 'supplier_name'
    }
    else if(trigger_field === 'custom_hns_sales_info'){
        var doctype = 'Sales Invoice'
        var party_name = 'customer_name'
    }
    frappe.call({
        method:"hns_common.dynamic_info.item_purchase_n_sales_data",
        args:{
            "doctype" : doctype,
            "item_code" : doc.name,
            "party_name" : party_name,
            "limit" : 5
        },
        callback:function(r){
            if(r.message){
                const customHtmlField = frm.get_field(output_filed);
                customHtmlField.$wrapper.html(r.message);
                customHtmlField.$wrapper.css({
                    backgroundColor: "#f4f5f6"
                });
            }
        }
    });
}

function Last_Documents(frm,trigger_field){
    var doc = frm.doc;
    var output_filed = trigger_field
    // Customer Fields
    if(trigger_field === 'custom_hns_sales_order_info'){
        var doctype = 'Sales Order'
        var party_type = 'customer'
        var party = doc.name
    }
    else if(trigger_field === 'custom_hns_delivery_note_info'){
        var doctype = 'Delivery Note'
        var party_type = 'customer'
        var party = doc.name
    }
    else if(trigger_field === 'custom_hns_sales_invoice_info'){
        var doctype = 'Sales Invoice'
        var party_type = 'customer'
        var party = doc.name
    }

    // Supplier Fields
    else if(trigger_field === 'custom_hns_purchase_order_info'){
        var doctype = 'Purchase Order'
        var party_type = 'supplier'
        var party = doc.name
    }
    else if(trigger_field === 'custom_hns_purchase_receipt_info'){
        var doctype = 'Purchase Receipt'
        var party_type = 'supplier'
        var party = doc.name
    }
    else if(trigger_field === 'custom_hns_purchase_invoice_info'){
        var doctype = 'Purchase Invoice'
        var party_type = 'supplier'
        var party = doc.name
    }

    frappe.call({
        method:"hns_common.dynamic_info.party_purchase_n_sales_data",
        args:{
            "doctype" : doctype,
            "party_type" : party_type,
            "party" : party,
            "limit" : 5
        },
        callback:function(r){
            if(r.message){
                const customHtmlField = frm.get_field(output_filed);
                customHtmlField.$wrapper.html(r.message);
                customHtmlField.$wrapper.css({
                    backgroundColor: "#f4f5f6"
                });
            }
        }
    });
}