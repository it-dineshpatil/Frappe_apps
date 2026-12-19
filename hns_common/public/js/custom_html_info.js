frappe.ui.form.on('Supplier', {
    supplier_name:function(frm)
    {
        var doc_type = frm.doc.doctype;
        handleHTMLEvent(frm, doc_type, 'supplier_name');
    }
});

frappe.ui.form.on('Customer', {
    customer_name:function(frm)
    {
        var doc_type = frm.doc.doctype;
        handleHTMLEvent(frm, doc_type, 'customer_name');
    }
});

frappe.ui.form.on('Item', {
    item_code:function(frm)
    {
        var doc_type = frm.doc.doctype;
        handleHTMLEvent(frm, doc_type, 'item_code');
    }
});

// frappe.ui.form.on('Purchase Order', {
//     supplier:function(frm)
//     {
//         var doc_type = frm.doc.doctype;
//         handleHTMLEvent(frm, doc_type, 'supplier');
//     }
// });

function handleHTMLEvent(frm, doc_type, fieldname) {
    var cust = frm.doc[fieldname];
    frappe.model.get_value("HNS Info Display",{"document_type":doc_type,"event_field":fieldname},["data_query","display_field","font_size","color","background_color"],function(a)
    {
        var targetValue = a.display_field;
        if(cust) 
        {
            var sqlquery = a.data_query
            var font = a.font_size || "13";
            var clor = a.color || "#000";
            var back_color = a.background_color || "#fff";
            frappe.call({
                method:"hns_common.custom_html_info.getcustdetail",
                args:
                {
                    "data_query":sqlquery,
                    "customer":cust,
                    "font":font,
                    "color":clor,
                    "background":back_color
                },
                callback:function(r)
                {
                    if(r.message)
                    {
                        var data = r.message;
                        frm.fields_dict[targetValue].html(data);
                    }
                }
            })
        }
        else
        {
            frm.fields_dict[targetValue].html("");
        }
    });
}