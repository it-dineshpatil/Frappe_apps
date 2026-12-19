# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

# import frappea
import frappe
import json
from datetime import datetime,date
from frappe.utils import getdate

from frappe.model.document import Document

class HnsIntegrationWebsiteEcomp(Document):
	pass

@frappe.whitelist()
def add_order(
	order_by,		
	order_address,
	order_date,
	order_no,
	order_type,		
	state_name,
	gstin,
	email,
	item,
	item_name,
	quantity,
	rate,
	gross_amount,
	discount,
	discount_amount,
	taxable_amount,
	gst_rate,
	gst_amount,
	total_amount,
	website_order_status,
):
	
	
	if not order_by or not order_no or not website_order_status:
		frappe.throw("Customer and Order Number are required.")


	order = frappe.db.get_values(
		"Hns Integration Website Ecomp",
		{"order_no": order_no,"item": item},
		["name"],
		as_dict=True,
	)
	print("Line 50:",order)

	if not order:
		date = getdate(order_date)	
		
		doc = frappe.new_doc("Hns Integration Website Ecomp")			
		doc.order_address = order_address
		doc.order_date = date
		doc.order_no = order_no
		doc.order_type = order_type
		doc.order_by = order_by
		doc.state_name = state_name
		doc.email = email
		doc.gstin = gstin
		doc.item = item
		doc.item_name = item_name
		doc.quantity = quantity
		doc.rate = rate
		doc.gross_amount = gross_amount
		doc.discount = discount
		doc.discount_amount = discount_amount
		doc.taxable_amount = taxable_amount
		doc.gst_rate = gst_rate
		doc.gst_amount = gst_amount
		doc.total_amount = total_amount
		doc.website_order_status =website_order_status

		doc.insert()

		return {"status": "True","Data":doc}
	else:
		return {"status": "False","reason": "Order Number and Item alredy exists ", "Order Number ": order_no,"Item ":item}


@frappe.whitelist()
def add_address(
	address_title,
	address_line1,
	address_line2,
	city,
	state,
	country,
	pincode,
	gstin,
	email_id,
):
	if not email_id:
		return {"status": "False","reason": "Email Account is Mendetory."}

	if not address_title or not address_line1 or not country:
		return {"status": "False","reason": "Required Fields : Address Title, Address Lines, Country"}

	address = frappe.db.get_values(
		"Address",
		{"email_id": email_id},
		["name"],
		as_dict=True,
	)

	if not address:

		doc = frappe.new_doc("Address")
		doc.address_title = address_title
		doc.address_type = "Billing"
		doc.address_line1 = address_line1
		doc.address_line2 = address_line2
		doc.city = city
		doc.state = state
		if not state:
			doc.tax_category = ""
		elif state == "Gujarat":
			doc.tax_category = "In-State"
		elif state != "Gujarat":
			doc.tax_category = "Out-State"
		doc.country = country
		doc.pincode = pincode
		doc.gstin = gstin
		if country == "India" and gstin:
			doc.gst_category = "Registered Regular"
		elif country == "India" and not gstin:
			doc.gst_category = "Unregistered"
		elif country != "India":
			doc.gst_category = "Overseas"
		doc.email_id = email_id

		doc.insert()

		child_doc = frappe.new_doc("Dynamic Link")
		child_doc.parent = doc.name
		child_doc.parentfield = "links"
		child_doc.parenttype = "Address"
		child_doc.link_doctype = "Customer"
		child_doc.link_name = "CB00073"

		child_doc.insert()

		return {"status": "True","Data":doc}

	else:
		# return {"status": "False","reason": "Address alredy exists for Email Account {0}".format(email_id)}

		address = frappe.get_doc("Address",{"email_id": email_id})

		if address.address_title != address_title:
			address.address_title = address_title

		if address.address_line1 != address_line1:
			address.address_line1 = address_line1
		
		if address.address_line2 != address_line2:
			address.address_line2 = address_line2

		if address.city != city:
			address.city = city

		if address.state != state:
			address.state = state
		
		if address.country != country:
			address.country = country

		if address.pincode != pincode:
			address.pincode = pincode

		if address.gstin != gstin:
			address.gstin = gstin

		if not state:
			address.tax_category = ""
		elif state == "Gujarat":
			address.tax_category = "In-State"
		elif state != "Gujarat":
			address.tax_category = "Out-State"		
		
		
		if country == "India" and gstin:
			address.gst_category = "Registered Regular"
		elif country == "India" and not gstin:
			address.gst_category = "Unregistered"
		elif country != "India":
			address.gst_category = "Overseas"

		address.save()

		return {"status": "True","Data":address}

@frappe.whitelist()
def add_contact(
	first_name,
	middle_name,
	last_name,
	mobile_no,
	email_id,
):
	if not mobile_no:
		return {"status": "False","reason": "Phone Number is Mendetory."}

	if not email_id:
		return {"status": "False","reason": "Email Account is Mendetory."}

	if not first_name:
		return {"status": "False","reason": "Required Fields Missing First Name"}

	contact = frappe.db.get_values(
		"Contact Phone",
		{"phone": mobile_no},
		["name"],
		as_dict=True,
	)

	if not contact:
		
		address = frappe.get_doc(
			"Address",
			{"email_id": email_id}
		)
		if not address:
			return {"status": "False","reason": "Address Data Missing for Email Account.".format(email_id)}

		doc = frappe.new_doc("Contact")
		doc.first_name = first_name
		doc.middle_name = middle_name
		doc.last_name = last_name
		doc.address = address.name
		doc.mobile_no = mobile_no
		doc.email_id = email_id

		doc.insert()

		child_doc = frappe.new_doc("Dynamic Link")
		child_doc.parent = doc.name
		child_doc.parentfield = "links"
		child_doc.parenttype = "Contact"
		child_doc.link_doctype = "Customer"
		child_doc.link_name = "CB00073"

		child_doc.insert()

		phone = frappe.new_doc("Contact Phone")
		phone.parent = doc.name
		phone.parentfield = "phone_nos"
		phone.parenttype = "Contact"
		phone.phone = mobile_no
		phone.is_primary_mobile_no = 1
		phone.insert()

		email = frappe.new_doc("Contact Email")
		email.parent = doc.name
		email.parentfield = "email_ids"
		email.parenttype = "Contact"
		email.email_id = email_id
		email.is_primary = 1

		email.insert()

		return {"status": "True","Data":doc}

	else:		
		# return {"status": "False","reason": "Contact alredy exists for Mobile No {0}".format(mobile_no)}

		contact_phone = frappe.get_doc("Contact Phone",{"phone": mobile_no})
		contact = frappe.get_doc("Contact",{"name": contact_phone.parent})
		print("Line 269:",email_id)
		address = frappe.db.get_values(
			"Address",
			{"email_id": email_id},
			["name"]
		)		
		if not address:
			return {"status": "False","reason": "Address Data Missing for Email Account.".format(email_id)}

		if contact.first_name != first_name:
			contact.first_name = first_name

		if contact.middle_name != middle_name:
			contact.middle_name = middle_name

		if contact.last_name != last_name:
			contact.last_name = last_name

		if contact.email_id != email_id:
			contact.email_id = email_id

		if contact.address != address:
			contact.address = address

		contact.save()

		phone = frappe.get_doc("Contact Phone",{"parent": contact.name})

		if phone.phone != mobile_no:
			phone.phone = mobile_no		

		phone.save()

		email = frappe.get_doc("Contact Email",{"parent": contact.name})

		if email.email_id != email_id:
			email.email_id = email_id		

		email.save()

		return {"status": "True","Data":contact}