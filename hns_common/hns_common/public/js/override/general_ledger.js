// class CustomStockController extends erpnext.stock.StockController {	
//     show_general_ledger() {		
// 		if(cur_frm.doc.docstatus > 0) {
// 			cur_frm.add_custom_button(__('Accounting Ledger'), function() {
// 				// frappe.route_options = {
// 				// 	voucher_no: me.frm.doc.name,
// 				// 	from_date: me.frm.doc.posting_date,
// 				// 	to_date: moment(me.frm.doc.modified).format('YYYY-MM-DD'),
// 				// 	company: me.frm.doc.company,
// 				// 	categorize_by: "Categorize by Voucher (Consolidated)",
// 				// 	show_cancelled_entries: me.frm.doc.docstatus === 2,
// 				// 	ignore_prepared_report: true
// 				// };
// 				// frappe.set_route("query-report", "General Ledger");
//                 frappe.set_route("query-report", "General Ledger - HnsRep");
// 			}, __("View"));
// 		}
// 	}
// }

// erpnext.stock.StockController = CustomStockController;

const TRANSACTION_DOCTYPES = [
    "Sales Invoice",
    // "Quotation",
    // "Sales Order",
    // "Delivery Note",    
    // "Purchase Order",
    // "Purchase Receipt",
    // "Purchase Invoice",
    // "Hns Blanket Order",
];

for (const doctype of TRANSACTION_DOCTYPES) {
    // hns_general_ledger(doctype);
}

function hns_general_ledger(doctype) {
    frappe.ui.form.on(doctype, {
        refresh(frm) {
            if(frm.doc.docstatus > 0) {
                cur_frm.add_custom_button(__('Hns Accounting Ledger'), function() {
                    // frappe.route_options = {
                    //     voucher_no: me.frm.doc.name,
                    //     from_date: me.frm.doc.posting_date,
                    //     to_date: moment(me.frm.doc.modified).format('YYYY-MM-DD'),
                    //     company: me.frm.doc.company,
                    //     categorize_by: "Categorize by Voucher (Consolidated)",
                    //     show_cancelled_entries: me.frm.doc.docstatus === 2,
                    //     ignore_prepared_report: true
                    // };
                    frappe.set_route("query-report", "General Ledger - HnsRep");
                }, __("View"));
            }
        },
    });
}