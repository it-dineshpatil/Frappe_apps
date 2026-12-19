# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class MachineBreakdown(Document):
	pass
	###### 11-02-2026 : Nisha : Discuss with Deepak sir and Ashish Sir Comment this Code
	# def validate(self):
	# 	if self.machine and self.date:
	# 		# "shift":self.shift,
	# 		if frappe.db.exists("Machine Breakdown", {"machine":self.machine, "date":self.date, "name":["Not In",self.name]}):
	# 			frappe.throw("Duplicate Record.")

