// Copyright (c) 2026, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns QR Label Printing Tool", {
	refresh: async function(frm)
	{
		$(document).off("click.print_log", "button[data-label='Print']").on("click.print_log", "button[data-label='Print']", function () {

			frappe.call({
				method: "hns_common.hns_common.doctype.hns_qr_label_printing_tool.hns_qr_label_printing_tool.generate_qr_printing_log",
				doc: frm.doc,
				freeze: true,
				async: true,
				callback: function(r) {
					if(r.message) {
						frappe.msgprint(__('Message'));
					}
				}
			});
		});

		frm.set_query("item", () => {
            return {
                filters: {
                    is_stock_item: 1
                }
            };
        });

		frm.set_query("batch", () => {
            return {
                filters: {
                    item: frm.doc.item
                }
            };
        });

		frm.set_query("docname", () => {
            return {
                filters: {
                    docstatus: 1
                }
            };
        });

		frm.set_query("batch_serial", "items", function(doc, cdt, cdn) {
            let child = locals[cdt][cdn];
            return {
                filters: {
                    item: child.item
                }
            };
		});

		// frm.set_query("category", () => {
        //     return {
        //         filters: {
        //             base_doctype: frm.doc.doc_type
        //         }
        //     };
        // });

		frm.set_df_property("docname", "hidden", true);
		frm.set_df_property("item", "hidden", true);
		frm.set_df_property("batch", "hidden", true);
		frm.set_df_property("print_copy_same_as_qty", "hidden", true);
		// frm.set_df_property("add", "hidden", true);

		if(frm.doc.mode === "Containers [Bags]"){
			frm.set_df_property("items", "hidden", false)
		}

		if(frm.doc.item && ["Bulk Printing of QR Code", "Purchase/Production"].includes(frm.doc.mode)){
			let r = await frappe.db.get_value("Item", frm.doc.item, ["has_batch_no", "has_serial_no"]);
			if(r.message){
				if(r.message.has_batch_no == 1 || r.message.has_serial_no == 1){
					frm.set_df_property("items", "hidden", false);
					frm.set_df_property("print_copy", "hidden", false);
					frm.set_df_property("stock_qty", "hidden", true);
					frm.set_df_property("qty", "hidden", true);
				}
				else{
					frm.set_df_property("items", "hidden", true);
					frm.set_df_property("print_copy", "hidden", false);
					frm.set_df_property("stock_qty", "hidden", false);
					frm.set_df_property("print_copy_same_as_qty", "hidden", true);
					frm.set_df_property("qty", "hidden", true);
					frm.set_df_property("add", "hidden", true);
				}
			}
		}
		// else if(frm.doc.mode === "Single-Bundle Item"){
		// 	frm.set_df_property("print_copy_same_as_qty", "hidden", true);
		// 	frm.set_df_property("qty", "hidden", false);
		// 	frm.set_df_property("add", "hidden", true);
		// }
		// else if(frm.doc.mode === "Mix-Bundle Item"){
		// 	frm.set_df_property("qty", "hidden", false);
		// 	frm.set_df_property("print_copy_same_as_qty", "hidden", false);
		// 	if(frm.is_new()){
		// 		frm.set_df_property("add", "hidden", false);
		// 	}
		// }
		else if(frm.doc.mode === "Containers [Bags]"){
			frm.set_df_property("qty", "hidden", false);
			frm.set_df_property("print_copy_same_as_qty", "hidden", false);
			if(frm.is_new()){
				frm.set_df_property("add", "hidden", false);
			}
		}
		if(frm.doc.doc_type){
			if(frm.doc.doc_type === "Item"){
				frm.set_df_property("item", "hidden", false);
			}
			else{
				frm.set_df_property("items", "hidden", false);
				frm.set_df_property("docname", "hidden", false);
				frm.set_df_property("warehouse", "hidden", true);
			}
		}
		toggle_child_columns(frm);
	},
	mode: function(frm){
		frm.set_value("category","")
		frm.set_value("docname","")
		frm.set_value("item","")
		frm.set_value("print_format","")
		// frm.set_value("warehouse","")
		frm.set_value("print_copy","")
		frm.set_value("qty","")

		if(["Bulk Printing of QR Code", "Purchase/Production"].includes(frm.doc.mode)){
			frm.set_df_property("items", "hidden", true);
			frm.set_df_property("print_copy", "hidden", false);
			frm.set_df_property("stock_qty", "hidden", true);
			frm.set_df_property("qty", "hidden", true);
			frm.set_df_property("add", "hidden", false);
			frm.set_value("doc_type", "")
			frm.set_df_property("doc_type", "hidden", false);
			frm.set_df_property("docname", "hidden", true);
			frm.set_df_property("item", "hidden", true);
			frm.set_df_property("print_copy_same_as_qty", "hidden", false);
			// frm.set_df_property("items", "hidden", true);
			// frm.set_df_property("print_copy", "hidden", false);
			// frm.set_df_property("stock_qty", "hidden", false);
			// frm.set_df_property("qty", "hidden", true);
		}
		// else if(frm.doc.mode === "Single-Bundle Item"){
		// 	frm.set_df_property("items", "hidden", true);
		// 	frm.set_value("doc_type", "Item")
		// 	frm.set_df_property("doc_type", "hidden", true)
		// 	frm.set_df_property("docname", "hidden", true)
		// 	frm.set_df_property("print_copy", "hidden", false)
		// 	frm.set_df_property("qty", "hidden", false);
		// 	frm.set_df_property("print_copy_same_as_qty", "hidden", true);
		// 	frm.set_df_property("add", "hidden", true);
		// }
		// else if(frm.doc.mode === "Mix-Bundle Item"){
		// 	frm.set_value("doc_type", "Item")
		// 	frm.set_df_property("doc_type", "hidden", true)
		// 	frm.set_df_property("qty", "hidden", false);
		// 	frm.clear_table("items");
		// 	frm.set_df_property("items", "hidden", false);
		// 	frm.set_df_property("print_copy", "hidden", false);
		// 	frm.set_df_property("stock_qty", "hidden", true);
		// 	frm.set_df_property("print_copy_same_as_qty", "hidden", false);
		// 	if(frm.is_new()){
		// 		frm.set_df_property("add", "hidden", false);
		// 	}
		// }
		else if(frm.doc.mode === "Containers [Bags]"){
			frm.set_value("doc_type", "Item")
			frm.set_df_property("doc_type", "hidden", true)
			frm.set_df_property("qty", "hidden", false);
			frm.clear_table("items");
			frm.set_df_property("items", "hidden", false);
			frm.set_df_property("print_copy", "hidden", false);
			frm.set_df_property("stock_qty", "hidden", true);
			frm.set_df_property("print_copy_same_as_qty", "hidden", false);
			if(frm.is_new()){
				frm.set_df_property("add", "hidden", false);
			}
		}
		toggle_child_columns(frm);
	},
	scan_barcode: function(frm) {
        let raw_input = frm.doc.scan_barcode;
        handle_scanned_input(frm, raw_input);
        frm.set_value("scan_barcode", "");
    },
	doc_type: function(frm){
		if(frm.doc.doc_type){
			if(frm.doc.doc_type === "Item"){
				frm.set_value("docname","")
				frm.set_value("category","")
				frm.set_df_property("item", "hidden", false);
				frm.set_df_property("docname", "hidden", true);
				frm.set_df_property("warehouse", "hidden", false);
			}
			else{
				frm.set_value("docname","")
				frm.set_value("category","")
				frm.set_df_property("item", "hidden", true);
				frm.set_df_property("docname", "hidden", false);
				frm.set_df_property("warehouse", "hidden", true);
				frm.clear_table("items");
				frm.set_df_property("items", "hidden", false);
			}
			if(frm.doc.mode === "Containers [Bags]"){
				frm.set_value("docname","")
				frm.set_value("category","")
				frm.set_df_property("stock_qty", "hidden", true)
				frm.clear_table("items");
				frm.set_df_property("items", "hidden", false)
			}
		}
		// toggle_child_columns(frm);
	},
	category: function(frm) {
		frappe.db.get_value("Hns QR Label Printing Multi Master",{"mode":"QR Format Master", "print_category_master": frm.doc.category},["qr_print_format"])
		.then(r => {
			frm.set_value("print_format", r.message.qr_print_format)
		})
	},
	item: async function(frm) 
	{
		if(frm.doc.item){
			erpnext.hide_company(frm);
			let r = await frappe.db.get_value("Item", frm.doc.item, ["has_batch_no", "has_serial_no"]);
			if(["Bulk Printing of QR Code", "Purchase/Production"].includes(frm.doc.mode)){
				if(r.message){
					if(r.message.has_batch_no == 1 || r.message.has_serial_no == 1){
						frm.set_df_property("print_copy", "hidden", false);
						frm.set_df_property("stock_qty", "hidden", true);
						frm.set_df_property("print_copy_same_as_qty", "hidden", false);
						frm.set_df_property("qty", "hidden", true);
						frm.clear_table("items");
						frm.set_df_property("items", "hidden", false);
						frm.set_df_property("add", "hidden", false);
						
						// toggle_child_columns(frm);
					}
					else{
						frm.set_df_property("print_copy", "hidden", false);
						frm.set_df_property("stock_qty", "hidden", false);
						frm.set_df_property("items", "hidden", true);
						frm.set_df_property("print_copy_same_as_qty", "hidden", true);
						frm.set_df_property("qty", "hidden", false);
						frm.set_df_property("add", "hidden", true);
						frm.set_df_property("qty", "hidden", true);
					}
				}
				get_item_detail(frm);
			}
			else if(frm.doc.mode === "Containers [Bags]"){
				if(r.message.has_batch_no == 1 || r.message.has_serial_no == 1){
					frm.set_df_property("batch", "hidden", false)
				}
				else{
					frm.set_df_property("batch", "hidden", true)
				}
			}
		}
	},
	docname: function(frm){
		if(frm.doc.docname){
			frappe.call({
				method: "hns_common.hns_common.doctype.hns_qr_label_printing_tool.hns_qr_label_printing_tool.get_items_data",
				args: {
					doc_type: frm.doc.doc_type,
					docname: frm.doc.docname
				},
				callback: async function(r) {
					if (r.message) {
						frm.set_df_property("items", "hidden", false);

						frm.clear_table("items");

						for (const item of r.message) {
							let row = frm.add_child("items");

							let batch = [];

							if (item.size) {
								batch = await frappe.db.get_list("Batch", {
									filters: {
										custom_size: item.size,
										item: item.item_code
									},
									fields: ["name"],
									limit: 1
								});
							}

							row.item = item.item_code;

							row.batch_serial = item.batch_no
								? item.batch_no
								: (batch.length ? batch[0].name : "");

							row.qty = item.qty;
						}

						// Refresh only after all batch queries are completed
						frm.refresh_field("items");
					}
				}
			});
		}
	},

	warehouse: async function(frm) {
		if(["Bulk Printing of QR Code", "Purchase/Production"].includes(frm.doc.mode)){
			get_item_detail(frm);
			let r = await frappe.db.get_value("Warehouse", frm.doc.warehouse, ["company"]);
			if(r.message){
				frm.set_value("company", r.message.company)
			}
		}
	},

	stock_qty: function(frm){
		if (!frm.max_qty)
            return;

        if (flt(frm.doc.stock_qty) > flt(frm.max_qty)) {
            frappe.msgprint(__("Quantity cannot be greater than Sales Order Qty ({0})", [frm.max_qty]));

            frm.set_value("stock_qty", frm.max_qty);
        }
	},

	print_copy_same_as_qty:	function(frm){
		
		if(frm.doc.print_copy_same_as_qty == 1){
			if(frm.doc.mode !== "Containers [Bags]"){
				frm.set_df_property("print_copy", "hidden", true);
				frm.set_df_property("add", "hidden", true);
			}
			if(frm.doc.items){
				frm.doc.items.forEach((row) => {
					if(row.stock_qty){
						frappe.model.set_value(row.doctype,	row.name, "print_copy",	row.stock_qty);
					}
					else if(row.qty){
						frappe.model.set_value(row.doctype,	row.name, "print_copy",	row.qty);
					}
				})
			}
		}
		else{
			frm.set_df_property("print_copy", "hidden", false);
			frm.set_df_property("add", "hidden", false);
		}
	},

	add: function(frm){
		if(frm.doc.mode === "Containers [Bags]"){
			if(frm.doc.batch.length > 0){
				frm.doc.batch.forEach((row, index) => {
					let child = frm.add_child("items");

					child.item = frm.doc.item;
					child.batch_serial = row.batch
					child.qty = frm.doc.qty
				});
			}
			else{
				let child = frm.add_child("items");

				child.item = frm.doc.item;
				child.qty = frm.doc.qty
			}
			frm.set_value("item", "")
			frm.set_value("batch", "")
			frm.set_value("warehouse", "")
			frm.set_value("qty", "")
			frm.refresh_field('items');
		}
		else if(["Bulk Printing of QR Code","Purchase/Production"].includes(frm.doc.mode)){
			if(frm.doc.items){
				frm.doc.items.forEach((row) => {
					frappe.model.set_value(row.doctype,	row.name, "print_copy",	frm.doc.print_copy);
				});
			}
		}
	}
});

