frappe.provide("hns_common.hns_add_less");

Validate_GST("Sales Invoice");
// setup_addless_actions("Sales Invoice");

frappe.ui.form.on('Sales Invoice', {
    onload: function(frm){
        frm.set_query("custom_print_format",function(){
            return{
                filters: {
					disabled: 0,
                    doc_type:"Sales Invoice"
				}
            }            
        });
    },
    custom_hns_sub_transaction_mode:function(frm){
        frm.set_df_property("is_return", "read_only", true);
        frm.set_df_property("is_debit_note", "read_only", true);
        if (frm.doc.custom_hns_sub_transaction_mode == "Invoice") {
            frm.doc.update_stock = 0;
            frm.doc.is_return = 0;
            frm.doc.is_debit_note = 0;
            frm.refresh_field("is_return");
            frm.refresh_field("is_debit_note");
            frm.refresh_field("update_stock");
        }
        if (frm.doc.custom_hns_sub_transaction_mode == "Credit Note" || frm.doc.custom_hns_sub_transaction_mode == "Return" ) {
            frm.doc.update_stock = 0;
            if (frm.doc.custom_hns_sub_transaction_mode == "Return" ) {
                frm.doc.update_stock = 1;    
            }
            frm.doc.is_return = 1;
            frm.doc.is_debit_note = 0;
            frm.refresh_field("is_return");
            frm.refresh_field("is_debit_note");
            frm.refresh_field("update_stock");            
        }
        if (frm.doc.custom_hns_sub_transaction_mode == "Debit Note") {
            frm.doc.update_stock = 0;
            frm.doc.is_return = 0;
            frm.doc.is_debit_note = 1;
            frm.refresh_field("is_return");
            frm.refresh_field("is_debit_note");
            frm.refresh_field("update_stock");
        }
        
        if(frm.is_new() && frm.doc.custom_hns_sub_transaction_mode == 'Credit Note' && frm.doc.is_return === 1)
        {
            frm.add_custom_button(__('Delivery Note Return'), function () {
                let dlg = erpnext.utils.map_current_doc({
                    method: "hns_common.custom_sales_invoice.fetch_dn_is_return",
                    source_doctype: "Delivery Note",
					target: frm,
					date_field: "posting_date",
					setters: {
                        customer: frm.doc.customer || undefined,
                        // project: frm.doc.project || undefined,
                        // posting_date:  undefined,
                    },
                    get_query_filters: {
                        docstatus: 1,
                        status: ["not in", ["Cancelled"]],
                        company: frm.doc.company,
                        is_return: 1,
                        // place_of_supply: frm.doc.place_of_supply || "",
                        // customer: frm.doc.customer || "",
                        posting_date: frm.doc.posting_date || "",
                    },
                    get_query_method: "hns_common.custom_sales_invoice.get_dn_items",
                    allow_child_item_selection: true,
					child_fieldname: "items",
					child_columns: ["item_code", "qty"],
                })
                console.log('line 75:',dlg);
            },__("Get Items From"));
        }
    },
    
    refresh(frm){

        frm.set_query("custom_hns_domain", function () {
            return {
                query: "hns_common.custom_sales_order.user_string",
                // filters: {
                //     user_string: ['like', '%' + frappe.session.user + '%']
                // }
            }
        });
    
        // hns.utils.get_missing_lot(frm);

        // 07-04-2025 Rajeev Dev For Hns Audit Master Permission Allow Then His User Show Button Only  

        // frappe.db.get_value("Hns Audit Master", { reference_doctype: frm.doc.doctype }, ["create_allowed_user_list","show_allowed_user_list","action_allowed_user_list"]).then(r => {
        //     // if (!r.message) return;
            
        //     const create_users = (r.message.create_allowed_user_list || "").split(',').map(u => u.trim()).filter(Boolean);
        //     const show_users = (r.message.show_allowed_user_list || "").split(',').map(u => u.trim()).filter(Boolean);
        //     const action_users = (r.message.action_allowed_user_list || "").split(',').map(u => u.trim()).filter(Boolean);
            
        //     const user = frappe.session.user;

        //     if (!frm.is_new() && create_users.includes(user)) {
        //         frm.add_custom_button(__("Raise Query"), function () {
        //             add_hns_audit_detail(frm)
        //         },"Hns Audit");
        //     }
        //     if (!frm.is_new() && show_users.includes(user)) {
        //         frm.add_custom_button(__("Show Query"), function () {
        //             add_hns_audit_system_read_only(frm)
        //         },"Hns Audit");
        //     }
        //     if (!frm.is_new() && action_users.includes(user)) {
        //         frm.add_custom_button(__("Action Query"), function () {
        //             add_hns_audit_system_pending(frm)
        //         },"Hns Audit");
        //     }
        // })

        // Dev Rajeev 21-05-2025 Delivery Note Return in Sales Invoice
       
        if(frm.is_new() && frm.doc.custom_hns_sub_transaction_mode == 'Credit Note')
        {
            frm.add_custom_button(__('Delivery Note Return'), function () {
                
                let dlg = erpnext.utils.map_current_doc({
                    method: "hns_common.custom_sales_invoice.fetch_dn_is_return",
                    source_doctype: "Delivery Note",
					target: frm,
					date_field: "posting_date",
					setters: {
                        customer: frm.doc.customer || undefined,
                        // posting_date: undefined,
                    },
                    get_query_filters: {
                        docstatus: 1,
                        status: ["not in", ["Cancelled"]],
                        company: frm.doc.company,
                        is_return: 1,
                    },
                    get_query_method: "hns_common.custom_sales_invoice.get_dn_items",
                    allow_child_item_selection: true,
					child_fieldname: "items",
					child_columns: ["item_code", "qty"],
                });
            },__("Get Items From"));
        }

        // 26-05-2025 Get Trial Basis //
        if(frm.is_new())
        {
            frm.add_custom_button(__('Trial Basis'), function () {
                get_trial_basis_items(frm);
            },__("Get Items From"));
        }
    },
   
    custom_hns_dim_account: function(frm)
    {
        $.each(frm.doc.items,  function(i,  d) {
            frappe.model.set_value(d.doctype, d.name, 'custom_hns_dim_account', frm.doc.custom_hns_dim_account);
            frm.refresh_field("items");
        });
        frm.refresh_field("items");
    },
    custom_hns_dim_employee: function(frm)
    {
        $.each(frm.doc.items,  function(i,  d) {
            frappe.model.set_value(d.doctype, d.name, 'custom_hns_dim_employee', frm.doc.custom_hns_dim_employee);
            frm.refresh_field("items");
        });
        frm.refresh_field("items");
    },
    custom_hns_dim_department: function(frm)
    {
        $.each(frm.doc.items,  function(i,  d) {
            frappe.model.set_value(d.doctype, d.name, 'custom_hns_dim_department', frm.doc.custom_hns_dim_department);
            frm.refresh_field("items");
        });
        frm.refresh_field("items");
    },
    custom_hns_dim_vehicle: function(frm)
    {
        $.each(frm.doc.items,  function(i,  d) {
            frappe.model.set_value(d.doctype, d.name, 'custom_hns_dim_vehicle', frm.doc.custom_hns_dim_vehicle);
            frm.refresh_field("items");
        });
        frm.refresh_field("items");
    },
    custom_hns_dim_premise: function(frm)
    {
        $.each(frm.doc.items,  function(i,  d) {
            frappe.model.set_value(d.doctype, d.name, 'custom_hns_dim_premise', frm.doc.custom_hns_dim_premise);
            frm.refresh_field("items");
        });
        frm.refresh_field("items");
    },
    onload_post_render: function(frm)
    {
        hns.master_search("customer_address", function () {
            return {
                filters: {
                    "link_doctype": ["=", "Customer"],
                    "link_name": ["=", frm.doc.customer]
                }
            }
        });
        hns.master_search("shipping_address_name", function () {
            return {
                filters: {
                    "link_doctype": ["=", "Customer"],
                    "link_name": ["=", frm.doc.customer]
                }
            }
        });

        if (frm.is_new() && frm.doc.items) {
            let toRemove = [];
            let promises = [];
        
            frm.doc.items.forEach((d, i) => {
                if (d.so_detail && d.sales_order) {
                    let promise = frappe.db.get_doc('Sales Order', d.sales_order)
                        .then(doc => {
                            doc.items.forEach(k => {
                                if (d.so_detail === k.name && (k.custom_item_status === "Close" || k.custom_item_status === "Hold")) {
                                    toRemove.push(i);
                                }
                            });
                        });
                    promises.push(promise);
                }
            });
        
            Promise.all(promises).then(() => {
                // console.log("Indexes to remove:", toRemove);
        
                toRemove.sort((a, b) => b - a);
        
                toRemove.forEach(index => {
                    frm.doc.items.splice(index, 1);
                });
        
                frm.refresh_field("items");
            });
        }
    },
    before_cancel: function(frm) {
		if (frm.doc.custom_hns_credit_note_debit_note) 
		{
			frappe.throw(__("Cancel from Hns Credit Note Debit Note: {0}",
					[frm.doc.custom_hns_credit_note_debit_note]));
		}
	}
});

