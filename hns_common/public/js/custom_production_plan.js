if(frappe.boot['Doctype~Production Plan~Default Bin Item and material request Item qty Bypass'].toLowerCase() == "true"){
    frappe.ui.form.on('Production Plan', {
        get_items(frm) {
            if (frm.doc.get_items_from == 'Sales Order'){
                let po_items = frm.doc.po_items
                for (let i = 0; i < po_items.length; i++) {
                    const poi_child = po_items[i];
                    frappe.db.get_value("Item",{"name":poi_child.item_code},["default_bom"],function(b){
                        frappe.model.set_value(poi_child.doctype, poi_child.name, "bom_no", b.default_bom)
                    })
                    
                    
                    frappe.call({
                        method: 'hns_common.custom_production_plan.Sales_Order',
                        args: {
                            item_code: poi_child.item_code,
                            sales_order: poi_child.sales_order
                        },
                        callback: function (r) {
                            let so_items = r.message;
                            var To_remove = [];
                            for (let s = 0; s < so_items.length; s++) {
                                const so_child = so_items[s];
                                if ( so_child.item_code == poi_child.item_code){
                                    let n_plan_qty = poi_child.planned_qty - so_child.production_plan_qty
                                    frappe.model.set_value(poi_child.doctype, poi_child.name, "custom_al_planned_qty", so_child.production_plan_qty)
                                    frappe.model.set_value(poi_child.doctype, poi_child.name, "planned_qty", n_plan_qty)
                                }                           
                                if ( poi_child.planned_qty == 0){                                      
                                        To_remove.push(s);                                
                                }
                            }

                            for (var i = To_remove.length - 1; i >= 0; i--) {                        
                                frm.doc.po_items.splice(To_remove[i], 1);
                            }

                            frm.refresh_field("po_items");

                        }  
                    })
                }
            }
            else if (frm.doc.get_items_from == 'Material Request'){
                let po_items = frm.doc.po_items
                for (let i = 0; i < po_items.length; i++) {
                    const poi_child = po_items[i];
                    frappe.db.get_value("Item",{"name":poi_child.item_code},["default_bom"],function(b){
                        frappe.model.set_value(poi_child.doctype, poi_child.name, "bom_no", b.default_bom)
                    })
                    
                    
                    frappe.call({
                        method: 'hns_common.custom_production_plan.Related_Material_Req',
                        args: {
                            item_code: poi_child.item_code,
                            material_request: poi_child.material_request
                        },
                        callback: function (r) {
                            let mr_items = r.message;
                            var To_remove = [];
                            for (let s = 0; s < mr_items.length; s++) {
                                const so_child = mr_items[s];
                                if ( so_child.item_code == poi_child.item_code){
                                    let n_plan_qty = poi_child.planned_qty - so_child.production_plan_qty
                                    frappe.model.set_value(poi_child.doctype, poi_child.name, "custom_al_planned_qty", so_child.production_plan_qty)
                                    frappe.model.set_value(poi_child.doctype, poi_child.name, "planned_qty", n_plan_qty)
                                }                           
                                if ( poi_child.planned_qty == 0 || poi_child.planned_qty <= 0){
                                        To_remove.push(s);
                                }
                            }

                            for (var i = To_remove.length - 1; i >= 0; i--) {
                                frm.doc.po_items.splice(To_remove[i], 1);
                            }

                            frm.refresh_field("po_items");

                        }  
                    })
                }
            }
            
        },

        custom_rm_al_planned_qty(frm){
            sales_order_items(frm)
        },
        
        custom_get_actual_request_qty: function (frm, cdt, cdn) {
            get_actual_req_data(frm)
        },


        for_warehouse: function (frm, cdt, cdn) {
            // frm.trigger("get_items_for_mr")
            get_actual_req_data(frm)
            refresh_field("po_items");
        },

        get_items_for_mr: function (frm, cdt, cdn) {
            get_actual_req_data(frm)
            refresh_field("po_items");
        },

        ignore_existing_ordered_qty: function (frm, cdt, cdn) {          
            get_actual_req_data(frm)
            refresh_field("po_items");
        },
    })

    frappe.ui.form.on('Material Request Plan Item', {    
        warehouse: function (frm, cdt, cdn) {
            let child=locals[cdt][cdn]
            get_row_bin_qty(frm, child,child.warehouse)
            get_row_actual_req_data(child)
        },
    })



    function sales_order_items(frm){
        if (frm.doc.custom_rm_al_planned_qty === 1){
            let po_items = frm.doc.po_items
            let new_po_items = []
            for (let m = 0; m < po_items.length; m++) {
                const child = po_items[m];
                if ( child.planned_qty > 0 && po_items.length > 0) {
                    new_po_items.push(child);
                    // frm.doc.mr_items.splice(m, 1);
                }
            }
            frm.doc.po_items = new_po_items;
            po_items = frm.doc.po_items
            
            for (let i = 0; i < po_items.length; i++) {
                frm.doc.po_items[i].idx = i + 1;
            }
            refresh_field("po_items");
        }    
    }

    function get_actual_qty(frm)
    {
        let item1 = frm.doc.mr_items
        for (let i = 0; i < item1.length; i++) {
            const child = item1[i];
            get_row_cur_stk(child)    
        }
        refresh_field("mr_items");
    }

    function get_row_cur_stk(child)
    {
        child.requested_qty = 0
        frappe.call({
            method: 'hns_common.custom_production_plan.Actual_Qty',
            args:{
                item_code:child.item_code,
                warehouse:child.warehouse
            },
            callback:(r) => {
                if(r.message) {                
                    child.actual_qty = r.message
                }
                else {
                    child.actual_qty = 0
                }
            }
        });
        refresh_field("mr_items");
    }

    function get_actual_req_data(frm)
    {
            let item1 = frm.doc.mr_items
            for (let i = 0; i < item1.length; i++) {
                const child = item1[i];
                let warehouse = child.warehouse
                frappe.call({
                    method: 'hns_common.custom_production_plan.Def_Warehouse',
                    args: {
                        item_code : child.item_code,
                        company : frm.doc.company
                    },
                    callback: function (r) {
                        if (r.message) {
                            let child1 = r.message[0];
                            if (r.message.length > 0){
                                console.log("Line 252",child1.default_warehouse)

                                warehouse = child1.default_warehouse
                                frappe.model.set_value(child.doctype,child.name,"warehouse",child1.default_warehouse)                            
                                get_row_bin_qty(frm, child,child1.default_warehouse)
                            }
                            else{
                                console.log("Line 259", child.warehouse)
                                get_row_bin_qty(frm, child,child.warehouse)
                            }
                            
                        }
                    }
                })    
            }
            refresh_field("mr_items");
    }

    function get_row_actual_req_data(child)
    {

        child.requested_qty = 0
        frappe.call({
            method: 'hns_common.custom_production_plan.Material_Req',
            args: {
                items: child.item_code,
                warehouse: child.warehouse
            },
            callback: function (r) {
                if (r.message) {
                    // console.log("Line 205",r.message[0])
                    let child1 = r.message[0];
                    if (r.message.length > 0){
                        let n_req_qty = child.requested_qty + child1.qty                            
                        child.requested_qty = n_req_qty
                                
                    }
                    refresh_field("mr_items");                    
                }
            }
        })
    }
    function get_row_bin_qty(frm, child,warehouse)
    {
        frappe.call({
            method: 'hns_common.custom_production_plan.bin_qty',
            args: {
                warehouse: warehouse,
                item_code: child.item_code
                
            },
            callback: function (r) {
                if (r.message.length>0) {
                    console.log("Line 335:", r.message)
                    let child1 = r.message[0];
                    child.projected_qty = child1.projected_qty
                    child.actual_qty = child1.actual_qty
                    child.ordered_qty = child1.ordered_qty
                    child.reserved_qty_for_production = child1.reserved_qty_for_production                
                    child.planned_qty = child1.planned_qty
                    let n_qty = child.required_bom_qty - child1.actual_qty
                    if(frm.doc.ignore_existing_ordered_qty){
                        n_qty = child.required_bom_qty
                    }
                    if (n_qty > 0){
                        frappe.model.set_value(child.doctype, child.name, "quantity", n_qty)
                    }
                    else {
                        frappe.model.set_value(child.doctype, child.name, "quantity", 0)
                    }
                }
                else{
                    child.projected_qty = 0
                    child.actual_qty = 0
                    child.ordered_qty = 0
                    child.reserved_qty_for_production = 0
                    child.planned_qty = 0
                    
                }
            }
        })
        // refresh_field("mr_items");
    }    
}