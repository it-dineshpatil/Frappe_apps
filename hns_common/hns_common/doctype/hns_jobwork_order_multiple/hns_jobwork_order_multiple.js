// Copyright (c) 2023, hns and contributors
// For license information, please see license.txt
// frappe.provide('erpnext.buying');
function set_css (frm) {
    let el = document.querySelectorAll('[data-fieldname="finish_item"]')[1].style.backgroundColor ="lightskyblue";
    let fl = document.querySelectorAll('[data-fieldname="service_item"]')[1].style.backgroundColor ="mediumaquamarine";
}
frappe.ui.form.on('Hns JobWork Order Multiple', {
    onload(frm) {
        erpnext.hide_company(frm);
    },
	refresh:function(frm){
        if (frm.doc.docstatus == 0)
        {
            set_css(frm);
        };

        if (frm.doc.docstatus == 0)
        {
            frm.set_query("service_item",function(){
                return {
                    filters: {
                        'is_stock_item': 0					
                    }
                }
            });

            frm.set_query("finish_item", function(){
                return {
                    filters: {
                        'is_stock_item': 1
                    }
                }
            });

            frm.set_query("supplier_warehouse", function(){
                return {
                    filters: {
                        'is_group': 0
                    }
                }
            });

            frm.set_query("warehouse", function(){
                return {
                    filters: {
                        'is_group': 0
                    }
                }
            });

            frm.set_query("item_code","raw_materials",function(frm,cdt,cdn){
                var child=locals[cdt][cdn];            
                return{
                    filters:{
                        is_stock_item:1
                    }
                }            
            });

            frappe.call({
                method: "Get_PO_Seires",
                doc:frm.doc,
                callback: function(r){
                    if(r.message) {
                        frm.set_df_property('purchase_order_series', 'options', r.message);                       
                    }
                }
            });

            frappe.call({
                method: "Get_SubContracting_Order_Seires",
                doc:frm.doc,
                callback: function(r){
                    if(r.message) {
                        frm.set_df_property('subcontracting_order_series', 'options', r.message);                       
                    }
                }
            });
        };   

        frm.set_query("company_address",function(){
            return {
                query: "frappe.contacts.doctype.address.address.address_query",
                filters: { 
                    is_your_company_address: 1, 
                    link_doctype: "Company", 
                    link_name: frm.doc.company || "" 
                },
            };
        });

        frm.set_query("contact_person",function(){
            return {
                filters: {
                    'link_doctype': "Supplier",
                    'link_name': frm.doc.supplier
                }
            }
        });

        frm.set_query("billing_address",function(){
            return {
                filters: {
                    'link_doctype': "Company",
                    'link_name': frm.doc.company,
                    'disabled': 0
                }
            }
        });

        // frm.set_query("shipping_address",function(){
        //     return {
        //         filters: {
        //             'link_doctype': "Company",
        //             'link_name': frm.doc.company,
        //             'disabled': 0
        //         }
        //     }
        // });
        frm.set_query("supplier_address", erpnext.queries.address_query);
        frm.set_query("shipping_address", () => {
            return erpnext.queries.company_address_query(frm.doc);
        });
    },
    supplier: function(frm)
    {
        erpnext.utils.get_party_details(frm);

        frm.set_query("supplier_address",function(){
			return {
                query: "frappe.contacts.doctype.address.address.address_query",
                filters: {
					link_doctype: "Supplier",
					link_name: frm.doc.supplier,
				},
            }
		});
    },
    company: function (frm) {
        erpnext.utils.get_shipping_address(frm);
		if (frm.doc.company) {
			frappe.call({
				method: "erpnext.setup.doctype.company.company.get_default_company_address",
				args: { name: frm.doc.company, existing_address: frm.doc.billing_address || "" },
				debounce: 2000,
				callback: function (r) {
                    // console.log(r);
					frm.set_value("billing_address", (r && r.message) || "");
                    frm.refresh_field("billing_address");
				},
			});
            if (frm.doc.billing_address) {
                frappe.call({
                    method: "frappe.contacts.doctype.address.address.get_address_display",
                    args: { address_dict: frm.doc.billing_address },
                    callback: function (r) {
                        if (r.message) {
                            frm.set_value("billing_address_display", r.message);
                        }
                    },
                });
            } else {
                frm.set_value("billing_address_display", "");
            }
		}
	},
    billing_address: function (frm) {
		if (frm.doc.billing_address) {
            frappe.call({
                method: "frappe.contacts.doctype.address.address.get_address_display",
                args: { address_dict: frm.doc.billing_address },
                callback: function (r) {
                    if (r.message) {
                        frm.set_value("billing_address_display", r.message);
                    }
                },
            });
        } else {
            frm.set_value("billing_address_display", "");
        }
	},
    
    shipping_address: function(frm)
    {
        if (frm.doc.shipping_address) {
            frappe.call({
                method: "frappe.contacts.doctype.address.address.get_address_display",
                args: { address_dict: frm.doc.shipping_address },
                callback: function (r) {
                    if (r.message) {
                        frm.set_value("shipping_address_display", r.message);
                    }
                },
            });
        } else {
            frm.set_value("shipping_address_display", "");
        }
    },
	before_save:function(frm){
        var totalqty = 0;
        var totalamt = 0;
 		//for all total
        $.each(frm.doc.raw_materials,function(i,v){
            totalqty+=v.qty;
            totalamt+=v.amount;
            
            frm.set_value("tot_qty", totalqty);
            frm.set_value("total_amount", totalamt);

            frm.refresh_field("tot_qty");
            frm.refresh_field("total_amount");
        });
        
        totalqty = 0;
        totalamt = 0;
        $.each(frm.doc.items,function(i,v){
            totalqty+=v.qty;
            totalamt+=v.amount;
            
            frm.set_value("tot_iqty", totalqty);           
            frm.set_value("total_iamount", totalamt);
            
            frm.refresh_field("tot_iqty");           
            frm.refresh_field("total_iamount");
        });
	},
	finish_item: function(frm) {
        frappe.call({
            method:"fetch_item",
            doc:frm.doc,
            callback:function(r){
                if (r.message){
                    frm.refresh_fields("raw_materials");
                }
			}
		});
    },
    create_bom: function(frm) {
        frappe.call({
			method:"Make_BOM",
			doc:frm.doc,
			callback:function(r){
				if (r.message){
					frm.refresh_fields("default_bom");
				}
			}
		});
    },
    add_item: function(frm){
		frappe.call({
			method:"Add_Items_Details",
			doc:frm.doc,
			callback:function(r){
				if (r.message){                    
					frm.refresh_fields("items");                    
				}
			}
		});
    }
});

