// Nisha : 14-08-2025 : override for multi select dialog page length parameter base set
frappe.ui.form.MultiSelectDialog = class extends frappe.ui.form.MultiSelectDialog {
    init(opts) {
        // super.init(opts);

        if (frappe.boot["Global~Multi Select Dialog~Multi Select Dialog Page Length"]) {
            this._custom_page_length = parseInt(
                frappe.boot["Global~Multi Select Dialog~Multi Select Dialog Page Length"]
            );
            this.page_length = this._custom_page_length;
            this.child_page_length = this._custom_page_length;

            this.fields = this.get_fields();

            this.make();

            this.selected_fields = new Set();
            this.selected_items = {};
        }
    }
};