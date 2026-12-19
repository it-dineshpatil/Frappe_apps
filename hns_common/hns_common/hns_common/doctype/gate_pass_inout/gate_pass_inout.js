// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.provide("erpnext.stock");

const DOCTYPE = "Gate Pass InOut";
setup_e_waybill_actions(DOCTYPE);

frappe.ui.form.on("Gate Pass InOut", {
	refresh: function(frm) {
		erpnext.hide_company(frm);

		frm.set_query("company_address", function() {
            return {
                query: "frappe.contacts.doctype.address.address.address_query",
                filters: { 
                    is_your_company_address: 1, 
                    link_doctype: "Company", 
                    link_name: frm.doc.company || "" 
                },
            };
        });

        frm.set_query("dispatch_address_name", function() {
			return {
                query: "frappe.contacts.doctype.address.address.address_query",
                filters: {
					link_doctype: "Company",
					link_name: frm.doc.company || ""
				},
            };
		});

        frm.set_query("item_code", "item", function(doc, cdt, cdn) {
			const child = locals[cdt][cdn];
			const filters = { is_purchase_item: true };

			if (child.group) {
				filters.item_group = child.group;
			}

			return { filters };
		});

		frm.set_query("item_code", "new_items", function(doc, cdt, cdn) {
			const child = locals[cdt][cdn];
			const filters = { is_purchase_item: true };

			return { filters };
		});

		frm.set_query("purchase_item", function() {
			return {
				filters: {
					is_stock_item: 0
				}
			};
		});
		
		if(frm.doc.docstatus == 0)
		{
			frm.add_custom_button(__('Get Items'), () => {	
				let party = frm.doc.party;
				let party_type = frm.doc.party_type
				if (party) 
				{
					if (frm.doc.return_status !== "No") {
						frappe.msgprint({
							title: __('Validation'),
							message: __('Please select Return Status as No.'),
						});
						return;
					}
					if(frm.doc.mode == "Out" && frm.doc.return_status == "No")
					{
						const table_fields = [
							{
								fieldtype: 'Data',
								fieldname: 'gin_name',
								label: 'Gate Pass InOut ID',
								reqd: 1,
								in_list_view: 1,
								in_standard_filter: 1,
								columns:2,
								read_only:1
							},
							{
								fieldtype: 'Data',
								fieldname: 'item_code',
								label: 'Item Code',
								reqd: 1,
								in_list_view: 1,
								in_standard_filter: 1,
								columns:2
							},
							{
								fieldtype: 'Data',
								fieldname: 'item_name',
								label: 'Item Name',
								reqd: 1,
								in_list_view: 1,
								in_standard_filter: 1,
								columns:2
							},
							{
								fieldtype: 'Float',
								fieldname: 'qty',
								label: 'Qty',
								reqd: 1,
								in_list_view: 1,
								in_standard_filter: 1,
								columns:1
							},
					
							{
								fieldtype: 'Float',
								fieldname: 'rate',
								label: 'Rate',
								in_list_view: 1,
								in_standard_filter: 1,
								columns:1
							},
							{
								fieldtype: 'Float',
								fieldname: 'amount',
								label: 'Amount',
								in_list_view: 1,
								in_standard_filter: 1,
								columns:1
							},
							{
								fieldtype: 'Date',
								fieldname: 'date',
								label: 'Date',
								in_list_view: 1,
								in_standard_filter: 1,
								columns:1,
								read_only:1
							},
							{
								fieldtype: 'Select',
								fieldname: 'return_status',
								label: 'Return Status',
								options: ['Yes','No'],
								in_list_view: 1,
								in_standard_filter: 1,
								columns:1,
								read_only:1
							},
							{
								fieldtype: 'Small Text',
								fieldname: 'description',
								label: 'Desciption',
								in_standard_filter: 1,
								in_list_view: 1,
								read_only:1,
								columns:1,
							},
							{
								fieldtype: 'Data',
								fieldname: 'itemid',
								label: 'Itemid',
								in_standard_filter: 1,
							},
							{
								fieldtype: 'Data',
								fieldname: 'uom',
								label: 'UOM',
								in_standard_filter: 1,
								read_only:1,
							},
							{
								fieldtype: 'Data',
								fieldname: 's_warehouse',
								label: 'Source Warehouse',
								in_standard_filter: 1,
								read_only:1,
							},
							{
								fieldtype: 'Data',
								fieldname: 't_warehouse',
								label: 'Target Warehouse',
								in_standard_filter: 1,
								read_only:1,
							},
							
							// {
							// 	fieldtype: 'Data',
							// 	fieldname: 'remarks',
							// 	label: 'Remarks',
							// 	in_list_view: 1,
							// 	in_standard_filter: 1,
							// 	columns:2
							// },

						]

						var mOut_Dialog = true
						if(frappe.ui.open_dialogs.length>0)
						{
							if (frappe.ui.open_dialogs[0].title == "Gate Pass Out"){
								mOut_Dialog = false
							}
						}

						if(mOut_Dialog)
						{
							var dOut = new frappe.ui.Dialog({
								title: 'Gate Pass Out',
								fields: [
									{
										fieldtype: 'Link',
										fieldname: 'party',
										label: 'Party',
										options: party_type,
										default:party,
										reqd: 1,
									},
									{
										fieldtype: 'Column Break',
										fieldname: 'column_break_first',
									},
									{
										fieldtype: 'Link',
										fieldname: 'gate_pass_inout_id',
										label: 'Gate Pass InOut ID',
										options: 'Gate Pass InOut',
										get_query: () => {
											return {
												filters: {
													mode: 'In',
													return_status: 'Yes',
													party: frm.doc.party,
													docstatus: 1
												}
											};
										}
									},
									{
										fieldtype: 'Column Break',
										fieldname: 'column_break_second',
									},
									{
										fieldtype: 'Date',
										fieldname: 'date',
										label: 'Date',
									},
									{
										fieldtype: 'Section Break',
										fieldname: 'section_break_items',
									},
									{
										fieldtype: 'Table',
										fieldname: 'gatepassin_table',
										label: 'Gate Pass In Item Selection',
										cannot_add_rows: 1,
										fields: table_fields,
										data : []
									},
								],
								size: 'extra-large', 
									primary_action: function() {
									frm.toggle_enable('party', false);
									frm.toggle_enable('return_status', false);
									
									var dialogData = dOut.get_value('gatepassin_table');
									let selected_items = dOut.fields_dict.gatepassin_table.grid.get_selected_children();
									var selectedArray = JSON.parse(JSON.stringify(selected_items));
									var checkedValues = selectedArray.filter(function(row) {
										return row.__checked === 1;
									});

									if (checkedValues.length === 0) {
										frappe.throw(__('Please select at least one row.'));
										return;
									}

									var allgatepassout = [];
									let qty = 0;
									$.each(checkedValues, function (i, row) {
										let child1 = frm.add_child('item', {});
										// frappe.model.set_value(child1.doctype, child1.name, 'name', row.name);
										frappe.model.set_value(child1.doctype, child1.name, 'item_code', row.item_code);
										frappe.model.set_value(child1.doctype, child1.name, 'qty', row.qty);
										frappe.model.set_value(child1.doctype, child1.name, 'current_stock', row.current_stock);
										frappe.model.set_value(child1.doctype, child1.name, 'rate', row.rate);
										frappe.model.set_value(child1.doctype, child1.name, 'amount', row.amount);
										frappe.model.set_value(child1.doctype, child1.name, 'itemid', row.itemid);
										frappe.model.set_value(child1.doctype, child1.name, 'return_status', row.return_status);
										frappe.model.set_value(child1.doctype, child1.name, 'item_name', row.item_name);
										frappe.model.set_value(child1.doctype, child1.name, 'uom', row.uom);
										frappe.model.set_value(child1.doctype, child1.name, 's_warehouse', row.s_warehouse);
										frappe.model.set_value(child1.doctype, child1.name, 't_warehouse', row.t_warehouse);
										frappe.model.set_value(child1.doctype, child1.name, 'date', row.date);
										frappe.model.set_value(child1.doctype, child1.name, 'description', row.description);
										// frappe.model.set_value(child1.doctype, child1.name, 'remarks', row.remarks);
										// frappe.model.set_value(child1.doctype, child1.name, 'act_qty', row.qty);
									});
									frm.refresh_field('item');
									dOut.hide();
								} ,
								primary_action_label: 'Submit',
								

							})
							dOut.show();

							frappe.call({
								method: frm.gate_pass_in_method,
								args: {
									"party": frm.doc.party,
									"warehouse": frm.doc.warehouse,
									"is_transfer": frm.doc.is_transfer_entry
								},
								callback: function(r){
									if (r.message) {
										var final_data = [];

										let takaItemBatchSum = {};

										if (frm.doc.item && frm.doc.item.length > 0) {
											$.each(frm.doc.item, function(i, v) {
												if (!takaItemBatchSum[v.itemid]) {
													takaItemBatchSum[v.itemid] = v.qty;
												} else {
													takaItemBatchSum[v.itemid] += v.qty;
												}
											})
										}

										$.each(r.message, (idx, row) => {
											let final_qty = row.qty;

											if (takaItemBatchSum[row.itemid]) {
												final_qty -= takaItemBatchSum[row.itemid];
											}

											if (final_qty > 0) {
												final_data.push({
													gin_name:row.name,
													item_code: row.item_code,
													qty: final_qty,
													current_stock:row.current_stock,
													rate:row.rate,
													amount:row.amount,
													itemid:row.itemid,
													item_name:row.item_name,
													return_status:row.return_status,
													uom:row.uom,
													s_warehouse:row.s_warehouse,
													t_warehouse:row.t_warehouse,
													date:row.date,
													description:row.description
													// remarks:row.remarks
													// act_qty:row.qty
												});
											}
										});
										final_data.forEach(function (row, index) {
											row.idx = index + 1;  // Assign idx manually (1-based index)
										});
										
										// 21-04-2025 Rajeev Dev For Filter Apply Date Wise
										function update_filtered_table() {
											const selected_date = dOut.get_value('date');
											const selected_gin = dOut.get_value('gate_pass_inout_id');
								
											let filtered_data = final_data;
								
											if (selected_date) {
												filtered_data = filtered_data.filter(row =>
													frappe.datetime.obj_to_str(row.date) === selected_date
												);
											}
											if (selected_gin) {
												filtered_data = filtered_data.filter(row =>
													row.gin_name === selected_gin
												);
											}
								
											dOut.set_df_property('gatepassin_table', 'data', filtered_data);
										}

										update_filtered_table();
								
										dOut.fields_dict.date.df.onchange = update_filtered_table;
										dOut.fields_dict.gate_pass_inout_id.df.onchange = update_filtered_table;


										// function update_filtered_table_by_date(selected_date) {
										// 	let filtered_data = final_data;
										// 	if (selected_date) {
										// 		filtered_data = final_data.filter(row => frappe.datetime.obj_to_str(row.date) === selected_date);
										// 	}
										// 	dOut.set_df_property('gatepassin_table', 'data', filtered_data);
										// }
										
										// update_filtered_table_by_date(dOut.get_value('date'));
					
										// dOut.fields_dict.date.df.onchange = function () {
										// 	const selected_date = dOut.get_value('date');
										// 	update_filtered_table_by_date(selected_date);
										// };

										dOut.set_df_property('gatepassin_table', 'data', final_data);
									}
								}
							})
						}
					}
					else if(frm.doc.mode == "In" && frm.doc.return_status =="No")
					{
						const table_fields = [
							{
								fieldtype: 'Data',
								fieldname: 'gin_name',
								label: 'Gate Pass InOut ID',
								reqd: 1,
								in_list_view: 1,
								in_standard_filter: 1,
								columns:2,
								read_only:1
							},
							{
								fieldtype: 'Data',
								fieldname: 'item_code',
								label: 'Item Code',
								reqd: 1,
								in_list_view: 1,
								in_standard_filter: 1,
								columns:1
							},
							{
								fieldtype: 'Data',
								fieldname: 'item_name',
								label: 'Item Name',
								reqd: 1,
								in_list_view: 1,
								in_standard_filter: 1,
								columns:2
							},
							{
								fieldtype: 'Float',
								fieldname: 'qty',
								label: 'Qty',
								reqd: 1,
								in_list_view: 1,
								in_standard_filter: 1,
								columns:1
							},
							{
								fieldtype: 'Float',
								fieldname: 'rate',
								label: 'Rate',
								in_list_view: 1,
								in_standard_filter: 1,
								columns:1
							},
							{
								fieldtype: 'Float',
								fieldname: 'amount',
								label: 'Amount',
								in_list_view: 1,
								in_standard_filter: 1,
								columns:1
							},
							{
								fieldtype: 'Small Text',
								fieldname: 'description',
								label: 'Desciption',
								in_standard_filter: 1,
								in_list_view: 1,
								read_only:1,
								columns:2
							},
							{
								fieldtype: 'Data',
								fieldname: 'remarks',
								label: 'Remarks',
								in_list_view: 1,
								in_standard_filter: 1,
								columns:2
							},
							{
								fieldtype: 'Date',
								fieldname: 'date',
								label: 'Date',
								in_list_view: 1,
								in_standard_filter: 1,
								columns:2,
								read_only:1
							},
							{
								fieldtype: 'Select',
								fieldname: 'return_status',
								label: 'Return Status',
								options: ['Yes','No'],
								in_list_view: 1,
								in_standard_filter: 1,
								columns:1,
								read_only:1
							},
							{
								fieldtype: 'Data',
								fieldname: 'itemid',
								label: 'Itemid',
								in_standard_filter: 1,
							},
							{
								fieldtype: 'Data',
								fieldname: 'uom',
								label: 'UOM',
								in_standard_filter: 1,
								read_only:1,
							},
							{
								fieldtype: 'Data',
								fieldname: 's_warehouse',
								label: 'Source Warehouse',
								in_standard_filter: 1,
								read_only:1,
							},
							{
								fieldtype: 'Data',
								fieldname: 't_warehouse',
								label: 'Target Warehouse',
								in_standard_filter: 1,
								read_only:1,
							},
							{
								fieldtype: 'Data',
								fieldname: 'remarks',
								label: 'Remarks',
								in_list_view: 1,
								in_standard_filter: 1,
								columns:2
							},
						]

						var mIn_Dialog = true
						if(frappe.ui.open_dialogs.length>0)
						{
							if (frappe.ui.open_dialogs[0].title == "Gate Pass In"){
								mIn_Dialog = false
							}
						}

						if(mIn_Dialog)
						{
							var dIn = new frappe.ui.Dialog({
								title: 'Gate Pass In',
								fields: [
									{
										fieldtype: 'Link',
										fieldname: 'party',
										label: 'Party',
										options: party_type,
										default:party,
										reqd: 1,
									},
									{
										fieldtype: 'Column Break',
										fieldname: 'column_break_first',
									},
									{
										fieldtype: 'Link',
										fieldname: 'gate_pass_inout_id',
										label: 'Gate Pass InOut ID',
										options: 'Gate Pass InOut',
										get_query: () => {
											return {
												filters: {
													mode: 'Out',
													return_status: 'Yes',
													party: frm.doc.party,
													docstatus: 1
												}
											};
										}
									},
									{
										fieldtype: 'Column Break',
										fieldname: 'column_break_second',
									},
									{
										fieldtype: 'Date',
										fieldname: 'date',
										label: 'Date',
									},
									{
										fieldtype: 'Section Break',
										fieldname: 'section_break_items',
										// label: "Items"
									},
									{
										fieldtype: 'Table',
										fieldname: 'gatepassout_table',
										label: 'Gate Pass Out Item Selection',
										cannot_add_rows: 1,
										fields: table_fields,
										data : []
									},
								],
								size: 'extra-large', // small, large, extra-large
								primary_action: function() {
									frm.toggle_enable('party', false);
									frm.toggle_enable('return_status', false);							
									var dialogData = dIn.get_value('gatepassout_table');
									// console.log("Line no 342 : ", dialogData);
									let selected_items = dIn.fields_dict.gatepassout_table.grid.get_selected_children();
									var selectedArray = JSON.parse(JSON.stringify(selected_items));
									var checkedValues = selectedArray.filter(function(row) {
										return row.__checked === 1;
									});

									if (checkedValues.length === 0) {
										frappe.throw(__('Please select at least one row.'));
										return;
									}
									
									var allgatepassout = [];
									let qty = 0;
									$.each(checkedValues, function (i, row) {
										let child1 = frm.add_child('item', {});
										// console.log("line 591",row.remarks)
										// var item_qty = row.qty;
										// frappe.model.set_value(child1.doctype, child1.name, 'name', row.name);
										frappe.model.set_value(child1.doctype, child1.name, 'item_code', row.item_code);
										frappe.model.set_value(child1.doctype, child1.name, 'qty', row.qty);
										frappe.model.set_value(child1.doctype, child1.name, 'current_stock', row.current_stock);
										frappe.model.set_value(child1.doctype, child1.name, 'rate', row.rate);
										frappe.model.set_value(child1.doctype, child1.name, 'amount', row.amount);
										frappe.model.set_value(child1.doctype, child1.name, 'itemid', row.itemid);
										frappe.model.set_value(child1.doctype, child1.name, 'return_status', row.return_status);
										frappe.model.set_value(child1.doctype, child1.name, 'item_name', row.item_name);
										frappe.model.set_value(child1.doctype, child1.name, 'uom', row.uom);
										frappe.model.set_value(child1.doctype, child1.name, 's_warehouse', row.s_warehouse);
										frappe.model.set_value(child1.doctype, child1.name, 't_warehouse', row.t_warehouse);
										frappe.model.set_value(child1.doctype, child1.name, 'date', row.date);
										frappe.model.set_value(child1.doctype, child1.name, 'remarks', row.remarks);
										frappe.model.set_value(child1.doctype, child1.name, 'description', row.description);
										// frappe.model.set_value(child1.doctype, child1.name, 'act_qty', row.qty);

									});
									frm.refresh_field('item');
									dIn.hide();
								} ,
								primary_action_label: 'Submit',

							})
							dIn.show();

							frappe.call({
								method: frm.gate_pass_out_method,
								args: {
									"party": frm.doc.party,
									"warehouse": frm.doc.warehouse,
									"is_transfer": frm.doc.is_transfer_entry
								},
								callback: function(r){
									// console.log("line 610",r.message);
									if (r.message) {
										var final_data = [];

										let takaItemBatchSum = {};

										if (frm.doc.item && frm.doc.item.length > 0) {
											$.each(frm.doc.item, function(i, v) {
												if (!takaItemBatchSum[v.itemid]) {
													takaItemBatchSum[v.itemid] = v.qty;
												} else {
													takaItemBatchSum[v.itemid] += v.qty;
												}
											})
										}

										$.each(r.message, (idx, row) => {
											let final_qty = row.qty;

											if (takaItemBatchSum[row.itemid]) {
												final_qty -= takaItemBatchSum[row.itemid];
											}

											if (final_qty > 0) {
												// console.log("line 645",row.remarks)
												final_data.push({
													gin_name:row.name,
													item_code: row.item_code,
													qty: final_qty,
													current_stock:row.current_stock,
													rate:row.rate,
													amount:row.amount,
													itemid:row.itemid,
													item_name:row.item_name,
													return_status:row.return_status,
													uom:row.uom,
													s_warehouse:row.s_warehouse,
													t_warehouse:row.t_warehouse,
													date:row.date,
													remarks:row.remarks,
													description:row.description
												});
											}
										});
										final_data.forEach(function (row, index) {
											row.idx = index + 1;  // Assign idx manually (1-based index)
										});

										// 21-04-2025 Rajeev Dev For Filter Apply Date Wise
										function update_filtered_table() {
											const selected_date = dIn.get_value('date');
											const selected_gin = dIn.get_value('gate_pass_inout_id');
								
											let filtered_data = final_data;
								
											if (selected_date) {
												filtered_data = filtered_data.filter(row =>
													frappe.datetime.obj_to_str(row.date) === selected_date
												);
											}
											if (selected_gin) {
												filtered_data = filtered_data.filter(row =>
													row.gin_name === selected_gin
												);
											}
								
											dIn.set_df_property('gatepassout_table', 'data', filtered_data);
										}

										update_filtered_table();
								
										dIn.fields_dict.date.df.onchange = update_filtered_table;
										dIn.fields_dict.gate_pass_inout_id.df.onchange = update_filtered_table;

										dIn.set_df_property('gatepassout_table', 'data', final_data);
									}
								}
							})
						}
					}
				}
				else
				{
					frappe.msgprint({
						title: __('Validation Error'),
						indicator: 'red',
						message: __('party cannot be blank.'),
					
					});
				}
			}).css({
				'background-color':'#000000','color':'white',
			});
		}

		if(frappe.boot['Doctype~Gate Pass InOut~Purchase Auto Invoice Generate'].toLowerCase() == "false")
		{
			frm.set_df_property("purchase_generate","hidden",1)
			if(frm.doc.mode == "In" && frm.doc.docstatus == 1){
				frappe.db.get_value('Purchase Invoice', {"custom_reference_document":frm.doc.name,"docstatus":1},"name")
				.then(exists => {
					// console.log(exists);
					let PI = exists.message.name
					if(!PI){
						frm.add_custom_button(__('Generate Invoice'), () => {
							var mOut_Dialog = true
							if(frappe.ui.open_dialogs.length>0)
							{
								if (frappe.ui.open_dialogs[0].title == "Gate Pass Out"){
									mOut_Dialog = false
								}
							}

							if(mOut_Dialog)
							{
								var dOut = new frappe.ui.Dialog({
									title: 'Gate Pass Out',
									fields: [
										{
											fieldtype: 'Link',
											fieldname: 'purchase_item',
											label: 'Purchase Item',
											options: 'Item',
											get_query: () => {
												return {
													filters: {
														is_stock_item: 0
													}
												};
											}
										}
									],
									size: 'small', 
									primary_action: function(values) {
										// console.log("line 756",values)
										// console.log("line 757",values.purchase_item)

										if(!values.purchase_item){
											frappe.throw("Item Must be Mandatory to Generate Invoice.")
										}

										frappe.call({
											method: "generate_invoice",
											doc:frm.doc,
											args: {
												item: values.purchase_item
											},
											callback: function(r) {
												frappe.msgprint("Purchase Invoice Generated!!!!!")
												frm.reload_doc();
											}
										});
										dOut.hide();
									},
									primary_action_label: 'Submit',
								})
								dOut.show()
							}
						}).css({
							'background-color':'#000000','color':'white',
						});
					}
				});
			}
		}
		warehouse_filter(frm);
	},
	company: function (frm) 
	{
		if (frm.doc.company) 
		{
			frappe.call({
				method: "erpnext.setup.doctype.company.company.get_default_company_address",
				args: { name: frm.doc.company, existing_address: frm.doc.company_address || "" },
				debounce: 2000,
				callback: function (r) {
					frm.set_value("company_address", (r && r.message) || "");
				},
			});

            if (frm.doc.company_address) 
			{
                frappe.call({
                    method: "frappe.contacts.doctype.address.address.get_address_display",
                    args: { address_dict: frm.doc.company_address },
                    callback: function (r) {
                        if (r.message) 
						{
                            frm.set_value("company_address_display", r.message);
                        }
                    },
                });
            } 
			else 
			{
                frm.set_value("company_address_display", "");
            }
		}
		warehouse_filter(frm);
	},
	party_type: function(frm)
	{
		frm.set_value("party","");
		frm.refresh_field("party");
		frm.set_value("party_name","");
		frm.refresh_field("party_name");
	},
	party: function(frm)
	{
		if(frm.doc.party_type === "Customer")
		{
			if(frm.doc.party)
			{
				frappe.model.get_value("Customer", {"name": frm.doc.party}, ["customer_name"], function(a) {
					if(a.customer_name)
					{
						frm.set_value("party_name",a.customer_name);
						frm.refresh_field("party_name");
					}
				});
			}

			erpnext.utils.get_party_details(
				frm,
				"erpnext.accounts.party.get_party_details",
				{
					party: frm.doc.party,
					party_type: "Customer"
				}
			);

			frm.set_query("customer_address", function() {
				return {
					query: "frappe.contacts.doctype.address.address.address_query",
					filters: {
						link_doctype: "Customer",
						link_name: frm.doc.party,
					},
				};
			});
		}
		else if(frm.doc.party_type === "Supplier")
		{
			frappe.model.get_value("Supplier", {"name": frm.doc.party}, ["supplier_name"], function(a) {
				if(a.supplier_name)
				{
					frm.set_value("party_name",a.supplier_name);
					frm.refresh_field("party_name");
				}
			});

			erpnext.utils.get_party_details(
				frm,
				"erpnext.accounts.party.get_party_details",
				{
					party: frm.doc.party,
					party_type: "Supplier"
				}
			);

			frm.set_query("supplier_address",function(){
				return {
					query: "frappe.contacts.doctype.address.address.address_query",
					filters: {
						link_doctype: "Supplier",
						link_name: frm.doc.party,
					},
				};
			});
		}
		else
		{
			frm.set_value("party_name","");
			frm.refresh_field("party_name");
		}
	},
	return_status: function(frm) 
	{
		if (frm.doc.return_status === "No") 
		{
			frm.set_df_property('party', 'reqd', 0);
		} 
		else 
		{
			frm.set_df_property('party', 'reqd', 1);
		}

		if(frm.doc.return_status)
		{
            frm.doc.item.forEach(row => {
                frappe.model.set_value(row.doctype,row.name, 'return_status', frm.doc.return_status)
            });
        }
	},
	transaction_date: function(frm)
	{
		frm.doc.item.forEach(function(item) 
		{
			item.date = frm.doc.transaction_date;
		});
		frm.refresh_field("item");
	},
	customer_address: function(frm)
    {
        erpnext.utils.get_address_display(frm, "customer_address");
        frappe.model.get_value("Address", {"name": frm.doc.company_address}, ["gst_state_number"], function(c) {
            frappe.model.get_value("Address", {"name": frm.doc.customer_address}, ["gst_state_number"], function(b) {
                if(c.gst_state_number == b.gst_state_number)
				{
                    frappe.model.get_value("Tax Category", {"disabled": 0, "is_inter_state": 0, "is_reverse_charge": 0}, ["name"], function(t) {
                        frm.set_value("tax_category", t.name);
                        frm.refresh_field("tax_category");
                    });
                }
                else
				{
                    frappe.model.get_value("Tax Category", {"disabled": 0, "is_inter_state": 1, "is_reverse_charge": 0}, ["name"], function(t) {
                        frm.set_value("tax_category", t.name);
                        frm.refresh_field("tax_category");
                    });
                }
            });
        });
    },
	supplier_address: function(frm)
	{
		erpnext.utils.get_address_display(frm, "supplier_address");
		frappe.model.get_value("Address", {"name": frm.doc.company_address}, ["gst_state_number"], function(c) {
            frappe.model.get_value("Address", {"name": frm.doc.supplier_address}, ["gst_state_number"], function(b) {
                if(c.gst_state_number == b.gst_state_number)
				{
                    frappe.model.get_value("Tax Category", {"disabled": 0, "is_inter_state": 0, "is_reverse_charge": 0}, ["name"], function(t) {
                        frm.set_value("tax_category", t.name);
                        frm.refresh_field("tax_category");
                    });
                }
                else{
                    frappe.model.get_value("Tax Category", {"disabled": 0, "is_inter_state": 1, "is_reverse_charge": 0}, ["name"], function(t) {
                        frm.set_value("tax_category", t.name);
                        frm.refresh_field("tax_category");
                    });
                }
            });
        });
	},

	// scan_code:function(frm){
	// 	if(frm.doc.scan_code){
	// 		// const barcode_scanner = new erpnext.utils.BarcodeScanner({frm:frm.doc.scan_code});
	// 		// barcode_scanner.process_scan();
	// 		// console.log("Line 621",barcode_scanner)	
	// 		if (frappe.db.exists("Item", { "name": frm.doc.scan_code })){
	// 			console.log("Line 620")
	// 			frappe.model.get_value("Item",{"name" : frm.doc.scan_code},["item_name","stock_uom"],function(a){
	// 				frm.add_child('item', {
	// 					item_code: frm.doc.scan_code,
	// 					item_name: a.item_name,
	// 					uom: a.stock_uom
						
	// 				});
	// 				frm.refresh_field('item');
	// 			})
	// 		}
	// 		else if (frappe.db.exists("Item Barcode",{"barcode" : frm.doc.scan_code})){
	// 			console.log("Line 632")
	// 			frappe.model.get_value("Item Barcode",{"barcode" : frm.doc.scan_code},["parent"],function(b){
	// 				frappe.model.get_value("Item",{"name" : b.parent},["item_name","stock_uom"],function(a){
	// 					frm.add_child('item', {
	// 						item_code: frm.doc.scan_code,
	// 						item_name: a.item_name,
	// 						uom: a.stock_uom
							
	// 				})
	// 				frm.refresh_field('item');
	// 				});
	// 			})

	// 		}
	// 	}
	// },

	scan_code: function(frm) 
	{
		if (frm.doc.scan_code) 
		{
			frappe.db.exists("Item", frm.doc.scan_code).then(exists => {
				if (exists) 
				{
					frappe.model.get_value("Item", { "name": frm.doc.scan_code }, ["item_name", "stock_uom"], function(a) {
						let child = frm.add_child('item', {
							item_code: frm.doc.scan_code,
							item_name: a.item_name,
							uom: a.stock_uom
						});
						frm.refresh_field('item');
					});
				}
				else
				{
					frappe.call({
						method:"get_item_from_barcode",
						doc:frm.doc,
						args:{
							item_barcode:frm.doc.scan_code
						},
						callback:function(r){
							if (r.message)
							{    
								frappe.model.get_value("Item", { "name": r.message }, ["name","item_name", "stock_uom"], function(a) {
									frm.add_child('item', {
										item_code: a.name,
										item_name: a.item_name,
										uom: a.stock_uom
									});
									frm.refresh_field('item');
								});
							}
						}
					});
				}
			});
		}
	},				
	company_address: function (frm) 
	{
		if (frm.doc.company_address) 
		{
            frappe.call({
                method: "frappe.contacts.doctype.address.address.get_address_display",
                args: { address_dict: frm.doc.company_address },
                callback: function (r) {
                    if (r.message) {
                        frm.set_value("company_address_display", r.message);
                    }
                },
            });

            frappe.model.get_value("Address",{"name":frm.doc.company_address},["gst_state_number"],function(c){
                frappe.model.get_value("Address",{"name":frm.doc.customer_address},["gst_state_number"],function(b){
                    if(c.gst_state_number == b.gst_state_number){
                        frappe.model.get_value("Tax Category",{"disabled":0,"is_inter_state":0,"is_reverse_charge":0,},["name"],function(t){
                            frm.set_value("tax_category", t.name);
                        });
                    }
                });              
            });
            
        } else {
            frm.set_value("company_address_display", "");
        }
	},
	before_save:function(frm)
	{
		total_calculaion(frm);
	},
	onload:function(frm)
	{

		// For Set HSN Code Help
		const grid = frm.fields_dict["item"].grid;
        frm.set_query("gst_hsn_code", "item", () => ({
            query: "india_compliance.gst_india.utils.get_hsn_code_list",
        }));
        frappe.meta.get_docfield(grid.doctype, "gst_hsn_code").ignore_validation = 1;
		// For Set HSN Code Help
		
		frm.gate_pass_in_method = "hns_common.hns_common.doctype.gate_pass_inout.gate_pass_inout.get_gate_pass_in";
		frm.gate_pass_out_method = "hns_common.hns_common.doctype.gate_pass_inout.gate_pass_inout.get_gate_pass_out";
		if (frm.doc.company) 
		{
			frm.set_query("s_warehouse", "item", function (doc, cdt, cdn) {
				return {
					filters: {
						company: doc.company,
						is_group: 0
					}
				};
			});
			
			frm.set_query("t_warehouse", "item", function (doc, cdt, cdn) {
				return {
					filters: {
						company: doc.company,
						is_group: 0
					}
				};
			});
		}
	}
});

