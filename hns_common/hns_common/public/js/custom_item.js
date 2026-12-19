dynamic_info("Item");

frappe.ui.form.on('Item', {
    item_code: function(frm)
    {
        if(frm.is_new())
        {
            var regex = /[\'\"]/;
            if (regex.test(frm.doc.item_code)) {
                frm.set_value("item_code","");
                frm.refresh_field("item_code");
                frappe.throw(__("Please enter valid name single and double quoat not allow."));
                frappe.validated = false;
                return;
            }
        }
    },
});
