# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 09 Dec 25
# external doctype join function added
# ver 04 sep 25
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

	mreport_name ='Un-wanted Report List - DynaRep'
	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None

	mcompany = filters.company
	msite_url= frappe.utils.get_url()
	#mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	#mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat

	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice

	mfilter_selection = 0 if filters.filter_selection == None else filters.filter_selection

	mfilt = ""
	if mfilter_selection == 1 :
		mfilt = " and a.name like '% script %'  or a.name like '% bak %'  or a.name like '% bakup %' \
						or a.name like '% tmp %'  or a.name like '% temp %' or a.name like '% test %' " 
	else :
		mfilt = ""
						
	#mfilt_root_type = '' if filters.filt_root_type == None else filters.filt_root_type
	#mfilt_root_type = ", ".join([f"'{code}'" for code in mfilt_root_type])
	#where_root_type = f" and a.root_type in ({mfilt_root_type}) "  if mfilt_root_type else ""

	###frappe.msgprint(msg=f"data-00 = {where_other}|{mfilt_custom_hns_dim_sales_order} |{where_hns_dim_sales_order}  ",title='debug' )


	# ... (previous code remains unchanged) date_format(a.transaction_date,'%d-%b-%y')



	#========================== START PERFORMANCE LOG 
	# log_report_header = report_name
	# mfilt_user = '' if filters.filt_user == None else filters.filt_user
	# msession_id = frappe.utils.nowtime()[0:5]
	# muser_name = frappe.session.user
	# #where_cond = user_cond+except_cond
	# mstart_time = frappe.utils.now()
	# log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": mfilt_repo_choice,\
	# 										"session_milestone":"00-Start","remark":"period dates thru api","filter_condition":"",\
	# 										"session_id":msession_id,"user_name":muser_name})
	# log_data.insert()
	# frappe.db.commit() 
	#========================== END  PERFORMANCE LOG 

	sql_report_data = None

	sql_report_data =f" select a.name, a.report_name, a.creation, a.owner, a.report_type, date(a.modified) modified, a.modified_by, a.module, \
						a.report_type from `tabReport` a " \
                    	+hns.add_join_table(filters.filt_repo_choice)+ f" \
						where 1=1 "+mfilt+  \
						hns.set_preset_filters(filters.filt_repo_choice)
							
	sql_data=sql_report_data
		
	###frappe.msgprint(msg=f"data-11 = {sql_data}",title='debug' )
	det_report_data = frappe.db.sql(sql_data, as_dict=True);
	###frappe.msgprint(msg=f"data-58 = {det_report_data}",title='debug' )
	hns.show_report_query(report_name,sql_data)

	for row in det_report_data :
		if msite_url :
			row.update({'site_url':msite_url})
			row.update({'company':mcompany})
			
	report_data = det_report_data

	###frappe.msgprint(msg=f"data-58 = {report_data}",title='debug' )

	col_string = []
	if mfilt_repo_choice == 'Report List' :
		col_string = hns.set_df_column("company","Company","Data",'left',100,0,"",0)
		col_string = col_string+hns.set_df_column("name","Report ID","Link",'left',300,0,"Report")
		col_string = col_string+hns.set_df_column("report_name","Report Name","Data",'left',200)
		col_string = col_string+hns.set_df_column("creation","Creation on","Date",'left',100)
		col_string = col_string+hns.set_df_column("owner","Created by","Data",'left',200)
		col_string = col_string+hns.set_df_column("report_type","Report Type","Date",'left',200)
		col_string = col_string+hns.set_df_column("modified","Modified on","Date",'left',100)
		col_string = col_string+hns.set_df_column("modified_by","Modified by ","Data",'left',200)
		col_string = col_string+hns.set_df_column("module","Module","Data",'left',200,)
		col_string = col_string+hns.set_df_column("site_url","Site Url ","Data",'left',200)
	else :
		col_string = []

	col_string = col_string+hns.set_df_column("cnt","Count","Float",'right',110,2,"",0)


	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1

	hns.gen_default_report_choice(col_string,mreport_name,"Report List")

	####frappe.msgprint(msg=f"data-0000 = {mfilt_repo_choice}|{mreport_name}||{report_data}  ",title='debug' )

	#para = hns.get_report_col_list(report_data,mreport_name,filters.filt_repo_choice)
	para = hns.get_report_col_list(report_data,mreport_name,mfilt_repo_choice)

	###frappe.msgprint(msg=f"data-1111 = {report_data}  ",title='debug' )


	#**************************
	#Report Choice Flow control
	#**************************
	if mfilt_repo_choice :
	#---
		if frappe.db.exists("Hns Report Choice Details",{"report_name": mreport_name,"variant": filters.filt_repo_choice,"report_mode":"Pivot"}):
			report_data = hns.gen_pivot_report(report_data,pivot_args = para[3],display_col_list=para[2])			
		
			data = report_data[0],report_data[1]
		else:
			report_data = hns.hns_report_grp_subgrp(para[0],para[1],"","",True)
			data = para[2],report_data  
	#---	
	else :
		frappe.msgprint(msg=f" <b>****</b> = Default Report Choice Generation...<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...",title='Alert...!!! ' ) 
			
			
	mfilt_fdat = mfilt_tdat = frappe.utils.now()
			
	#------------ START PERFORMANCE LOG : at Bottom

	# mfilt_period = mfilt_fdat + ' to ' + mfilt_tdat
	# mend_time = frappe.utils.now()
	# mtime_in_seconds = frappe.utils.time_diff_in_seconds(mend_time,mstart_time)
	# log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": mfilt_repo_choice,\
	# 														"session_milestone":"99-End","remark":"period dates thru api","filter_condition":mfilt_period,\
	# 														"session_id":msession_id,"user_name":muser_name,"time_secs":mtime_in_seconds})
	# log_data.insert()
	# frappe.db.commit() 
	#------------ 




	return  data
