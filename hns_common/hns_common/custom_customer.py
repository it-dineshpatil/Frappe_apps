import json

import frappe
from frappe.model.document import Document

@frappe.whitelist()
def getcustdetail(data_query,customer,font,color,background):
    cust_name = customer
    data = ""

    cust_na = f'%{cust_name}%'
        
    results = frappe.db.sql(data_query, (cust_na), as_dict=True)
    # print("line no 15 : ",results)
    data += """<table style='padding:5px; border:1px solid #cfcfcf; font-size:"""+font+"""px; color:"""+color+"""; background-color:"""+background+""";'>
                <thead>"""
                    
    for index, row in enumerate(results):
        if index == 0:
            data += """<tr>"""
            for item in row:
                # print(item)
                data += """<th style="padding:5px; border:1px solid #cfcfcf;">""" + item + """</th>"""
            
        data += """</tr>
                </thead>
                <tbody>"""

    for index1, row1 in enumerate(results):
        data += """<tr>"""
        for item1 in row1.values():
            data += """<td style="padding:5px; border:1px solid #cfcfcf;">""" + str(item1) + """</td>"""

        data += """</tr>"""
        
    data += """</tbody>
        </table>"""
    # print(data)
    return data

def before_save(self,method):
    full_add=''
    add_line=''
    if not self.custom_hns_address or not self.custom_hns_short_address:
        if frappe.db.exists("Dynamic Link",{"link_name":self.name,"parenttype":"address","link_doctype":"Customer"},"parent"):
            dl_parent = frappe.get_value("Dynamic Link",{"link_name":self.name,"parenttype":"address","link_doctype":"Customer"},"parent")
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

@frappe.whitelist()
def set_tax_category(self):
    company = frappe.defaults.get_user_default("company")

    gst_no = self.get("gst_state_number")
    if not gst_no and self.get("gstin"):
        gst_no = self.get("gstin")[:2]

    if not company:
        return None

    address_data = {
        "def_address": "",
        "gst_state_no": ""
    }
    doc_state = ''
    address_name = None
    company_state = ""
    if frappe.db.exists("Dynamic Link", {"link_doctype": "Company", "parenttype": "Address", "link_name": company}):
        company_addresses = frappe.get_all("Dynamic Link", {"link_doctype": "Company", "parenttype": "Address", "link_name": company})

        for address in company_addresses:
            company_address = frappe.db.get_value("Dynamic Link", {"name": address.name}, "parent")
            company_gst_state, primary,company_state = frappe.db.get_value("Address", {"name": company_address}, ["gst_state_number", "is_primary_address","state"])

            if primary:
                address_data.update({"def_address": company_address, "gst_state_no": company_gst_state})
                break
            else:
                address_data.update({"def_address": company_address, "gst_state_no": company_gst_state})
    if frappe.db.exists("Dynamic Link",{"link_name":self.name,"parenttype":"address","link_doctype":self.doctype},"parent"):
        dl_parent = frappe.get_value("Dynamic Link",{"link_name":self.name,"parenttype":"address","link_doctype":self.doctype},"parent")        
        if dl_parent:
            address = frappe.get_doc("Address",{"name":dl_parent})
            address_name = address.name
            doc_state = address.state        
    company_gst_state_no = address_data.get("gst_state_no")
    is_same_state = None 
    if gst_no :
        is_same_state  = (company_gst_state_no == gst_no)
    else :
        is_same_state  = (company_state == doc_state)
    # is_same_state        = (company_gst_state_no == gst_no) or (company_state == doc_state)
    is_reverse_charge    = self.get("is_reverse_charge_applicable")
    gst_category         = self.get("gst_category")

    def fetch_tax_category(filters):    
        # print("line 114",filters)    
        return frappe.db.get_value("Tax Category", filters, "name")

    tax_category = None
    if address_name :
        # if self.get("gstin"):
            if is_same_state and not is_reverse_charge:
                if gst_category == "Deemed Export":
                    tax_category = fetch_tax_category({"is_inter_state": 0, "disabled": 0, "is_reverse_charge": 0, "name": ["like", "Deemed Export In%"]})
                else:
                    tax_category = fetch_tax_category({"is_inter_state": 0, "disabled": 0, "is_reverse_charge": 0, "name": ["like", "In%"]})

            elif is_same_state and is_reverse_charge:
                tax_category = fetch_tax_category({"is_inter_state": 0, "disabled": 0, "is_reverse_charge": 1, "name": ["like", "%In%"]})

            elif not is_same_state and is_reverse_charge:
                tax_category = fetch_tax_category({"is_inter_state": 1, "disabled": 0, "is_reverse_charge": 1, "name": ["like", "%Out%"]})

            else:
                if gst_category == "Deemed Export":
                    tax_category = fetch_tax_category({"is_inter_state": 1, "disabled": 0, "is_reverse_charge": 0, "name": ["like", "Deemed Export Out%"]})
                else:
                    tax_category = fetch_tax_category({"is_inter_state": 1, "disabled": 0, "is_reverse_charge": 0, "name": ["like", "Out%"]})
        # else:
        #     if is_same_state:    
        #         print("line 138")        
        #         tax_category = fetch_tax_category({"is_inter_state": 0, "disabled": 0, "is_reverse_charge": 0, "name": ["like", "In%"]})
        #         print("line 140",tax_category)
        #     else:            
        #         tax_category = fetch_tax_category({"is_inter_state": 0, "disabled": 0, "is_reverse_charge": 0, "name": ["like", "Out%"]})
        #         print("line 143",tax_category)
    if tax_category and self.get("name") and self.get("doctype"):        
        self.db_set("tax_category", tax_category)
