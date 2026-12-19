// Timeline button for Frappe
$(document).on('app_ready', function () {
    $.each(frappe.boot.user.can_write, function (i, doctype) {    
        frappe.ui.form.on(doctype, {
            validate: function (frm) {                        
                frappe.call({
                    method: "hns_common.hns_common.overrides.fiscal_year_validate_date.fiscal_year_date_validate",
                    args: {
                        doc_data:frm.doc
                    },
                    callback: function (r) {
                        if (r.message && r.message[0] === true) {
                            frappe.validated = false; 
                            frappe.throw(r.message[1])
                        }
                    }
                });
            },
        });
    });
});