// function get_trial_basis_items(frm)
// {
//     erpnext.utils.map_current_doc({
//         method: "erpnext.stock.doctype.delivery_note.delivery_note.make_sales_invoice",
// 		source_doctype: "Delivery Note",
// 		target: this.cur_frm,
// 		date_field: "posting_date",
// 		setters: {
// 			customer: frm.doc.customer || undefined,
// 		},
// 		get_query: function () {
// 			var filters = {
// 				docstatus: 1,
// 				company: frm.doc.company,
// 				is_return: 0,
// 				custom_trial_basis: 1
// 			};
// 			if (frm.doc.customer) filters["customer"] = frm.doc.customer;
// 			return {
// 				query: "erpnext.controllers.queries.get_delivery_notes_to_be_billed",
// 				filters: filters,
// 			};
// 		},
//     });
// }

// Trial Basis - Get Items
function get_trial_basis_items(frm) {
	const table_fields = [
		{
			fieldtype: 'Link',
			fieldname: 'name',
			label: 'Delivery Note',
			options: 'Delivery Note',
			in_list_view: 1,
			read_only: 1,
			columns: 3
		},
		{
			fieldtype: 'Data',
			fieldname: 'customer_name',
			label: 'Customer Name',
			in_list_view: 1,
			read_only: 1
		},
		{
			fieldtype: 'Date',
			fieldname: 'posting_date',
			label: 'Posting Date',
			in_list_view: 1,
			read_only: 1
		}
	];

	let d = new frappe.ui.Dialog({
		title: 'Select Delivery Notes (Trial Basis)',
		fields: [
            {
				fieldtype: 'Link',
				fieldname: 'name',
				label: 'Name',
				options: 'Delivery Note',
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
				fieldname: 'customer',
				label: 'Customer',
				options: 'Customer',
				default: frm.doc.customer || ""
			},
			{
				fieldtype: 'Section Break'
			},
			{
				fieldtype: 'Table',
				fieldname: 'delivery_notes',
				cannot_add_rows: 1,
				cannot_delete_rows: 1,
				fields: table_fields,
				data: []
			}
		],
		size: 'large',
		primary_action_label: 'Get Items',
		primary_action: async function () {
			let selected_rows = d.fields_dict.delivery_notes.grid.get_selected_children();
			if (!selected_rows.length) {
				frappe.msgprint("Please select at least one Delivery Note.");
				return;
			}

			// for (let row of selected_rows) {
				await frappe.call({
                    method: "hns_common.custom_sales_invoice.fetch_items_from_dn",
                    args: {
                        // source_name: row.name,
                        source_doc: selected_rows,
                        target_doc: frm.doc
                    },
                    freeze: true,
                    callback: function (r) {
                        if (r.message) {
                            frappe.model.sync(r.message);
                            frappe.set_route("Form", r.message.doctype, r.message.name);
                        }
                    }
                });
			// }
			d.hide();
		}
	});

	d.show();

	function update_table_data() {
		const customer = d.get_value('customer');

		let filters = {
            docstatus: 1,
            company: frm.doc.company,
            is_return: 0,
            custom_trial_basis: 1
        };

        if (customer) {
            filters.customer = customer;
        }

        frappe.call({
            method: "erpnext.controllers.queries.get_delivery_notes_to_be_billed",
            args: {
                doctype: "Delivery Note",
                txt: "",
                filters: filters,
                fields: ["name", "customer_name", "posting_date"],
                searchfield: "name",    
                start: 0,               
                page_len: 50,
                as_dict: 1 

            },
			freeze: true,
			callback: function (r) {
				const data = r.message || [];
				d.set_df_property('delivery_notes', 'data', data);
				d.fields_dict.delivery_notes.grid.refresh();
			}
		});
	}

	d.fields_dict.customer.df.onchange = update_table_data;
	update_table_data();
}
// Trial Basis - Get Items End


