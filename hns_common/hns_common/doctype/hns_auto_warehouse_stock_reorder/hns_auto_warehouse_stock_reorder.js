frappe.ui.form.on("Hns Auto Warehouse Stock Reorder", {
    before_save(frm){
        frm.doc.details.forEach((row)=>{
            if(row.required_qty < 1){
                frappe.msgprint({
                    title : __('Error'),
                    message: __("Item {0} Require Qty is not {1}",[row.item_id,row.required_qty]),
                    indicator: 'red',
                });
                frappe.validated = false;
            }
        })
    },
	refresh(frm) {
        erpnext.hide_company(frm);
        if(!frm.is_new()){
            frm.set_df_property('warehouse', 'read_only', 1)
        }
        if(!frm.is_new() && frm.doc.material_request_status!=='T' && frm.doc.docstatus === 1){
            frm.add_custom_button(__("Material Request"), function() {
                frappe.call({
                    method:"material_request_update",
                    doc: frm.doc,
                    callback:function(r){
                        if (r.message) {
                            frappe.show_alert({
                                message:__('Material Request Generated successfully'),
                                indicator:'green'
                            }, 5);
                            frm.refresh();
                            frm.reload_doc();
                        } else {
                            frappe.show_alert({
                                message:__('Failed To Generated Material Request'),
                                indicator:'red'
                            }, 5);
                        }
                    }
                });
            })
            frm.btn_hns("Material Request");
        }
        batch_filter(frm)
    },
    company: function (frm) {
        warehouse_filter(frm);
    },
    source_warehouse: function(frm) {
        source_warehouse_update_child(frm);
    },
    purpose: function(frm) {
        source_warehouse_update_child(frm);
    },
});

frappe.ui.form.on('Hns Warehouse Stock Reorder Detail', {
    details_add: function(frm) {
        source_warehouse_update_child(frm);
    },
    item_id : function(frm){
        // console.log("Line 47")
        batch_filter(frm)
    },
});

function batch_filter(frm) {
    frm.fields_dict['details'].grid.get_field('batch').get_query = function(doc, cdt, cdn) {
        var child = locals[cdt][cdn];
        if (child.item_id) {
            return {
                filters: [
                    ['item','=', child.item_id],
                    ['disabled','=', 0]
                ]
            };
        }
    };
}

// warehouse Filter
function warehouse_filter(frm){
    if (frm.doc.company) {
        frm.set_query('source_warehouse', function () {
            return {
                filters: {
                    company: frm.doc.company,
                    is_group: 0
                }
            };
        });
        frm.set_query('warehouse', function () {
            return {
                filters: {
                    company: frm.doc.company,
                    is_group: 0
                }
            };
        });
        frm.fields_dict.details.grid.get_field('source_warehouse').get_query = function (doc, cdt, cdn) {
            return {
                filters: {
                    company: frm.doc.company,
                    is_group: 0
                }
            };
        };
    }
}
//Set Target Warehouse to Child Target Warehouse 
function source_warehouse_update_child(frm){
    let t_warehouse = frm.doc.source_warehouse;
    let purpose = frm.doc.purpose 
    if(t_warehouse || purpose){
        frm.doc.details.forEach((row) => {
            if(t_warehouse){
                frappe.model.set_value(row.doctype, row.name, 'source_warehouse', t_warehouse);
            }
            if(!row.purpose){
                frappe.model.set_value(row.doctype, row.name, 'purpose', purpose);
            }
        });
        frm.refresh_field('details');
    }
}

