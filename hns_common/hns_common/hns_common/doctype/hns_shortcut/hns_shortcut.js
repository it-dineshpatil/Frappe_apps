// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt


frappe.ui.form.on('Hns Shortcut', {
	setup_fieldname_select: function (frm) {
		// get the doctype to update fields
		if (!frm.doc.ref_doctype) {
			return;
		}			
		

		if (frm.doc.ref_doctype) {
			frappe.model.with_doctype(frm.doc.ref_doctype, () => {
				let fieldnames = frappe
					.get_meta(frm.doc.ref_doctype)
					.fields.filter((d) => {
						return frappe.model.no_value_type.indexOf(d.fieldtype) === -1;
					})
					.map((d) => {
						return { label: `${d.fieldname}`, value: d.fieldname };
					});
				frm.fields_dict.field_item.grid.update_docfield_property(
					"document_field",
					"options",
					fieldnames
				);
				// frm.fields_dict.field_item.grid.refresh();
			});
		}
		
	},
	setup:function(frm)
	{
		frm.trigger('setup_fieldname_select');
		frm.set_df_property("ref_doctype", "read_only", frm.is_new() ? 0 : 1);
	},
	refresh: function(frm) {
		frm.trigger('setup_fieldname_select');
		frm.set_df_property("ref_doctype", "read_only", frm.is_new() ? 0 : 1);		
		frm.set_query("ref_doctype", function () {
			return {
				filters: {
					istable:0
				},
			};
		});		
	},
	

	ref_doctype:function(frm)
	{
		frm.trigger('setup_fieldname_select');
			
	},
	before_save:function(frm)
	{
		frm.set_df_property("ref_doctype", "read_only", frm.is_new() ? 0 : 1);		
	}
});
