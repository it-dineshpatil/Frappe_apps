// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns TDS Challan Updation", {
	refresh:function(frm){
		frm.disable_save();

		frm.add_custom_button(__("Update Challan Details"), function() {
			if(frm.doc.tds_payment_no && frm.doc.bsr_code && frm.doc.tds_challan_no && frm.doc.tds_challan_date)
			{
				frappe.call({
					method:"update_challan_detail",
					doc: frm.doc,
					freeze: true,
					freeze_message: __("Update Challan Detail..."),
					callback: function(r) {
						frm.reload_doc();
					}
				});
			}
            else
			{
				frappe.throw("TDS Payment No, BSR code, TDS Challan No and TDS Challan Date Mandatory.")
			}
        });
        frm.btn_hns("Update Challan Details");

		frm.set_query("tds_payment_no",function(){
			return{
				filters:{	
					"docstatus":1,
					"company":frm.doc.company
				}
			}
		})
	},
	tds_payment_no:function(frm){
		frappe.call({
			method:"set_challan_detail",
			doc:frm.doc,
			callback:function(r){
				frm.refresh_field("bsr_code")
				frm.refresh_field("tds_challan_no")
				frm.refresh_field("tds_challan_date")
			}
		})
	},
	onload(frm) {
		// blank_value(frm)
	},
	after_save: function(frm){
		// blank_value(frm)
	}
});
function blank_value(frm){
	frm.set_value("bsr_code","")
	frm.set_value("tds_challan_no","")
	frm.set_value("tds_challan_date","")
	frm.set_value("tds_payment_no","")	
}