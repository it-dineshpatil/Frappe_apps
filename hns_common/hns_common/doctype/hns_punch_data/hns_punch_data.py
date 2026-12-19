# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import json
import frappe
from datetime import datetime,date
from requests.auth import HTTPBasicAuth
from frappe.model.document import Document
from frappe.utils import getdate
import requests
from frappe.utils.file_manager import save_file
import base64
import datetime


class HnsPunchData(Document):
	pass
	@frappe.whitelist()
	def validate(self):
		flag = 0
		if self.visit_type == "Sales" and self.new_party == "False":
			if self.project:
				flag = 1
			elif self.party:
				flag = 1

			if flag == 0:	
				frappe.throw("Enter Party either Project.")

	@frappe.whitelist()
	def set_location_features(self):

		features = []

		features.append({		
			"type":"Feature",
			"properties":{},
			"geometry":{
				"type":"Point","coordinates":[self.longitude,self.lattitude]
			}
		})


		if not self.location:
			self.location = '{"type":"FeatureCollection","features":[]}'

		location = json.loads(self.location)
		location["features"] = features		

		self.db_set("location", json.dumps(location), commit=True)


		return True

	@frappe.whitelist()
	def data_transfer(self):
		new = frappe.new_doc("Employee Checkin")
		new.employee = self.employee_code
		new.log_type = self.log_type
		new.custom_hns_reason_details = self.meeting_notes
		new.save()

		newname = new.name
		self.db_set("employee_checkin_id",new.name)
		# doc.employee_checkin_id = new.name
		# doc.save()
		# return newname

@frappe.whitelist()
def add_punch_data(	
	summary_id,
	imei,
	virsionNo,
	device,
	otherInfo,
	employee_code,	
	address,
	address_google,
	time,
	log_type,
	visit_type,
	is_new_party,
	party,
	new_party_name,
	project,
	is_new_lead,
	lead,
	new_lead_name,
	email,
	phone,
	call_category,
	meeting_notes,
	lattitude,
	longitude,
	mode,
	source,
	image_name="",
	encoded_file_data="",
	face_recongnized="False",
	face_id="",
	employee_fieldname="name",
):
		
	current_date = frappe.utils.nowdate()
	current_time = frappe.utils.nowtime()
	if not employee_code or not time:
		frappe.throw(("'Employee_field_value' and 'time stamp' are required."))

	employee = frappe.db.get_values(
		"Employee",
		{employee_fieldname: employee_code},
		["name", "employee_name"],
		as_dict=True,
	)

	if image_name:
		decoded_data = base64.b64decode(encoded_file_data)		
		file_data = frappe.utils.file_manager.save_file(image_name, decoded_data,"Hns Punch Data","vvv", "Home")		

	if employee:
		employee = employee[0]
	else:
		return ("No Employee found for the given employee field value. '{}': {}").format(
				employee_fieldname, employee_code
			)
		# frappe.throw(
		# 	("No Employee found for the given employee field value. '{}': {}").format(
		# 		employee_fieldname, employee_code
		# 	)
		# )
	if log_type == 'IN':
		summary_id = summary_id
		# summary_id = summary_id[0:-4]
	date = getdate(time)	
	
	doc = frappe.new_doc("Hns Punch Data")	
	doc.employee_code = employee.name
	doc.employee_name = employee.employee_name
	doc.date = date
	doc.summary_id = summary_id
	doc.or_date = current_date
	doc.address = address
	doc.address_google = address_google
	doc.time = time
	doc.or_time = current_time
	doc.log_type = log_type
	doc.mode = mode
	doc.visit_type = visit_type
	doc.new_party = is_new_party
	doc.party = party
	doc.project = project # new field DP
	doc.new_party_name = new_party_name
	doc.new_lead = is_new_lead
	doc.lead = lead
	doc.new_lead_name = new_lead_name
	doc.call_category = call_category
	doc.meeting_notes = meeting_notes
	doc.lattitude = lattitude
	doc.longitude = longitude
	doc.source = source
	
	if image_name:
		doc.image_url = file_data.file_url

	doc.face_recongnized = face_recongnized
	doc.face_id = face_id
	doc.imei = imei
	doc.virsionno = virsionNo
	doc.device = device
	doc.otherinfo = otherInfo

	doc.insert()

	
	# if is_new_lead == 'True':
	# 	docOfContact = frappe.new_doc('Lead')
	# 	docOfContact.mobile_no = phone
	# 	docOfContact.email_id = email
	# 	docOfContact.lead_name = new_lead_name
	# 	docOfContact.insert()
		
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


@frappe.whitelist()
def create_lead(is_new_lead,phone,email,new_lead_name):
	if is_new_lead == 'True':
		docOfContact = frappe.new_doc('Lead')
		docOfContact.mobile_no = phone
		docOfContact.email_id = email
		docOfContact.lead_name = new_lead_name
		docOfContact.insert()
		return docOfContact
	else:
		return False
		
