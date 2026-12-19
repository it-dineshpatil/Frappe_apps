// Copyright (c) 2023, hns and contributors
// For license information, please see license.txt

// frappe.provide('solar_manufacture');
function set_css (frm) 
{
    let el = document.querySelectorAll('[data-fieldname="ok"]')[1].style.backgroundColor ="#2490ef";
	let el1 = document.querySelectorAll('[data-fieldname="ok"]')[1].style.color ="white";
	let el2 = document.querySelectorAll('[data-fieldname="ok"]')[1].style.float ="right";
}

frappe.ui.form.on('HNS Update Shipping Detail', {
	refresh: function(frm) {
		set_css(frm);
		frm.set_query("port_address","update_shipping_item",function(frm,cdt,cdn){
			var child=locals[cdt][cdn]            
			return{
				filters: {
					address_type:"Other"
			  	}
			}            
			});
	},

	ok:function(frm)
	{
		frappe.call({
			method:"Set_Ship_Item",
			doc:frm.doc,			
			callback:function(r){
				if (r.message){                
                    frm.set_value("update_shipping_item",r.message)
                    frm.refresh_fields("update_shipping_item")
                }
				frm.refresh_fields("update_shipping_item")
			}
		});
	}
});
