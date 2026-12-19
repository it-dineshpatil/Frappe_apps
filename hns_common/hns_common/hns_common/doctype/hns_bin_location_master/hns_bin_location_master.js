// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Bin Location Master", {
    is_transit: function (frm) {
        if(frm.doc.is_transit === 1){
            frm.set_value("bin_name","Transit")
            frm.set_df_property("bin_name", "hidden", true); 
        }
        else{
            frm.set_df_property("bin_name", "hidden", false); 
        }
    },
	bin_name: function(frm) {
        set_bin_code(frm);
    },

    warehouse: function(frm) {
        frm.set_value("transit_wh",`${frm.doc.bin_name}-${frm.doc.warehouse}`)
        set_bin_code(frm);
    }
});

function set_bin_code(frm) {
    if(frm.doc.is_transit == 0){
        if (frm.doc.bin_name && frm.doc.warehouse) {
            frm.set_value("bin_code", `${frm.doc.warehouse}-${frm.doc.bin_name}`);
        } else {
            frm.set_value("bin_code", "");
        }
    }
    else{
        frm.set_value("bin_code",frm.doc.transit_wh)
    }
}