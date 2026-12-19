import frappe

def execute():
    add_standard_navbar_items()
    delete_navbar_items()
    
def add_standard_navbar_items():
    navbar_settings = frappe.get_single("Navbar Settings")
	
    hns_standard_help_items = [
        # {
        #     "item_label": "",
        #     "item_type": "Separator",
        #     "route": "",
        #     "is_standard": 0,
        # },
        {
            "item_label": "Tutorials for Client Users",
            "item_type": "Route",
            "route": "https://hns-docs.frappe.cloud/for_client_team",
            "is_standard": 0,
        },
        {
            "item_label": "Tutorials for HNS Team",
            "item_type": "Route",
            "route": "https://hns-docs.frappe.cloud/for_hns_team",
            "is_standard": 0,
        }
    ]

    for item in hns_standard_help_items:
        navbar_settings.append("help_dropdown", item)

    navbar_settings.save()
    
def delete_navbar_items():
    navbar_settings = frappe.get_single("Navbar Settings")
    for item in navbar_settings.help_dropdown:
        if item.item_label in [
            'Hns Enhancements',
            'Hns Optional Add On',
            'Hns Context Special Link',
            'Hns ERP & Management Concepts'
        ]:
            frappe.delete_doc("Navbar Item", item.name)