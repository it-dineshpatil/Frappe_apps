# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# ver 10 apr 25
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

	mreport_name = 'Product Base Account Interest - iDashboard'
	report_name = mreport_name
	report_columns = None
	report_data  = None
	report_header = report_name	
	chart = None
	report_card_summary = None


	mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice	


	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat
	mfilt_gl_account = '' if filters.filt_gl_account == None else filters.filt_gl_account
	mfilt_cust = '' if filters.filt_cust == None else filters.filt_cust
	mfilt_supp = '' if filters.filt_supp == None else filters.filt_supp
	mfilt_emp = '' if filters.filt_emp == None else filters.filt_emp
	mcompany = '' if filters.company == None else filters.company
	mfilt_rate = 0.00 if filters.filt_rate == None else filters.filt_rate/100
	mfilt_days = 0 if filters.filt_days == None else filters.filt_days


	where_account = f" and account = '{mfilt_gl_account}' " if mfilt_gl_account else ""
	where_customer = f" and party_type ='Customer' and party = '{mfilt_cust}' " if mfilt_cust else ""
	where_supplier = f" and party_type ='Supplier' and party = '{mfilt_supp}' " if mfilt_supp else ""
	where_employee = f" and party_type ='Employee' and party = '{mfilt_emp}' " if mfilt_emp else ""
	where_company = f" and company = '{mcompany}' " if mcompany else ""

	"""
	mfilt_account = '' if filters.filt_account == None else filters.filt_account
	mfilt_account = ", ".join([f"'{code}'" for code in mfilt_account])
	where_account =  f" and account IN ({mfilt_account})" if mfilt_account else ""
	""" 

	where_date =  f" and  posting_date >= '{mfilt_fdat}' and posting_date <='{mfilt_tdat}' " if mfilt_fdat else ""
	where_fdat_ob = f" and  posting_date < '{mfilt_fdat}' " if mfilt_fdat else ""



	#--
	mreport_choice_details = ''
	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		#=============================================================
		repo_choices = 'GL Account,Customer,Supplier,Employee'            
		#-------          
		mreport_choice_details = hns.hns_update_report_choice(mreport_name,repo_choices)    
	#--


	report_header =  '<b>'+report_header+'</b> <br>'+ mfilt_repo_choice
	mfilt_repo_choice = mfilt_repo_choice.lower()

	###frappe.msgprint(msg=f"data-63 = {mfilt_rate}",title='debug' )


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

	if mfilt_repo_choice == 'gl account' :
		sql_report_data =f" with intcalc as \
							( \
							Select row_number() over(partition by account order by account,dat) id ,T0.*\
							from (\
							Select account \
							,case when sum(debit-credit)<0 then abs(sum(debit-credit)) else 0 end credit  \
							,case when sum(debit-credit)>0 then abs(sum(debit-credit)) else 0 end debit \
							,'{mfilt_fdat}' dat,0 voucher_no, 'Opening' voucher_subtype "+ hns.set_additional_fields(filters.filt_repo_choice) +f" \
							From `tabGL Entry` \
							Where docstatus=1 "+ where_company + where_fdat_ob  + where_account + f" \
							group by account \
							union all \
							Select account ,credit,debit \
							,posting_date dat,voucher_no,voucher_subtype  \
							From `tabGL Entry` \
							Where docstatus=1  "+ where_account +where_company+where_date+ f" \
							) T0 \
							) \
							Select account \
							,credit \
							,debit \
							,(case when debit>0 then DATEDIFF(dat,'{mfilt_tdat}')-30 else DATEDIFF(dat,'{mfilt_tdat}') end)  days \
							,round((debit*(DATEDIFF(dat,'{mfilt_tdat}')-30)) /{mfilt_days},2) drprod \
							,round((credit*DATEDIFF(dat,'{mfilt_tdat}'))/{mfilt_days},2) crprod \
							,round((((debit-credit)*(case when debit>0 then DATEDIFF(dat,'{mfilt_tdat}')-30 \
																		else DATEDIFF(dat,'{mfilt_tdat}') end))/{mfilt_days})*{mfilt_rate},2) interest \
							,dat,voucher_no,voucher_subtype \
							from intcalc "

	if mfilt_repo_choice == 'customer' :
		sql_report_data =f" with intcalc as \
							( \
							Select row_number() over(partition by party order by party,dat) id ,T0.*\
							from (\
							Select party \
							,case when sum(debit-credit)<0 then abs(sum(debit-credit)) else 0 end credit  \
							,case when sum(debit-credit)>0 then abs(sum(debit-credit)) else 0 end debit \
							,'{mfilt_fdat}' dat,0 voucher_no, 'Opening' voucher_subtype "+ hns.set_additional_fields(filters.filt_repo_choice) +f" \
							From `tabGL Entry` \
							Where docstatus=1 "+ where_company + where_fdat_ob  + where_customer + f" \
							group by party \
							union all \
							Select party ,credit,debit \
							,posting_date dat,voucher_no,voucher_subtype  \
							From `tabGL Entry` \
							Where docstatus=1  "+ where_customer +where_company+where_date+ f" \
							) T0 \
							) \
							Select party account\
							,credit \
							,debit \
							,(case when debit>0 then DATEDIFF(dat,'{mfilt_tdat}')-30 else DATEDIFF(dat,'{mfilt_tdat}') end)  days \
							,round((debit*(DATEDIFF(dat,'{mfilt_tdat}')-30)) /{mfilt_days},2) drprod \
							,round((credit*DATEDIFF(dat,'{mfilt_tdat}'))/{mfilt_days},2) crprod \
							,round((((debit-credit)*(case when debit>0 then DATEDIFF(dat,'{mfilt_tdat}')-30 \
																		else DATEDIFF(dat,'{mfilt_tdat}') end))/{mfilt_days})*{mfilt_rate},2) interest \
							,dat,voucher_no,voucher_subtype \
							from intcalc "

	if mfilt_repo_choice == 'supplier' :
		sql_report_data =f" with intcalc as \
							( \
							Select row_number() over(partition by party order by party,dat) id ,T0.*\
							from (\
							Select party \
							,case when sum(debit-credit)<0 then abs(sum(debit-credit)) else 0 end credit  \
							,case when sum(debit-credit)>0 then abs(sum(debit-credit)) else 0 end debit \
							,'{mfilt_fdat}' dat,0 voucher_no, 'Opening' voucher_subtype "+ hns.set_additional_fields(filters.filt_repo_choice) +f" \
							From `tabGL Entry` \
							Where docstatus=1 "+ where_company + where_fdat_ob  + where_supplier + f" \
							group by party \
							union all \
							Select party ,credit,debit \
							,posting_date dat,voucher_no,voucher_subtype  \
							From `tabGL Entry` \
							Where docstatus=1  "+ where_supplier +where_company+where_date+ f" \
							) T0 \
							) \
							Select party account\
							,credit \
							,debit \
							,(case when debit>0 then DATEDIFF(dat,'{mfilt_tdat}')-30 else DATEDIFF(dat,'{mfilt_tdat}') end)  days \
							,round((debit*(DATEDIFF(dat,'{mfilt_tdat}')-30)) /{mfilt_days},2) drprod \
							,round((credit*DATEDIFF(dat,'{mfilt_tdat}'))/{mfilt_days},2) crprod \
							,round((((debit-credit)*(case when debit>0 then DATEDIFF(dat,'{mfilt_tdat}')-30 \
																		else DATEDIFF(dat,'{mfilt_tdat}') end))/{mfilt_days})*{mfilt_rate},2) interest \
							,dat,voucher_no,voucher_subtype \
							from intcalc "
							
							

	if mfilt_repo_choice == 'employee' :
		sql_report_data =f" with intcalc as \
							( \
							Select row_number() over(partition by party order by party,dat) id ,T0.*\
							from (\
							Select party \
							,case when sum(debit-credit)<0 then abs(sum(debit-credit)) else 0 end credit  \
							,case when sum(debit-credit)>0 then abs(sum(debit-credit)) else 0 end debit \
							,'{mfilt_fdat}' dat,0 voucher_no, 'Opening' voucher_subtype "+ hns.set_additional_fields(filters.filt_repo_choice) +f" \
							From `tabGL Entry` \
							Where docstatus=1 "+ where_company + where_fdat_ob  + where_employee + f" \
							group by party \
							union all \
							Select party ,credit,debit \
							,posting_date dat,voucher_no,voucher_subtype  \
							From `tabGL Entry` \
							Where docstatus=1  "+ where_employee +where_company+where_date+ f" \
							) T0 \
							) \
							Select party account\
							,credit \
							,debit \
							,(case when debit>0 then DATEDIFF(dat,'{mfilt_tdat}')-30 else DATEDIFF(dat,'{mfilt_tdat}') end)  days \
							,round((debit*(DATEDIFF(dat,'{mfilt_tdat}')-30)) /{mfilt_days},2) drprod \
							,round((credit*DATEDIFF(dat,'{mfilt_tdat}'))/{mfilt_days},2) crprod \
							,round((((debit-credit)*(case when debit>0 then DATEDIFF(dat,'{mfilt_tdat}')-30 \
																		else DATEDIFF(dat,'{mfilt_tdat}') end))/{mfilt_days})*{mfilt_rate},2) interest \
							,dat,voucher_no,voucher_subtype \
							from intcalc "

	###frappe.msgprint(msg=f"data-104 = {sql_report_data}",title='debug' )
	det_report_data = frappe.db.sql(sql_report_data, as_dict=True);
	###frappe.msgprint(msg=f"data-104 = {det_report_data}",title='debug' )


	report_data = det_report_data
	col_string = []

	col_string = col_string+hns.create_cols("account","Account/Party","Link",'left',250,0,"Account")     	
	col_string = col_string+hns.create_cols("dat","Date","Date",'left',150,2)
	col_string = col_string+hns.create_cols("voucher_no","Voucher No","Data",'left',125,2)
	col_string = col_string+hns.create_cols("voucher_subtype","Vch.Sub.Type","Data",'left',125,2)
	col_string = col_string+hns.create_cols("debit","Dr Amt","Float",'right',150,2)
	col_string = col_string+hns.create_cols("drprod","Cr Amt","Float",'right',150,2)
	col_string = col_string+hns.create_cols("credit","Dr Prod","Float",'right',150,2)
	col_string = col_string+hns.create_cols("crprod","Cr Prod","Float",'right',150,2)
	col_string = col_string+hns.create_cols("days","Days","Int",'right',125,2)
	col_string = col_string+hns.create_cols("interest","Interest","Float",'right',150,2)

	report_data = report_data_grid = hns.hns_report_grp_subgrp(report_data,f'separate~no_sub_totals,,,,debit,drprod,credit,crprod,interest') 

	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1

				
	#**************************
	#Report Choice Flow control
	#**************************
	###frappe.msgprint(msg=f"ln-251 = {mfilt_repo_choice,mfilt_emp,mfilt_supp,mfilt_cust,mfilt_gl_account}",title='debug' )
	if mfilt_repo_choice  and (mfilt_emp or mfilt_supp or mfilt_cust or mfilt_gl_account)  :
		data = col_string,report_data ,report_header 
	
			
			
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
	else :
		frappe.msgprint(msg=f" <b>****</b> = Default Report Choice Generation...<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...and Party or Account...",title='Alert...!!! ' ) 
		




