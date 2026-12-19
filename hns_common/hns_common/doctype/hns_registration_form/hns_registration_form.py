# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import json

import frappe
from frappe.model.document import Document
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter
from india_compliance.gst_india.utils.gstin_info import _get_gstin_info

class HnsRegistrationForm(Document):
    @frappe.whitelist()
    def get_gstin_info(doc):
        gstin_info = _get_gstin_info(doc.gstin_no, throw_error=False)
        return gstin_info
    
    def before_save(self):
        var = read_parameter("Hns Registration Form", "Insert After Auto Submit")
        if var.lower() == "true":
            self.docstatus = 1
            self.before_submit()
            
    def before_submit(self):
        # print("Line no 16 : ", self.mode)
        if self.mode == "Customer":
            # print("Line no 18 : ", self.gstin_no)
            # Rinkita -- Start Dev For Change Condition For Create and Update Customer -- Raghav bhai
            if self.gstin_no and self.gstin_no.strip():
                # print("Line no 21 : ", self.gstin_no)
                exist_gst = frappe.db.get_value("Customer", {"gstin": self.gstin_no},"name")
                if exist_gst:
                    frappe.throw("Gst No Already Exists.")
            # else:
            # print("Line no 26 : ", self.gstin_no)
            existing_customer = frappe.db.exists("Customer", {
                "customer_name": self.name_of_the_company,
                "gstin": self.gstin_no
            })
            # print("Line no 31 : ", existing_customer)
            if not existing_customer:
                cus = frappe.new_doc("Customer")
                cus.customer_name = self.name_of_the_company
                cus.gstin = self.gstin_no
                cus.pan = self.pan_no
                cus.customer_group = self.customer_group
                cus.custom_hns_whatsapp = self.hns_whatsapp
                # print("Line no 36 : ", self.gstin_no)
                cus.attachment_details = []
                for row in self.attachment:
                    cus.append("attachment_details", {
                        "document": row.document,
                        "docname": row.docname,
                        "attachment_header": row.attachment_header,
                        # "description": row.description,
                        # "mandatory": row.mandatory
                    })
                        
                cus.insert(ignore_mandatory=True)
                # print("Line no 48 : ", cus.name)
                    
                # for row in self.attachment:
                #     if row.document:
                #         frappe.get_doc({
                #             "doctype": "File",
                #             "file_url": row.document,
                #             "file_name": row.docname or row.attachment_header,
                #             "attached_to_doctype": "Customer",
                #             "attached_to_name": cus.name,
                #             "is_private": 1
                #         }).insert(ignore_permissions=True)
                        
                self.doc_ref_id = cus.name
            else:
                cus = frappe.get_doc("Customer", existing_customer)

                cus.customer_name = self.name_of_the_company
                cus.gstin = self.gstin_no
                cus.pan = self.pan_no
                cus.customer_group = self.customer_group
                cus.custom_hns_whatsapp = self.hns_whatsapp

                cus.attachment_details = []  
                for row in self.attachment:
                    cus.append("attachment_details", {
                        "document": row.document,
                        "docname": row.docname,
                        "attachment_header": row.attachment_header,
                        # "description": row.description,
                        # "mandatory": row.mandatory
                    })
                    
                    # if row.document:
                    #     frappe.get_doc({
                    #         "doctype": "File",
                    #         "file_url": row.document,
                    #         "file_name": row.docname or row.attachment_header,
                    #         "attached_to_doctype": "Customer",
                    #         "attached_to_name": existing_customer,
                    #         "is_private": 1
                    #     }).insert(ignore_permissions=True)

                cus.save(ignore_permissions=True)
                self.doc_ref_id = cus.name
            # Rinkita -- End Dev For Change Condition For Create and Update Customer -- Raghav bhai
        if self.mode == "Supplier":
            if self.gstin_no:
                exist_gst = frappe.db.get_value("Supplier", {"gstin": self.gstin_no}, "name")
                if exist_gst:
                    frappe.throw("Gst No Already Exists.")

            existing_supplier = frappe.db.exists("Supplier", {
                "supplier_name": self.name_of_the_company,
                "gstin": self.gstin_no
            })
            if not existing_supplier:
                sup = frappe.new_doc("Supplier")
                sup.supplier_name = self.name_of_the_company
                sup.gstin = self.gstin_no
                sup.pan = self.pan_no
                sup.custom_tan_no = self.tan_no
                sup.supplier_group = self.supplier_group
                sup.custom_hns_whatsapp = self.hns_whatsapp
                
                sup.attachment_details = []
                for row in self.attachment:
                    sup.append("attachment_details", {
                        "document": row.document,
                        "docname": row.docname,
                        "attachment_header": row.attachment_header,
                        # "description": row.description,
                        # "mandatory": row.mandatory
                    })
                
                sup.insert(ignore_mandatory=True)
                
                # for row in self.attachment:
                #     if row.document:
                #         frappe.get_doc({
                #             "doctype": "File",
                #             "file_url": row.document,
                #             "file_name": row.docname or row.attachment_header,
                #             "attached_to_doctype": "Supplier",
                #             "attached_to_name": sup.name,
                #             "is_private": 1
                #         }).insert(ignore_permissions=True)
                        
                self.doc_ref_id = sup.name
            else:
                sup = frappe.get_doc("Supplier", existing_supplier)

                sup.supplier_name = self.name_of_the_company
                sup.gstin = self.gstin_no
                sup.pan = self.pan_no
                sup.custom_tan_no = self.tan_no
                sup.supplier_group = self.supplier_group
                sup.custom_hns_whatsapp = self.hns_whatsapp
                sup.attachment_details = []
                for row in self.attachment:
                    sup.append("attachment_details", {
                        "document": row.document,
                        "docname": row.docname,
                        "attachment_header": row.attachment_header,
                        # "description": row.description,
                        # "mandatory": row.mandatory
                    })
                    
                    # if row.document:
                    #     frappe.get_doc({
                    #         "doctype": "File",
                    #         "file_url": row.document,
                    #         "file_name": row.docname or row.attachment_header,
                    #         "attached_to_doctype": "Supplier",
                    #         "attached_to_name": existing_supplier,
                    #         "is_private": 1
                    #     }).insert(ignore_permissions=True)
                
                sup.save(ignore_mandatory=True)
                self.doc_ref_id = sup.name

                
        if self.shipping_address_line_1:
            self.create_or_update_address(
                name=self.shipping_address_line_1,
                address_type="Shipping",
                line1=self.shipping_address_line_1,
                line2=self.shipping_address_line_2,
                city=self.city,
                state=self.state,
                country=self.shipping_country,
                zip_code=self.shipping_area,
                pincode=self.shipping_postal,
                email=self.shipping_email,
                phone=self.shipping_phone,
                gstin=self.gstin_no
            )

        if self.address_line_1:
            self.create_or_update_address(
                name=self.address_line_1,
                address_type="Billing",
                line1=self.address_line_1,
                line2=self.address_line_2,
                city=self.citytown,
                state=self.stateprovince,
                country=self.country,
                zip_code=self.area,
                pincode=self.postal_code,
                email=self.email_address,
                phone=self.phone,
                gstin=self.gstin_no
            )
            
        if self.all_address:
            all_address = json.loads(self.all_address)
            # all_address = all_address[1:]
            for address in all_address:
                self.create_or_update_address(
                    name=address.get("address_line1"),
                    address_type="Billing",
                    line1=address.get("address_line1"),
                    line2=address.get("address_line2"),
                    city=address.get("city"),
                    state=address.get("state"),
                    country=address.get("country"),
                    pincode=address.get("pincode"),
                    gstin=self.gstin_no
                )
            

        if self.contact_person_name:
            self.create_or_update_contact(
                name=self.contact_person_name,
                first_name=self.contact_person_name,
                designation=self.designation,
                landline=self.landline_no,
                email=self.email_id,
                mobile=self.mobile_no,
                department=self.department,
            )
        if self.contact_person_name_2:
            self.create_or_update_contact(
                name=self.contact_person_name_2,
                first_name=self.contact_person_name_2,
                designation=self.designation_2,
                email=self.email_2,
                mobile=self.mob_2,
                department=self.department_2,
            )
            
    def create_or_update_address(self, name, address_type, line1, line2, city, state, country, pincode, gstin, zip_code=None, email=None, phone=None):
            if not frappe.db.exists("Address", {"name": name}):
                add = frappe.new_doc("Address")
                add.address_type = address_type
                add.address_title = self.name_of_the_company
                add.address_line1 = line1
                add.address_line2 = line2
                add.city = city
                add.state = state
                add.country = country
                add.zip_code = zip_code
                add.pincode = pincode
                add.email_id = email
                add.phone = phone
                add.tax_category = self.tax_category if self.tax_category else ""
                add.gst_category = self.gst_category if self.gst_category else ""
                add.gstin = self.gstin_no if self.gstin_no else ""
                for link in self.get_links():
                    add.append("links", link)
                add.insert()
            else:
                frappe.db.set_value("Address", name, {
                    "address_type": address_type,
                    "address_title": self.name_of_the_company,
                    "address_line1": line1,
                    "address_line2": line2,
                    "city": city,
                    "state": state,
                    "country": country,
                    "zip_code": zip_code,
                    "pincode": pincode,
                    "email_id": email,
                    "phone": phone,
                    "tax_category": self.tax_category,
                    "gst_category": self.gst_category,
                    "gstin": self.gstin_no
                })

    def create_or_update_contact(self, name, designation, landline=None, email=None, mobile=None,department=None,first_name=None):
            if not frappe.db.exists("Contact", {"name": name}):
                contact = frappe.new_doc("Contact")
                contact.designation = designation
                contact.department = department 
                contact.first_name = first_name 
                contact.phone = landline
                if email:
                    contact.append("email_ids", {
                        "email_id": email,
                        "is_primary": 1
                    })
                if mobile:
                    contact.append("phone_nos", {
                        "phone": mobile,
                        "is_primary_mobile_no": 1,
                        "is_primary_phone": 1
                    })
                for link in self.get_links():
                    contact.append("links", link)
                contact.insert()
            else:
                contact = frappe.get_doc("Contact", {"name": name})
                contact.db_set("designation", designation)
                contact.db_set("department", department)
                contact.db_set("phone", landline)
                if email:
                    contact.append("email_ids", {
                        "email_id": email,
                        "is_primary": 1
                    })
                if mobile:
                    contact.append("phone_nos", {
                        "phone": mobile,
                        "is_primary_mobile_no": 1,
                        "is_primary_phone": 1
                    })
                for link in self.get_links():
                    contact.append("links", link)

    def get_links(self):
            links = []
            customer = frappe.db.get_value("Customer", {"customer_name": self.name_of_the_company}, "name")
            if customer:
                links.append({
                    "link_doctype": "Customer",
                    "link_name": customer,
                    "parenttype": "Address"
                })
            supplier = frappe.db.get_value("Supplier", {"supplier_name": self.name_of_the_company}, "name")
            if supplier:
                links.append({
                    "link_doctype": "Supplier",
                    "link_name": supplier,
                    "parenttype": "Address"
                })
            return links
    
    # --Komal--30-07-2025--attach file to party--Start--
    
     # Rinkita -- Start Dev For Change Condition For Create and Update Customer -- Raghav bhai
    def on_submit(self):
        # company_name = self.name_of_the_company
        gst_no = self.gstin_no
        print("Line no 325 : ", gst_no)
        # frappe.throw("Test")
        if self.mode == "Customer":
            # self.create_or_update_customer()
            party_type = "Customer"
            party_name = frappe.db.get_value(party_type, {"gstin": gst_no}, "name")
            # party_name = frappe.db.get_value(party_type, {"customer_name": company_name}, "name")

        elif self.mode == "Supplier":
            # self.create_or_update_supplier()
            party_type = "Supplier"
            party_name = frappe.db.get_value(party_type, {"gstin": gst_no}, "name")
            # party_name = frappe.db.get_value(party_type, {"supplier_name": company_name}, "name")

        else:
            frappe.throw("Invalid mode. Must be 'Customer' or 'Supplier'.")
            return

        if party_name:
            self._attach_file_to_party(party_type, party_name)
            # frappe.throw("GST No already exists.")
            # frappe.db.set_value(party_type, party_name, "disabled", 1)
        # Rinkita -- Start Dev For Change Condition For Create and Update Customer -- Raghav bhai


    def _attach_file_to_party(self, doctype, docname):
        if not self.attachment:
            frappe.msgprint("No attachments to copy.")
            return

        for row in self.attachment:
            if not row.document:
                continue

            file_doc = frappe.new_doc("File")
            file_doc.file_url = row.document    
            file_doc.file_name = row.document.split("/")[-1]  
            file_doc.attached_to_doctype = doctype
            file_doc.attached_to_name = docname
            file_doc.attached_to_field = "attachment"
            file_doc.insert(ignore_mandatory=True)
            
     # --Komal--30-07-2025--attach file to party--End--

     # --Isha--29-09-2025--Add Attach Table--Start--
    def create_or_update_customer(doc):
        customer = frappe.db.exists("Customer", {"customer_name": doc.name_of_the_company,"gstin":doc.gstin_no})
        if customer:
            customer_doc = frappe.get_doc("Customer", customer)
        else:
            customer_doc = frappe.new_doc("Customer")
            customer_doc.customer_name = doc.name_of_the_company
            customer_doc.customer_group = doc.customer_group

        customer_doc.attachment_details = []
        for row in doc.attachment:
            customer_doc.append("attachment_details", {
                "docname": row.docname,
                "attachment_header": row.attachment_header,
                # "description": row.description,
                # "mandatory": row.mandatory
            })

        customer_doc.save(ignore_permissions=True)
        # frappe.db.set_value("Customer", customer_doc.name, "disabled", 1)


    def create_or_update_supplier(doc):
        supplier = frappe.db.exists("Supplier", {"supplier_name": doc.name_of_the_company})
        if supplier:
            supplier_doc = frappe.get_doc("Supplier", supplier)
        else:
            supplier_doc = frappe.new_doc("Supplier")
            supplier_doc.supplier_name = doc.name_of_the_company

        supplier_doc.attachment_details = []
        for row in doc.attachment:
            supplier_doc.append("attachment_details", {
                "docname": row.docname,
                "attachment_header": row.attachment_header,
                # "description": row.description,
                # "mandatory": row.mandatory
            })

        supplier_doc.save(ignore_permissions=True)
        frappe.db.set_value("Supplier", supplier_doc.name, "disabled", 1)
    
     # --Isha--29-09-2025--Add Attach Table--End--

            
   
