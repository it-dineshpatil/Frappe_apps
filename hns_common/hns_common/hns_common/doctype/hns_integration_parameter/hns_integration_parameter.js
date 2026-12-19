// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Integration Parameter', {
	onload: function(frm) { 		
		frm.get_field('para_items').grid.cannot_add_rows = false;
	},

	para_doctype: function(frm){
		console.log("Doctype:",frm.doc.para_doctype)
		frappe.call({			
			method:"Add_Doc_Details",
			doc:frm.doc,
			callback:function(r){
				if (r.message){                    
					frm.refresh_fields("para_items")                    
				}
			}
		})
	}
});