function get_item_detail(frm)
{
	frappe.call({
		method: "hns_common.hns_common.doctype.hns_qr_label_printing_tool.hns_qr_label_printing_tool.get_batch_detail",
		args: {
			doc: frm.doc
		},
		freeze: true,
		async: true,
		callback: function(r) {
			if(r.message) {
				// toggle_child_columns(frm);
				let value = r.message;
				if (Array.isArray(value)) 
				{
					frm.set_value('items', value);
					frm.refresh_field('items');
				} 
				else if ((typeof value === "string" || typeof value === "number")) 
				{
					frm.max_qty = value
					frm.set_value('stock_qty', value);
					frm.refresh_field('stock_qty');
				}
			}
		}
	});
}


// function toggle_child_columns(frm) {
//     let grid = frm.fields_dict.items.grid;

//     const is_bulk = frm.doc.mode === "Bulk Printing of QR Code";
//     grid.update_docfield_property("stock_qty", "hidden", !is_bulk);
//     grid.update_docfield_property("qty", "hidden", is_bulk);

//     grid.visible_columns = null;
//     grid.setup_visible_columns();
//     grid.refresh();
// }

function toggle_child_columns(frm) {
    let grid = frm.fields_dict.items.grid;

    const is_bulk = frm.doc.mode === "Bulk Printing of QR Code";

    let columns = [
        "item",
        "batch_serial"
    ];

    if (is_bulk) {
        columns.push("stock_qty");
    } else {
        columns.push("qty");
    }

    columns.push("print_copy");
    columns.push("label_qty");

    // Keep only fields that exist in the grid
    let grid_columns = columns
        .filter(f => grid.fields_map[f])
        .map(f => ({
            fieldname: f,
            columns: 1
        }));

    let value = {};
    value["Hns QR Label Printing Tool Item"] = grid_columns;

    frappe.model.user_settings
        .save(frm.doc.doctype, "GridView", value)
        .then((r) => {
            frappe.model.user_settings[frm.doc.doctype] = r.message || r;
            grid.reset_grid();
        });

    // Hide/show in row dialog also
    for (const fieldname in grid.fields_map) {
        grid.fields_map[fieldname].hidden =
            !columns.includes(fieldname);
    }
}

