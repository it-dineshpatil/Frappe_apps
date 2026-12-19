frappe.ui.form.on("Bank Clearance", {
    account:function(frm) 
    {
        get_ledger_balance(frm);
        get_opening_balance(frm);
    },
    from_date:function(frm) 
    {
        get_ledger_balance(frm);
        get_opening_balance(frm);
    }
});

frappe.ui.form.on('Bank Clearance Detail', {
	clearance_date:function(frm,cdt,cdn)
    {
	    let debit=0;
	    let credit=0;
	    let child=locals[cdt][cdn];
        if (child.clearance_date)
        {
            for (let i = 0; i < frm.doc.payment_entries.length; i++) 
            {
                if(frm.doc.payment_entries[i].clearance_date)
                {
                    var amountStr = frm.doc.payment_entries[i].amount;
                    var amount = parseFloat(amountStr.replace(/[^0-9.-]+/g,""));  // Extract numeric value
                    var type = amountStr.includes("Dr") ? "dr" : (amountStr.includes("Cr") ? "cr" : null);  // Determine type
        
                    if (type === "dr") {
                        debit += amount;  // Add if debit
                    } else if (type === "cr") {
                        credit += amount;  // Subtract if credit
                    }
                }
            }
            frm.set_value('hns_debit',debit);
            frm.set_value('hns_credit',credit);
            frm.set_value('hns_balance',frm.doc.hns_opening+frm.doc.hns_debit-frm.doc.hns_credit);
        }
	}
});

function get_opening_balance(frm)
{
    if(frm.doc.account && frm.doc.from_date)
    {
    	frappe.call({
            method:"hns_common.custom_bank_clearance.get_bank_balance",
            args:{
                bank_account:frm.doc.account,
                from_date:frm.doc.from_date
            },
            callback:function(r){
                if(r.message)
                {
                    balance = r.message[0].balance
                    frm.set_value('hns_opening',balance);
                    frm.set_value('hns_balance',balance);
                }
    		}
    	});
    }
}

function get_ledger_balance(frm)
{
    if(frm.doc.account && frm.doc.from_date)
    {
        frappe.call({
            method:"hns_common.custom_bank_clearance.get_ledger_balance",
            args:{
                bank_account:frm.doc.account,
                from_date:frm.doc.from_date
            },
            callback:function(r){
                if(r.message !== undefined && r.message !== null)
                {
                    frm.set_value('ledger_bal',r.message);
                    frm.refresh_field('ledger_bal');
                }
            }
        });
    }
}