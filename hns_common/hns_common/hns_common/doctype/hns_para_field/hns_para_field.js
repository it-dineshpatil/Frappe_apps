// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Para Field', {
	// refresh: function(frm) {
	onload: function(frm) {

			frm.get_field('field_item').grid.cannot_add_rows = true;
	},

	// }
	doc_type: function(frm){
		frappe.call({
			method:"Add_Doc_Details",
			doc:frm.doc,
			callback:function(r){
				if (r.message){                    
					frm.refresh_fields("change_column_name")                    
				}
			}
		})
	 },
	 reload: function(frm){
		frappe.call({
			method:"Update_Doc_Details",
			doc:frm.doc,
			callback:function(r){
				if (r.message){                    
					frm.refresh_fields("change_column_name")                    
				}
			}
		})
	 }
});

