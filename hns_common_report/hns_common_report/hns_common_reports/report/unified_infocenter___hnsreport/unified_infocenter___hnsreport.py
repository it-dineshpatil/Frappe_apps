# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#============================
# 28 Jan 26
# Latest DynaRep functions incorporated
# Report choice field updated for common log posting
# NOTE: Script report choice and Standard report choice creates conflict 
## so use either Standard or script report repo_choice rest delete
# Note: Unified new Doctype is created in Account module before Implementation must be changed to Hns Common Reports
# NOTE: Do not use table aliase name more than one chareter 
# Note: * marked at end in the section header means it is first time introduced dynamic section.
# Note: If html tags used in any query in hns unified doctype then those entrie must be re-checked after 
## transfer to other site as ther some unwated charectors replace the originals
#============================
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
	#----------------------------------------
	#Basic Veriable fields and default values
	#----------------------------------------
	global hns_trn_link, mstart_time

	report_name = 'Unified Infocenter - HnsReport'
	report_columns = None
	report_data  = None
	report_header = '<b>'+filters.filt_repo_choice+'</b>'
	chart = None
	report_card_summary = None

	mreport_name = report_name
	###=================================================================================================================



	#---------------------------------
	#Filters fields and default values
	#---------------------------------
	mfilt_company = '' if filters.filt_company == None else filters.filt_company
	mfilt_doctype = '' if filters.filt_doctype == None else filters.filt_doctype
	mfilt_value = '' if filters.filt_value == None else filters.filt_value
	mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice
	mfilt_fdat = '01-04-1900' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat = '' if filters.filt_tdat == None else filters.filt_tdat
	mfilt_period = '' if filters.filt_period == None else filters.filt_period
	mperiod = ''
	if mfilt_period and 'FY' not in mfilt_period :
		mperiod = hns.spl_period(mfilt_period)
		mfilt_fdat = mperiod[0]
		mfilt_tdat = mperiod[1]
	else :
		mfilt_fdat = frappe.db.get_value('Hns Period Master',mfilt_period,'from_date')
		mfilt_tdat = frappe.db.get_value('Hns Period Master',mfilt_period,'upto_date')

	mfilt_docstatus = '' if filters.filt_docstatus == None else filters.filt_docstatus 
	where_docstatus= ''
	if mfilt_docstatus == 'Submitted' :
		where_docstatus= f' and z.docstatus = 1 '
	if mfilt_docstatus == 'Draft' :
		where_docstatus= f' and z.docstatus = 0 '   
	if mfilt_docstatus == 'Cancelled' :
		where_docstatus= f' and z.docstatus = 2 ' 
	if mfilt_doctype == 'User' :
		where_docstatus= ''
	if mfilt_doctype == 'Employee' :
		where_docstatus= ''    
		
	###mfilt_is_opening = '' if filters.filt_is_opening == None else filters.filt_is_opening 
	###where_is_opening= f" and z.is_opening = '{mfilt_is_opening}' " if mfilt_is_opening else ""

	###frappe.msgprint(msg=f" Test-000 = {mfilt_docstatus}||{where_docstatus}|{mfilt_tdat}",title='debug ' ) 
	##=========================================================================================================================



	#----------------
	# Log Generation
	#----------------
	###frappe.msgprint(msg=f" Test-000 = { mfilt_doctype,mfilt_value,mfilt_repo_choice}",title='debug ' ) 

	if mfilt_repo_choice :

		#========================== START PERFORMANCE LOG 
		log_report_header = report_name
		mfilt_user = '' if filters.filt_user == None else filters.filt_user
		msession_id = frappe.utils.nowtime()[0:5]
		muser_name = frappe.session.user
		#where_cond = user_cond+except_cond
		mstart_time = frappe.utils.now()
		log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": mfilt_repo_choice,\
												"session_milestone":"00-Start","remark":"period dates thru api","filter_condition":"",\
												"session_id":msession_id,"user_name":muser_name})
		log_data.insert()
		frappe.db.commit() 
		#========================== END  PERFORMANCE LOG 
	##=========================================================================================================================
		


		#-----------------------------------------------------------------
		# SQL dictionery generation Dynamically i.e.for multiple reports.*
		#-----------------------------------------------------------------   
		report_data=[]

		minfo_mode = mfilt_doctype
		mquery_name = mfilt_repo_choice
		mquery_base = frappe.db.get_value('Hns Unified Infocenter Master',{'info_mode':mfilt_doctype,'query_name':mfilt_repo_choice},['query_base'])
		
		mjoin = frappe.db.get_value('Hns Unified Infocenter Master',{'info_mode':mfilt_doctype,'query_name':mfilt_repo_choice},'join_doctype')
		
		mcompany_field = frappe.db.get_value('Hns Unified Infocenter Master',{'info_mode':mfilt_doctype,'query_name':mfilt_repo_choice},['company_field']) 
		mcompany_field = mcompany_field if mcompany_field else "'"+mfilt_company+"'"
		
		mdate_field = frappe.db.get_value('Hns Unified Infocenter Master',{'info_mode':mfilt_doctype,'query_name':mfilt_repo_choice},['date_field'])
		mmain_filter_field = frappe.db.get_value('Hns Unified Infocenter Master',{'info_mode':mfilt_doctype,'query_name':mfilt_repo_choice},['main_filter_field'])
		mwhere =  frappe.db.get_value('Hns Unified Infocenter Master',{'info_mode':mfilt_doctype,'query_name':mfilt_repo_choice},['where_cond'])
		mselect_field = frappe.db.get_value('Hns Unified Infocenter Master',{'info_mode':mfilt_doctype,'query_name':mfilt_repo_choice},['select_field'])
		mfield_name_label = frappe.db.get_value('Hns Unified Infocenter Master',{'info_mode':mfilt_doctype,'query_name':mfilt_repo_choice},['field_name_label'])
		mfilt_choi = '' if filters.filt_choi == None else filters.filt_choi
		
		where_period = f" and {mdate_field}>='{mfilt_fdat}' and {mdate_field}<='{mfilt_tdat}' and {mmain_filter_field} = '{mfilt_value}' and {mcompany_field} = '{mfilt_company}'  "
		
		###frappe.msgprint(msg=f" grid_sql-000 = {mwhere}   ",title='debug ' )
		
		if frappe.db.get_value('Hns Report Choice Details',{'variant':mfilt_repo_choice},'variant') :
			sql = f"select "+ mselect_field +hns.set_additional_fields(filters.filt_repo_choice)+ \
					f" from  `tab"+mquery_base+ f"` z "+mjoin+ "   "+mwhere+where_period + where_docstatus  \
					+ hns.set_preset_filters(filters.filt_repo_choice) 
		else :
			sql = f"select "+ mselect_field +  f" from  `tab"+mquery_base+ f"` z "+mjoin+ "   "+mwhere+where_period  + where_docstatus 
					
					
		###frappe.msgprint(msg=f" grid_sql-000 = {sql}   ",title='debug ' )
		report_dict = frappe.db.sql(sql,as_dict=1);
		###frappe.throw(msg=f" grid_sql-000 = {minfo_mode}|{mquery_name}||{report_dict}   ",title='debug ' )
		
		report_data = report_dict
	##=========================================================================================================================


		
		#--------------------
		# Column Generation * 
		#-------------------- 
		fld_len = len(mselect_field.split(','))
		lbl_len = len(mfield_name_label.split(','))
		
		fld_column = mselect_field.split(',')
		fld_column = [item.split('.')[-1].strip() for item in fld_column]
		lbl_column = mfield_name_label.split(',')
		
		col_string = []
		n=0
		if fld_len == lbl_len :
			while fld_len > n :
				col_string =col_string+hns.set_df_column(fld_column[n],lbl_column[n],"Data",'left',150,0)
				
				#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
				#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1
				n=n+1
		else :
			frappe.throw(msg=f" <b style='color:red;'>Warning</b> = Field Length & Label Length : {fld_len}|{lbl_len} || Lenght of lebel and field not matching  ",title='debug ' )
	##=========================================================================================================================

		###frappe.msgprint(msg=f" chk-0000 = {para}   ",title='debug ' )
		
		#-----------------------------------------------------------
		# START Report Choice Generation *
		#-----------------------------------------------------------    
		temp_sql = f" select group_concat(query_name separator ',')  q_name \
						from `tabHns Unified Infocenter Master` where info_mode ='{mfilt_doctype}'  "
		rep_choi_list = frappe.db.sql(temp_sql,as_list=1);
		rep_choi_list = rep_choi_list[0][0]
		len_rep_choi_list = len(rep_choi_list.split(','))

		if  frappe.db.get_value('Hns Report Choice Details',{'variant':mfilt_repo_choice},['variant']) == None :
			hns.gen_default_report_choice(col_string,mreport_name,mfilt_repo_choice)
		#----END Report Choice Generation
	##=========================================================================================================================
		
		
		
		#-------------------------
		# START Dyna Rep functions 
		#-------------------------
		
		
		""" #--- 27/01/2026 -------------------------------------------------------------------------------------
		frappe.msgprint(msg=f" chk-0000 = {mfilt_repo_choice}||{mreport_name}||{report_data}   ",title='debug ' )
		
		para = hns.get_report_col_list(report_data,mreport_name,mfilt_repo_choice)
		
		frappe.msgprint(msg=f" chk-1111 = {para[1]}   ",title='debug ' )
			
		
		#---
		if frappe.db.exists("Hns Report Choice Details",{"report_name": mreport_name,"variant": filters.filt_repo_choice,"report_mode":"Pivot"}):
			report_data = hns.gen_pivot_report(report_data,pivot_args = para[3],display_col_list=para[2])			
			data = report_data[0],report_data[1]
		
		else:
		
			#frappe.msgprint(msg=f" grid_sql-173 = {para[1]}   ",title='debug ' )
		
			report_data = hns.hns_report_grp_subgrp(para[0],para[1],"","",True)
			
			#frappe.msgprint(msg=f" grid_sql-184 = {mreport_name}   ",title='debug ' ) 
			
			data = para[2],report_data,report_header  
		#--- 
		""" #===================================================================================================
	##===================================================================================================================

		
		result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)

		data = result


		#-------------------
		# Report Closing Log 
		#-------------------
		#------------ START PERFORMANCE LOG : at Bottom

		mfilt_period = str(mfilt_fdat) + ' to ' + str(mfilt_tdat)
		mend_time = frappe.utils.now()
		mtime_in_seconds = frappe.utils.time_diff_in_seconds(mend_time,mstart_time)
		log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": mfilt_repo_choice,\
																"session_milestone":"99-End","remark":"period dates thru api","filter_condition":mfilt_period,\
																"session_id":msession_id,"user_name":muser_name,"time_secs":mtime_in_seconds})
		log_data.insert()
		frappe.db.commit() 
		#------------ 

	else : 
		frappe.msgprint(msg=f" Error = Please provide appropriate Filters ",title='Alert...!!! ' ) 
	##===================================================================================================================

		



	#----------------------------------
	# Auto All Report Choice Generation 
	#----------------------------------

	###frappe.msgprint(msg=f" sql-000000: {mfilt_repo_choice}     ",title='Debug !!! ' )
	#===============================================================================================
	# Auto generation of report choice =============================================================
	#----------------------------------

	#rep_choi_sql = f" select group_concat(query_name separator ',') from `tabHns Unified Infocenter Master` where info_mode = '{mfilt_doctype}' "
	rep_choi_sql = f" select group_concat(query_name separator ',') from `tabHns Unified Infocenter Master`  "
	rep_choi_data = frappe.db.sql(rep_choi_sql,as_list=1);
	rep_choi = rep_choi_data[0][0]
	rep_choi = rep_choi.split(',')
	len_rep_choi = len(rep_choi)
	n = 0

	while len_rep_choi > n :
		mfld_name = frappe.db.get_value('Hns Unified Infocenter Master',{'query_name':rep_choi[n]},['select_field'])
		mfld_label = frappe.db.get_value('Hns Unified Infocenter Master',{'query_name':rep_choi[n]},['field_name_label'])
		mselect_field = frappe.db.get_value('Hns Unified Infocenter Master',{'query_name':rep_choi[n]},['select_field'])
		mfield_name_label = frappe.db.get_value('Hns Unified Infocenter Master',{'query_name':rep_choi[n]},['field_name_label'])
		#=============================
		# Column Generation 
		#============================= 
		fld_len = len(mselect_field.split(','))
		lbl_len = len(mfield_name_label.split(','))
		
		fld_column = mselect_field.split(',')
		fld_column = [item.split('.')[-1].strip() for item in fld_column]
		lbl_column = mfield_name_label.split(',')
		
		col_string = []
		m=0
		if fld_len == lbl_len :
			while fld_len > m :
				col_string =col_string+hns.set_df_column(fld_column[m],lbl_column[m],"Data",'left',150,0)
				
				#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
				#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1
				m=m+1
		else :
			frappe.throw(msg=f" Warning => Field Length : {fld_len} => Label Length : {lbl_len} => Query Name {rep_choi[n]} => Lenght of lebel and field not matching  ",title='debug ' )
			
		if  frappe.db.get_value('Hns Report Choice Details',{'variant':rep_choi[n]},['variant']) == None :
			hns.gen_default_report_choice(col_string,mreport_name,rep_choi[n])
		
		n=n+1
    
	return data
