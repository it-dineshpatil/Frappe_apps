# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import json
import frappe
from tenacity import retry, retry_if_exception_type, stop_after_attempt
from frappe.utils import cstr
from frappe.model.document import Document

class HnsSystemPerformanceLog(Document):	
    
	# end: auto-generated types
	@staticmethod
	def clear_old_logs(days=365):
		from frappe.query_builder import Interval
		from frappe.query_builder.functions import Now

		table = frappe.qb.DocType("Hns System Performance Log")
		frappe.db.delete(table, filters=(table.modified < (Now() - Interval(days=days))))


@frappe.whitelist()
def make_sys_performance_log(
	report_name=None,
	filters=None,	
	time_in_secs=0,
	total_entries=0
):
	_make_sys_performance_log(
		report_name,
		filters,
		time_in_secs,
		total_entries
	)


@frappe.write_only()
@retry(
	stop=stop_after_attempt(3),
	retry=retry_if_exception_type(frappe.DuplicateEntryError),
	reraise=True,
)
def _make_sys_performance_log(	
	report_name=None,
	filters=None,	
	time_in_secs=0,
	total_entries=0
):
	user = frappe.session.user
	in_request = frappe.request and frappe.request.method == "GET"
	# print("line 50",filters)
	if isinstance(filters, str):
		filters = json.loads(filters)
	from_date = filters.get("filt_fdat") or filters.get("from_date") or filters.get("f_date") 
	# print("From Date:", from_date)
	to_date = filters.get("filt_tdat") or filters.get("to_date") or filters.get("t_date")
	report_selected = filters.get("filt_repo_choice")
	# print("To Date:", to_date)
	access_log = frappe.get_doc(
		{
			"doctype": "Hns System Performance Log",
			"user_name": user,
			"report_name": report_name,
			"filter_condition": cstr(filters) or None,
			"time_in_secs": time_in_secs,
			"session_milestone":"00-Start",
			"total_row":total_entries,
			"from_date": from_date or None,
			"to_date": to_date or None,
			"report_selected":report_selected or None
	
		}
	)

	if frappe.flags.read_only:
		access_log.deferred_insert()
		return
	else:
		access_log.db_insert()

	# `frappe.db.commit` added because insert doesnt `commit` when called in GET requests like `printview`
	# dont commit in test mode. It must be tempting to put this block along with the in_request in the
	# whitelisted method...yeah, don't do it. That part would be executed possibly on a read only DB conn
	if not frappe.flags.in_test or in_request:
		frappe.db.commit()
