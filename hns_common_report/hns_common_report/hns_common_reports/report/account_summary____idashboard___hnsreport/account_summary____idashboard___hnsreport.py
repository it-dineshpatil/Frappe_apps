# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# ver 30 May 26
# Accounting period added on Dainik's Unimaple requirement
# Opening balance Bug recified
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

	mreport_name= 'Account Summary  - iDashBoard - HnsReport'
	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None

	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat
	#mfilt_inactive_days = 30 if filters.filt_inactive_days == None else filters.filt_inactive_days

	mfilt_company = '' if  filters.company== None else filters.company
	where_company = f" and company = '{mfilt_company}' " if mfilt_company else ""

	mfilt_account = '' if filters.filt_account == None else filters.filt_account
	mfilt_account = ", ".join([f"'{code}'" for code in mfilt_account])
	where_account =  f" and account IN ({mfilt_account})" if mfilt_account else ""

	where_date =  f" and  posting_date >= '{mfilt_fdat}' and posting_date <='{mfilt_tdat}' " if mfilt_fdat else ""

	#--
	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		#=============================================================
		repo_choices = 'Month Wise,Date Wise'            
		#-------          
		mreport_choice_details = hns.hns_update_report_choice('Account Summary  - iDashBoard - HnsReport',repo_choices)    
	#--
	report_header =  '<b>'+report_header+'</b> <br>'+ mfilt_repo_choice
	mfilt_repo_choice = mfilt_repo_choice.lower()


	###frappe.msgprint(msg=f"data-16 = {mrep_choi}|{report_header}|{mfilt_repo_choice}",title='debug' )




	sql_report_data = None
	""" #---------------------------------------------------------------------------------------------
	sql_report_data =f" select date_format(b.posting_date,'%d-%b-%y') posting_date \
					"+hns.set_additional_fields(filters.filt_repo_choice)+"    \
					from `tabSales Invoice Item` a left join `tabSales Invoice` b on b.name=a.parent \
					where 1=1 "+ where_date+ where_other + hns.set_preset_filters(filters.filt_repo_choice) 
	""" #---------------------------------------------------------------------------------------------

#--- Update 30/05/2026 
	if mfilt_repo_choice == 'date wise' :
		sql_report_data =f" with accsum as \
							(select 0 id,company,account ,'Opening..' dat,case when sum(debit-credit) > 0 then round(sum(debit-credit),2) else 0 end debit \
								,case when sum(debit-credit) < 0 then round(abs(sum(debit-credit)),2) else 0 end credit \
								from `tabGL Entry` \
								where docstatus=1 and is_cancelled != 1 and posting_date < '{mfilt_fdat}' " + where_account+  \
								f" group by account \
							union all \
							select row_number() over(order by min(posting_date)) id ,company,account,posting_date dat,sum(debit) debit \
							,sum(credit) credit \
							from `tabGL Entry` \
							where docstatus=1 and is_cancelled != 1  " + where_account+ where_date + \
							f" group by account,posting_date \
							) \
							select \
							t.* ,(select round(sum(debit),2) from accsum where id<=t.id ) cum_dr \
							,(select round(sum(credit),2) from accsum where id<=t.id ) cum_cr  \
							,(select round(abs(sum(debit-credit)),2) from accsum where id<=t.id ) balance \
							,(select case when sum(debit-credit)<0 then 'Cr' else 'Dr' end \
										from accsum where id<=t.id ) drcr \
							from accsum t where 1=1 "+ where_company + f"\
							order by id	 "


	if mfilt_repo_choice == 'month wise' :          
		sql_report_data =f" with accsum as \
							( \
							select 0 id,company,account,'Opening..' mth ,min('2024-04-01') dat \
							,case when sum(debit-credit) > 0 then sum(debit-credit) else 0 end debit \
							,case when sum(debit-credit) < 0 then abs(sum(debit-credit)) else 0 end credit \
							from `tabGL Entry` \
							where docstatus=1 and is_cancelled != 1 and posting_date < '{mfilt_fdat}' " + where_account+ \
							f" group by account \
							union all \
							select \
							row_number() over(order by min(posting_date)) id,company,account,concat(fiscal_year,' : ', monthname(posting_date)) mth  \
							,min(posting_date) dat,sum(debit) debit,sum(credit) credit \
							from `tabGL Entry` \
							where docstatus=1 and is_cancelled != 1  " + where_account+ where_date+ \
							f"group by account,concat(fiscal_year,' : ', monthname(posting_date)) \
							) \
							select \
							t.* \
							,(select sum(debit) from accsum where id<=t.id ) cum_dr \
							,(select sum(credit) from accsum where id<=t.id ) cum_cr \
							,(select abs(sum(debit-credit)) from accsum where id<=t.id ) balance \
							,(select case when sum(debit-credit)<0 then 'Cr' else 'Dr' end \
										from accsum where id<=t.id ) drcr \
							from accsum t where 1=1 "+ where_company + f"\
							order by id "

#===


	# frappe.msgprint(msg=f"data-104 = {sql_report_data}",title='debug' )
	det_report_data = frappe.db.sql(sql_report_data, as_dict=True);
	###frappe.msgprint(msg=f"data-104 = {det_report_data}",title='debug' )


	report_data = det_report_data
	col_string = []
	col_string = col_string+hns.create_cols("id","ID","Data",'left',40)
	col_string = col_string+hns.create_cols("account","Account","Link",'left',250,0,"Account")
	if mfilt_repo_choice == 'date wise' :
		col_string = col_string+hns.create_cols("dat","Date","Data",'left',120)
	if mfilt_repo_choice == 'month wise' :
		col_string = col_string+hns.create_cols("mth","Month","Data",'left',200)
	col_string = col_string+hns.create_cols("debit","Debit","Float",'right',125,2)
	col_string = col_string+hns.create_cols("credit","Credit","Float",'right',125,2)
	col_string = col_string+hns.create_cols("cum_dr","Cumelative Dr.","Float",'left',150,2)
	col_string = col_string+hns.create_cols("cum_cr","Cumelative Cr.","Float",'left',150,2)
	col_string = col_string+hns.create_cols("balance","Balance","Float",'left',125,2)
	col_string = col_string+hns.create_cols("drcr","Dr-Cr","Data",'left',50)

	report_data = report_data_grid = hns.hns_report_grp_subgrp(report_data,f'separate~no_sub_totals,account,,,dat,debit,credit,cum_dr,cum_cr') 

	for row in report_data :

		if mfilt_repo_choice == 'date wise' and row.get('dat') != 'Opening..' :
			row.update({'dat':frappe.utils.formatdate(row.get('dat'), "dd-mm-yyyy")})
		
		if (row.get('dat') and row.get('dat') == 'Opening..') or (row.get('mth') and row.get('mth') == 'Opening..') :
			row.update({'formatter':'bold'})
			
		#if row.get('account'): 
		#    row.update({'account':'<b>'+row.get('account')+'</b>'})


	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1
	#para = hns.get_report_col_list(report_data,mreport_name,filters.filt_repo_choice)
	#para = hns.get_report_col_list(report_data,mreport_name,mfilt_repo_choice)

	#frappe.msgprint(para[1])
	#log(para[2])
	#frappe.msgprint(msg=f" {para[0]} ",title='debug ' )              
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




	return  data
