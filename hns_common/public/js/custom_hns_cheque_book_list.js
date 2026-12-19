frappe.listview_settings['Hns Cheque Book Register'] = {
	onload: function(listview){
        listview.page.add_inner_button(__("Generate Cheque"), function () {
                    let mShow_Dialog = true;
                    if(frappe.ui.open_dialogs.length>0)
                    {
                        if (frappe.ui.open_dialogs[0].title == "Batch Selection"){
                            mShow_Dialog = false;
                        }
                    }
                    if(mShow_Dialog)
                    {
                        let d = new frappe.ui.Dialog({
                            title: 'Batch List',
                            fields: [
                                {
                                    fieldtype: 'Link',
                                    fieldname: 'company',
                                    label: 'Company',
                                    options: 'Company',
                                    default: frappe.defaults.get_user_default('company'),
                                    reqd: 1,
                                },
                                {
                                    fieldtype: 'Column Break',
                                    fieldname: 'column_break_item',
                                },
                                {
                                    fieldtype: 'Link',
                                    fieldname: 'account',
                                    label: 'Bank',
                                    options: 'Account',
                                    reqd: 1,
                                    get_query: function() {
                                    return {
                                        filters: {
                                            'company':d.get_value('company'),
                                            'is_group':0,
                                            'account_type':['in',['Bank','Cash']]
                                        }
                                    };
                                }
                                },
                                {
                                    fieldtype: 'Section Break',
                                    fieldname: 'section_break_items',
                                },
                                {
                                    fieldtype: 'Column Break',
                                    fieldname: 'column_break_item',
                                },
                                {
                                    fieldtype: 'Int',
                                    fieldname: 'cheque_no',
                                    label: 'Cheque No:',
                                    reqd: 1,
                                },
                                {
                                    fieldtype: 'Column Break',
                                    fieldname: 'column_break_item',
                                },
                                {
                                    fieldtype: 'Int',
                                    fieldname: 'up_to',
                                    label: 'Up To:',
                                    reqd: 1,
                                },
                            ],
                            size: 'large', // small, large, extra-large 
                            primary_action_label: 'Submit',
                            primary_action(values) {
                    
                            frappe.call({
                            method: "hns_common.custom_hns_cheque_book.add_cheque_entry",
                            args: {
                                'company' : d.get_value('company'),
                                'cheque_no' : d.get_value('cheque_no'),
                                'up_to' : d.get_value('up_to'),
                                'account' : d.get_value('account'),
                            },
                            callback: function(r) {
                                if (r.message) {
                                    not_generated = String(r.message)

                                    if (not_generated.length == 0){
                                        frappe.msgprint({
                                            message: "Cheque generated successfully.",
                                            indicator: 'green'
                                        });
                                        setTimeout(function() {
                                            window.location.reload();
                                        }, 2000);                                    
                                    }
                                    else{
                                        frappe.msgprint({
                                            message: "Cheque no <br>" + not_generated.split(",").join("<br>") + "<br> not generated.",
                                            indicator: 'red',
                                            primary_action: {
                                                label: __('Close'),
                                                action: function() {
                                                    window.location.reload(); // This should reload the page
                                                }
                                            }
                                        });
                                    }
                                }
                            }
                        
                            })
                            
                            d.hide();
                            }
                        });
                        
                        d.show();
                    }
                
        }).css({
            'background-color': '#000','color': 'white',
        });
	}
}
