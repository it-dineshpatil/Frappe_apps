frappe.ui.toolbar.Toolbar = class Toolbar extends frappe.ui.toolbar.Toolbar {
    setup_notifications() {
        super.setup_notifications()
        this.favourite = new frappe.ui.Favourite();
    }
}