// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Integration Control Center', {
	onload: function(frm) {
		frm.disable_save(); 		
		frm.get_field('integration_control_items').grid.cannot_add_rows = true;
	},
	btn_pullorder: function(frm){
		frappe.call({
			method:"save_preordedr",
			doc:frm.doc,
			callback:function(r){				
				if (r.message){
					frm.refresh_fields("integration_control_items")
				}

			}
		})
	}
});