frappe.ui.form.on('Sales Invoice Item', {
    gst_hsn_code:function(frm, cdt, cdn){
        item_tex_temp_from_gst_hsn(frm,cdt,cdn)
    },
    item_code:function(frm,cdt,cdn)
    {
		let child = locals[cdt][cdn];
		if(child.item_code && child.item_tax_template)
        {
			frappe.model.get_value("Item",child.item_code,["item_name","custom_is_freight"],function(i){
                if (i.custom_is_freight === 1) 
                {
                    df_company = frm.doc.company
                    frappe.call({
                        method:"hns_common.custom_sales_invoice.set_freight_gst_rate",
                        args:
                        {
                            "company":df_company,
                            "item_code":child.item_code,
                            "tax_template":child.item_tax_template
                        },
                        callback:function(r){
                            if(r.message[1] == false){
                                frappe.msgprint(__("Item Tax Template with <b>{0}% Rate</b> not Avaliable for <b>{1}</b>", [r.message[0],i.item_name]));
                            }
                            else{
                                child.item_tax_template = r.message[0]
                                frm.refresh_field("items")
                            }
                        }
                    });
                }
            })
		}
	},
    items_add: function(frm, cdt, cdn) {
        var child = locals[cdt][cdn];
        frappe.model.set_value(child.doctype, child.name, 'custom_hns_dim_account', frm.doc.custom_hns_dim_account);
        frappe.model.set_value(child.doctype, child.name, 'custom_hns_dim_employee', frm.doc.custom_hns_dim_employee);
        frappe.model.set_value(child.doctype, child.name, 'custom_hns_dim_department', frm.doc.custom_hns_dim_department);
        frappe.model.set_value(child.doctype, child.name, 'custom_hns_dim_vehicle', frm.doc.custom_hns_dim_vehicle);
        frappe.model.set_value(child.doctype, child.name, 'custom_hns_dim_premise', frm.doc.custom_hns_dim_premise);
    }
});


