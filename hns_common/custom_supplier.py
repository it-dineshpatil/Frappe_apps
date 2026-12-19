import frappe
from frappe.model.document import Document
from hns_common.custom_customer import set_tax_category

def before_save(self,method):
    full_add=''
    add_line=''
    if not self.custom_hns_address or not self.custom_hns_short_address:
        if frappe.db.exists("Dynamic Link",{"link_name":self.name,"parenttype":"address","link_doctype":"Supplier"},"parent"):
            dl_parent = frappe.get_value("Dynamic Link",{"link_name":self.name,"parenttype":"address","link_doctype":"Supplier"},"parent")
            if dl_parent:
                address = frappe.get_doc("Address",{"name":dl_parent})
                if address.address_line1:
                    full_add += address.address_line1
                    add_line = address.address_line1
                if address.address_line2:
                    full_add += ' ' + address.address_line2
                if address.state:
                    full_add += '\n' + address.state
                if address.country:
                    full_add += ', ' + address.country
                if address.pincode:
                    full_add += ' - ' + address.pincode

    if not self.custom_hns_address:
        self.db_set("custom_hns_address",full_add)
    if not self.custom_hns_short_address:
        self.db_set("custom_hns_short_address",add_line)
    
    set_tax_category(self)

