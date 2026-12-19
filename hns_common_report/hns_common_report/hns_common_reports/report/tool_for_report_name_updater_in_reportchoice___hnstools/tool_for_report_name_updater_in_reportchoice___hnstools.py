# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
#============================================================
# 16 jun 26
# STANDARD report created
# Version 01 Jun 26
# Developmente started
#============================================================
###----------------------------------------------------------
import frappe
import frappe.utils
from frappe.core.doctype.report import report 
report_columns = None
report_data  = None
report_header = 'Ledger '
chart = None
report_card_summary = None
from hns_common_report.utils.report import hns_common_report as hns

def execute(filters=None):

	report_name = "Tool for report name updater in ReportChoice - HnsTools"
	report_columns = None
	report_data = None
	report_header = 'Tool for report name updater in ReportChoice - HnsTools'
	report_graph = None
	report_card_summary= None
	###----------------------------------------------------------
	global api_token, headers,dev_api_urlm_filt , hns_numeric,cstr,mbold_on,mbold_off,create_cols,create_pivot_header_cols
	#---
	mselect_newreport_name = '' if filters.select_newreport_name == None else filters.select_newreport_name
	mselect_newreport_name = ", ".join([f"'{code}'" for code in mselect_newreport_name])
	whr_newreport_name =  f" and  new_name in ({mselect_newreport_name}) " if mselect_newreport_name else ""

	sql = f" Select * from `tabHns Old and New Report Name Link Reference` where 1=1 {whr_newreport_name} "

	#frappe.msgprint(msg=f" tmp : {sql} ",title='debug ' ) 
	sql_data = frappe.db.sql(sql,as_dict=1);

	# print(sql_data)

	for row in sql_data :
		mo_name = row.get('old_name')
		mn_name = row.get('new_name')
		if filters.data_update == 1 :
			frappe.db.set_value("Hns System Performance Log",{'report_name': mo_name},'report_name',mn_name)
	#       frappe.db.commit()

		sql_a = f" select * from `tabHns Report Choice Details` where 1=1 and report_name = '{mo_name}' "
		
		sql_data_a = frappe.db.sql(sql_a,as_dict=1);

		if sql_data_a :
			for row_a in sql_data_a :
				m_id = row_a.get('report_id')

				if row_a.get('report_name') == mo_name :
					m_id = m_id.replace(mo_name,mn_name)
					if filters.data_update == 1 :
						frappe.db.set_value("Hns Report Choice Details",{'report_name': mo_name},'report_name',mn_name)
						frappe.db.set_value("Hns Report Choice Details",{'report_name': mo_name},'report_id',m_id)
						frappe.db.commit()   




	col_string = []
	col_string = col_string+hns.set_df_column("old_name","Old Report Name","Data",'left',350)
	col_string =col_string+ hns.set_df_column("new_name","New Report Name","Link",'left',350,0,"Report")

	#frappe.msgprint(msg=f" tmp : {col_string} ",title='debug ' ) 

	data = col_string,sql_data









	
	return data
