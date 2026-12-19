# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt
#============================================================
# 05 may 25
# Updated to Standard
# Version : 23 Jul
# In SQL query for large size of script was 
#failing to filter the text, so updatd the 
#filtering script to Python script
#--------------------------
# Version : 14 jun 24 : 
# To search any test in any Doctype(table) with dynamic selecrtions for:
# - Doctype
# - Field 
# - Text 
# - Having diect link to access the Doctype  and Record.
#============================================================
###----------------------------------------------------------
# import frappe
import frappe
import frappe.utils
from hns_common_report.utils.report import hns_common_report as hns
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter
import re
#=============================================================================================

def execute(filters=None):

	report_name = "Tool to Search Text in any Field - HnsTool"
	report_columns = None
	report_data = None
	report_header = 'Tool to Search Text in any Field - HnsTool'
	report_graph = None
	report_card_summary= None
	###----------------------------------------------------------
	global api_token, headers,dev_api_urlm_filt , hns_numeric,cstr,mbold_on,mbold_off,create_cols,create_pivot_header_cols
	#---
	def create_cols(fld_name,fld_label,fld_type,align,width,precision=2,fld_opt='{}') :
		tmp_columns = [
			{
				'fieldname': fld_name,
				'label': (fld_label),
				'fieldtype': fld_type,
				'align': align,
				'width': width,
				'options': fld_opt,            
				'precision': precision
			},
		]
		return tmp_columns
	###======================================================================================
	user_select_doctype = '' if filters.select_doctype == None else filters.select_doctype
	user_select_field = '' if filters.select_field == None else filters.select_field
	user_select_text ='' if filters.select_text == None else filters.select_text

	script_formatting = f" user_select_field "

	where_text ='' if user_select_text == None else f" and {user_select_field} like  '%{user_select_text}%'    "

	where_cond=""
	if filters.select_doctype == 'Report' :
		where_cond = f" and disabled != 1 "
	else :
		where_cond = ''
		
	sql=f" select name, ifnull({user_select_field},'') script from `tab{user_select_doctype}` where 1=1 "+where_cond+f" and {user_select_field} is not null "

	###data_sql = frappe.db.sql(sql,as_dict=True);
	#========================== START PERFORMANCE LOG 
	# log_report_header = report_name
	# mfilt_user = '' if filters.filt_user == None else filters.filt_user
	# msession_id = frappe.utils.nowtime()[0:5]
	# muser_name = frappe.session.user
	# #where_cond = user_cond+except_cond
	# mstart_time = frappe.utils.now()
	# log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": user_select_doctype,\
	# 										"session_milestone":"00-Start","remark":"period dates thru api","filter_condition":"",\
	# 										"session_id":msession_id,"user_name":muser_name})
	# log_data.insert()
	# frappe.db.commit() 
	#========================== END  PERFORMANCE LOG 	
	###frappe.msgprint(msg=f" data_dict = {sql} ",title='debug ' ) 

	#START New Modification : 23/07/2024 ===========================================================
	data_dict=frappe.db.sql(sql,as_dict=True);
	###frappe.msgprint(msg=f" data_dict = {data_dict} ",title='debug ' ) 

	report_data = []
	for row in data_dict :
		if user_select_text in row.get('script') :
			report_data.append({'name':row.get('name')})
			


	column_dict=[]
	column_dict = column_dict + create_cols("name","Name(ID) having the String","Link",'left',500,0,user_select_doctype)
	#column_dict = column_dict + create_cols(user_select_field,"Selected Field View","Text",'left',500,0,user_select_doctype)
	report_columns = column_dict

	data = report_columns ,report_data  ,report_header  ,report_graph , report_card_summary

	#------------ START PERFORMANCE LOG : at Bottom

	# mfilt_period = user_select_field + ' / ' + user_select_text
	# mend_time = frappe.utils.now()
	# mtime_in_seconds = frappe.utils.time_diff_in_seconds(mend_time,mstart_time)
	# log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": user_select_doctype ,\
	# 														"session_milestone":"99-End","remark":"period dates thru api","filter_condition":mfilt_period,\
	# 														"session_id":msession_id,"user_name":muser_name,"time_secs":mtime_in_seconds})
	# log_data.insert()
	# frappe.db.commit() 
	#------------ 

	return data
