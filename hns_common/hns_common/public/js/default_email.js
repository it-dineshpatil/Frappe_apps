
$(document).on("app_ready", function () {
	if (!frappe.datetime.is_timezone_same()) {
		$.each(
			[
                "Purchase Invoice",
                "Purchase Receipt",
                "Purchase Order",
                "Supplier Quotation",
                "Request for Quotation",
                "Material Request",
                "Sales Invoice",
                "Delivery Note",
                "Sales Order",
                "Quotation",
                "Opportunity",
                "Stock Entry",
                "Pick List"
			],
			function (i, d) {
				frappe.ui.form.on(d, "refresh", function (frm) {
                    if (["Purchase Invoice","Purchase Receipt","Purchase Order","Supplier Quotation","Request for Quotation","Material Request"].includes(frm.doctype)){
                        hns.setup_def_email("Buying Settings")
                    }
                    if (["Sales Invoice","Delivery Note","Sales Order","Quotation","Opportunity"].includes(frm.doctype)){
                        hns.setup_def_email("Selling Settings")
                    }
                    if (["Stock Entry","Pick List"].includes(frm.doctype)){
                        hns.setup_def_email("Stock Settings")
                    }					
				});
			}
		);
	}
});



// erpnext.TransactionController = email_TransactionController