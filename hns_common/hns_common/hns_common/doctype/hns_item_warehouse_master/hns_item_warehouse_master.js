// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Item Warehouse Master", {
	refresh(frm) {
        Base_filter(frm)
        Batch_filter(frm)
        frm.set_df_property('doc_name', 'label', frm.doc.based_on);
        if(!frm.is_new()){
            frm.set_df_property('based_on', 'read_only', true);
            frm.set_df_property('doc_name', 'read_only', true);
            if(frm.doc.based_on != "Item"){
                frm.set_df_property('warehouse', 'read_only', true);
            }
            frm.add_custom_button('Hns Tool', () => {
		        frappe.set_route("query-report", "Tool To Update Stock Levels - HnsTools");
            });
            frm.btn_hns("Hns Tool")
            }

        if(frm.doc.warehouse){
            frm.set_df_property('warehouse_group', 'read_only', true);
            frm.update_in_all_rows("warehouse_details", "warehouse_name", frm.doc.warehouse);
        }else{
            frm.set_df_property('warehouse_group', 'read_only', false);
        }
        if (frm.doc.warehouse_group) {
            frm.set_df_property('warehouse', 'read_only', true);
        } else {
            frm.set_df_property('warehouse', 'read_only', false);
        }

        frm.set_query("hns_item_category",function(){
			return {
                query: "hns_common.dynamic_info.get_item_category",
                filters: {
                    'item_group':frm.doc.doc_name || "",
                    'disable': 0
                }
            }
		});

        frm.set_query("hns_item_group", function () {
            return {
                filters: {
                    'custom_item_category': frm.doc.hns_item_category,
                    'disable': 0
                },
            };
        });
	},
	based_on(frm) {
        Base_filter(frm)
        frm.set_df_property('doc_name', 'label', frm.doc.based_on);
        frm.clear_table("warehouse_details")
        frm.refresh_field("warehouse_details")

        if(frm.doc.doc_name){
            frm.set_value("doc_name", '')
            frm.refresh_field("doc_name")
        }
        if(frm.doc.item_code){
            frm.set_value("item_code", '')
            frm.refresh_field("item_code")
            frm.set_value("base_item_code", '')
            frm.refresh_field("base_item_code")
        }
	},
	doc_name(frm) {
        Batch_filter(frm)
        if(frm.doc.based_on === "Item"){
            frm.set_value("item_code", frm.doc.doc_name)
            frm.refresh_field("item_code")
            frm.set_value("doc_id", frm.doc.doc_name)
            frm.refresh_field("doc_id")
            frm.set_value("base_item_code", '')
            frm.refresh_field("base_item_code")
        }
        else{
            let doc_id = frm.doc.doc_name + " - " + frm.doc.warehouse
            frm.set_value("doc_id", doc_id)
            frm.refresh_field("doc_id")
        }
	},
	warehouse(frm) {
        if(frm.doc.based_on != "Item"){
            let doc_id = frm.doc.doc_name + " - " + frm.doc.warehouse
            frm.set_value("doc_id", doc_id)
            frm.refresh_field("doc_id")
        }
        if(frm.doc.warehouse){
            frm.set_df_property('warehouse_group', 'read_only', true);
            frm.update_in_all_rows("warehouse_details", "warehouse_name", frm.doc.warehouse);
        }else{
            frm.set_df_property('warehouse_group', 'read_only', false);
        }
	},
    warehouse_group(frm) {
        if (frm.doc.warehouse_group) {
            frm.set_df_property('warehouse', 'read_only', true);

            frappe.call({
                method: 'add_warehouse',
                doc: frm.doc,
                callback: function(r) {
                    if (r.message) {
            
                        frm.clear_table("warehouse_details");

                        r.message.forEach(function(row) {
                            let child = frm.add_child("warehouse_details");
                            child.warehouse_name = row.name;  
                            child.avg_days = frm.doc.average_days
                            child.stock_days = frm.doc.stock_days
                            child.max_factor = frm.doc.max_factor
                        });
                        frm.refresh_field("warehouse_details");
                    }
                }
            });

        } else {
            frm.set_df_property('warehouse', 'read_only', false);
        }
    },
    max_factor(frm){

    },
	average_days(frm) {
        frm.update_in_all_rows("warehouse_details", "avg_days", frm.doc.average_days);
	},
	stock_days(frm) {
        frm.update_in_all_rows("warehouse_details", "stock_days", frm.doc.stock_days);
	},
    before_save: function(frm) {
        frm.doc.warehouse_details.forEach(child => {
            child.avg_days = frm.doc.average_days;
            child.stock_days = frm.doc.stock_days;
            child.max_factor = frm.doc.max_factor;

            if (frm.doc.warehouse) {
                child.warehouse_name = frm.doc.warehouse;
            }
        });

        frm.refresh_field("warehouse_details");
    }
});

frappe.ui.form.on("Hns Item Warehouse Details", {
    warehouse_details_add(frm,cdt,cdn){
        let child = locals[cdt][cdn]
        child.avg_days = frm.doc.average_days
        child.stock_days = frm.doc.stock_days
        child.max_factor = frm.doc.max_factor
        if(frm.doc.warehouse){
            child.warehouse_name = frm.doc.warehouse
        }
        frm.refresh_field("warehouse_details")
    }
})

function Base_filter(frm){
    if(frm.doc.based_on === "Item"){
        frm.set_query("doc_name", function () {
            return {
                filters: {
                    'is_stock_item': 1,
                    'custom_auto_stock_planning': 1,
                    'has_variants': 0,
                    'disabled': 0
                },
            };
        });
    }
    else if(frm.doc.based_on === "Item Group"){
        frm.set_query("doc_name", function () {
            return {
                filters: {
                    'is_group': 0
                },
            };
        });
    }
    else{
        frm.set_query("doc_name", function () {
            return {
                filters: {},
            };
        });        
    }
}

function Batch_filter(frm){
    let item_id = frm.doc.item_code
    if(!frm.is_new()){
        item_id = frm.doc.name
    }
    frappe.model.get_value("Item", item_id, "has_batch_no", function(i){
        if(i.has_batch_no === 1){
            frm.set_query("batch", "warehouse_details", function () {
                return {
                    filters: {
                        'item': item_id,
                        'disabled':0
                    },
                };
            });
        }
        else{
            frm.set_query("batch", "warehouse_details", function () {
                return {
                    filters: {
                        'item': null
                    },
                };
            });
        }
    })
}