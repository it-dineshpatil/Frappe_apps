frappe.ui.form.on('Payment Reconciliation', {
    refresh: function(frm) {

        let dynamic_comment = frappe.boot['Doctype~Payment Reconciliation~Dynamic_Comment']
        if(dynamic_comment == "True")
        {
            // if(frm.doc.invoices.length > 0)
            // {
            //     frm.fields_dict['invoices'].grid.wrapper.on('change', '.grid-row-check', function() {
            //         const total = (frm.doc.invoices || []).reduce((sum, row) => {
            //             return row.__checked ? sum + (row.outstanding_amount || 0) : sum;
            //         }, 0);
            //         console.log("Line no 17 : ", total);
            //     });
            // }

            // if(frm.doc.payments.length > 0)
            // {
            //     frm.fields_dict['payments'].grid.wrapper.on('change', '.grid-row-check', function() {
            //         const total = (frm.doc.payments || []).reduce((sum, row) => {
            //             return row.__checked ? sum + (row.amount || 0) : sum;
            //         }, 0);
            //         console.log("Line no 17 : ", total);
            //     });
            // }

            let invoice_dict = [{
                'name':"",
                'invoice_number' : 0,
                "outstanding_amount":0
            }]
            let jv_dict = [{
                'name':"",
                'reference_name' : 0,
                "amount":0
            }]
            let pay_dict = [{
                'name':"",
                'reference_type':"",
                'reference_name' : "",
                "amount":0
            }]

            Add_Comment(frm,invoice_dict,jv_dict,pay_dict)
            frm.fields_dict.invoices.grid.wrapper.off('click', '.grid-row');
            frm.fields_dict.invoices.grid.wrapper.on('click', '.grid-row', function(event) {            
                frm.doc.invoices.forEach(function(invoice) {
                    let newInvoice = {
                        "name": invoice.name,
                        "invoice_number": invoice.invoice_number,
                        "outstanding_amount": invoice.outstanding_amount
                    };

                    if (invoice.__checked) {
                        if (!invoice_dict.some(invoice => invoice.name === newInvoice.name)) {
                            invoice_dict.push(newInvoice);
                        }
                    }
                    else {
                        invoice_dict = invoice_dict.filter(invoice => invoice.name !== newInvoice.name);
                    }
                    // let newInvoice = {
                    //     "name": invoice.name,
                    //     "invoice_number": invoice.invoice_number,
                    //     "outstanding_amount":invoice.outstanding_amount
                    // };
    
                    // if(invoice.__checked){
                    //     if (!invoice_dict.some(invoice => invoice.name === newInvoice.name)) {
                    //         invoice_dict.push(newInvoice);
                    //         Add_Comment(frm,invoice_dict,jv_dict,pay_dict)
                    //     }
                    // }
                    // else{
                    //     invoice_dict = invoice_dict.filter(invoice => invoice.name !== newInvoice.name);                        
                    //     Add_Comment(frm,invoice_dict,jv_dict,pay_dict)
                    // }
                });
                Add_Comment(frm, invoice_dict, jv_dict, pay_dict);
            });
    
            frm.fields_dict.payments.grid.wrapper.off('click', '.grid-row');
            frm.fields_dict.payments.grid.wrapper.on('click', '.grid-row', function(event) {
                let payment_calls = [];
                frm.doc.payments.forEach(function(invoice) {
                    let newInvoice = {
                        "name": invoice.name,
                        "reference_name": invoice.reference_name,
                        "amount": invoice.amount,
                    };

                    let newPayed = {
                        "name": invoice.name,
                        "reference_type": invoice.reference_type,
                        "reference_name": invoice.reference_name,
                        "amount": invoice.amount,
                    };

                    if (invoice.__checked) {
                        if (!jv_dict.some(invoice => invoice.name === newInvoice.name)) {
                            jv_dict.push(newInvoice);
                        }

                        payment_calls.push(
                            frappe.call({
                                method: "hns_common.custom_payment_reconciliation.get_doc_total",
                                args: {
                                    'ref_doctype': invoice.reference_type,
                                    'reference_name': invoice.reference_name,
                                    'ref_party': frm.doc.party_type
                                }
                            }).then(r => {
                                if (r.message) {
                                    newPayed.amount = r.message;
                                }
                                if (!pay_dict.some(invoice => invoice.reference_name === newPayed.reference_name)) {
                                    pay_dict.push(newPayed);
                                }
                            })
                        );
                    }
                    else {

                        jv_dict = jv_dict.filter(invoice => invoice.name !== newInvoice.name);
                        let stillSelected = frm.doc.payments.some(item =>item.__checked && item.reference_name === invoice.reference_name);
                        if (!stillSelected) {
                            pay_dict = pay_dict.filter(invoice => invoice.reference_name !== newPayed.reference_name);
                        }
                    }
                });

                Promise.all(payment_calls).then(() => {
                    Add_Comment(frm, invoice_dict, jv_dict, pay_dict);
                });
                // frm.doc.payments.forEach(function(invoice) {
                //     let newInvoice = {
                //         "name": invoice.name,
                //         "reference_name": invoice.reference_name,
                //         "amount":invoice.amount,
                //     };
    
                //     let newPayed = {
                //         "name": invoice.name,
                //         "reference_type":invoice.reference_type,
                //         "reference_name": invoice.reference_name,
                //         "amount":invoice.amount,
                //     };
                //     // console.log("line 76",newInvoice)
                //     // console.log("line 77",newPayed)
                //     if(invoice.__checked){
                //         if (!jv_dict.some(invoice => invoice.name === newInvoice.name)) {
                //             // console.log("line 86",newInvoice)
                //             jv_dict.push(newInvoice);
                //             Add_Comment(frm,invoice_dict,jv_dict,pay_dict)
                //         }
                //         // if (!pay_dict.some(invoice => invoice.reference_name === newPayed.reference_name)) {
                //         //     pay_dict.push(newPayed);
                //         //     Add_Comment(frm,invoice_dict,jv_dict,pay_dict)
                //         // }
                //         frappe.call({
                //             method: "hns_common.custom_payment_reconciliation.get_doc_total",
                //             args: {
                //                 'ref_doctype' : invoice.reference_type,
                //                 'reference_name' : invoice.reference_name,
                //                 'ref_party' : frm.doc.party_type
                //             },
                //             callback: function(r){
                //                 // console.log("Line 67:",r.message)
                //                 if(r.message){
                //                     if (!pay_dict.some(invoice => invoice.reference_name === newPayed.reference_name)) {
                //                         newPayed.amount = r.message
                //                         pay_dict.push(newPayed);
                //                         Add_Comment(frm,invoice_dict,jv_dict,pay_dict)
                //                     }
                //                 }
                //                 else{
                //                     if (!pay_dict.some(invoice => invoice.reference_name === newPayed.reference_name)) {
                //                         pay_dict.push(newPayed);
                //                     }
                //                 }
                //             }
                //         })
                //     }
                //     else{
                //         // console.log("line 119",newInvoice)
                //         jv_dict = jv_dict.filter(invoice => invoice.name !== newInvoice.name);

                //         let stillSelected = frm.doc.payments.some(item => item.__checked && item.reference_name === invoice.reference_name);
                //         if (!stillSelected) {
                //             pay_dict = pay_dict.filter(invoice => invoice.reference_name !== newPayed.reference_name);
                //         }
                //         Add_Comment(frm,invoice_dict,jv_dict,pay_dict)
                //     }
                // })
            });
        }
    },
    allocate() {
        frappe.boot['invoice']="";
		frappe.boot['payments']="";
		let payments = cur_frm.fields_dict.payments.grid.get_selected_children();
        let invoices = cur_frm.fields_dict.invoices.grid.get_selected_children();
        if(frappe.boot['Doctype~Payment Reconciliation~FIFO Wise Reconcile']?.toLowerCase() == "true")
        {
            if (!payments.length) {
                $("button:contains('Allocate')").prop('disabled', false);
                frappe.throw("Please Select Payments");
                // payments = cur_frm.doc.payments;
            }
            if (!invoices.length) {
                $("button:contains('Allocate')").prop('disabled', false);
                frappe.throw("Please Select Invoices");
                // invoices = cur_frm.doc.invoices;
            }
        }
        else
        {
            if (!payments.length) {
			    payments = cur_frm.doc.payments;
		    }
            if (!invoices.length) {
                invoices = cur_frm.doc.invoices;
            }
        }
		frappe.boot['invoice']=invoices;
		frappe.boot['payments']=payments;
	},
	reconcile() {        
        let invoices=frappe.boot['invoice'];
        let payments=frappe.boot['payments'];	
        return cur_frm.call({
            
            method: "hns_common.utils.utils.reconcile",
            args: {
                doc: cur_frm.doc,
                party_type:cur_frm.doc.party_type,
                party:cur_frm.doc.party,
                payments: payments,
                invoices: invoices,
                allocation:cur_frm.doc.allocation
            },
            callback: (r) => {
                let doctype = 'Hns Payment Reconciliation Print';
                let recon = r.message;
                let doc_link = `<a href="/app/Form/${doctype}/${recon}" onclick="d.hide()">${recon}</a>`;
                let message = `<b>Recon No: ${doc_link}</b>`;
                
                // Create a custom dialog
                let d = new frappe.ui.Dialog({
                    title: 'Successfully Reconciled',
                    fields: [
                        {
                            fieldtype: 'HTML',
                            options: `<p>${message}</p>`
                        }
                    ],
                });
                d.show();
            },
        });
	}
});

