# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
import ast
from frappe.query_builder import Interval
from frappe.query_builder.functions import Now
from frappe.utils.background_jobs import get_jobs

class HnsInfoRobotLog(Document):
	@staticmethod
	def clear_old_logs(days=30):
		table = frappe.qb.DocType("Hns Info Robot Log")
		frappe.db.delete(table, filters=(table.modified < (Now() - Interval(days=days))))

def gen_queued_info_robot():
	queued_reports = frappe.get_all(
		"Hns Info Robot Log",
  		filters={"status": "Queued"},
    	fields=["name","hns_info_robot","filter","send_to"],
		order_by="creation asc",
		limit=5
	)
	if queued_reports:
		jobs = get_jobs()
		for report in queued_reports:
			job_name=f"Hns Info Robot Log : {report.name} - {report.hns_info_robot}"		
			if not jobs or job_name not in jobs[frappe.local.site]:
				frappe.enqueue(job_name=job_name,job_id=job_name, method=gen_report, queue="long", report=report)

  
def gen_report(report):	
	auto_email_report = frappe.get_doc("Hns Info Robot", report.hns_info_robot)
	try:
		auto_email_report.filters = ast.literal_eval(report.filter)
		if report.send_to:
			auto_email_report.send(report.send_to,set_dynamic_date_filter=False)
		else:
			auto_email_report.send(set_dynamic_date_filter=False)
		frappe.db.set_value("Hns Info Robot Log",report.name,{"status":"Completed","error":""})
	except Exception:
		frappe.db.set_value("Hns Info Robot Log",report.name,{"status":"Error","error":f"{type(report.filter)}\n{report.filter}\n{frappe.get_traceback()}"})
    
def info_robot_log(name,filter,send_to=""):
    doc = frappe.new_doc("Hns Info Robot Log")
    doc.hns_info_robot = name
    doc.filter = filter
    doc.send_to = send_to
    doc.insert(ignore_permissions=True)
    

@frappe.whitelist()
def clear_info_logs():
	"""Flush all Error Logs"""
	frappe.only_for("System Manager")
	frappe.db.truncate("Hns Info Robot Log")