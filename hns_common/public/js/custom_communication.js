frappe.ui.form.on('Communication', {
    onload:function(frm)
    {
        if(!frm.doc.__islocal) 
        {
            frm.set_value("custom_hns_seen", 1);
            frm.refresh_field("custom_hns_seen");
            frm.save();
        }
    }
});