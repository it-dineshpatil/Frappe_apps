// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Punch Data', {

	onload:function(frm) {
		if (!frm.doc.location && frm.doc.lattitude && frm.doc.longitude) {
			// frm.fields_dict.location.map.setView([frm.doc.lattitude, frm.doc.longitude], 13);
			// frm.refresh_field("location");
			frappe.call({
				method: 'set_location_features',
				doc:frm.doc,
				callback: function(response) {
					if (response.message) {
						frm.refresh_field("location")						
					}
				}
			});			
		}
	},
	
	after_save:function(frm){
		frappe.call({
			method: 'data_transfer',
			doc:frm.doc,
			callback: function(r){
				// frm.set_value("employee_checkin_id",r.message)
				// frm.refresh_field("employee_checkin_id")
				frm.refresh()
			}
		});
	},
	
});
