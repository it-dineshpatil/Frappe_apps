import frappe
from hns_common.custom_customer import set_tax_category


@frappe.whitelist()
def Get_Default_Address(company):
    if company:
        address_data = {
            "def_address":'',
            "gst_state_no":''
        }
        if frappe.db.exists("Dynamic Link",{"link_doctype":'Company',"parenttype":'Address',"link_name":company}):
            company_addresses =  frappe.get_all("Dynamic Link",{"link_doctype":'Company',"parenttype":'Address',"link_name":company})
            for address in company_addresses:
                company_address =  frappe.db.get_value("Dynamic Link",{"name":address.name},"parent")
                company_gst_state,primary =  frappe.db.get_value("Address",{"name":company_address},["gst_state_number","is_primary_address"])
                if primary:
                    address_data.update(
                        {
                            "def_address":company_address,
                            "gst_state_no":company_gst_state
                        }
                    )
                    break
                else:
                    address_data.update(
                        {
                            "def_address":company_address,
                            "gst_state_no":company_gst_state
                        }
                    )                    

        return address_data
    
def before_save(self,method):
    set_tax_category(self)