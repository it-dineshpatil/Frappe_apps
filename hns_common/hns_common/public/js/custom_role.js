frappe.ui.form.on("Role", {
    refresh: function(frm)
    {
        frm.add_custom_button(__('Clone'), () => {
            let d = new frappe.ui.Dialog({
                title: 'Set Role',
                fields: [
                    {
                        label: 'Role',
                        fieldname: 'role',
                        fieldtype: 'Data',
                        reqd: 1
                    }
                ],
                size: 'small', // small, large, extra-large 
                primary_action_label: 'Submit',
                primary_action(values) {
                    // console.log(values);
                    var role = d.get_value('role');
                    frappe.dom.freeze(__("Role Clone Please Wait..."));
                    frappe.call({
                        method: 'hns_common.custom_role.genrate_role_permission',
                        args: {
                            "old_role":frm.doc.name,
                            "new_role":role,
                            "doctype":frm.doc.doctype,
                            "name":frm.doc.name
                        },
                        callback: function(r) {
                            frappe.dom.unfreeze();
                            // console.log(r.message)
                            if (r.message)
                            {
                                frappe.msgprint(__("Role Clone as <b>{0}</b>", [r.message]));
                            }
                        }
                    });
                    d.hide();                                            
                }
            });
            d.show();
        }).css({
            'background-color':'#000000','color':'white',
        });
    }
});