if(frappe.boot['Doctype~Payment Reconciliation~FIFO Wise Reconcile']?.toLowerCase() == "true")
{
    erpnext.accounts.PaymentReconciliationController = class CustomPaymentReconciliationController extends erpnext.accounts.PaymentReconciliationController {
        allocate() {
            frappe.boot['invoice']="";
            frappe.boot['payments']="";
            let payments = cur_frm.fields_dict.payments.grid.get_selected_children();
            if (!payments.length) {
                $("button:contains('Allocate')").prop('disabled', false);
                frappe.throw("Please Select Payments");
                // payments = cur_frm.doc.payments;
            }
            let invoices = cur_frm.fields_dict.invoices.grid.get_selected_children();
            if (!invoices.length) {
                $("button:contains('Allocate')").prop('disabled', false);
                frappe.throw("Please Select Invoices");
                // invoices = cur_frm.doc.invoices;
            }
            frappe.boot['invoice']=invoices;
            frappe.boot['payments']=payments;
            return cur_frm.call({
                doc: cur_frm.doc,
                method: "allocate_entries",
                args: {
                    payments: payments,
                    invoices: invoices,
                },
                callback: () => {
                    cur_frm.refresh();
                },
            });
        }
    };
}


// function Add_Comment(frm,invoice_dict,jv_dict){
//     let total_outstanding = 0
//     let total_allocated = 0
//     invoice_dict.forEach(function(item) {
//         total_outstanding += item.outstanding_amount;
//     });
//     jv_dict.forEach(function(item) {
//         total_allocated += item.amount;
//     });

