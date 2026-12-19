# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 20 Apr 26
# Implemented
#==========================================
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
	
	report_columns = None
	report_data  = None
	report_header = 'Script Tool to Update Field Within Self - HnsTools'
	mreport_name = 'Script Tool to Update Field Within Self - HnsTools'
	report_name = mreport_name
	chart = None
	report_card_summary = None

	if filters.filt_pass == hns.spl_pass() :
		mdoctype_1 = '' if filters.doctype_1 == None else filters.doctype_1
		mdoctype_1_fields = '' if filters.doctype_1_fields == None else filters.doctype_1_fields
		mlink_field = '' if filters.doctype_2_fields == None else filters.doctype_2_fields
		mmaster_doctype = '' if filters.master_doctype == None else filters.master_doctype
		mmaster_doctype_fields = '' if filters.master_doctype_fields == None else filters.master_doctype_fields
		mover_write_existing = 0 if filters.over_write_existing == None else filters.over_write_existing
		mupdate_where_condition = '' if filters.update_where_condition == None else filters.update_where_condition
		mfilt_update = 0 if filters.filt_update == None else filters.filt_update


		###frappe.msgprint(msg=f" chk-000:  {mdoctype_1,mdoctype_1_fields,mlink_field,mmaster_doctype,mmaster_doctype_fields}      ",title='Debug !!! ' )   


		#if (mnew_value_user_defined=='' or mnew_value_user_defined==None) and (mnew_value=='' or mnew_value==None) :
		#    frappe.msgprint(msg=f" Please Provide either New Value or New User Defined value...  {mnew_value_user_defined,mnew_value}    ",title='Debug !!! ' )

		#mfilt_company = '' if filters.filt_company == None else filters.filt_company
		#mfilt_company = ", ".join([f'"{code}"' for code in mfilt_company])
		#where_company = f" and a.company in ({mfilt_company}) "  if mfilt_company else ""

		if mover_write_existing :
			mwhere = f" "
		else :
			mwhere = f" and (a.{mdoctype_1_fields} is null  or a.{mdoctype_1_fields} = '') "


		sql = f" select a.name,'{mdoctype_1_fields}'  field_to_update,ifnull(a.{mdoctype_1_fields},'') current_value,b.{mmaster_doctype_fields} new_value  \
					from `tab"+mdoctype_1+f"` a\
					left join `tab"+mmaster_doctype+f"` b on a.{mlink_field} = b.name\
					where 1=1 {mwhere} {mupdate_where_condition} " 


		###  frappe.msgprint(msg=f" chk-000:  {sql}      ",title='Debug !!! ' )
		det_report_data = frappe.db.sql(sql, as_dict=True);
		###frappe.msgprint(msg=f" chk-000:  {det_report_data}      ",title='Debug !!! ' )

		hns.show_report_query(report_name,sql)


		report_data = det_report_data


		col_string = []
		col_string = col_string+hns.set_df_column("name","Doc.ID.","Data",'left',150)
		col_string = col_string+hns.set_df_column("field_to_update","Field To Update","Data",'left',150)
		col_string = col_string+hns.set_df_column("current_value","Current Value","Data",'left',150)
		col_string = col_string+hns.set_df_column("new_value","New Value","Data",'left',150)

		#result = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
		###data = result[0],result[1]


		data = col_string,report_data
			
		##frappe.msgprint(msg=f" chk-000:  {len(report_data)}      ",title='Debug !!! ' )    
		#--- Data Update ---------------------------------------------------------------------------------------------

		if mfilt_update == 1 :
			for row in report_data :
				frappe.db.set_value(mdoctype_1, row.get('name'), mdoctype_1_fields, row.get('new_value'))
				frappe.db.commit() 
	
		return  data
	else :
		frappe.throw(f"Please enter correct password...!!!")