frappe.ui.form.on('Gate Pass InOut Item', {
	item_add:function(frm, cdt, cdn) 
	{
		var child = locals[cdt][cdn];
		frappe.model.set_value(child.doctype, child.name, "date", frm.doc.transaction_date);
		if(frm.doc.mode == "In")
		{
			if(frm.doc.is_transfer_entry == 1 && frm.doc.target_warehouse)
			{
				frappe.model.set_value(child.doctype, child.name, "s_warehouse", frm.doc.warehouse);
				frappe.model.set_value(child.doctype, child.name, "t_warehouse", frm.doc.target_warehouse);
			}
			else
			{
				frappe.model.set_value(child.doctype, child.name, "t_warehouse", frm.doc.warehouse);
			}
			frm.refresh_field("item");
		}
		else
		{
			frappe.model.set_value(child.doctype, child.name, "s_warehouse", frm.doc.warehouse);
			if(frm.doc.is_transfer_entry == 1 && frm.doc.target_warehouse)
			{
				frappe.model.set_value(child.doctype, child.name, "t_warehouse", frm.doc.target_warehouse);
			}
			frm.refresh_field("item");
		}

		if(frm.doc.return_status)
		{
            frappe.model.set_value(child.doctype, child.name, 'return_status', frm.doc.return_status);
        }

		if(frm.doc.is_transfer_entry == 1 && frm.doc.transfer_mode == "Repack" && frm.doc.new_item)
		{
			frappe.model.set_value(child.doctype, child.name, 'new_item', frm.doc.new_item);
		}

		if (frm.doc.company) 
		{
			frm.set_query("s_warehouse", "item", function (doc, cdt, cdn) {
				return {
					filters: {
						company: doc.company,
						is_group: 0
					}
				};
			});
			
			frm.set_query("t_warehouse", "item", function (doc, cdt, cdn) {
				return {
					filters: {
						company: doc.company,
						is_group: 0
					}
				};
			});
		}
	},
	item_name:function(frm,cdt,cdn)
	{
		var child = locals[cdt][cdn];
		frappe.model.set_value(child.doctype, child.name, "description", child.item_name);
	},
	qty:function(frm,cdt,cdn)
	{
		var child = locals[cdt][cdn];
		var amount = child.qty*child.rate;
		frappe.model.set_value(child.doctype, child.name, "amount", amount);
		frm.refresh_field("item");
		total_calculaion(frm);
	},
	amount:function(frm)
	{
		total_calculaion(frm);
	},
	rate:function(frm,cdt,cdn)
	{
		var child=locals[cdt][cdn];
		var amount= child.qty*child.rate;
		frappe.model.set_value(child.doctype,child.name,"amount",amount);
		frm.refresh_field("item");
	},
	item_code:function(frm,cdt,cdn)
	{
		var child=locals[cdt][cdn];
		frm.doc.posting_date = frm.doc.transaction_date;
		// console.log("Line 1169 : ", frm.doc);
		if(child.item_code)
		{
			let no_batch_serial_number_value = false;
			frappe.model.get_value("Item",{"name":child.item_code},["has_batch_no","has_serial_no"],function(a){
				if(a.has_batch_no == 1 || a.has_serial_no == 1)
				{
					no_batch_serial_number_value = true;

					if (
						no_batch_serial_number_value &&
						!frappe.flags.hide_serial_batch_dialog &&
						!frappe.flags.dialog_set
					) {
						frappe.flags.dialog_set = true;
						erpnext.stock.select_batch_and_serial_no(frm, child);
					} else {
						frappe.flags.dialog_set = false;
					}
				}
			});
		}

		if(child.item_code && child.s_warehouse)
		{
			frappe.call({
				method:"Add_Bin_Cur_Stk",
				doc:frm.doc,
				args:{
					item:child.item_code,
					warehouse:child.s_warehouse
				},
				callback:function(r){
					if (r.message)
					{    
						frappe.model.set_value(cdt, cdn, 'current_stock', (r.message || 0.0));
						frm.refresh_field('item');
					}
				}
			});
		}
	},
	add_serial_batch_bundle:function(frm, cdt, cdn) 
	{
		var child = locals[cdt][cdn];
		frm.doc.posting_date = frm.doc.transaction_date;
		erpnext.stock.select_batch_and_serial_no(frm, child);
	},
	item_remove:function(frm,cdt,cdn)
	{
		var child1  = frm.doc.item.length;
		if(child1 == 0)
		{
			frm.toggle_enable('party', true);
			frm.toggle_enable('return_status', true);
		}
	},
	discount_percentage:function(frm,cdt,cdn)
	{
		discount_per_calculation(frm,cdt,cdn)
	},
	s_warehouse:function(frm,cdt,cdn)
	{
		var child=locals[cdt][cdn];
		if(child.item_code && child.s_warehouse)
		{
			frappe.call({
				method:"Add_Bin_Cur_Stk",
				doc:frm.doc,
				args:{
					item:child.item_code,
					warehouse:child.s_warehouse
				},
				callback:function(r){
					if (r.message)
					{    
						frappe.model.set_value(cdt, cdn, 'current_stock', (r.message || 0.0));
					}
				}
			});
		}
	}
});