// function add_hns_audit_detail(frm) 
// {
//     let d = new frappe.ui.Dialog({
//         title: `${frm.doctype} Audit`,
//         fields: [
//             {
//                 label: 'Type',
//                 fieldname: 'audit_type',
//                 fieldtype: 'Link',
//                 options: 'Hns Analytics Master',
//                 reqd: 1,
//                 get_query: function(doc) {
//                     return {
//                         filters: { 
//                             display_mode: "Field",
//                             doc_type: "Hns Audit System",
//                             disable: 0,
//                             fields: "audit_type",
//                             is_child: 0,

//                          }
//                     }
//                 }
//             },
//             {
//                 label: 'Reference Doctype',
//                 fieldname: 'reference_doctype',
//                 fieldtype: 'Link',
//                 options: 'DocType',
//                 default: frm.doctype,
//                 read_only: 1,
//                 hidden: 1,
//             },
//             {
//                 label: 'Reference Voucher',
//                 fieldname: 'reference_voucher',
//                 fieldtype: 'Dynamic Link',
//                 options: 'reference_doctype',
//                 default: frm.docname,
//                 read_only: 1,
//                 hidden: 1,
//             },
//             {
//                 label: 'Category',
//                 fieldname: 'category',
//                 fieldtype: 'Link',
//                 options: 'Hns Analytics Master',
//                 reqd: 1,
//                 get_query: function(doc) {
//                     return {
//                         filters: { 
//                             display_mode: "Field",
//                             doc_type: "Hns Audit System",
//                             disable: 0,
//                             fields: "category",
//                             is_child: 0,
//                         }
//                     }
//                 },
//             },
//             {
//                 label: 'Remark',
//                 fieldname: 'audit_remark',
//                 fieldtype: 'Data',
//                 reqd: 1
//             },
//             {
//                 label: 'Details',
//                 fieldname: 'details',
//                 fieldtype: 'Small Text',
//                 // reqd: 1
//             },
//         ],
//         // size: 'large',
//         primary_action_label: 'Submit',
//         primary_action(values) {
//             if (!values.audit_type || !values.category || !values.audit_remark) {
//                 frappe.msgprint({
//                     title: __('Validation Error'),
//                     message: __('Please fill all required fields: Type, Category, and Remark.'),
//                     indicator: 'red'
//                 });
//                 // return;
//             }
//             frappe.call({
//                 method: 'hns_common.custom_sales_invoice.hns_audit_system_update',
//                 args: {
//                     reference_doctype: values.reference_doctype,
//                     reference_voucher: values.reference_voucher,
//                     audit_type: values.audit_type,
//                     audit_remark: values.audit_remark,
//                     details: values.details,
//                     category: values.category
//                 },
//                 callback: function (r) {
//                     frappe.msgprint(__('Audit Entry Updated Successfully'));
//                 }
//             });
//             d.hide();
//         }
//     });
//     d.show();
// }

