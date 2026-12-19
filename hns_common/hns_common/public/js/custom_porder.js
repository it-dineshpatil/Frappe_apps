// frappe.provide("hns_common.hns_add_less");
// setup_addless_actions("Purchase Order");

frappe.ui.form.on('Purchase Order', {
    onload: function(frm){
        supplier_flag = frappe.boot['Doctype~Purchase Order~Supplier_validation']
        if(supplier_flag =='True'){
            frm.set_df_property('custom_hns_party_group','reqd',1);
        }
    },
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

        //##### 29-05-2025 : Get Items from Template Group #####
        if (frm.is_new()) 
        {
            frm.add_custom_button('Hns Template', () => {
                get_items_from_template_group(frm);
            },__("Get Items From"));
        }
        
        frm.set_query("custom_template_group", function () {
			return {
				filters: {
				    doc_type: frm.doc.doctype
				},
			};
		});
        //##### 29-05-2025 : Get Items from Template Group #####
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

		if (frm.doc.docstatus !== 0) {
            return;
        }
        if(frm.doc.items && frm.doc.items.length > 0){
            let sup_quotation = frm.doc.items[0].supplier_quotation
            if(sup_quotation){
                frappe.db.get_doc("Supplier Quotation",sup_quotation).then(r=>{
                    if(r){
                        if(r.custom_delivery_terms){
							console.log("Custom delivery terms found:", r.custom_delivery_terms);
                            frm.clear_table("custom_terms_detail");
                            frm.set_value("custom_delivery_terms",r.custom_delivery_terms)
                            r.custom_terms_detail.forEach(d => {
                                let row = frm.add_child("custom_terms_details");
								row.terms_type = d.terms_type,
                				row.terms_description = d.terms_description;
                            });
                            frm.refresh_field("custom_terms_details");
                        }
                    }
                })
            }
        }
 
		if (frm.is_new() && frm.doc.items) {
			let toRemove = [];
			let promises = [];

			frm.doc.items.forEach((d, i) => {
				if (d.material_request_item && d.material_request) {
					let promise = frappe.call({
						method: "hns_common.custom_purchase_order.check_material_request_item",
						args: {
							material_request: d.material_request,
							material_request_item: d.material_request_item
						}
					}).then(r => {
						if (r.message) {
							// console.log("line 55")
							toRemove.push(i);
						}
					});

					promises.push(promise);
				}
			});

			Promise.all(promises).then(() => {
				toRemove.sort((a, b) => b - a);

				toRemove.forEach(index => {
					frm.doc.items.splice(index, 1);
				});
				frm.doc.items.forEach((row, i) => {
					row.idx = i + 1;
				});
				frm.refresh_field("items");
			});
		}

		// if (frm.is_new() && frm.doc.items) {
		// 	let toRemove = [];
		// 	let promises = [];

		// 	frm.doc.items.forEach((d, i) => {
		// 		if (d.material_request_item && d.material_request) {
		// 			let promise = frappe.db.get_list('Material Request Item', {
		// 				filters: {
		// 					parent: d.material_request,
		// 					name: d.material_request_item,
		// 					custom_item_status: ["in", ["Close", "Hold"]]
		// 				},
		// 				fields: ['name']
		// 			}).then(res => {
		// 				// console.log("line 55",res)
		// 				if (res.length > 0) {
		// 					toRemove.push(i);
		// 				}
		// 			});

		// 			promises.push(promise);
		// 		}
		// 	});

		// 	Promise.all(promises).then(() => {
		// 		// console.log("Indexes to remove:", toRemove);

		// 		toRemove.sort((a, b) => b - a);

		// 		toRemove.forEach(index => {
		// 			frm.doc.items.splice(index, 1);
		// 		});
		// 		frm.doc.items.forEach((row, i) => {
		// 			row.idx = i + 1;
		// 		});
		// 		frm.refresh_field("items");
		// 	});
		// }


        // if (frm.is_new() && frm.doc.items) {
        //     let toRemove = [];
        //     let promises = [];
        
        //     frm.doc.items.forEach((d, i) => {
        //         if (d.material_request_item && d.material_request) {
        //             let promise = frappe.db.get_doc('Material Request', d.material_request)
		// 			// let promise = frappe.db.get_list('Material Request Item', { filters: { parent: d.material_request,name:d.material_request_item },fields: ['name','custom_item_status'], limit:0})
        //                 .then(row => {
		// 					console.log("line 50",row)
        //                     row.items.forEach(k => {
        //                         if (d.material_request_item === k.name && (k.custom_item_status === "Close" || k.custom_item_status === "Hold")) {
        //                             toRemove.push(i);
        //                         }
        //                     });
        //                 });
        //             promises.push(promise);
        //         }
        //     });
        
        //     Promise.all(promises).then(() => {
        //         console.log("Indexes to remove:", toRemove);
        
        //         toRemove.sort((a, b) => b - a);
        
        //         toRemove.forEach(index => {
        //             frm.doc.items.splice(index, 1);
        //         });
        
        //         frm.refresh_field("items");
        //     });
        // }
    },
	custom_delivery_terms:function(frm){
        frm.clear_table("custom_terms_details")
        if(frm.doc.custom_delivery_terms){
           frappe.db.get_doc("Hns Delivery Terms", frm.doc.custom_delivery_terms)
            .then(doc => {
                if (doc.terms) {
                    doc.terms.forEach(d => {
                        let row = frm.add_child("custom_terms_details");
                        row.terms_type = d.terms_type;
                        row.terms_description = d.terms_description;
                    });
                    frm.refresh_field("custom_terms_details");
                }
            });
        }
        else{
            frm.refresh_field("custom_terms_details");
        }
    }
	// validate: function (frm) {
	// 	frm.doc.items.forEach((row, i) => {
	// 			row.idx = i + 1;
	// 		});
	// },
});

