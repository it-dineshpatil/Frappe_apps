frappe.provide("hns_common.hns_add_less");
// setup_addless_actions("Purchase Receipt");

frappe.ui.form.on('Purchase Receipt', {
    refresh(frm){
        frm.set_query("custom_hns_domain", function () {            
            return {
                query: "hns_common.custom_sales_order.user_string",
                // filters: {
                //     doc_type: frm.doctype,
                //     // user_string: ['like', '%' + frappe.session.user + '%']
                // }
            }
        });

        if (!frm.is_new() && frm.doc.docstatus === 1 && frappe.model.can_create("Quality Inspection")) {
			frm.add_custom_button(__("Quality Inspection"), () => {
                const hasIncompleteQC = frm.doc.items.some(d => !d.quality_inspection);
                if (hasIncompleteQC) {
                    frappe.model.open_mapped_doc({
                        method: "hns_common.custom_purchase_receipt.generate_quality_inspection",
                        frm: cur_frm,
                    });
                } else {
                    frappe.msgprint(__("All items in this document already have a linked Quality Inspection."));
                }
            }, __("Create"));
			frm.page.set_inner_btn_group_as_primary(__('Create'));
		}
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
        
            frm.doc.items.forEach((d, i) => {
                if (d.purchase_order_item && d.purchase_order) {
                    let promise = frappe.db.get_doc('Purchase Order', d.purchase_order)
                        .then(doc => {
                            doc.items.forEach(k => {
                                if (d.purchase_order_item === k.name && (k.custom_item_status === "Close" || k.custom_item_status === "Hold")) {
                                    toRemove.push(i);
                                }
                            });
                        });
                    promises.push(promise);
                }
            });
        
            Promise.all(promises).then(() => {
                console.log("Indexes to remove:", toRemove);
        
                toRemove.sort((a, b) => b - a);
        
                toRemove.forEach(index => {
                    frm.doc.items.splice(index, 1);
                });
        
                frm.refresh_field("items");
            });
        }
    }
})

frappe.ui.form.on('Purchase Taxes and Charges', {
	account_head:function(frm,cdt,cdn){
	    let child=locals[cdt][cdn]
        let wordsToCheck = ["TDS", "T.D.S", " T.D.S ", " T.D.S. "];
	    let acc_name = child.account_head
	    
        for (let word of wordsToCheck) {
            if (acc_name.includes(word)) {
                child.add_deduct_tax = 'Deduct'
            }
        }
	}
})