function tot_calculation(frm)
{
	frappe.call({
        method:"total_job_order",
        doc:frm.doc,
        callback:function(r){
            if(r.message){
                frm.refresh_fields("tot_qty");
                frm.refresh_fields("total_amount");
                frm.refresh_fields("tot_iqty");
                frm.refresh_fields("total_iamount");
            }
        }
    });
}

function amt_calculation(frm,child)
{
    var vqty=0;
    var vrate=0;
    if (flt(child.qty) > 0){ vqty= child.qty; }    
    if (flt(child.rate) > 0){ vrate= child.rate; }    

    if (vqty > 0){
        child.amount = flt(vqty) * flt(vrate);
    }
    frm.refresh_field("raw_materials");
    frm.refresh_field("items");
};

frappe.ui.form.on("Hns JobWork Order Multiple Detail",{
    raw_materials_add:function(frm,cdt,cdn){
        tot_calculation(frm);
    },
    raw_materials_remove:function(frm,cdt,cdn){
        tot_calculation(frm);
    },
    item_code:function(frm,cdt,cdn){
        var child=locals[cdt][cdn];
        amt_calculation(frm,child);
        tot_calculation(frm);
    },    
    rate:function(frm,cdt,cdn){
        var child=locals[cdt][cdn];
        amt_calculation(frm,child);
        tot_calculation(frm);        
    },
    qty:function(frm,cdt,cdn){
        var child=locals[cdt][cdn];
        amt_calculation(frm,child);
        tot_calculation(frm);
        
    }    
});

frappe.ui.form.on("Hns JobWork Order Multiple Items",{
    items_add:function(frm,cdt,cdn){
        tot_calculation(frm);
    },
    items_remove:function(frm,cdt,cdn){
        tot_calculation(frm);
    },
    item_code:function(frm,cdt,cdn){
        var child=locals[cdt][cdn];
        amt_calculation(frm,child);
        tot_calculation(frm);
    },    
    rate:function(frm,cdt,cdn){
        var child=locals[cdt][cdn];
        amt_calculation(frm,child);
        tot_calculation(frm);       
    },
    qty:function(frm,cdt,cdn){
        var child=locals[cdt][cdn];
        amt_calculation(frm,child);
        tot_calculation(frm);
        
    }    
});