# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

from hns_common_report.utils.utils import auto_disable

import frappe

def execute(filters=None):
	columns, data = [], []

	mfilt_fcheck = filters.get("fcheck")
	if mfilt_fcheck == 1:

		update_query_flag = False
		status = 0
		conditions = " and 1=1"
		mfilt_mode = filters.get("mode")
		msg_mode =''
		if mfilt_mode == "Enable Hns user":
			update_query_flag = True
			status = 1
			conditions = conditions + " and enabled = 0"
			msg_mode = "Enabled"
			
		elif mfilt_mode == "Disable Hns User":
			update_query_flag = True
			status = 0
			conditions = conditions + " and enabled = 1"
			msg_mode = "Disabled"
			
		
		elif mfilt_mode == "Test Site Setup":
			# email_account = frappe.db.get_all("Email Account", or_filters={"default_outgoing": 1, "default_incoming": 1}, fields=["name","enable_incoming","default_incoming","enable_outgoing","default_outgoing"])
			# frappe.db.set_single_value("GST Settings","sandbox_mode", 1)
			# frappe.db.set_single_value("Google Drive", "enable", 0)
			# frappe.db.commit()
			# data = []
			# if email_account:
			# 	for email in email_account:
			# 		if email["enable_incoming"] == 0 and email["default_incoming"] == 0 and email["enable_outgoing"] == 0 and email["default_outgoing"] == 0:
			# 			continue
			# 		frappe.db.set_value("Email Account", email["name"], {"enable_incoming": 0,"default_incoming": 0,"enable_outgoing": 0,"default_outgoing": 0})
			# 	frappe.db.commit()
			# frappe.msgprint("Validate HSN/SAC Code in Sales Items and Transactions Enabled In GST Setting And Email Account Disabled successfully")
			auto_disable()
		else:
			frappe.throw("Please Select Mode")
		
		if update_query_flag:
			update_query = f"""UPDATE `tabUser`
								SET enabled = {status}								
								where (name like 'hns.%' or name like 'erp.%' or name like 'hardnsoft.%')
								{conditions}
							"""
			frappe.db.sql(update_query)
			frappe.db.commit()
			frappe.msgprint(f"Hns User {msg_mode} successfully")
			
	return columns, data
