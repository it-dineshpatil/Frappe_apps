// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

let empty_html = "<pre><b style='font-size:16px; padding-left:10px; color:black'> Select Item to Get Data </b></pre>"

frappe.ui.form.on('Hns Delivery Plan', {
    onload(frm) {
        erpnext.hide_company(frm);
    },
    refresh(frm) {
        Sales_Order_Filter(frm)
        Order_Item_Filter(frm)
        if(frm.doc.docstatus === 1 && frm.doc.plan_status === "F" && frm.doc.items.length > 0){
            frm.add_custom_button('Hns Logistics Order', () => {
                frappe.model.open_mapped_doc({
                    method: "hns_common.hns_common.doctype.hns_logistics_order.hns_logistics_order.map_delivery_plan_to_logistics_order",
                    frm: cur_frm,
                });
            }, 'Create')
        }
    },
    customer(frm) {
        Sales_Order_Filter(frm)
    },
    sales_order(frm) {
        if(frm.doc.sales_order){
            frm.clear_table("items")
            let sales_order = frm.doc.sales_order
            erpnext.utils.map_current_doc({
                method: "hns_common.hns_common.doctype.hns_delivery_plan.hns_delivery_plan.map_sales_order_to_delivery_plan",
				source_name: sales_order,
				frm: frm,
			});
            frm.refresh_field("item_details")
            Order_Item_Filter(frm)
        }
    },
    delivery_date(frm) {
        Delivery_Date(frm)
    }
})

frappe.ui.form.on('Hns Delivery Plan Details', {
    item_code(frm,cdt,cdn) {
        Get_Item_Data_Html(frm,cdt,cdn)
    },
    uom(frm,cdt,cdn) {
        Get_Item_Data_Html(frm,cdt,cdn)
    },
    items_add(frm) {
        Delivery_Date(frm)
    },
    items_remove(frm) {
        Total_Qty(frm)
        const customHtmlField = frm.get_field('item_details');
        customHtmlField.$wrapper.html(empty_html);
        frm.refresh_field("item_details")
    },
    qty(frm) {
        Total_Qty(frm)
    }
})

function Sales_Order_Filter(frm){
    if(frm.doc.customer){
        frm.set_query("sales_order", function () {
            return {
                filters: {
                    customer: frm.doc.customer,
                    status: ['!=',"Closed"],
                    docstatus: 1,
                    per_delivered : ['<',100]
                }
            }
        })
    }
    else{
        frm.set_query("sales_order", function () {
            return {
                filters: {
                    name: "None"
                }
            }
        })
    }
}

function Order_Item_Filter(frm){
    if(frm.doc.sales_order){
        frm.set_query("item_code", "items", function () {
            return {
                query: "hns_common.hns_common.doctype.hns_delivery_plan.hns_delivery_plan.get_order_item",
                filters: {
                    sales_order: frm.doc.sales_order
                },
            };
        })
        frm.fields_dict['items'].grid.reset_grid();
    }
    else{
        frappe.model.clear_table(frm.doc, "items");
        const customHtmlField = frm.get_field('item_details');
        customHtmlField.$wrapper.html(empty_html);
        frm.refresh_field("item_details")

        frm.set_query("item_code", "items", function () {
            return {
                filters: {
                    name: "None"
                },
            };
        })
        frm.fields_dict['items'].grid.reset_grid();
        Total_Qty(frm)
    }
}

function Get_Item_Data_Html(frm,cdt,cdn){
    let child = locals[cdt][cdn]
    if(child.item_code && child.uom){
        frappe.call({
            method: "hns_common.hns_common.doctype.hns_delivery_plan.hns_delivery_plan.get_item_data_html",
            args:{
                sales_order_item: child.name,
                sales_order : frm.doc.sales_order,
                item_code : child.item_code,
                item_uom : child.uom,
                current_doc : frm.doc.name
            },
            callback: function (r) {
                if (r.message) {
                    const customHtmlField = frm.get_field('item_details');
                    customHtmlField.$wrapper.html(r.message);
                    // Apply CSS styles to the Custom HTML field
                    customHtmlField.$wrapper.css({
                        backgroundColor: "#f4f5f6"
                    });
                }
            },
        });
    }
}

function Total_Qty(frm){
    let total_qty = 0
    frm.doc.items.forEach(function(item) {
        total_qty += item.qty
    })
    frm.set_value("total_qty",total_qty)
    frm.refresh_field("total_qty")
}

function Delivery_Date(frm){
    if(frm.doc.delivery_date){
        frm.doc.items.forEach(function(item) {
            item.delivery_date = frm.doc.delivery_date
        })
        frm.refresh_field("items")
    }
    else{
        const today = new Date();
        const currentDate = new Date(today);
        currentDate.setDate(today.getDate());
        frm.set_value("delivery_date",currentDate)
        frm.refresh_field("delivery_date")
        frm.doc.items.forEach(function(item) {
            item.delivery_date = currentDate
        })
        frm.refresh_field("items")
    }
}