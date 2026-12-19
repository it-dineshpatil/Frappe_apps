frappe.provide("hns_common.hns_add_less");

// setup_addless_actions("Purchase Invoice");

frappe.ui.form.on('Purchase Invoice', {
    onload:function(frm){  
        //21-07-2025 : Nisha : Changes to solve issue update stock value change
        if(frm.is_new())  
            frm.trigger("custom_hns_sub_transaction_mode");
    },
    setup: function (frm) {
		frm.ignore_doctypes_on_cancel_all = [
			"Journal Entry",
		];
	},
    refresh(frm)
    {       
        // 05-07-2025 Isha :  Purchase Invoice Amount Check
        let pi_amt_check = frappe.boot['Doctype~Purchase Invoice~Purchase Invoice Amount Check'];
        if(pi_amt_check && pi_amt_check.toLowerCase() == "true")
        {
            frm.set_df_property("custom_invoice_amount","hidden",0);
        }
        else
        {
            frm.set_df_property("custom_invoice_amount","hidden",1);
        }
        // 05-07-2025 Isha :  Purchase Invoice Amount Check

        frm.set_query("custom_hns_domain", function () {
            return {
                query: "hns_common.custom_sales_order.user_string",
                // filters: {
                //     doc_type: frm.doctype,
                // }
            }
        });
        // hns.utils.get_missing_lot(frm);
    },
    supplier:function(frm){
        var mTds_Parameter = frappe.boot['Global~HNS TDS System Parameter~hns_tds_system'];
        if(frm.doc.is_return === 1 && mTds_Parameter && mTds_Parameter.toLowerCase() == "true")
        {
            frm.doc.apply_tds = 0;
            frm.refresh_field("apply_tds");
        }
    },
    custom_hns_sub_transaction_mode:function(frm){
        var mTds_Parameter = frappe.boot['Global~HNS TDS System Parameter~hns_tds_system'];
        frm.set_df_property("is_return", "read_only", true);
        frm.set_df_property("custom_is_credit_note", "read_only", true);
        if (frm.doc.custom_hns_sub_transaction_mode == "Invoice") {
            cur_frm.set_df_property("return_against","read_only",1)
            frm.doc.is_return = 0;          
            frm.doc.update_stock = 0;
            frm.doc.custom_is_credit_note  = 0
            frm.refresh_fields("is_return");
            frm.refresh_fields("custom_is_credit_note");
            frm.refresh_fields("update_stock");
        }
        if (frm.doc.custom_hns_sub_transaction_mode == "Credit Note") {
            cur_frm.set_df_property("return_against","read_only",1)
            frm.doc.is_return = 0;
            frm.doc.update_stock = 0;
            frm.doc.custom_is_credit_note  = 1
            frm.refresh_fields("is_return");
            frm.refresh_fields("custom_is_credit_note");
            frm.refresh_fields("update_stock");
        }
        if (frm.doc.custom_hns_sub_transaction_mode == "Debit Note" || frm.doc.custom_hns_sub_transaction_mode == "Return" ) {
            cur_frm.set_df_property("return_against","read_only",0)
            frm.doc.update_stock = 0;
            if (frm.doc.custom_hns_sub_transaction_mode == "Return" ) {
                frm.doc.update_stock = 1;
            }
            frm.doc.is_return = 1;
            frm.refresh_fields("is_return");
            if(frm.doc.is_return === 1 && mTds_Parameter && mTds_Parameter.toLowerCase() == "true")
            {
                frm.doc.apply_tds = 0;
                frm.refresh_fields("apply_tds");
            }
            frm.doc.custom_is_credit_note  = 0
            frm.refresh_fields("custom_is_credit_note");
            frm.refresh_fields("update_stock");
        }
        
        
    },
    // custom_hns_dim_account: function(frm)
    // {
    //     $.each(frm.doc.items,  function(i,  d) {
    //         frappe.model.set_value(d.doctype, d.name, 'custom_hns_dim_account', frm.doc.custom_hns_dim_account);
    //         frm.refresh_fields("items");
    //     });
    //     frm.refresh_fields("items");
    // },
    custom_hns_dim_employee: function(frm)
    {
        $.each(frm.doc.items,  function(i,  d) {
            frappe.model.set_value(d.doctype, d.name, 'custom_hns_dim_employee', frm.doc.custom_hns_dim_employee);
            frm.refresh_fields("items");
        });
        frm.refresh_fields("items");
    },
    custom_hns_dim_department: function(frm)
    {
        $.each(frm.doc.items,  function(i,  d) {
            frappe.model.set_value(d.doctype, d.name, 'custom_hns_dim_department', frm.doc.custom_hns_dim_department);
            frm.refresh_fields("items");
        });
        frm.refresh_fields("items");
    },
    custom_hns_dim_vehicle: function(frm)
    {
        $.each(frm.doc.items,  function(i,  d) {
            frappe.model.set_value(d.doctype, d.name, 'custom_hns_dim_vehicle', frm.doc.custom_hns_dim_vehicle);
            frm.refresh_fields("items");
        });
        frm.refresh_fields("items");
    },
    custom_hns_dim_premise: function(frm)
    {
        $.each(frm.doc.items,  function(i,  d) {
            frappe.model.set_value(d.doctype, d.name, 'custom_hns_dim_premise', frm.doc.custom_hns_dim_premise);
            frm.refresh_fields("items");
        });
        frm.refresh_fields("items");
    },
    is_return(frm) {
		if (frm.doc.is_return){
		    frm.set_value("apply_tds",0);
		    frm.set_value("tax_withholding_category","");
		    frm.refresh_fields("apply_tds");
		}
		else{
		    frm.set_value("apply_tds",1);
		    cur_frm.add_fetch("Supplier",  "supplier",  "tax_withholding_category");
		}
	},
    total(frm) {
        console.log("Line 101:",frm.doc.total)
    },
    onload_post_render: function(frm)
    {

        hns.master_search("supplier_address", function () {
            return {
                filters: {
                    "link_doctype": ["=", "Supplier"],
                    "link_name": ["=", frm.doc.supplier]
                }
            }
        });
        hns.master_search("dispatch_address", function () {
            return {
                filters: {
                    "link_doctype": ["=", "Supplier"],
                    "link_name": ["=", frm.doc.supplier]
                }
            }
        });
        
        if (frm.is_new() && frm.doc.items) {
            let toRemove = [];
            let promises = [];
            let removedItems = [];
        
            frm.doc.items.forEach((d, i) => {
                if (d.po_detail && d.purchase_order) {
                    let promise = frappe.db.get_doc('Purchase Order', d.purchase_order)
                        .then(doc => {
                            doc.items.forEach(k => {
                                if (d.po_detail === k.name && (k.custom_item_status === "Close" || k.custom_item_status === "Hold")) {
                                    toRemove.push(i);
                                    removedItems.push({
                                        item_code: d.item_code,
                                        item_name: d.item_name,
                                        purchase_order: d.purchase_order,
                                        status: k.custom_item_status
                                    });
                                }
                            });
                        });
                    promises.push(promise);
                }
            });
        
            Promise.all(promises).then(() => {
                console.log("Indexes to remove:", toRemove);
                if (toRemove.length > 1){
                    frappe.msgprint({
                        title: "Items Removed from List",
                        indicator: "orange",
                        message: `
                            <b>The following items were removed because their status is Close/Hold:</b><br><br>
                            ${removedItems.map((item, idx) => `
                                ${idx + 1}. <b>${item.item_code}</b> - ${item.item_name}<br>
                                &nbsp;&nbsp;&nbsp;PO: ${item.purchase_order} | Status: <b style="color:red">${item.status}</b>
                            `).join("<br>")}
                        `
                    });
                }
                toRemove.sort((a, b) => b - a);
        
                toRemove.forEach(index => {
                    frm.doc.items.splice(index, 1);
                });
        
                frm.refresh_field("items");
            });
        }
    }
});

