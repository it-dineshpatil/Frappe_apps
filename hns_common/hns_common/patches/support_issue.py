import frappe

def execute():
    navbar_settings = frappe.get_single("Navbar Settings")
    hns_standard_help_items = [
        {
            "item_label": "Hns Support",
            "item_type": "Route",
            "route": "https://hns-support.m.frappe.cloud/app/issue/new",
            "is_standard": 0,
        }
    ]
    
    for item in hns_standard_help_items:
        navbar_settings.append("help_dropdown", item)

    navbar_settings.save()