// function add_hns_audit_system_read_only(frm) 
// {
//     let d = new frappe.ui.Dialog({
//         title: `${frm.doctype} Audit`,
//         fields: [
//             {
//                 label: '',
//                 fieldname: 'child_table',
//                 fieldtype: 'Table',
//                 cannot_add_rows: 1,
//                 cannot_delete_rows: 1,
//                 fields: [
//                     {
//                         label: 'Reference Voucher',
//                         fieldname: 'reference_voucher',
//                         fieldtype: 'Data',
//                         read_only: 1,
//                         hidden: 1,
//                         // in_list_view: 1,
//                     },
//                     {
//                         label: 'Hns Audit',
//                         fieldname: 'name',
//                         fieldtype: 'Data',
//                         read_only: 1,
//                         hidden: 1,
//                         // in_list_view: 1,
//                     },
//                     {
//                         label: 'Remark',
//                         fieldname: 'audit_remark',
//                         fieldtype: 'Data',
//                         read_only: 1,
//                         in_list_view: 1,
//                     },
//                     {
//                         label: 'Details',
//                         fieldname: 'details',
//                         fieldtype: 'Small Text',
//                         read_only: 1,
//                         in_list_view: 1,
//                     },  
//                     {
//                         label: 'Action Remark',
//                         fieldname: 'action_remark',
//                         fieldtype: 'Small Text',
//                         read_only: 1,
//                         in_list_view: 1,
//                         // reqd: 1
//                     },
//                     {
//                         label: 'Status',
//                         fieldname: 'status',
//                         fieldtype: 'Select',
//                         options: ['Pending','Close'],
//                         read_only: 1,
//                         in_list_view: 1,
//                     },
//                     {
//                         label: 'Type',
//                         fieldname: 'audit_type',
//                         fieldtype: 'Data',
//                         read_only: 1,
//                         // in_list_view: 1,
//                     },
//                     {
//                         label: 'Category',
//                         fieldname: 'category',
//                         fieldtype: 'Data',
//                         read_only: 1,
//                         // in_list_view: 1,
                       
//                     }, 
                    
//                 ],
//             },
//         ],
//         size: 'large',
//         primary_action_label: 'Close',
//         primary_action(values) {
//             d.hide();
//         }
//     });
//     hns_audit_system_show(frm,frm.docname,d)
//     d.show();
// }