frappe.ui.form.on('Purchase Invoice Item', {
    items_add: function(frm, cdt, cdn) {
        var child = locals[cdt][cdn];
        frappe.model.set_value(child.doctype, child.name, 'custom_hns_dim_account', frm.doc.custom_hns_dim_account);
        frappe.model.set_value(child.doctype, child.name, 'custom_hns_dim_employee', frm.doc.custom_hns_dim_employee);
        frappe.model.set_value(child.doctype, child.name, 'custom_hns_dim_department', frm.doc.custom_hns_dim_department);
        frappe.model.set_value(child.doctype, child.name, 'custom_hns_dim_vehicle', frm.doc.custom_hns_dim_vehicle);
        frappe.model.set_value(child.doctype, child.name, 'custom_hns_dim_premise', frm.doc.custom_hns_dim_premise);
    },
    // qty: function(frm, cdt, cdn) {
    //     let child = locals[cdt][cdn];
    //     console.log("Line 113:",frm.doc.total)
    //     frappe.call({
    //         method: 'hns_common.custom_purchser_invoice.TDS_Calculation',
    //         args:{
    //             'company':frm.doc.company,
    //             'tax_withholding_category':frm.doc.tax_withholding_category,
    //             'posting_date':frm.doc.posting_date,
    //             'supplier':frm.doc.supplier,
    //             'tds_calculation_mode':frm.doc.custom_tds_calculation_mode,
    //             'tds_base':frm.doc.custom_tds_base,
    //             'tds_base_amount':frm.doc.custom_tds_base_amount,
    //             'total':frm.doc.total,
    //             'net_total':frm.doc.net_total
    //         },
    //         callback: function (r) {
    //             if(r.message){
    //                 console.log("Line 128:",r.message)
    //                 console.log("Line 129:",r.message.tds_account)

    //                 frm.set_value('custom_tds_account',r.message.tds_account)
    //                 frm.refresh_field("custom_tds_account")

    //                 frm.set_value('custom_tds_section',r.message.tds_section)
    //                 frm.refresh_field("custom_tds_section")

    //                 frm.set_value('custom_tds_base_amount',r.message.tds_base_amount)
    //                 frm.refresh_field("custom_tds_base_amount")

    //                 frm.set_value('custom_tds_rate',r.message.tds_rate)
    //                 frm.refresh_field("custom_tds_rate")

    //                 frm.set_value('custom_tds_amount',r.message.tds_amount)
    //                 frm.refresh_field("custom_tds_amount")
    //             }
    //         }
    //     })
    // }
});

frappe.ui.form.on('Purchase Taxes and Charges', {
	account_head:function(frm,cdt,cdn){
	    let child=locals[cdt][cdn]
        let TDS_Words = ["TDS", "T.D.S", " T.D.S ", " T.D.S.", "TDS ", " TDS"];
        let TCS_Words = ["TCS", "T.C.S", " T.C.S", " T.C.S.", "TCS ", " TCS"];
	    let acc_name = child.account_head
	    
        for (let tds of TDS_Words) {
            if (acc_name.includes(tds)) {
                child.add_deduct_tax = 'Deduct'
                frm.refresh_field("taxes")
            }
        }
        for (let tcs of TCS_Words) {
            if (acc_name.includes(tcs)) {
                child.add_deduct_tax = 'Add'
                frm.refresh_field("taxes")
            }
        }
	}
})