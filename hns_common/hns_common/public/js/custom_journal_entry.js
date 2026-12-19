frappe.ui.form.on('Journal Entry', {
    onload:function(frm){
        if(frm.is_new()){
            fetch_cheque(frm)
        }
    },
    voucher_type:function(frm){
        fetch_cheque(frm)
    },
    before_cancel:function(frm){
        if (frm.doc.is_system_generated == 1 && frappe.session.user !== "Administrator") {
            frappe.throw("System-generated Journal Entries cannot be cancelled manually.")
        }
    }
})
frappe.ui.form.on('Journal Entry Account', {
    account:function(frm,cdt,cdn){
        fetch_cheque(frm)
    }
})

function fetch_cheque(frm){
    if (frm.doc.voucher_type == "Bank Entry" || frm.doc.voucher_type == "Journal Entry"){
        console.log("Line 5")
        frm.doc.accounts.forEach(row => {
                if (row.account && row.account.toLowerCase().includes("bank")) {
                    frm.set_query('custom_hns_cheque_no', function() {
                        return{
                            filters:{
                                account : row.account,
                                status : 'Pending'
                            }
                        }
                    })            
                frappe.call({
                    method: "hns_common.custom_payment_entry.set_cheque",
                    args: {
                        'company' : frm.doc.company,
                        'account' : row.account
                    },
                    callback: function(r){
                        if(r.message){
                            c_no = r.message
                            if(c_no.length > 0){
                                c_no = c_no[0][0]
                                frm.set_value("custom_hns_cheque_no", c_no)
                                frm.refresh_fields("custom_hns_cheque_no")
                            }else{
                                frm.set_value("custom_hns_cheque_no", '')
                                frm.refresh_fields("custom_hns_cheque_no")
                            }
                        }
                    }
                })
            }
        });

    }
}