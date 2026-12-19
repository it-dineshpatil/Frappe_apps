# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

import os

import frappe
from frappe.model.document import Document
from frappe.modules.utils import get_module_app
from frappe.modules import get_module_path, scrub



class HnsReportDelete(Document):
    
	@frappe.whitelist()
	def before_save(self):
		report_Del_ = self.get_check_report()
		if not report_Del_:
			frappe.throw(
				f"<b>${self.report}</b> is a Standard Report.<br> Its query file still exists in the system and cannot be modified or deleted."
			)
  
    
	@frappe.whitelist()
	def get_check_report(self):
		if frappe.db.exists("Report",self.report):
			report_doc = frappe.get_doc("Report", self.report)
			app_name = report_doc.module
			module_path = get_module_path(app_name)
			report_file_path = os.path.join(module_path, "report", scrub(self.report))

			if report_doc.is_standard == "No":
				return True
			else:
				if os.path.exists(report_file_path):
					return False
				else:
					return True

	@frappe.whitelist()
	def report_delete(self):
		savepoint = "hns_report_delete"
		try:
			frappe.db.savepoint(savepoint)
			report_Del_ = self.get_check_report()
			if not report_Del_:
				return False
			else:
				if frappe.db.exists('Hns Report Choice Details', {"report_name":self.report}):
					report_doc_choice_entries = frappe.get_all('Hns Report Choice Details', {"report_name":self.report},pluck="name")
					for name in report_doc_choice_entries:
						frappe.delete_doc("Hns Report Choice Details",name,force=True)
      
				if frappe.db.exists('Hns Report Setting', {"report":self.report}):
					report_doc_setting_entries = frappe.get_all('Hns Report Setting', {"report":self.report},pluck="name")
					for name in report_doc_setting_entries:
						frappe.delete_doc("Hns Report Setting",name,force=True)
                
				report_doc = frappe.get_doc("Report", self.report)
				report_doc.delete(force=True)
				return True

		except Exception as e:
			frappe.db.rollback(save_point=savepoint)
			frappe.log_error(message=str(e), title=f"Hns Report Delete:{self.name}")
			frappe.db.set_value("Hns Report Delete",self.name,"status","Failed")
			frappe.db.set_value("Hns Report Delete",self.name,"error",str(e))
			return False
 
@frappe.whitelist()
def bulk_report_delete(report_list):
	# print("line 62",report_list)
	repo_list = report_list.split(",")
	# print("line 64",repo_list)
	savepoint = "hns_bulk_report_delete"
	try:
		frappe.db.savepoint(savepoint)
		reports_to_delete = frappe.get_all("Hns Report Delete", filters={"status": ("in", ["Pending","Failed"]), "name": ("in", repo_list)}, pluck="name")
		# print("line 50",reports_to_delete)
		for report in reports_to_delete:
			if frappe.db.exists("Hns Report Delete",report):
				report_doc = frappe.get_doc("Hns Report Delete", report)
				# print("line 54",report_doc)

				rep_del_flag = report_doc.report_delete()
				# print("line 60",rep_del_flag)
				if rep_del_flag:
					report_doc.db_set("status", "Success")
					report_doc.db_set("deleted_by", frappe.session.user)
					report_doc.db_set("error", "")
	except Exception as e:
		frappe.db.rollback(save_point=savepoint)
		frappe.log_error(message=str(e), title="Bulk Hns Report Delete Failed")   