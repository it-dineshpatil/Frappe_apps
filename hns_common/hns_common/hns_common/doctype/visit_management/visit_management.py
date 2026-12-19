# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

# import frappe
import json
import frappe
from datetime import datetime,date
from requests.auth import HTTPBasicAuth
from frappe.model.document import Document
from frappe.utils import getdate
import requests
from frappe.utils.file_manager import save_file
import base64

class VisitManagement(Document):
	pass

@frappe.whitelist()
def add_visit_management(	
	employee_code,	
	time,
	mode,
	is_new_party,
	party,
	new_party_name,
	call_category,
	meeting_notes,
	lattitude,
	longitude,
	image_name="",
	encoded_file_data="",
	face_recongnized="False",
	face_id="",
	employee_fieldname="name",
):
	
	
	if not employee_code or not time:
		frappe.throw(("'Employee_field_value' and 'time stamp' are required."))

	employee = frappe.db.get_values(
		"Employee",
		{employee_fieldname: employee_code},
		["name", "employee_name"],
		as_dict=True,
	)

	if party and islower(is_new_party) == "false":
		customer = frappe.db.get_values(
			"Customer",
			{"customer_name": party},
			["name", "customer_name"],
			as_dict=True,
		)


	if image_name:
		decoded_data = base64.b64decode(encoded_file_data)		
		file_data = frappe.utils.file_manager.save_file(image_name, decoded_data,"Visit Management","vvv", "Home")		

	if employee:
		employee = employee[0]
	else:
		frappe.throw(
			("No Employee found for the given employee field value. '{}': {}").format(
				employee_fieldname, employee_code
			)
		)	

	if customer:
		customer = customer[0]
	else:
		frappe.throw(
			("No Customer found for the given Party field value. '{}': {}").format(party)						
		)

	
	date = getdate(time)
	party = ""
	if party and islower(is_new_party) == "false":
		party = customer.name

	
	doc = frappe.new_doc("Visit Management")	
	doc.employee_code = employee.name
	doc.employee_name = employee.employee_name
	doc.date = date
	doc.time = time
	doc.mode = mode
	doc.new_party = is_new_party
	doc.party = party
	doc.new_party_name = new_party_name
	doc.call_category = call_category
	doc.meeting_notes = meeting_notes
	doc.lattitude = lattitude
	doc.longitude = longitude
	if image_name:
		doc.image_url = file_data.file_url
	doc.face_recongnized = face_recongnized
	doc.face_id = face_id

	doc.insert()
		
	if image_name:
		if file_data.name:			
			
			img_url = frappe.db.get_values(
				"File",
				{"file_url": file_data.file_url},
				["name"],
				as_dict=True,
			)			
			if img_url:
				img_url = img_url[0]							
				file_doc = frappe.get_doc("File", img_url.name)
				file_doc.file_name = image_name
				file_doc.attached_to_name = doc.name
				file_doc.save()	

	return doc
		
