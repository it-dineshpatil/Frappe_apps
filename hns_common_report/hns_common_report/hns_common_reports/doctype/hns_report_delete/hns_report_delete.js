// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Report Delete", {
	report:function(frm){
        if(frm.doc.report){
            frappe.call({
                method: "get_check_report",
                doc:frm.doc,
                callback: function(r) {
                    // console.log("line 11",r.message)
                    if(!r.message){
                        frappe.msgprint(
                            `<b>${frm.doc.report}</b> is a Standard Report.<br>
                            Its query file still exists in the system and cannot be modified or deleted.`
                        );
                        frm.set_value("report","")
                    }
                }
            });
        }
    }
});
