// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Url Master', {
	before_save(frm) {
	    var sub_cat_dta = ""
		if(frm.doc.allow_user.length > 0){
			frm.doc.allow_user.forEach(row =>{
				if(row.idx == 1){
					sub_cat_dta = row.user
					frm.set_value('allowed_user_data', sub_cat_dta); 
					frm.refresh_field('allowed_user_data');
				}
				else{
					sub_cat_dta = sub_cat_dta + ',' + row.user
					frm.set_value('allowed_user_data', sub_cat_dta);
					frm.refresh_field('allowed_user_data');
				}

			})
		}
		else{
			frm.set_value('allowed_user_data', sub_cat_dta);
			frm.refresh_field('allowed_user_data');
		}

		var sub_cat_dta1 = ""
		if(frm.doc.allow_role.length > 0){
			frm.doc.allow_role.forEach(row =>{
				if(row.idx == 1){
					sub_cat_dta1 = row.role
					frm.set_value('allow_role_data', sub_cat_dta1); 
					frm.refresh_field('allow_role_data');
				}
				else{
					sub_cat_dta1 = sub_cat_dta1 + ',' + row.role
					frm.set_value('allow_role_data', sub_cat_dta1);
					frm.refresh_field('allow_role_data');
				}

			})
		}
		else{
			frm.set_value('allow_role_data', sub_cat_dta1);
			frm.refresh_field('allow_role_data');
		}
	},
	link_to:function(frm){
		if(frm.doc.link_to){
			frm.set_value("label",frm.doc.link_to)
		}
	}
})