// function add_hns_audit_system_pending(frm) 
// {
//     let d = new frappe.ui.Dialog({
//         title: `${frm.doctype} Audit`,
//         fields: [
//             {
//                 label: '',
//                 fieldname: 'child_table',
//                 fieldtype: 'Table',
//                 cannot_add_rows: 1,
//                 cannot_delete_rows: 1,
//                 fields: [
//                     {
//                         label: 'Reference Voucher',
//                         fieldname: 'reference_voucher',
//                         fieldtype: 'Data',
//                         read_only: 1,
//                         hidden: 1,
//                         // in_list_view: 1,
//                     },
//                     {
//                         label: 'Hns Audit',
//                         fieldname: 'name',
//                         fieldtype: 'Data',
//                         read_only: 1,
//                         hidden: 1,
//                         // in_list_view: 1,
//                     },
//                     {
//                         label: 'Remark',
//                         fieldname: 'audit_remark',
//                         fieldtype: 'Data',
//                         read_only: 1,
//                         in_list_view: 1,
//                     },
//                     {
//                         label: 'Details',
//                         fieldname: 'details',
//                         fieldtype: 'Small Text',
//                         read_only: 1,
//                         in_list_view: 1,
//                     },  
//                     {
//                         label: 'Action Remark',
//                         fieldname: 'action_remark',
//                         fieldtype: 'Small Text',
//                         in_list_view: 1,
//                         reqd: 1
//                     },
//                     {
//                         label: 'Status',
//                         fieldname: 'status',
//                         fieldtype: 'Select',
//                         options: ['Pending','Close'],
//                         in_list_view: 1,
//                     },
//                     {
//                         label: 'Type',
//                         fieldname: 'audit_type',
//                         fieldtype: 'Data',
//                         read_only: 1,
//                         // in_list_view: 1,
//                     },
//                     {
//                         label: 'Category',
//                         fieldname: 'category',
//                         fieldtype: 'Data',
//                         read_only: 1,
//                         // in_list_view: 1,
                       
//                     }, 
                    
//                 ],
//             },
//         ],
//         size: 'large',
//         primary_action_label: 'Submit',
//         primary_action(values) {

//             let formatted_rows = (values.child_table || []).map(row => {
//                 const timestamp = frappe.datetime.now_datetime();
//                 const user = frappe.session.user;
//                 row.action_remark = `${timestamp} ~ ${user} ~ ${row.action_remark}`;
        
//                 return row;
//             });

//             frappe.call({
//                 method: "hns_common.custom_sales_invoice.save_hns_audit_system",
//                 args: {
//                     child_tb: values.child_table
//                 },
//                 callback: function(response) {
//                     if (response.message === true) {
//                         frappe.msgprint(__('Audit data updated successfully'));
//                         frm.refresh();
//                     } else {
//                         frappe.msgprint(__('Failed to update audit data'));
//                     }
//                 }
//             });
//             d.hide();
//         }
//     });
//     hns_audit_system_update(frm, frm.docname, d);
//     d.show();
// }

// function hns_audit_system_update(frm,reference_voucher,dialog) {
//     if (reference_voucher) {
//         frappe.call({
//             method: "hns_common.custom_sales_invoice.get_hns_audit_data",
//             args: {
//                 reference_voucher: reference_voucher,
//             },
//             callback: function (r) {
//                 if (r.message && Array.isArray(r.message)) {
//                     let audit = r.message;
//                     if (dialog) {
//                         let tableField = dialog.get_field("child_table");
//                         tableField.grid.df.data = audit;
//                         tableField.grid.refresh();
//                     }
//                 }
//                 else {
//                     frappe.msgprint(__('No HNS audit System document found for the current doctype'));
//                 }
//             }
//         });
//     }
// }

// function hns_audit_system_show(frm,reference_voucher,dialog) {
//     if (reference_voucher) {
//         frappe.call({
//             method: "hns_common.custom_sales_invoice.get_hns_audit_data_and_show",
//             args: {
//                 reference_voucher: reference_voucher,
//             },
//             callback: function (r) {
//                 if (r.message && Array.isArray(r.message)) {
//                     let audit = r.message;
//                     if (dialog) {
//                         let tableField = dialog.get_field("child_table");
//                         tableField.grid.df.data = audit;
//                         tableField.grid.refresh();
//                     }
//                 }
//                 else {
//                     frappe.msgprint(__('No HNS audit System document found for the current doctype'));
//                 }
//             }
//         });
//     }
// }