frappe.ui.form.on('Gate Pass InOut New Item', {
	new_items_add: function(frm, cdt, cdn)
	{
		let child = locals[cdt][cdn];
		if(frm.doc.target_warehouse)
		{
			frappe.model.set_value(child.doctype, child.name, "warehouse", frm.doc.target_warehouse);
		}
		frm.refresh_field("new_items");
	}
});

erpnext.stock.select_batch_and_serial_no = (frm, item) => {
	let path = "assets/erpnext/js/utils/serial_no_batch_selector.js";
	// console.log("Line 1255 : ", frm.doc);
	frappe.db.get_value("Item", item.item_code, ["has_batch_no", "has_serial_no"]).then((r) => {
		if (r.message && (r.message.has_batch_no || r.message.has_serial_no)) {
			// console.log("Line No 550 : ", item);
			item.has_serial_no = r.message.has_serial_no;
			item.has_batch_no = r.message.has_batch_no;
			item.type_of_transaction = item.s_warehouse ? "Outward" : "Inward";

			// console.log("Line No 555 : ", item.type_of_transaction)

			new erpnext.SerialBatchPackageSelector(frm, item, (r) => {
				if (r) {
					frappe.model.set_value(item.doctype, item.name, {
						serial_and_batch_bundle: r.name,
						use_serial_batch_fields: 0,
						basic_rate: r.avg_rate,
						qty:
							Math.abs(r.total_qty) /
							flt(item.conversion_factor || 1, precision("conversion_factor", item)),
						// qty:
						// 	Math.abs(r.total_qty) / 1,
						// 	//flt(item.conversion_factor || 1, precision("conversion_factor", item))
					});
				}
			});
		}
	});
};

