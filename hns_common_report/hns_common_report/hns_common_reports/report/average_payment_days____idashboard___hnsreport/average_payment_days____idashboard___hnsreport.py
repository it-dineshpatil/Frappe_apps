# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# ver 24 Sep 25
# Hardcoded date found to be corrected
# Party Group filter added
# ver 03 apr 25
# fields updated for null value bug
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

	global mfilt_repo_choice


	mreport_name= 'Average Payment Days  - iDashBoard - HnsReport'
	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None


	mfilt_company = '' if  filters.company== None else filters.company
	where_company = f" and t.company = '{mfilt_company}' " if mfilt_company else ""

	mfilt_repo_choice = '' if filters.filt_repo_choice else filters.filt_repo_choice		
	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat

	mfilt_value = '' if filters.filt_value == None else filters.filt_value
	where_party_group =  f" and (case when t3.customer_group is not null then t3.customer_group else t4.supplier_group end) =  '{mfilt_value}'  " if mfilt_value else ""

	#--- START 24/09/2025
	yr_start_date = fy_strt_dt = frappe.db.get_value("Fiscal Year",{"year_end_date":(">=",mfilt_fdat),"year_start_date":("<=",mfilt_fdat)},"year_start_date")
	prev_yr_end_date = frappe.utils.add_days(yr_start_date, -1)

	###frappe.msgprint(msg=f"ln-34 = {yr_start_date,prev_yr_end_date}",title='debug' )
	#--- END 24/09/2025

	"""
	mfilt_account = '' if filters.filt_account == None else filters.filt_account
	mfilt_account = ", ".join([f"'{code}'" for code in mfilt_account])
	where_account =  f" and account IN ({mfilt_account})" if mfilt_account else ""
	""" 

	where_date =  f" and  posting_date >= '{mfilt_fdat}' and posting_date <='{mfilt_tdat}' " if mfilt_fdat else ""

	#--
	mreport_choice_details = ''
	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		#=============================================================
		repo_choices = 'Customer,Supplier'            
		#-------          
		mreport_choice_details = hns.hns_update_report_choice('Average Payment Days  - iDashBoard - HnsReport',repo_choices)    
	#--


	report_header =  '<b>'+report_header+'</b> <br>'+ mfilt_repo_choice
	mfilt_repo_choice = mfilt_repo_choice.lower()

	




	sql_report_data = None
	""" #---------------------------------------------------------------------------------------------
	sql_report_data =f" select date_format(b.posting_date,'%d-%b-%y') posting_date \
					"+hns.set_additional_fields(filters.filt_repo_choice)+"    \
					from `tabSales Invoice Item` a left join `tabSales Invoice` b on b.name=a.parent \
					where 1=1 "+ where_date+ where_other + hns.set_preset_filters(filters.filt_repo_choice) 
	""" #---------------------------------------------------------------------------------------------

	if mfilt_repo_choice == 'customer' :
		sql_report_data =f" with apdcalc as \
							( \
							select \
					company,party \
							,count(*) cnt \
							,sum(debit) debit \
							,sum(credit) credit \
							,sum(debit*datediff('2025-03-31',posting_date)) dr_prod \
							,sum(credit*datediff('2025-03-31',posting_date)) cr_prod \
							from `tabGL Entry` \
							where docstatus=1  \
							and posting_date >='{mfilt_fdat}' and posting_date <='{mfilt_tdat}' \
							and party_type='Customer' \
					group by company,party \
							) \
							,apdcalcopn as \
							(select \
					company,party \
							,ifnull(sum((debit-credit)*datediff('2025-03-31','{mfilt_fdat}')),0) opn_prod \
							from `tabGL Entry` \
							where docstatus=1 \
							and posting_date <'2024-04-01' \
							and party_type='Customer' \
					group by company,party \
							) \
							select \
							t.* \
							,ifnull(t2.opn_prod,0) opn_prod \
							,round(((t.dr_prod-t.cr_prod+ifnull(t2.opn_prod,0))/t.debit),2) apd \
							,(case when t3.customer_name is not null then t3.customer_name else t4.supplier_name end) party_name \
							,(case when t3.customer_group is not null then t3.customer_group else t4.supplier_group end) party_group \
							from apdcalc t \
							left join `tabCustomer` t3 on t.party=t3.name \
							left join `tabSupplier` t4 on t.party=t4.name \
							left join apdcalcopn t2 on t2.party=t.party where 1=1 " \
							+where_party_group + where_company + f" \
							order by party "

	if mfilt_repo_choice == 'supplier' :
		sql_report_data =f" with apdcalc as \
							( \
							select \
					company,party \
							,count(*) cnt \
							,sum(debit) debit \
							,sum(credit) credit \
							,sum(debit*datediff('2025-03-31',posting_date)) dr_prod \
							,sum(credit*datediff('2025-03-31',posting_date)) cr_prod \
							from `tabGL Entry` \
							where docstatus=1  \
							and posting_date >='2024-04-01' and posting_date <='2025-03-31' \
							and party_type='Supplier' \
					group by company,party \
							) \
							,apdcalcopn as \
							(select \
					company,party \
							,ifnull(sum((debit-credit)*datediff('2025-03-31','2024-04-01')),0) opn_prod \
							from `tabGL Entry` \
							where docstatus=1 \
							and posting_date <'2024-04-01' \
							and party_type='Supplier' \
					group by company,party \
							) \
							select \
							t.* \
							,ifnull(t2.opn_prod,0) opn_prod \
							,round(((t.dr_prod-t.cr_prod+ifnull(t2.opn_prod,0))/t.debit),2) apd \
							,(case when t3.customer_name is not null then t3.customer_name else t4.supplier_name end) party_name \
							,(case when t3.customer_group is not null then t3.customer_group else t4.supplier_group end) party_group \
							from apdcalc t \
							left join apdcalcopn t2 on t2.party=t.party \
							left join `tabCustomer` t3 on t.party=t3.name \
							left join `tabSupplier` t4 on t.party=t4.name where 1=1 " \
							+where_party_group + where_company + f" \
							order by party "


	# frappe.msgprint(msg=f"ln-159 = {sql_report_data}",title='debug' )
	det_report_data = frappe.db.sql(sql_report_data, as_dict=True);
	###frappe.msgprint(msg=f"data-104 = {det_report_data}",title='debug' )

	mfilt_party_master = filters.filt_repo_choice if filters.filt_repo_choice else ''


	report_data = det_report_data
	col_string = []
	#col_string = col_string+hns.create_cols("party","Party","Link",'left',250,0,"Account")
	col_string = col_string+hns.create_cols("party_group","Party Group","Data",'left',250,0)
	col_string = col_string+hns.create_cols("party","Party","Link",'left',250,0,mfilt_party_master)
	col_string = col_string+hns.create_cols("party_name","Party Name","Data",'left',250,0)

	##col_string = col_string+hns.create_cols("cnt","Doc.Count","Data",'left',75)
	col_string = col_string+hns.create_cols("opn_prod","Opn Prod.","Float",'right',125,2)
	col_string = col_string+hns.create_cols("debit","Debit","Float",'right',125,2)
	col_string = col_string+hns.create_cols("credit","Credit","Float",'right',125,2)
	col_string = col_string+hns.create_cols("dr_prod","Dr Prod.","Float",'right',150,2)
	col_string = col_string+hns.create_cols("cr_prod","Cr Prod.","Float",'right',150,2)
	col_string = col_string+hns.create_cols("apd","APD","Int",'right',125,2)


	report_data = report_data_grid = hns.hns_report_grp_subgrp(report_data,f'separate~no_sub_totals,,,,opn_prod,debit,credit,dr_prod,cr_prod') 


	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1
	#para = hns.get_report_col_list(report_data,mreport_name,filters.filt_repo_choice)
	#para = hns.get_report_col_list(report_data,mreport_name,mfilt_repo_choice)


            
	#**************************
	#Report Choice Flow control
	#**************************
	if mfilt_repo_choice :
		data = col_string,report_data ,report_header 
	else :
		frappe.msgprint(msg=f" <b>****</b> = Default Report Choice Generation...<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...",title='Alert...!!! ' ) 
			
			
			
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

 	 





	return data
