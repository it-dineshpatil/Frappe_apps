
frappe.provide("frappe.ui.form");

// frappe.ui.form.HnsAnalyticsMasterQuickEntryForm = class HnsAnalyticsMasterQuickEntryForm extends (
// 	frappe.ui.form.QuickEntryForm
// ) {
class HnsAnalyticsMasterQuickEntryForm extends frappe.ui.form.QuickEntryForm {
	// constructor(doctype, after_insert, init_callback, doc, force) {
	// 	super(doctype, after_insert, init_callback, doc, force);
	// 	this.skip_redirect_on_error = true;
	// }

    // setup() {
	// 	this.dialog.doc["display_mode"] = "Field";
	// 	this.dialog.doc["doc_type"] = doc.doctype;

	// 	return super.setup();
    // }

	render_dialog() {
		const fields_to_exclude = []
        fields_to_exclude.push("display_mode", "doc_type");
		this.mandatory = [
			...this.mandatory.filter(
                field => !fields_to_exclude.includes(field.fieldname)
            ),
            // ...this.get_fields(),
        ];
		super.render_dialog();
        // this.dialog.set_value("doc_type", "Item");
		// this.dialog.set_value("fields", "custom_hns_group");		
    }
	// get_fields() {
    //     return [
	// 		{
    //             label: __("ar_Field"),
    //             fieldname: "_ar_field",
    //             fieldtype: "Data",
    //         },
	// 	]
	// }
	update_doc() {
        const doc = super.update_doc();
        doc.fields = doc.quick_fields;
		if (doc.child_doctype) {
			doc.is_child = 1
		};
		// doc.fields = "custom_hns_group";
        return doc;
    }

}

frappe.ui.form.HnsAnalyticsMasterQuickEntryForm = HnsAnalyticsMasterQuickEntryForm;