function handle_scanned_input(frm, raw_input) {
    let parts = raw_input.split("^^");
    let reconstructed = [];
    let temp = "";

    // for (let i = 0; i < parts.length; i++) {
    //     temp += (temp ? " " : "") + parts[i];
    //     if (/~\d+$/.test(temp)) {
    //         reconstructed.push(temp.trim());
    //         temp = "";
    //     }
    // }
	temp = parts[0]
    if (temp) reconstructed.push(temp.trim());

    for (let scanned_value of reconstructed) {
        let item_code = "", sku_id = "", qty = 1;

  
        // if (scanned_value.includes("-") && scanned_value.includes("~")) {
        //     let [codePart, qtyStr] = scanned_value.split("~");
        //     [item_code, sku_id] = codePart.split("-");
        //     qty = parseFloat(qtyStr.trim());
        // }

  
        
		const raw = scanned_value;
		frappe.db.get_value('Batch', { custom_sku_id: raw }, ['name', 'item']).then(r => {
			console.log("line 497",r.message)
			console.log("line 497",r.message.length)
			if (r && r.message.name) {
				let row = frm.doc.items.find(row => row.batch_serial === r.message.name);
				if (row) {
					frappe.model.set_value(row.doctype,row.name,"qty",(Number(row.qty) || 0) + 1);
				} 
				else {
					let row = frm.add_child("items");
					row.item = r.message.item;
					row.batch_serial = r.message.name;
					row.qty = 1;
					frm.refresh_field("items");
				}
			}
			else{
				let row = frm.doc.items.find(row => row.item === raw);
				if (row) {
					frappe.model.set_value(row.doctype,row.name,"qty",(Number(row.qty) || 0) + 1);
				} 
				else {
					console.log("line 518",raw)
					let row = frm.add_child("items");
					row.item = raw;
					row.qty = 1;
					frm.refresh_field("items");
				}
			}
		});

        // if (!item_code || isNaN(qty)) {
        //     frappe.msgprint(`Invalid scan: ${scanned_value}`);
        //     continue;
        // }

  
        // if (sku_id) {
        //     let id = `${item_code}-${sku_id}`.trim();
        //     frappe.db.get_value('Batch', { 'custom_sku_id': id }, 'name').then(r => {
        //         if (r.message && r.message.name) {
        //             add_item_row_with_batch(frm, item_code, r.message.name, qty);
        //         } else {
        //             frappe.msgprint(`No batch found for SKU: ${id}`);
        //         }
        //     });
        // } else {
        //     add_item_row(frm, item_code, qty);
        // }
    }

    frm.refresh_field("items");
}