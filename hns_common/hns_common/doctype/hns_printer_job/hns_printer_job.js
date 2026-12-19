frappe.ui.form.on("Hns Printer Job", {
    onload: function(frm) {
        set_print_format_query(frm);
    },
    ref_doctype: function(frm) {
        set_print_format_query(frm);
    }
});

function set_print_format_query(frm) {
    frm.set_query("print_format", function() {
        return {
            filters: {
                doc_type: frm.doc.ref_doctype
            }
        };
    });
}
