# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

import frappe
from hns_common_report.utils.report import hns_common_report as hns


def execute(filters=None):
	mfilt_doc_status = "" if filters.filt_report_status == None else filters.filt_report_status

	if mfilt_doc_status:
		where_doc_status = f" and status = '{mfilt_doc_status}'  "  if mfilt_doc_status else ""
	else : 
		where_doc_status = ""

	sql_query = f"""
		SELECT
			r1.name,r1.report,r1.status
		FROM `tabHns Report Delete` r1
		WHERE 1=1
	""" + where_doc_status
	
	det_report_data = frappe.db.sql(sql_query, as_dict=True)

	report_data = det_report_data


	col_string = []
	col_string =col_string + hns.set_df_column("report", "Report Name", "Link", "left", 500,0,"Report",1)
	col_string =col_string + hns.set_df_column("status", "Report Status", "Data", "left", 100,0,"",1)
	col_string =col_string + hns.set_df_column("name", "Report ID", "Link", "left", 100,0,'Hns Report Delete',0)

	result  = hns.gen_report(report_data,"Hns Report Delete Utility","Delete Report List",col_string)
	data = result
	return data
