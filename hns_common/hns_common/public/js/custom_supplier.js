set_tax_category("Supplier");
dynamic_info("Supplier");

frappe.ui.form.on('Supplier', {
    onload:function(frm)
    {
        frm.set_query("custom_hns_party_group",function(){
            return{
                filters: {
					disable: 0,
                    is_supplier: 1
				}
            }            
        });

        // var inputElement = frm.get_field('supplier_name').input;
        // console.log(inputElement);
        // inputElement.setAttribute('pattern', '[A-Za-z0-9]+');
    },
    validate: function(frm)
    {
        if(frm.doc.supplier_name && frm.is_new())
        {
            var regex = /[\'\"]/;
            if (regex.test(frm.doc.supplier_name)) {
                frm.set_value("supplier_name","");
                frm.refresh_field("supplier_name");
                frappe.throw(__("Please enter valid name single and double quoat not allow."));
                frappe.validated = false;
                return;
            }
        }
    },
    supplier_name:function(frm)
	{
	    if(frm.is_new())
		{
    	    var regex = /[\'\"]/;
            if (regex.test(frm.doc.supplier_name)) {
                frm.set_value("supplier_name","");
                frm.refresh_field("supplier_name");
                frappe.throw(__("Please enter valid name single and double quoat not allow."));
                frappe.validated = false;
                return;
            }
		}
	}
});