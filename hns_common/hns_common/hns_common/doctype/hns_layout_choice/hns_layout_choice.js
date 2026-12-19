frappe.ui.form.on("Hns Layout Choice", {
    validate: function (frm) {
        if (!frm.doc.jrxml_filename) {
            frappe.throw(__("Please attach a JRXML file before saving."));
        }
    },

    refresh: function (frm) {
        if (!frm.is_new()) {
            frm.add_custom_button('Download', function () {
                download_file(frm);
            });
            frm.btn_hns("Download")
        }
        
    }
});

function download_file(frm) {
    let file_url = frm.doc.jrxml_filename;
    if (file_url) {
        file_url = file_url.replace(/#/g, "%23");
        window.open(file_url);
    } else {
        frappe.msgprint(__("File URL is missing."));
    }
}
