frappe.ui.form.on('Account', {
	account_name:function(frm) {
		if(frm.is_new())
		{
		    var regex = /[\'\"]/;
            if (regex.test(frm.doc.account_name)) {
                frm.set_value("account_name","");
                frm.refresh_field("account_name");
                frappe.throw(__("Please enter valid name single and double quoat not allow."));
                return;
            }
		}
	}
});