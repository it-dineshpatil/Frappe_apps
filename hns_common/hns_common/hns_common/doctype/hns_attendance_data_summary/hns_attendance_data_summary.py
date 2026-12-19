# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from datetime import timedelta

class HNSAttendanceDataSummary(Document):
	pass
	@frappe.whitelist()
	def validate(self):
		flag = 0
		if self.visit_type == "Sales":
			if self.project:
				flag = 1
			elif self.customer_name:
				flag = 1

			if flag == 0:	
				frappe.throw("Enter Customer Name either Project.")
		
	@frappe.whitelist()
	def before_save(self):
		pass

@frappe.whitelist()
def add_attendance_data_for_in(
	employee_name,
	attendance_date,
	visit_type,
	customer_name,
	lead_name,
	time1,
	project,
):
	doc = frappe.new_doc("HNS Attendance Data Summary")
	doc.employee_name = employee_name
	doc.attendance_date = attendance_date
	doc.visit_type = visit_type
	doc.customer_name = customer_name
	doc.lead_name = lead_name
	doc.time1 = time1[0:-3] # -4 to -3
	doc.time2 = '00:00:00'
	doc.project = project
	doc.insert(ignore_permissions=True)

	return doc

@frappe.whitelist()
def add_attendance_data_for_out(
	summary_id,
	time2,
	employee_name = "",
	date = "",
	time1 = "",	
):
	doc = frappe.get_doc("HNS Attendance Data Summary", summary_id)
	doc.time2 = time2	
	doc.save(ignore_permissions=True)	
	return doc
