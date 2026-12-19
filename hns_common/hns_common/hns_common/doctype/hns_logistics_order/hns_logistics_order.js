// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Logistics Order", {
    onload(frm) {
        erpnext.hide_company(frm);
    },
    dispatch_date(frm) {
        frm.doc.plan_items.forEach(function(item) {
            item.plan_item_id = ""
        })
    },
    refresh: function(frm,cdt,cdn){
        Item_Filter(frm)
        frm.set_query("delivery_plan_id", "plan_items", function () {
            let plan_list = []
            if(frm.doc.items.length > 0){
                frm.doc.items.forEach(function(record) {
                    plan_list.push(record.dp_no);
                })
                return {
                    filters: {
                        'name': ['in', plan_list]
                    },
                };
            }
        })
        if(frm.doc.docstatus === 1 && frm.doc.order_status === "F" && frm.doc.quotation_details.length > 0){
            frm.add_custom_button('Purchase Order', () => {
                frappe.model.open_mapped_doc({
                    method: "hns_common.hns_common.doctype.hns_logistics_order.hns_logistics_order.map_logistics_order_to_purchase_order",
                    frm: cur_frm,
                });
            }, 'Create')
        }
        else if(frm.doc.docstatus === 0 && frm.doc.order_status === "F"){
            frm.add_custom_button(
				__("Supplier Quotation"),
				function () {
					erpnext.utils.map_current_doc({
						method: "hns_common.hns_common.doctype.hns_logistics_order.hns_logistics_order.map_supplier_quotation_to_logistics_order",
						source_doctype: "Supplier Quotation",
						target: frm,
						setters: {
							supplier: frm.doc.transporter,
						},
						get_query_filters: {
							docstatus: 1
						},
					});
				},
				__("Get Items From")
			);

            frm.add_custom_button(
				__("Hns Delivery Plan"),
				function () {
					erpnext.utils.map_current_doc({
						method: "hns_common.hns_common.doctype.hns_logistics_order.hns_logistics_order.map_delivery_plan_to_logistics_order",
						source_doctype: "Hns Delivery Plan",
						target: frm,
						setters: {
							plan_status: 'F',
						},
                        get_query_filters: {
							plan_status: 'F',
						},
					});
				},
				__("Get Items From")
			);
        }
    },
	before_submit(frm) {
        if(frm.doc.tonnage != frm.doc.total_qty){
            frappe.throw(
                {message:__("Total Quantity does not match with Tonnage"), title: __("Quantity Mismatch")}
            );
        }
	},
});

frappe.ui.form.on('Hns Logistics Order Details', {
    dp_no: function(frm,cdt,cdn) {
        let row = locals[cdt][cdn]; 
        console.log("DP NO:", row.dp_no);
        frappe.db.get_doc('Hns Delivery Plan', row.dp_no)
            .then(doc => {
                // frm.clear_table('plan_items');

                (doc.items).forEach(de => {      
                    if(de.item_status == "Pending"){
                        let child = frm.add_child('plan_items');
                        child.item_id = de.item_code;
                        child.item_name = de.item_name;
                        child.uom = de.uom;
                        child.delivery_plan_id = de.parent;
                    }
                });
                frm.refresh_field('plan_items');
            });
        }
});

frappe.ui.form.on("Hns Logistics Quotation Details", {
    qty(frm,cdt,cdn) {
        let child = locals[cdt][cdn]
        child.amount = child.qty * child.rate
        frm.refresh_fields("quotation_details")
	},
    rate(frm,cdt,cdn) {
        let child = locals[cdt][cdn]
        child.amount = child.qty * child.rate
        frm.refresh_fields("quotation_details")
	},
})

frappe.ui.form.on("Hns Logistics Plan Details", {
    item_id(frm,cdt,cdn) {
        let child = locals[cdt][cdn]
        if(frm.doc.items.length===1){
            child.delivery_plan_id = frm.doc.items[0].dp_no
            refresh_field("delivery_plan_id", child.name, child.parent_field)
        }
    },
    uom(frm,cdt,cdn) {
        let child = locals[cdt][cdn]
        child.plan_item_id = ""
        frm.refresh_fields("plan_items")
	},
    delivery_plan_id(frm) {
        let child = locals[cdt][cdn]
        child.plan_item_id = ""
        frm.refresh_fields("plan_items")
	}
});

function Item_Filter(frm){
    frm.set_query("item_id", "plan_items", function () {
        let plan_list = []
        frm.doc.items.forEach(function(record) {
            plan_list.push(record.dp_no);
        })
        return {
            query: "hns_common.hns_common.doctype.hns_logistics_order.hns_logistics_order.get_plan_items",
            filters: {
                delivery_plans: plan_list
            },
        };
    })
}