# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 07 May 26
# Bug rectied in field selection
# Filter added
# ver 20 Apr 26
# Implemented
#==========================================
###----------------------------------------------------------
import frappe
import frappe.utils
from hns_common_report.utils.report import hns_common_report as hns
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter
import re
#=============================================================================================
def execute(filters=None):
	
	#Tool to Update Field Within Self - HnsTools
	#frappe.throw(msg=f" chk-000:  {filters}      ",title='Debug !!! ' )    

	report_columns = None
	report_data  = None
	report_header = 'Tool to Update Field Within Self - HnsTools'
	mreport_name = 'Tool to Update Field Within Self - HnsTools'
	report_name = mreport_name
	chart = None
	report_card_summary = None

	if filters.filt_pass == hns.spl_pass() :
    
		mdoctype_1 = '' if filters.doctype_1 == None else filters.doctype_1
		mdoctype_1_fields = '' if filters.doctype_1_fields == None else filters.doctype_1_fields
		mold_value = '' if filters.old_value == None else filters.old_value
		mnew_value_existing = '' if filters.new_value_existing == None else filters.new_value_existing
		mnew_value = '' if filters.new_value == None else filters.new_value
		mnew_value_user_defined = '' if filters.new_value_user_defined == None else filters.new_value_user_defined
		mupdate = 0 if filters.filt_update == None else filters.filt_update

		mupdate_where_condition = "" if filters.update_where_condition == None else filters.update_where_condition
		mwhere_condition = f" {mupdate_where_condition} " if mupdate_where_condition else ""

		###	frappe.msgprint(msg=f" chk-000:  {mold_value}      ",title='Debug !!! ' )

		if (mnew_value_user_defined=='' or mnew_value_user_defined==None) and (mnew_value=='' or mnew_value==None) :
			frappe.msgprint(msg=f" Please Provide either New Value or New User Defined value...  {mnew_value_user_defined,mnew_value}    ",title='Debug !!! ' )

		#mfilt_company = '' if filters.filt_company == None else filters.filt_company
		#mfilt_company = ", ".join([f'"{code}"' for code in mfilt_company])
		#where_company = f" and a.company in ({mfilt_company}) "  if mfilt_company else ""

		if mnew_value :
			new_value = mnew_value
		else :
			new_value = mnew_value_user_defined

		if mold_value :
			mov = f" and {mdoctype_1_fields} = '{mold_value}' "
		else :
			mov = f" and ({mdoctype_1_fields} is null or {mdoctype_1_fields} = '' ) "

		sql = f" select name,'{mdoctype_1_fields}'  field_to_update,'{mold_value}' old_value, '{new_value}' new_value \
					from `tab"+mdoctype_1+f"` \
					where  1=1 {mov} {mwhere_condition} " 


		###frappe.msgprint(msg=f" chk-000:  {sql}      ",title='Debug !!! ' )
		det_report_data = frappe.db.sql(sql, as_dict=True);
		###frappe.msgprint(msg=f" chk-000:  {det_report_data}      ",title='Debug !!! ' )

		hns.show_report_query(report_name,sql)


		report_data = det_report_data


		col_string = []
		col_string = col_string+hns.set_df_column("name","Doc.ID.","Data",'left',150)
		col_string = col_string+hns.set_df_column("field_to_update","Field To Update","Data",'left',150)
		col_string = col_string+hns.set_df_column("old_value","Old Value","Data",'left',150)
		col_string = col_string+hns.set_df_column("new_value","New Value","Data",'left',150)

		#result = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
		###data = result[0],result[1]


		data = col_string,report_data
			
		###frappe.msgprint(msg=f" chk-000:  {len(report_data)}      ",title='Debug !!! ' )    
		#--- Data Update ---------------------------------------------------------------------------------------------

		if mupdate == 1 :
			for row in report_data :
				frappe.db.set_value(mdoctype_1, row.get('name'), mdoctype_1_fields, new_value)
				frappe.db.commit()
				
				
				
				
				
				
				
		return  data

	else :
		frappe.throw(f"Please enter correct password...!!!")