function get_items_from_template_group(frm)
{
    const table_fields = [
		{
			fieldtype: 'Link',
			fieldname: 'name',
			label: 'Name',
			options: 'Purchase Order',
			in_list_view: 1,
			read_only:1,
			columns:3
		},
		{
			fieldtype: 'Data',
			fieldname: 'supplier',
			label: 'Supplier',
			in_list_view: 1,
			read_only:1,
		},
		{
			fieldtype: 'Link',
			fieldname: 'template_group',
			label: 'Template Group',
			options: 'Hns Template Group Master',
			in_list_view: 1,
			read_only:1,
		},
	]

	var d = new frappe.ui.Dialog({ 
		title: 'Select Purchase Order',
		fields: [
			{
				fieldtype: 'Link',
				fieldname: 'name',
				label: 'Name',
				options: 'Purchase Order',
				get_query: function(doc, cdt, cdn) {
					return {
						filters: {
							docstatus : 1
						}
					};
				}
			},
			{
				fieldtype: 'Column Break',
				fieldname: 'column_break_1',
				label: null
			},
			{
				fieldtype: 'Link',
				fieldname: 'template_group',
				label: 'Template Group',
				options: 'Hns Template Group Master',
				default: frm.doc.custom_template_group || "",
				get_query: function(doc, cdt, cdn) {
					return {
						filters: {
							doc_type : frm.doctype
						}
					};
				}
			},
			{
				fieldtype: 'Section Break',
				fieldname: 'section_break_items',
				// label: "Items"
			},
			{
				fieldtype: 'Table',
				fieldname: 'items',
				cannot_add_rows: 1,
				cannot_delete_rows: 1,
				fields: table_fields,
				data : []
			},
		],
		size: 'large', // small, large, extra-large   
		primary_action: async function() {
			var selected_row = d.fields_dict.items.grid.get_selected_children();
			// console.log("Line no 102 : ", selected_row);
			if (!selected_row.length) {
				frappe.msgprint("Please select at least one Purchase Order.");
				return;
			}

			for (const row of selected_row) {
				await frappe.call({
					method: "hns_common.custom_purchase_order.get_items_of_porder",
					args: {
						source_name: row.name,
						target_doc: frm.doc
					},
					freeze: true,
					callback: function (r) {
						if (r.message) {
                            // console.log("Line no 171 : ",r.message);
							frappe.model.sync(r.message);
                            frm.refresh();
							// frm.refresh_field("items");
						}
					}
				});
			}

			d.hide();
		},
		primary_action_label: 'Get Items',
	});
	d.show();

	function update_table_data() {
		const porder_name = d.get_value('name');
		const template_group = d.get_value('template_group');

		frappe.call({
			method: "hns_common.custom_purchase_order.get_porder_items",
			args: {
				company: frm.doc.company,
				name: porder_name || null,
				template_group: template_group || null,
			},
			freeze: true,
			callback: function (r) {
				if (r.message && r.message.length > 0) {
					const filtered_data = r.message.map(item => ({
						name: item.name,
						supplier: item.supplier,
						template_group: item.custom_template_group
					}));
					d.set_df_property('items', 'data', filtered_data);
					d.fields_dict.items.grid.refresh();
				} else {
					d.set_df_property('items', 'data', []);
					d.fields_dict.items.grid.refresh();
				}
			}
		});
	}

	d.fields_dict.name.df.onchange = update_table_data;
	d.fields_dict.template_group.df.onchange = update_table_data;

	update_table_data();
}