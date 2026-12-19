frappe.ui.form.on('Payment Entry', {
    party: function (frm) {
        handle_tax_withholding_fields(frm);
    },
    onload_post_render: function (frm) {
        hns.master_search("customer_address", function () {
            return {
                filters: {
                    "link_doctype": ["=", frm.doc.party_type],
                    "link_name": ["=", frm.doc.party]
                }
            }
        });
    },
    refresh: function(frm){
        frm.fields_dict["references"].grid.wrapper.find('.grid-heading-row').css({'position':'sticky','top':'110px','z-index':'1020'})
        frm.set_query('custom_tds_account', function(doc, cdt, cdn) {
            return{
                filters:{
                    account_type : 'Tax',
                    company : frm.doc.company
                }
            }
        })
        frm.set_query('custom_hns_cheque_no', function() {
            return{
                filters:{
                    account : frm.doc.paid_from,
                    status : 'Pending'
                }
            }
        })
    },
    // party: function (frm) {
    //     handle_tax_withholding_fields(frm);
    // }
    paid_from:function(frm){
        frappe.call({
            method: "hns_common.custom_payment_entry.set_cheque",
            args: {
                'company' : frm.doc.company,
                'account' : frm.doc.paid_from
            },
            callback: function(r){
                if(r.message){
                    c_no = r.message
                    if(c_no.length > 0){
                        console.log("31",c_no)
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
    },
    custom_hns_cheque_no:function(frm){
        if(frm.doc.custom_hns_cheque_no){
            frappe.model.get_value("Hns Cheque Book Register",{"name":frm.doc.custom_hns_cheque_no},"cheque_no",function(a){
                console.log("DD",a.cheque_no)
                frm.set_value('reference_no',a.cheque_no);
            })
            frm.set_df_property('reference_no', 'read_only', 1);
        }
        else{
            frm.set_value('reference_no','');
            frm.set_df_property('reference_no', 'read_only', 0);
        }
    },
    before_save: function(frm,cdt,cdn){
        let child = locals[cdt][cdn]

        if(!frm.doc.custom_tds_account && frm.doc.custom_total_tds_amount && frm.doc.custom_total_tds_amount > 0){
            frappe.model.get_value("Company", frm.doc.company, ["abbr"], function(c){
                tds_based_on_comp = frappe.boot['Doctype~Payment Entry~tds_account_based_on_company']
                withholding_ac = frappe.boot['Doctype~Payment Entry~tds_account']
    
                if((tds_based_on_comp === "True" || tds_based_on_comp === "true") && withholding_ac){
                    withholding_ac = withholding_ac + " - " + c.abbr
                    frm.set_value("custom_tds_account",withholding_ac)
                    frm.refresh_fields("custom_tds_account")
                }
                else{
                    if (withholding_ac){
                        frm.set_value("custom_tds_account",withholding_ac)
                        frm.refresh_fields("custom_tds_account")
                    }
                    else{
                        frappe.throw(__("TDS Account Missing in Parameters/Entry"));
                    }
                }

                $.each(frm.doc.references, function(i, d) {
                    if(d.reference_name){
                        if(child.reference_doctype=='Sales Invoice'||child.reference_doctype=='Purchase Invoice'){
                            frappe.model.get_value(d.reference_doctype,{"name":d.reference_name},["name","total"],function(a){
                                d.custom_gross_amount = a.total;
                            });
                            frm.refresh_fields("references");
                        }                
                    }
                })
            })
        }
    }
})
frappe.ui.form.on('Payment Entry Reference', {
	custom_tds_rate: function(frm,cdt,cdn){
        Gross_Amt(frm,cdt,cdn)
        Amount_Cal(frm,cdt,cdn,"tds_rate")
	},
    custom_tds_amount: function(frm,cdt,cdn){
        Gross_Amt(frm,cdt,cdn)
        Amount_Cal(frm,cdt,cdn,"tds_amt")
	},
    custom_write_off_amount: function(frm,cdt,cdn){
        Gross_Amt(frm,cdt,cdn)
        Amount_Cal(frm,cdt,cdn,"tds_amt")
	}
    ,allocated_amount: function(frm,cdt,cdn){
        Gross_Amt(frm,cdt,cdn)
        Amount_Cal(frm,cdt,cdn,"tds_amt")
	},
    reference_name: function(frm,cdt,cdn) {
        Gross_Amt(frm,cdt,cdn)   
	}
})

function Amount_Cal(frm,cdt,cdn,tds_mode){
    let child = locals[cdt][cdn]
    if(child.reference_doctype.includes("Invoice")){
        frappe.model.get_value(child.reference_doctype,{"name":child.reference_name},["name","total"],function(a){
            if (a.total){
                var tds_amt = 0

                if (tds_mode == "tds_rate"){
                    tds_amt = Math.round((child.custom_tds_rate*a.total)/100)
                    child.custom_tds_amount  = tds_amt
                    frm.refresh_field("references");                    
                    var tds_rate = a.total ? ((tds_amt/a.total)*100) : 0;
                    child.custom_tds_rate  = tds_rate.toFixed(2)
                }else{                    
                    var tds_rate = a.total ? ((child.custom_tds_amount/a.total)*100) : 0;
                    child.custom_tds_rate  = tds_rate.toFixed(2)
                }
                child.custom_hns_net_outstanding_amt = child.outstanding_amount - child.allocated_amount - child.custom_tds_amount - child.custom_write_off_amount
                frm.refresh_field("references");
            }

            let total_tds_amount = frm.doc.references.reduce((total, item) => total + (item.custom_tds_amount || 0), 0);
            frm.set_value("custom_total_tds_amount", total_tds_amount);
            frm.refresh_field("custom_total_tds_amount");


            let total_bill_amount = frm.doc.references.reduce((total, item) => {
                return total + ((item.allocated_amount) ? item.total_amount : 0);
            }, 0);
            frm.set_value("custom_hns_total_bill_amount", total_bill_amount);
            frm.refresh_field("custom_hns_total_bill_amount");

            let total_outstanding_amount = frm.doc.references.reduce((total, item) => {
                return total + ((item.allocated_amount) ? item.custom_hns_net_outstanding_amt : 0);
            }, 0);
            frm.set_value("custom_hns_total_outstanding_amount", total_outstanding_amount);
            frm.refresh_field("custom_hns_total_outstanding_amount");
        })
    }
    else if(child.reference_doctype === 'Journal Entry'){
        frappe.model.get_value(child.reference_doctype,{"name":child.reference_name},["name","total_debit"],function(a){
            if (a.total_debit){
                var tds_amt = 0

                if (tds_mode == "tds_rate"){
                    tds_amt = Math.round((child.custom_tds_rate*a.total)/100)
                    child.custom_tds_amount  = tds_amt
                    frm.refresh_field("references");                    
                    var tds_rate = a.total_debit ? ((tds_amt/a.total_debit)*100) : 0;
                    child.custom_tds_rate  = tds_rate.toFixed(2)
                }else{
                    var tds_rate = a.total_debit ? ((child.custom_tds_amount/a.total_debit)*100) : 0;
                    child.custom_tds_rate  = tds_rate.toFixed(2)
                }
                child.custom_hns_net_outstanding_amt = child.outstanding_amount - child.allocated_amount - child.custom_tds_amount - child.custom_write_off_amount
                frm.refresh_field("references");
            }

            let total_tds_amount = frm.doc.references.reduce((total, item) => total + (item.custom_tds_amount || 0), 0);
            frm.set_value("custom_total_tds_amount", total_tds_amount);
            frm.refresh_field("custom_total_tds_amount");


            let total_bill_amount = frm.doc.references.reduce((total, item) => {
                return total + ((item.allocated_amount) ? item.total_amount : 0);
            }, 0);
            frm.set_value("custom_hns_total_bill_amount", total_bill_amount);
            frm.refresh_field("custom_hns_total_bill_amount");

            let total_outstanding_amount = frm.doc.references.reduce((total, item) => {
                return total + ((item.allocated_amount) ? item.custom_hns_net_outstanding_amt : 0);
            }, 0);
            frm.set_value("custom_hns_total_outstanding_amount", total_outstanding_amount);
            frm.refresh_field("custom_hns_total_outstanding_amount");
        })
    }
}

function Gross_Amt(frm,cdt,cdn){
    let child = locals[cdt][cdn]
    if(child.reference_name){        
        if(child.reference_doctype=='Sales Invoice'||child.reference_doctype=='Purchase Invoice'){
            frappe.model.get_value(child.reference_doctype,{"name":child.reference_name},["name","total"],function(a){
                child.custom_gross_amount = a.total;
            });
            // frm.refresh_fields("references");
        }        
    }
}


function handle_tax_withholding_fields(frm) {
    if (!frm.doc.party || !frm.doc.party_type) return;

    frappe.model.with_doctype(frm.doc.party_type, function () {
        const meta = frappe.get_meta(frm.doc.party_type);
        const fieldExists = meta && meta.fields.some(f => f.fieldname === 'tax_withholding_category');

        if (fieldExists) {
            frappe.db.get_value(frm.doc.party_type, frm.doc.party, 'tax_withholding_category')
            .then(function (r) {
                if (r.message && r.message.tax_withholding_category) 
                {
                    category = r.message.tax_withholding_category;
                    if (category) 
                    {
                        frm.set_value('apply_tax_withholding_amount', 0);
                        frm.set_value('tax_withholding_category', category);

                        frappe.db.get_doc('Tax Withholding Category', category)
                        .then(function (doc) {
                            var accounts = doc.accounts;
                            if (accounts.length > 0) 
                            {
                                var account = accounts[0].account;
                                if (account) 
                                {
                                    frm.set_value('custom_tds_account', account);
                                }
                            } 
                            else 
                            {
                                frm.set_value('custom_tds_account', '');
                            }
                        });
                    } 
                    else 
                    {
                        frm.set_value('apply_tax_withholding_amount', 0);
                        frm.set_value('tax_withholding_category', '');
                        frm.set_value('custom_tds_account', '');
                    }
                }
            });
        }
    });
}

