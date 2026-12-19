frappe.ui.form.on("Print Format", {
    // onload_post_render(frm) {
    //     generate_button_added(frm);
    // },
    refresh(frm) {
        generate_button_added(frm);
    },
    print_format_for(frm) {
        generate_button_added(frm);
    },
    print_format_type(frm) {
        generate_button_added(frm);
    }
});
function generate_button_added(frm) {
    setTimeout(() => {
        frm.clear_custom_buttons();

        const format_for = frm.doc.print_format_for;
        const format_type = frm.doc.print_format_type || frm.get_value("print_format_type");

        if (format_for === "Report" && format_type === "JS") {
            frm.add_custom_button(__('Generate Default Template'), () => {

                let apply_template = () => {
                    frappe.call({
                        method: 'hns_common.print_format.gen_html_text',
                        callback: function (r) {
                            if (r.message) {
                                frm.set_value("html", r.message);
                                frappe.msgprint(__('Report HTML updated successfully'));
                            }
                        }
                    });
                };
                if (frm.doc.html && frm.doc.html.trim() !== "") {
                    frappe.confirm(__('HTML content already exists. Do you want to replace it?'),() => {
                            apply_template();
                        },
                        () => {}
                    );
                } else {
                    apply_template();
                }
            });
        }
    }, 100); 
}