function total_calculaion(frm)
{
	const { total_qty, net_amount } = (frm.doc.item || []).reduce(
		(acc, row) => {
			acc.total_qty += flt(row.qty);
			acc.net_amount += flt(row.amount);
			return acc;
		},
		{ total_qty: 0, net_amount: 0 }
	);

	frm.set_value("total_qty", total_qty);
	frm.set_value("net_amount", net_amount);
}

function discount_per_calculation(frm,cdt,cdn)
{
	let child = locals[cdt][cdn];
	if(child.discount_percentage > 0 || child.discount_amount > 0)
	{
		// let qty = child.qty
		let rate = child.rate;
		let disc_rate = child.discount_percentage;
		let disc_amt = child.discount_amount;

		disc_amt = ((rate * disc_rate)/100);
		rate = (rate - disc_amt);
		final_amt = (rate * child.qty);
		frappe.model.set_value(cdt,cdn,"discount_amount",disc_amt);
		frappe.model.set_value(cdt,cdn,"net_rate",rate ? rate : child.rate);
		frappe.model.set_value(cdt,cdn,"amount",final_amt);
	}
}

function warehouse_filter(frm)
{
    if (frm.doc.company) 
	{
        frm.set_query('warehouse', function () {
            return {
                filters: {
                    company: frm.doc.company,
                    is_group: 0
                }
            };
        });
	}
}