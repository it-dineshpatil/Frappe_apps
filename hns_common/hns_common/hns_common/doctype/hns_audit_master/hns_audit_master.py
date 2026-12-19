# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class HnsAuditMaster(Document):
	pass
	def before_save(self):
    
		doc_existing = frappe.db.get_value("Hns Audit Master",{"reference_doctype": self.reference_doctype,"disabled": 0,"name": ["!=", self.name]},"client_script_id")
		if doc_existing and frappe.db.exists("Client Script", doc_existing):
			self.client_script_id = doc_existing

		if not self.client_script_id:
			ref_doctype = self.reference_doctype
			final_data = """frappe.ui.form.on('"""+ref_doctype+"""', {
		refresh(frm) {
			frappe.db.get_value("Hns Audit Master", { reference_doctype: frm.doc.doctype }, ["create_allowed_user_list","show_allowed_user_list","action_allowed_user_list","status_allowed_user_list"]).then(r => {
				
				const create_users = (r.message.create_allowed_user_list || "").split(',').map(u => u.trim()).filter(Boolean);
				const show_users = (r.message.show_allowed_user_list || "").split(',').map(u => u.trim()).filter(Boolean);
				const action_users = (r.message.action_allowed_user_list || "").split(',').map(u => u.trim()).filter(Boolean);
				const status_user = (r.message.status_allowed_user_list || "").split(',').map(u => u.trim()).filter(Boolean);
				
				const user = frappe.session.user;

				if (!frm.is_new() && create_users.includes(user)) {
					frm.add_custom_button(__("Raise Query"), function () {
						add_hns_audit_detail(frm)
					},"Hns Audit");
				}
				if (!frm.is_new() && show_users.includes(user)) {
					frm.add_custom_button(__("Show Query"), function () {
						add_hns_audit_system_read_only(frm)
					},"Hns Audit");
				}
				if (!frm.is_new() && action_users.includes(user)) {
					frm.add_custom_button(__("Action Query"), function () {
						add_hns_audit_system_pending(frm)
					},"Hns Audit");
				}
				if (!frm.is_new() && status_user.includes(user)) {
					frm.add_custom_button(__("Close Query"), function () {
						add_hns_audit_system_close(frm)
					},"Hns Audit");
				}
			})
		}
	})

	// For Raise Query
	function add_hns_audit_detail(frm) 
	{
		let d = new frappe.ui.Dialog({
			title: `${frm.doctype} Audit`,
			fields: [
				{
					label: 'Type',
					fieldname: 'audit_type',
					fieldtype: 'Link',
					options: 'Hns Analytics Master',
					reqd: 1,
					get_query: function(doc) {
						return {
							filters: { 
								display_mode: "Field",
								doc_type: "Hns Audit System",
								disable: 0,
								fields: "audit_type",
								is_child: 0,
								create_allow_user_list: ["like", "%" + frappe.session.user + "%"],
							}
						}
					}
				},
				{
					label: 'Reference Doctype',
					fieldname: 'reference_doctype',
					fieldtype: 'Link',
					options: 'DocType',
					default: frm.doctype,
					read_only: 1,
					hidden: 1,
				},
				{
					label: 'Reference Voucher',
					fieldname: 'reference_voucher',
					fieldtype: 'Dynamic Link',
					options: 'reference_doctype',
					default: frm.docname,
					read_only: 1,
					hidden: 1,
				},
				{
					label: 'Category',
					fieldname: 'category',
					fieldtype: 'Link',
					options: 'Hns Analytics Master',
					reqd: 1,
					get_query: function(doc) {
						return {
							filters: { 
								display_mode: "Field",
								doc_type: "Hns Audit System",
								disable: 0,
								fields: "category",
								is_child: 0,
							}
						}
					},
					onchange: function () {
                        let category = d.get_value('category');
                        if (category && category === 'Hns Audit System-category-All Ok') {
                            d.set_df_property('raise_to', 'reqd', 0);
                        } else {
                            d.set_df_property('raise_to', 'reqd', 1);
                        }
                        d.refresh();
                    }

				},
				{
					label: 'Remark',
					fieldname: 'audit_remark',
					fieldtype: 'Data',
					reqd: 1
				},
				{
					label: 'Details',
					fieldname: 'details',
					fieldtype: 'Small Text',
				},
				{
					label: 'Raise To',
					fieldname: 'raise_to',
					fieldtype: 'Link',
					options: 'User',
					onchange: function () {
						let current_data = d.get_value('raise_to_data') || "";
						let selected_user = d.get_value('raise_to');
		
						let user_list = current_data ? current_data.split(',').map(u => u.trim()) : [];
		
						if (!user_list.includes(selected_user)) {
							user_list.push(selected_user);
							d.set_value('raise_to_data', user_list.join(','));
						}
					}
				},
				{
					label: 'Raise To Data',
					fieldname: 'raise_to_data',
					fieldtype: 'Data',
					read_only: 1,
				},
			],
			// size: 'large',
			primary_action_label: 'Submit',
			primary_action(values) {
				if (!values.audit_type || !values.category || !values.audit_remark) {
					frappe.msgprint({
						title: __('Validation Error'),
						message: __('Please fill all required fields: Type, Category, Remark'),
						indicator: 'red'
					});
				}
				frappe.call({
					method: 'hns_common.hns_common.doctype.hns_audit_system.hns_audit_system.hns_audit_system_update',
					args: {
						reference_doctype: values.reference_doctype,
						reference_voucher: values.reference_voucher,
						audit_type: values.audit_type,
						audit_remark: values.audit_remark,
						details: values.details,
						category: values.category,
						raise_to_data: values.raise_to_data
					},
					callback: function (r) {
						frappe.msgprint(__('Audit Entry Updated Successfully'));
					}
				});
				d.hide();
			}
		});
		d.show();
	}

	// For Show Query
	function add_hns_audit_system_read_only(frm) 
	{
		let d = new frappe.ui.Dialog({
			title: `${frm.doctype} Audit`,
			fields: [
				{
					label: '',
					fieldname: 'child_table',
					fieldtype: 'Table',
					cannot_add_rows: 1,
					cannot_delete_rows: 1,
					fields: [
						{
							label: 'Reference Voucher',
							fieldname: 'reference_voucher',
							fieldtype: 'Data',
							read_only: 1,
							hidden: 1,
						},
						{
							label: 'Hns Audit',
							fieldname: 'name',
							fieldtype: 'Data',
							read_only: 1,
							hidden: 1,
						},
						{
							label: 'Remark',
							fieldname: 'audit_remark',
							fieldtype: 'Data',
							read_only: 1,
							in_list_view: 1,
							columns: 2
						},
						{
							label: 'Details',
							fieldname: 'details',
							fieldtype: 'Small Text',
							read_only: 1,
							in_list_view: 1,
							columns: 2
						},  
						{
							label: 'Action Remark',
							fieldname: 'action_remark',
							fieldtype: 'Small Text',
							read_only: 1,
							in_list_view: 1,
							columns: 4
						},
						{
							label: 'Status',
							fieldname: 'status',
							fieldtype: 'Select',
							options: ['Pending','Close','Suspend'],
							read_only: 1,
							in_list_view: 1,
							columns: 2
						},
						{
							label: 'Type',
							fieldname: 'audit_type',
							fieldtype: 'Data',
							read_only: 1,
						},
						{
							label: 'Category',
							fieldname: 'category',
							fieldtype: 'Data',
							read_only: 1,
						
						}, 
						
					],
				},
			],
			size: 'extra-large',
			primary_action_label: 'Close',
			primary_action(values) {
				d.hide();
			}
		});
		
		hns_audit_system_show(frm,frm.docname,d)
		d.show();
	}

	// For Action Query
	function add_hns_audit_system_pending(frm) 
	{
		let d = new frappe.ui.Dialog({
			title: `${frm.doctype} Audit`,
			fields: [
				{
					label: '',
					fieldname: 'child_table',
					fieldtype: 'Table',
					cannot_add_rows: 1,
					cannot_delete_rows: 1,
					fields: [
						{
							label: 'Reference Voucher',
							fieldname: 'reference_voucher',
							fieldtype: 'Data',
							read_only: 1,
							hidden: 1,
						},
						{
							label: 'Hns Audit',
							fieldname: 'name',
							fieldtype: 'Data',
							read_only: 1,
							hidden: 1,
						},
						{
							label: 'Remark',
							fieldname: 'audit_remark',
							fieldtype: 'Data',
							read_only: 1,
							in_list_view: 1,
							columns: 2
						},
						{
							label: 'Details',
							fieldname: 'details',
							fieldtype: 'Small Text',
							read_only: 1,
							in_list_view: 1,
							columns: 2
						},  
						{
							label: 'Action Remark',
							fieldname: 'action_remark',
							fieldtype: 'Small Text',
							in_list_view: 1,
							reqd: 1,
							columns: 4
						},
						{
							label: 'Type',
							fieldname: 'audit_type',
							fieldtype: 'Data',
							read_only: 1,
							// in_list_view: 1,
							// columns: 2
						},
						{
							label: 'Category',
							fieldname: 'category',
							fieldtype: 'Data',
							read_only: 1,
						}, 
						
					],
				},
			],
			size: 'large',
			primary_action_label: 'Submit',
			primary_action(values) {

				frappe.call({
					method: "hns_common.hns_common.doctype.hns_audit_system.hns_audit_system.save_hns_audit_system",
					args: {
						child_tb: values.child_table
					},
					callback: function(response) {
						if (response.message === true) {
							frappe.msgprint(__('Audit data updated successfully'));
							frm.refresh();
						} else {
							frappe.msgprint(__('Failed to update audit data'));
						}
					}
				});
				d.hide();
			}
		});
		hns_audit_system_update(frm, frm.docname, d);
		d.show();
	}

	// For Close Query
	function add_hns_audit_system_close(frm) 
	{
		frappe.db.get_value("Hns Audit Master", { reference_doctype: frm.doc.doctype }, ["status_allowed_user_list"]).then(r => {
			const status_users = (r.message.status_allowed_user_list || "").split(',').map(u => u.trim()).filter(Boolean);
			const current_user = frappe.session.user;
			
			let d = new frappe.ui.Dialog({
				title: `${frm.doctype} Audit`,
				fields: [
					{
						label: '',
						fieldname: 'child_table',
						fieldtype: 'Table',
						cannot_add_rows: 1,
						cannot_delete_rows: 1,
						fields: [
							{
								label: 'Reference Voucher',
								fieldname: 'reference_voucher',
								fieldtype: 'Data',
								read_only: 1,
								hidden: 1,
							},
							{
								label: 'Hns Audit',
								fieldname: 'name',
								fieldtype: 'Data',
								read_only: 1,
								hidden: 1,
							},
							{
								label: 'Remark',
								fieldname: 'audit_remark',
								fieldtype: 'Data',
								read_only: 1,
								in_list_view: 1,
							},
							{
								label: 'Details',
								fieldname: 'details',
								fieldtype: 'Small Text',
								read_only: 1,
							},
							{
								label: 'Action Remark History',
								fieldname: 'action_remark',
								fieldtype: 'Small Text',
								read_only: 1,
								in_list_view: 1,
							},
							{
								label: 'Action Remark',
								fieldname: 'action_remark_s',
								fieldtype: 'Small Text',
								in_list_view: 1,
								reqd: 1,
							},
							{
								label: 'Status',
								fieldname: 'status',
								fieldtype: 'Select',
								options: ['Pending','Close','Suspend'],
								in_list_view: 1,
								hidden: !status_users.includes(current_user)
							},
							{
								label: 'Type',
								fieldname: 'audit_type',
								fieldtype: 'Data',
								read_only: 1,
							},
							{
								label: 'Category',
								fieldname: 'category',
								fieldtype: 'Data',
								read_only: 1,
							}, 
							
						],
					},
				],
				size: 'large',
				primary_action_label: 'Submit',
				primary_action(values) {
		
					frappe.call({
						method: "hns_common.hns_common.doctype.hns_audit_system.hns_audit_system.status_and_action_remark_save",
						args: {
							child_tb: values.child_table
						},
						callback: function(response) {
							if (response.message === true) {
								frappe.msgprint(__('Audit data updated successfully'));
								frm.refresh();
							} else {
								frappe.msgprint(__('Failed to update audit data'));
							}
						}
					});
					d.hide();
				}
			});
			status_and_action_remark_history(frm, frm.docname, d);
			d.show();
		})
	}

	function hns_audit_system_update(frm,reference_voucher,dialog) {
		if (reference_voucher) {
			frappe.call({
				method: "hns_common.hns_common.doctype.hns_audit_system.hns_audit_system.get_hns_audit_data",
				args: {
					reference_voucher: reference_voucher,
				},
				callback: function (r) {
					if (r.message && Array.isArray(r.message)) {
						let audit = r.message;
						if (dialog) {
							let tableField = dialog.get_field("child_table");
							tableField.grid.df.data = audit;
							tableField.grid.refresh();
						}
					}
					else {
						frappe.msgprint(__('No HNS audit System document found for the current doctype'));
					}
				}
			});
		}
	}

	function hns_audit_system_show(frm,reference_voucher,dialog) {
		if (reference_voucher) {
			frappe.call({
				method: "hns_common.hns_common.doctype.hns_audit_system.hns_audit_system.get_hns_audit_data_and_show",
				args: {
					reference_voucher: reference_voucher,
				},
				callback: function (r) {
					if (r.message && Array.isArray(r.message)) {
						let audit = r.message;
						if (dialog) {
							let tableField = dialog.get_field("child_table");
							tableField.grid.df.data = audit;
							tableField.grid.refresh();
						}
					}
					else {
						frappe.msgprint(__('No HNS audit System document found for the current doctype'));
					}
				}
			});
		}
	}

	function status_and_action_remark_history(frm,reference_voucher,dialog) {
		if (reference_voucher) {
			frappe.call({
				method: "hns_common.hns_common.doctype.hns_audit_system.hns_audit_system.action_remrak_history_and_status",
				args: {
					reference_voucher: reference_voucher,
				},
				callback: function (r) {
					if (r.message && Array.isArray(r.message)) {
						let audit = r.message;
						if (dialog) {
							let tableField = dialog.get_field("child_table");
							tableField.grid.df.data = audit;
							tableField.grid.refresh();
						}
					}
					else {
						frappe.msgprint(__('No HNS audit System document found for the current doctype'));
					}
				}
			});
		}
	}
			"""
			print("line 567",final_data)
			csname = """allowed user in hns audit master in """+ref_doctype+""""""
			print("line 569",csname)
		
			# create a new document
			new_doc = frappe.new_doc('Client Script')
			new_doc.dt = self.reference_doctype
			new_doc.view = "Form"
			new_doc.enabled = 1
			new_doc.script = final_data
			new_doc.name = csname
			new_doc.insert()

			if frappe.db.exists("Client Script", {"name":new_doc.name}):
				self.client_script_id = new_doc.name
    
		if self.client_script_id:
			if frappe.db.exists("Client Script", self.client_script_id):
				doc = frappe.get_doc('Client Script', self.client_script_id)
				if self.disabled == 1:
					frappe.db.set_value("Client Script", doc.name, "enabled", 0)
				else:
					frappe.db.set_value("Client Script", doc.name, "enabled", 1)
    
	def on_trash(self):
		existing = frappe.db.get_all("Hns Audit Master",{"reference_doctype": self.reference_doctype})
		if len(existing) == 1:
			if frappe.db.exists("Client Script", self.client_script_id):
				doc = frappe.get_doc('Client Script', self.client_script_id)
				doc.delete()
				frappe.msgprint("Client Script {0} Delete !!!".format(doc))