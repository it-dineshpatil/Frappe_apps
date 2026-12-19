import frappe

def execute():
    adoc = frappe.get_all("Hns Analytics Master", {"display_mode":"Popup", "event_field":"Cancel"}, ["doc_type", "display_mode", "event_field"], group_by="doc_type")
    for i in adoc:
        clientscript = i.doc_type + "~" + i.display_mode + "~" + i.event_field
        final_script = """frappe.ui.form.on('"""+i.doc_type+"""', {
        before_cancel: function(frm) {
            return new Promise((resolve, reject) => {
                frappe.db.get_list('Hns Analytics Master', {
                    fields: ['short_name'],
                    filters: {
                        doc_type: frm.doc.doctype,
                        display_mode: "Popup",
                        disable: 0,
                        event_field: "Cancel"
                    }
                }).then(records => {
                    var options = records.map(record => record.short_name);
                    
                    if (!options.some(option => option.toLowerCase().startsWith('other') || option.toLowerCase().includes('other'))) {
                        options.push('Other');
                    }
                    
                    cancel_dialog(frm, options, resolve, reject);
                }).catch(error => {
                    frappe.msgprint(__('Error fetching options: ' + error.message));
                    reject();
                });
            });
        }
    });

    function cancel_dialog(frm, options, resolve, reject)
    {
        var d = new frappe.ui.Dialog({
            title: 'Cancel Reason',
            fields: [
                {
                    fieldtype: 'Select',
                    fieldname: 'reason',
                    label: 'Reason',
                    reqd: 1,
                    options: options.join("\\n")
                },
                {
                    fieldtype: 'Small Text',
                    fieldname: 'description',
                    label: 'Description'
                }
            ],
            size: 'small', // small, large, extra-large   
            primary_action: function() {
                let reason = d.get_value('reason');
                let desc = d.get_value('description') || '';
                
                frappe.call({
                    method: 'hns_common.utils.utils.store_cancel_reason',
                    args: {
                        doctype: frm.doctype,
                        name: frm.doc.name,
                        reason: desc ? `${reason} - ${desc}` : reason
                    },
                    callback() {
                        d.hide();
                        resolve(); // allow cancel
                    }
                });
            },
            primary_action_label: 'Submit',
        });
        d.show();
    }
    """
        if frappe.db.exists("Client Script", clientscript):
            frappe.db.set_value("Client Script", clientscript, "script", final_script, update_modified=False)