//     if(total_outstanding > 0 || total_allocated > 0 ){
//         frm.dashboard.clear_comment()
//         frm.dashboard.add_comment(__('<b style="font-size:14px">Total Selected Outstanding Amount : {0}</b>', [total_outstanding]),"blue",true)
//         frm.dashboard.add_comment(__('<b style="font-size:14px">Total Selected Unallocated Amount : {0}</b>', [total_allocated]),"blue",true)
//     }
//     else{
//         frm.dashboard.clear_comment()        
//     }
// }

async function Add_Comment(frm, invoice_dict, jv_dict,pay_dict) {
    let total_outstanding = 0;
    let total_unallocated = 0;
    let total_payed = 0;

    let precision = await frappe.db.get_single_value('System Settings', 'currency_precision');
    
    invoice_dict.forEach(function(item) {
        total_outstanding += parseFloat(item.outstanding_amount.toFixed(precision));
    });
    // console.log("Line no 172 : ", total_outstanding);
    
    // console.log("line 253",jv_dict)
    jv_dict.forEach(function(item) {
        total_unallocated += parseFloat(item.amount.toFixed(precision));
    });
    // console.log("Line no 176 : ", total_unallocated);
    
    pay_dict.forEach(function(item) {
        // Math.abs()
        total_payed += parseFloat(item.amount.toFixed(precision));
    }); 
    // console.log("Line no 180 : ", total_payed);
    let Dynamic_Comment = document.getElementById('fixed-comment-container');
    let stickyTop = document.querySelector(".sticky-top"); // Select sticky-top element
    
    if (!Dynamic_Comment) {
        Dynamic_Comment = document.createElement('div');
        Dynamic_Comment.id = 'fixed-comment-container';
        Dynamic_Comment.style.position = 'sticky';
        Dynamic_Comment.style.top = '48px';
        Dynamic_Comment.style.left = '0';
        Dynamic_Comment.style.width = '100%';
        Dynamic_Comment.style.height = '17%';
        Dynamic_Comment.style.backgroundColor = 'rgb(44, 53, 57)';
        Dynamic_Comment.style.color = 'rgb(245, 245, 245)';
        Dynamic_Comment.style.zIndex = '1000';
        Dynamic_Comment.style.boxShadow = 'rgba(0, 0, 0, 0.1) 0px 2px 4px';
        Dynamic_Comment.style.padding = '10px 50px';
        Dynamic_Comment.style.visibility = 'visible';
    
        if (stickyTop && stickyTop.parentNode) {
            stickyTop.parentNode.insertBefore(Dynamic_Comment, stickyTop.nextSibling);
        } else {
            document.body.appendChild(Dynamic_Comment);
        }
    }
    
    // window.addEventListener('scroll', function () {
    //     if (window.scrollY === 0) {
    //         Dynamic_Comment.style.height = '17%';
    //         Dynamic_Comment.style.padding = '10px 50px';
    //     } else {
    //         Dynamic_Comment.style.height = '17%';
    //         Dynamic_Comment.style.padding = '10px 50px';
    //     }
    // });
    
    if (total_outstanding > 0 || total_unallocated > 0 || total_payed > 0) {
        let diff_amt = total_outstanding - total_unallocated;
        Dynamic_Comment.style.visibility = 'visible';
        Dynamic_Comment.innerHTML = `
            <div style="display: flex; width: 100%;">
                <div style="flex: 1;">
                    <b style="font-size:14px;">
                        Total Selected Outstanding Amount: ${parseFloat(total_outstanding).toFixed(precision)}<br>
                        Total Selected Unallocated Amount: ${parseFloat(total_unallocated).toFixed(precision)}
                    </b>
                </div>
                <div style="flex: 1;">
                    <b style="font-size:14px;">
                        Total Difference Amount: ${parseFloat(diff_amt).toFixed(precision)}<br>
                        Total Selected Paid Amount: ${parseFloat(total_payed).toFixed(precision)}
                    </b>
                </div>
            </div>
        `;
    } else {
        Dynamic_Comment.style.visibility = 'hidden';
    }
        
    // let Dynamic_Comment = document.getElementById('fixed-comment-container');
    // // const stickyTop = document.querySelector(".sticky-top");

    // if (!Dynamic_Comment) {
    //     Dynamic_Comment = document.createElement('div');
    //     Dynamic_Comment.id = 'fixed-comment-container';
    //     Dynamic_Comment.style.position = 'fixed';
    //     Dynamic_Comment.style.top = '0';
    //     Dynamic_Comment.style.left = '0';
    //     Dynamic_Comment.style.width = '100%';
    //     Dynamic_Comment.style.height = '14%';
    //     Dynamic_Comment.style.backgroundColor = '#2C3539';
    //     Dynamic_Comment.style.color = '#F5F5F5';
    //     Dynamic_Comment.style.zIndex = '1000';
    //     Dynamic_Comment.style.boxShadow = '0 2px 4px rgba(0, 0, 0, 0.1)';
    //     Dynamic_Comment.style.padding = '50px';
    //     // stickyTop.parentNode.insertBefore(temp, stickyTop.nextSibling);
    //     document.body.appendChild(Dynamic_Comment);

    //     window.addEventListener('scroll', function() {
    //         if (window.scrollY === 0) {
    //             Dynamic_Comment.style.height = '8%';
    //             Dynamic_Comment.style.padding = '5px';
    //             Dynamic_Comment.style.paddingLeft = '50px';
    //             Dynamic_Comment.style.top = 'auto';
    //             Dynamic_Comment.style.bottom = '0';
    //         } else {
    //             Dynamic_Comment.style.height = '14%';
    //             Dynamic_Comment.style.padding = '50px';
    //             Dynamic_Comment.style.top = '0';
    //             Dynamic_Comment.style.bottom = 'auto';
    //         }
    //     });
    // }

    // if (total_outstanding > 0 || total_unallocated > 0 || total_payed > 0 ) {
    //     Dynamic_Comment.style.visibility = 'visible';
    //     Dynamic_Comment.innerHTML = `
    //         <div style="display: flex; width: 100%;">
    //             <div style="flex: 1;">
    //                 <b style="font-size:14px;">
    //                     Total Selected Outstanding Amount: ${total_outstanding}<br>
    //                     Total Selected Unallocated Amount: ${total_unallocated}
    //                 </b>
    //             </div>
    //             <div style="flex: 1;">
    //                 <b style="font-size:14px;">
    //                     Total Difference Amount: ${total_unallocated - total_outstanding}<br>
    //                     Total Selected Paid Amount: ${total_payed}
    //                 </b>
    //             </div>
    //         </div>
    //     `;
    // } else {
    //     Dynamic_Comment.style.visibility = 'hidden';
    // }
}
