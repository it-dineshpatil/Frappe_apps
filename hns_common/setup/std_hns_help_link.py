import frappe

def add_standard_navbar_items():
    navbar_settings = frappe.get_single("Navbar Settings")
	
    for i in navbar_settings.help_dropdown:
        if i.item_label == 'Tutorials for Client Users':
            return

    for item in frappe.get_hooks("hns_standard_help_items"):
        navbar_settings.append("help_dropdown", item)

    navbar_settings.save()