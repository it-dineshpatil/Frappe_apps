# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt

# import frappe
#======================
# ver 15 oct 24
# Provisional entry bug rectified
#------------------------
# ver 25 sep 24
# New Trial Balance with latest facilities:
# With or Without Group
# Appropriate Toals
# With Mid Accounting year Implementation Balance effect 
#======================


import frappe
import frappe.utils
from hns_common_report.utils.report import hns_common_report as hns
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter
#=============================================================================================








#-------------    
def execute(filters=None):
	mhide_zero_closing = 0 if filters.hide_zero_closing == None else filters.hide_zero_closing
	###For Script Report (nonstandarrd)
	mfilt_mode = '' if filters.filt_mode == None else filters.filt_mode
	report_name = "Beta - Trial Balance - HnsReport"
	site_url= frappe.utils.get_url()
	global api_token, headers,api_url,hns_str,mbold_on,mbold_off,mdefa_grand_total_format,mdefa_group_total_format,mdefa_subgroup_total_format,mparty
	##mbold_on='<b>'       
	##mbold_off='</b>' 

	report_columns = None
	report_data  = None
	report_header = 'Beta - Trial Balance - HnsReport'
	chart = None
	report_card_summary = None
	#-------------------------



	### Standard Report script starts from here =======================================================================

	#------------------------------------------
	###mbold_on='<b>' if filters.for_data_export == None else ''       
	###mbold_off='</b>' if filters.for_data_export == None else ''  
	mbold_on='<b>' if filters.for_data_export  else ''       
	mbold_off='</b>' if filters.for_data_export  else ''  

	#--- 
	mcolor1 =  '<h4><b><span style="color: red; background-color :white;">' 
	#--------
	mfilt_clos_stk_val =0 if filters.clos_stk_val == None else filters.clos_stk_val
	mfilt_mode = filters.filt_mode
	mfilt_company = filters.filt_company  
	mfilt_Account_Type = ", ".join([f"'{i}'" for i in filters.filt_Account_Type])
	#--- 
	mfilt_account  = '' if filters.filt_account == None else filters.filt_account
	mfilt_cust = '' if filters.filt_cust == None else filters.filt_cust
	mfilt_supp = '' if filters.filt_supp == None else filters.filt_supp
	#---
	mfilt_period = filters.filt_period
	mfilt_fdat = filters.filt_fdat
	mfilt_tdat = filters.filt_tdat

	mfilt_sort = '' if filters.filt_sort== None else filters.filt_sort

	#--- 
	mshow_anote =  0 if filters.show_anote == None else filters.show_anote
	mshow_misc_cols =  0 if filters.show_misc_cols == None else filters.show_misc_cols
	#---- 
	mshow_voucher_type =  0 if filters.show_voucher_type == None else filters.show_voucher_type
	#---- 
	mshow_separate_grp_subgrp  =  0 if filters.show_separate_grp_subgrp == None else filters.show_separate_grp_subgrp
	mshow_grp_subgrp_summary =  0 if filters.show_grp_subgrp_summary == None else filters.show_grp_subgrp_summary

	mshow_income =  1 #if filters.show_income == None else filters.show_income
	mshow_expenses =  1 #if filters.show_expenses == None else filters.show_expenses
	mshow_assets =  1 #if filters.show_assets == None else filters.show_assets
	mshow_liabilities =  1 #if filters.show_liabilities == None else filters.show_liabilities
	msave_trbal_data =  0 if filters.save_trbal_data == None else filters.save_trbal_data
	mshow_group = filters.show_group

	mpervious_year_balance_effect = 'no' if filters.pervious_year_balance_effect == None else filters.pervious_year_balance_effect.lower()
	minclude_provisional_transactions = 'no' if filters.include_provisional_transactions == None else filters.include_provisional_transactions.lower()

	###------
	#mpervious_year_balance_effect = frappe.db.get_value('Hns Parameters Item', {'Parent':'Global-ignore previous year transactions'},'parameter_value')
	#mpervious_year_balance_effect_date= frappe.db.get_value('Hns Parameters Item', {'Parent':'Global-Opening Date'},'parameter_value')
	
	mpervious_year_balance_effect =  read_parameter("ignore previous year transactions","ignore previous year transactions").lower()
	mpervious_year_balance_effect_date= read_parameter("Opening Date","opening_date").lower()
	minclude_provisional_transactions = read_parameter("include provisional transactions","include_provisional_transactions").lower()

	


	mfilt_billtran = 1 if mpervious_year_balance_effect=='yes' else 0
	mfilt_billtran_date = '' if mpervious_year_balance_effect == None else mpervious_year_balance_effect_date
	minclude_provisional_transactions =  1 if minclude_provisional_transactions == 'yes' else 0
	###------
	



	mshow_opbal =  0 if filters.show_opbal == None else filters.show_opbal
	mshow_compact =  0 if filters.show_compact == None else filters.show_compact
	#-------------

	mreport_header_prefix = '<h3><span style="color:red;">' 
	mreport_header_suffix =   '</h3> </span> <b>'
	#--------
				

	#---     
	if mfilt_fdat == None :
		mfilt_fdat = '2000-01-01'
	if mfilt_tdat == None :    #---------- based on Period Selection Option
		mfilt_tdat = '2099-01-01'
	if mfilt_fdat == None :
		mfilt_fdat = '2000-01-01'
	if mfilt_tdat == None :    #---------- based on Period Selection Option
		mfilt_tdat = '2099-01-01'

	where7 =  f" and  posting_date  >= '{mfilt_fdat}'"
	where8 =  f" and  posting_date  <= '{mfilt_tdat}'"

	where_opening_date =  f" and  posting_date  < '{mfilt_fdat}'"
	where_closing_date =  f" and  posting_date  <= '{mfilt_tdat}'"

	#-------
	mfrom = "  FROM `tabGL Entry` as T "
	mjoin = " left join tabAccount as M on T.account=M.name  "
	mjoin2 = " left join tabCustomer as C on T.party=C.name  "
	mjoin3 = " left join tabSupplier as S on T.party=S.name  "
	#-------
	where1 = "T.docstatus = 1  "
	where2 = " and ifnull(T.company,'') like '%" + mfilt_company +"%' "
	if mfilt_mode == 'GL Account' : 
		where_parent = f" and account.parent_account  like '%{mfilt_account}%' "
		where_root_type ='' if mfilt_Account_Type == '' else f" and account.root_type in ({mfilt_Account_Type}) "
		where_parent = where_parent + where_root_type
	master_name = ''  #hns_mn(mfilt_account,'Account')



	where_group=''
	if mfilt_mode == 'Customer' : 
		where_group = f" and ifnull(customer.customer_group,'')  like '%{mfilt_cust}%' "
	#master_name = hns_mn(mfilt_cust,'Customer')
	if mfilt_mode == 'Supplier' : 
		where_group = f" and ifnull(supplier.supplier_group,'')  like '%{mfilt_supp}%' "
		
	#----- 
	report_header = f'<h4>Beta - Trial Balance for {mfilt_mode} : </h4>{mreport_header_prefix} {master_name} {mreport_header_suffix} '
	where_root_filter = ' and '
	where_assets = '' if mshow_assets == 0 else " account.root_type  = 'Asset' "
	where_liabilities = '' if mshow_liabilities == 0 else " account.root_type  = 'Liability' "
	where_income = '' if mshow_income == 0 else " account.root_type  = 'Income' "
	where_expense = '' if mshow_expenses == 0 else " account.root_type  = 'Expense' "
	mshow_all = mshow_assets+mshow_liabilities+mshow_income+mshow_expenses
	where_root_filter = '' 
	if mshow_all==4 : 
		where_root_filter = '' 
	else :
		if len(where_assets)>0 and len(where_root_filter) ==0  : 
			where_root_filter =  f"({where_assets} " 
		#-----
		if len(where_liabilities)>0 :
			if len(where_root_filter) ==0  : 
				where_root_filter =  f"({where_liabilities} " 
			else : 
				where_root_filter =  where_root_filter+ f" or {where_liabilities} " 
		#-----
		if len(where_income)>0 : 
			if len(where_root_filter) ==0  : 
				where_root_filter =  f"({where_income} " 
			else : 
				where_root_filter =  where_root_filter+ f" or {where_income} " 
		#-----
		if len(where_expense)>0 : 
			if  len(where_root_filter) ==0  : 
				where_root_filter =  f"({where_expense} " 
			else : 
				where_root_filter =  where_root_filter+ f" or {where_expense} " 
		#-----
		where_root_filter = 'and ' +where_root_filter+')' if len(where_root_filter)>0 else ''
	#---------
			
	#===============================================================================================
	if mfilt_mode == 'GL Account' and minclude_provisional_transactions != 1 : 
		if mshow_voucher_type == 1 : 
			sql_flds = f"select account.root_type,account.parent_account, t.account,account.account_name,voucher_type,"
		else  : 
			sql_flds = f"select account.root_type,account.parent_account, t.account,account.account_name,"
	elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier'  or mfilt_mode == 'Employee') and  minclude_provisional_transactions != 1 : 
		if mshow_voucher_type == 1 and mfilt_mode == 'Customer' : 
			sql_flds = f"select party_type root_type,ifnull(customer.customer_group,'') party_group,party,voucher_type,"
		if mshow_voucher_type == 1 and mfilt_mode == 'Supplier' : 
			sql_flds = f"select party_type root_type,ifnull(supplier.supplier_group,'') party_group,party,voucher_type,"		
		elif mfilt_mode == 'Customer':
			sql_flds = f"select party_type root_type,ifnull(customer.customer_group,'') party_group,party,"
		elif  mfilt_mode == 'Supplier'  :
			sql_flds = f"select party_type root_type,ifnull(supplier.supplier_group,'') party_group,party,"
		else  : 
			sql_flds = f"select party,"





	### Start Modify on 01/04/2024 for OB/CB special effect
	whr_pl_ac = f" and posting_date< '{mfilt_fdat}' "
	whr7 = f" '{mfilt_fdat}' "
	whr8 = f" and posting_date <= '{mfilt_tdat}' "
	###===============<<< START Finding Opening Date for given Period >>>================================
	f_dd=mfilt_fdat[8:10]
	f_mm=mfilt_fdat[5:7]
	f_yyyy=mfilt_fdat[0:4]
	if int(f_mm)>3 :
		s_dd='01'
		s_mm='04'
		s_yyyy=mfilt_fdat[0:4]
	else :
		s_dd='01'
		s_mm='04'
		s_yyyy=int(mfilt_fdat[0:4])-1
	yr_opn_dt= x=str(s_yyyy)+'-'+s_mm+'-'+s_dd  
	###whr_opn_dt = f" posting_date>='{yr_opn_dt}' "

	###if mfilt_fdat>mpervious_year_balance_effect_date :
	if frappe.utils.getdate(mfilt_fdat)>frappe.utils.getdate(mpervious_year_balance_effect_date) :
		whr_opn_dt = f" posting_date>='{mpervious_year_balance_effect_date}' "
	else :
		whr_opn_dt = f" posting_date>='{yr_opn_dt}' "


	###===============<<< END Finding Opening Date for given Period >>>================================
	whr_ob_all =  f" and  (posting_date  < '{mfilt_fdat}' or report_type='Yes')"

	###===============<<< START Finding Last accounting Year's Last Date for given Period >>>================================
	#flt_opn_dt=f" posting_date>=DATE_ADD('{yr_opn_dt}', INTERVAL -1 DAY) and posting_date<'{yr_opn_dt}' "
	flt_opn_dt=f" posting_date<'{mfilt_billtran_date}' "
	###===============<<< END Finding Last accounting Year's Last Date for given Period >>>================================




	###----------------------------------------------------------------------
	mgrp_by = ''
	mord_by = ''
	if mfilt_sort == 'Group Wise' and mfilt_mode == 'GL Account' :
		mgrp_by = f" group by account.root_type,account.parent_account, account.account_name,t.account "
		mord_by = f" order by account.root_type,account.parent_account, account.account_name,t.account "
	if mfilt_sort == 'Group Wise' and (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' ) :
		mgrp_by = f" group by party_group,party "
		mord_by = f" order by party_group,party "

	if mfilt_sort == 'Alphabetical Wise' and mfilt_mode == 'GL Account' :
		mgrp_by = f" group by  account.account_name,t.account "
		mord_by = f" order by account.account_name,t.account "
	if mfilt_sort == 'Alphabetical Wise' and (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' ) :
		mgrp_by = f" group by party "
		mord_by = f" order by party "
	###----------------------------------------------------------------------




	fy_start_dt=hns.acyr_fdat(mfilt_fdat)
	if mfilt_billtran== 0 :
		if mfilt_mode != "GL Account" :
			sql_amt = f" \
						sum(case when t.posting_date < '{mfilt_fdat}' or t.is_opening='Ýes' then t.debit else 0 end ) as op_dr,\
						sum(case when t.posting_date < '{mfilt_fdat}'  or t.is_opening='Ýes' then t.credit else 0 end ) as op_cr, \
						sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' and t.is_opening!='Ýes' then t.debit else 0 end ) as dr_tot, \
						sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' and t.is_opening!='Ýes'  then t.credit else 0 end ) as cr_tot, \
						sum(case when t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ) as dr_bal, \
						sum(case when t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ) as cr_bal "
			
		if mfilt_mode == "GL Account" :    
			sql_amt = f" \
					sum(case when (t.posting_date < '{mfilt_fdat}' or t.is_opening='Ýes') and account.report_type='Balance Sheet' then t.debit \
					when account.report_type!='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date < '{mfilt_fdat}' then t.debit \
					else 0 end ) as op_dr,\
					sum(case when (t.posting_date < '{mfilt_fdat}' or t.is_opening='Ýes') and account.report_type='Balance Sheet' then t.credit \
					when account.report_type!='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date < '{mfilt_fdat}' then t.credit \
					else 0 end  ) as op_cr, \
					sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' and t.is_opening != 'Ýes'  then t.debit else 0 end ) as dr_tot, \
					sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' and t.is_opening != 'Ýes'  then t.credit else 0 end ) as cr_tot, \
					sum(case when t.posting_date <= '{mfilt_tdat}' and account.report_type='Balance Sheet' then t.debit \
					when account.report_type !='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ) as dr_bal, \
					sum(case when t.posting_date <= '{mfilt_tdat}' and account.report_type='Balance Sheet' then t.credit \
					when account.report_type !='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ) as cr_bal "

	if mfilt_billtran== 1 :
		sql_amt = f" \
				sum(case when 1=1 and (("+flt_opn_dt+" and t.is_opening='Yes') or \
				("+whr_opn_dt+whr_pl_ac+")) then t.debit  else 0 end ) as op_dr,\
				sum(case when 1=1 and (("+flt_opn_dt+" and t.is_opening='Yes') or \
				("+whr_opn_dt+whr_pl_ac+")) then t.credit else 0 end  ) as op_cr, \
				\
				sum(case when 1=1 "+where7 +where8 + " and t.is_opening!='Yes' then t.debit else 0 end ) as dr_tot, \
				sum(case when 1=1 "+where7 +where8 + " and t.is_opening!='Yes' then t.credit else 0 end ) as cr_tot, \
				\
				sum(case when 1=1 and (("+flt_opn_dt+" and t.is_opening='Yes') or ("+whr_opn_dt+whr8+")) then t.debit else 0 end ) as dr_bal, \
				sum(case when 1=1 and (("+flt_opn_dt+" and is_opening='Yes') or ("+whr_opn_dt+whr8+")) then t.credit else 0 end ) as cr_bal "
	### END Modify on 01/04/2024 for OB/CB special effect
	
	
	
	if mhide_zero_closing == 1 :
		where_zero_filt = f" and dr_bal-cr_bal!=0 "	
	else :
		where_zero_filt = f""

	if mfilt_mode == 'GL Account'  and minclude_provisional_transactions != 1: 
		if mshow_voucher_type == 1 : 
			sql_post = f" \
					from `tabGL Entry` as t \
					left join tabAccount as account on t.account = account.name \
					where t.company = '{mfilt_company}' and t.docstatus = 1 and is_cancelled = 0  {where_root_filter} {where_parent}\
					{mgrp_by},t.voucher_type having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0 "+where_zero_filt+ f" \
					{mord_by},t.voucher_type"
		else : 
			sql_post = f" \
					from `tabGL Entry` as t \
					left join tabAccount as account on t.account = account.name \
					where t.company = '{mfilt_company}' and t.docstatus = 1 and is_cancelled = 0  {where_root_filter} {where_parent}\
					{mgrp_by} having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0  "+where_zero_filt+ f" {mord_by}"
	elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier') and  minclude_provisional_transactions != 1 : 
		if mshow_voucher_type == 1 : 
			sql_post = f" \
					from `tabGL Entry` as t \
					left join `tabCustomer` as customer on t.party = customer.name and party_type='Customer'\
					left join `tabSupplier` as supplier on t.party = supplier.name and party_type='Supplier' \
					where t.company = '{mfilt_company}' and t.docstatus = 1  and is_cancelled = 0 and party_type = '{mfilt_mode}' {where_group} \
					{mgrp_by},voucher_type having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0  "+where_zero_filt+ f"  \
					{mord_by},voucher_type "
		else  : 
			if mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' :
				sql_post = f" \
					from `tabGL Entry` as t \
					left join `tabCustomer` as customer on t.party = customer.name and party_type='Customer'\
					left join `tabSupplier` as supplier on t.party = supplier.name and party_type='Supplier' \
					where t.company = '{mfilt_company}' and t.docstatus = 1  and is_cancelled = 0 and party_type = '{mfilt_mode}' {where_group}  \
					{mgrp_by} having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0  "+where_zero_filt+ f"   \
					{mord_by}  "
	else    :
				sql_post = f" \
					from `tabGL Entry` as t \
					left join `tabCustomer` as customer on t.party = customer.name and party_type='Customer'\
					left join `tabSupplier` as supplier on t.party = supplier.name and party_type='Supplier' \
					where t.company = '{mfilt_company}' and t.docstatus = 1  and is_cancelled = 0 and party_type = '{mfilt_mode}' {where_group}  \
					group by party having abs(op_dr-op_cr)+dr_tot+cr_tot+dr_bal+cr_bal!=0   "+where_zero_filt+ f" \
					order by party  "
								
						
						
					
	#join tabCustomer as customer on t.party = customer.name \

	

	#-----

	if mfilt_mode == 'GL Account' and minclude_provisional_transactions != 1: 
		sql = sql_flds+sql_amt+sql_post
		###frappe.msgprint(msg=f"data-000 = {sql}",title='debug' )
		report_data = frappe.db.sql(sql, as_dict=True);


	elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee') and minclude_provisional_transactions != 1 :
		sql = sql_flds+sql_amt+sql_post
		###frappe.msgprint(msg=f"data-111 = {where_zero_filt}||{sql}",title='debug' )
		report_data = frappe.db.sql(sql, as_dict=True);


	ledger_rep_name = 'General Ledger - HnsReport'
	ledger_url=f"{site_url}/app/query-report/{ledger_rep_name}"
	###if mfilt_mode == 'GL Account' and minclude_provisional_transactions != 1: 
	if minclude_provisional_transactions != 1: 
		for row in report_data : 
			acc_details = '' 
			mparty_name = ''
			if mfilt_mode == 'GL Account' and minclude_provisional_transactions != 1 : 
				mparty = ''
				maccount  = '' if row.get('account') == None else row.get('account')
				mparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				mparent_account = hns.hns_mn(mparent_account,'Account')
				row.update({'parent_account':mparent_account})

				if len(maccount) >0 :
					filter_url =  f"{ledger_url}?filt_company={mfilt_company}&filt_mode={mfilt_mode}&filt_account={maccount}&filt_fdat={mfilt_fdat}&filt_tdat={mfilt_tdat}&show_anote=1"
					
					sql_det = f"select against,credit,debit,date_format(posting_date,'%d-%b-%y') as mdate \
									from`tabGL Entry` \
									where is_cancelled = 0 \
										and account = '{maccount}' \
										and posting_date >='{mfilt_fdat}'  \
										and posting_date<='{mfilt_tdat}'  \
									order by posting_date"


			
			elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee') and minclude_provisional_transactions != 1  : 
				mparty  = '' if row.get('party') == None else row.get('party')
				if len(mparty) >0 :
					#----- 
					mparty_name= hns.hns_mn(mparty,mfilt_mode)
					###filter_field = 'filt_cust' if mfilt_mode == 'Customer' else 'filt_supp'
					filter_field = 'filt_cust' if mfilt_mode == 'Customer' else 'filt_supp'  if mfilt_mode == 'Supplier' else 'filt_emp' 
					
					
					
					filter_url =  f"{ledger_url}?filt_company={mfilt_company}&filt_mode={mfilt_mode}&{filter_field}={mparty}&filt_fdat={mfilt_fdat}&filt_tdat={mfilt_tdat}&show_anote=1"

					
					#----- 
					sql_det = f"select against,credit,debit,date_format(posting_date,'%d-%b-%y') as mdate \
									from`tabGL Entry` \
									where is_cancelled = 0 \
										and party = '{mparty}' \
										and posting_date >='{mfilt_fdat}'  \
										and posting_date<='{mfilt_tdat}' \
									order by mdate"
			if mshow_anote == 1 :
				det_data = frappe.db.sql(sql_det, as_dict=True);

				retval = '' 
				for row_det in det_data : 
					posting_date = '' if row_det.get('mdate') == None else row_det.get('mdate')
					against = '' if row_det.get('against') == None else row_det.get('against')[0:20]
					credit = 0 if row_det.get('credit') == None else row_det.get('credit')
					debit = 0 if row_det.get('debit') == None else row_det.get('debit')
					camt = hns.hns_cstr(debit,0,'comma')+'(Dr)' if debit >0 else hns.hns_cstr(credit,0,'comma')+'(Cr)'
					retval = retval+f"{camt}=>{against} {posting_date} <br>"
				acc_details = acc_details+retval

			#-------------- 
			op_dr_bal = row.get('op_dr') - row.get('op_cr')  if row.get('op_dr')>row.get('op_cr') else 0 
			op_cr_bal = row.get('op_cr') - row.get('op_dr')  if row.get('op_cr')>row.get('op_dr') else 0
			op_bal = op_dr_bal if op_dr_bal>0 else (-1)*op_cr_bal
			op_drcr = 'Dr' if op_dr_bal>0 else 'Cr'
			
			
			
			#--- 
			cl_dr_bal = row.get('dr_bal') - row.get('cr_bal')  if row.get('dr_bal')>row.get('cr_bal') else 0 
			cl_cr_bal = row.get('cr_bal') - row.get('dr_bal')  if row.get('cr_bal')>row.get('dr_bal') else 0
			cl_bal = cl_dr_bal if cl_dr_bal>0 else (-1)*cl_cr_bal
			cl_drcr = 'Dr' if cl_dr_bal>0 else 'Cr'

			op_bal = abs(op_bal)
			cl_bal = abs(cl_bal)

			
			###ref_link = f'<h5><a href= "{filter_url}"   target= "_blank"  ><u>Ledger</u></a></h5> '
			mstd='Standard'
			msyn='Yes'
			maccount=row.get('account')
			if mfilt_mode == "GL Account"	:
				mled_url=f" {ledger_url}?filt_company={mfilt_company}&filt_doctype=Account&account={maccount}&filt_fdat={mfilt_fdat}&filt_tdat={mfilt_tdat}&filt_repo_type={mstd}&ledger_summary=No"
			else	:
				mled_url=f" {ledger_url}?filt_company={mfilt_company}&filt_doctype={mfilt_mode}&account={mparty}&filt_fdat={mfilt_fdat}&filt_tdat={mfilt_tdat}&filt_repo_type={mstd}&ledger_summary=No"
			
			ref_link = f'<h5><a href= "{mled_url}"   target= "_blank"  ><u>Ledger</u></a></h5> ' 
			
			row.update({'party':mparty_name,'op_dr_bal':op_dr_bal,'op_cr_bal':op_cr_bal,'op_bal':op_bal,'op_drcr':op_drcr,\
						'cl_dr_bal':cl_dr_bal,'cl_cr_bal':cl_cr_bal,'cl_bal':cl_bal,'cl_drcr':cl_drcr,\
						'acc_details':acc_details,'ref_link':ref_link})





	#---

	#--- 

	#==========================================Start Provisional Entry=======================================================

	if mfilt_mode == 'GL Account' and minclude_provisional_transactions == 1 : 
		if mshow_voucher_type == 1 : 
			sql_flds = f"select account.root_type,account.parent_account, t.account,account.account_name,voucher_type,"
		else  : 
			sql_flds = f"select account.root_type,account.parent_account, t.account,account.account_name,"
	elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee') and minclude_provisional_transactions == 1: 
		if mshow_voucher_type == 1 : 
			sql_flds = f"select party,voucher_type,"
		else  : 
			sql_flds = f"select party,"

	fy_start_dt=hns.acyr_fdat(mfilt_fdat)
	if mfilt_billtran== 0 :
		if mfilt_mode != "GL Account" :
			sql_amt = f" \
						sum(case when t.posting_date < '{mfilt_fdat}' or t.is_opening='Ýes' then t.debit else 0 end ) as op_dr,\
						sum(case when t.posting_date < '{mfilt_fdat}'  or t.is_opening='Ýes' then t.credit else 0 end ) as op_cr, \
						sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' and t.is_opening!='Ýes' then t.debit else 0 end ) as dr_tot, \
						sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' and t.is_opening!='Ýes'  then t.credit else 0 end ) as cr_tot, \
						sum(case when t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ) as dr_bal, \
						sum(case when t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ) as cr_bal "
		if mfilt_mode == "GL Account" :    
			sql_amt = f" \
					sum(case when t.posting_date < '{mfilt_fdat}' and account.report_type='Balance Sheet' then t.debit \
					when account.report_type!='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date < '{mfilt_fdat}' then t.debit \
					else 0 end ) as op_dr,\
					sum(case when t.posting_date < '{mfilt_fdat}' and account.report_type='Balance Sheet' then t.credit \
					when account.report_type!='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date < '{mfilt_fdat}' then t.credit \
					else 0 end  ) as op_cr, \
					sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ) as dr_tot, \
					sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ) as cr_tot, \
					sum(case when t.posting_date <= '{mfilt_tdat}' and account.report_type='Balance Sheet' then t.debit \
					when account.report_type !='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ) as dr_bal, \
					sum(case when t.posting_date <= '{mfilt_tdat}' and account.report_type='Balance Sheet' then t.credit \
					when account.report_type !='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ) as cr_bal "


	###frappe.msgprint(msg=f"data-000 = {flt_opn_dt}||{whr_opn_dt}",title='debug' )

	if mfilt_billtran== 1 :
		sql_amt = f" \
				sum(case when 1=1 and (("+flt_opn_dt+" and t.is_opening='Yes') or ("+whr_opn_dt+whr_pl_ac+")) then t.debit  else 0 end ) as op_dr,\
				sum(case when 1=1 and (("+flt_opn_dt+" and t.is_opening='Yes') or ("+whr_opn_dt+whr_pl_ac+")) then t.credit else 0 end  ) as op_cr, \
				sum(case when 1=1 "+where7 +where8 + " and t.is_opening!='Yes' then t.debit else 0 end ) as dr_tot, \
				sum(case when 1=1 "+where7 +where8 + " and t.is_opening!='Yes' then t.credit else 0 end ) as cr_tot, \
				sum(case when 1=1 and (("+flt_opn_dt+" and t.is_opening='Yes') or ("+whr_opn_dt+whr8+")) then t.debit else 0 end ) as dr_bal, \
				sum(case when 1=1 and (("+flt_opn_dt+" and is_opening='Yes') or ("+whr_opn_dt+whr8+")) then t.credit else 0 end ) as cr_bal "

	### END Modify on 01/04/2024 for OB/CB special effect


	if mfilt_mode == 'GL Account' and minclude_provisional_transactions == 1: 
		if mshow_voucher_type == 1 : 
			sql_post = f" \
					from `tabGL Entry` as t \
					left join tabAccount as account on t.account = account.name \
					where t.company = '{mfilt_company}' and t.docstatus = 1 and is_cancelled = 0  {where_root_filter} {where_parent}\
					group by account.root_type,account.parent_account, account.account_name,t.account,t.voucher_type "
		else : 
			sql_post = f" \
					from `tabGL Entry` as t \
					left join tabAccount as account on t.account = account.name \
					where t.company = '{mfilt_company}' and t.docstatus = 1 and is_cancelled = 0  {where_root_filter} {where_parent}\
					group by account.root_type,account.parent_account, account.account_name,t.account "
	elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee') and minclude_provisional_transactions == 1: 
		if mshow_voucher_type == 1 : 
			sql_post = f" \
					from `tabGL Entry` as t \
					where t.company = '{mfilt_company}' and t.docstatus = 1  and is_cancelled = 0 and party_type = '{mfilt_mode}' \
					group by party,voucher_type "
		else  : 
			sql_post = f" \
					from `tabGL Entry` as t \
					where t.company = '{mfilt_company}' and t.docstatus = 1  and is_cancelled = 0 and party_type = '{mfilt_mode}' \
					group by party  "

	#join tabCustomer as customer on t.party = customer.name \

	###---------------------------------------------------------------------------------------------------------------------
	if mfilt_mode == 'GL Account' and minclude_provisional_transactions == 1 : 
		if mshow_voucher_type == 1 : 
			sql_flds1 = f"select account.root_type,account.parent_account, t.account,account.account_name,voucher_type,"
		else  : 
			sql_flds1 = f"select account.root_type,account.parent_account, t.account,account.account_name,"

	elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee') and minclude_provisional_transactions == 1: 
		if mshow_voucher_type == 1 : 
			sql_flds1 = f"select party,voucher_type,"
		else  : 
			sql_flds1 = f"select party,"

	fy_start_dt=hns.acyr_fdat(mfilt_fdat)
	sql_amt1 = f" \
				sum(case when t.posting_date < '{mfilt_fdat}' and account.report_type='Balance Sheet' then t.debit \
				when account.report_type!='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date < '{mfilt_fdat}' then t.debit \
				else 0 end ) as op_dr,\
				sum(case when t.posting_date < '{mfilt_fdat}' and account.report_type='Balance Sheet' then t.credit \
				when account.report_type!='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date < '{mfilt_fdat}' then t.credit \
				else 0 end  ) as op_cr, \
				sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ) as dr_tot, \
				sum(case when t.posting_date >= '{mfilt_fdat}' and t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ) as cr_tot, \
				sum(case when t.posting_date <= '{mfilt_tdat}' and account.report_type='Balance Sheet' then t.debit \
				when account.report_type !='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date <= '{mfilt_tdat}' then t.debit else 0 end ) as dr_bal, \
				sum(case when t.posting_date <= '{mfilt_tdat}' and account.report_type='Balance Sheet' then t.credit \
				when account.report_type !='Balance Sheet' and t.posting_date >= '{fy_start_dt}' and t.posting_date <= '{mfilt_tdat}' then t.credit else 0 end ) as cr_bal "

	if mfilt_mode == 'GL Account' and minclude_provisional_transactions == 1  : 
		if mshow_voucher_type == 1 : 
			sql_post1 = f" \
					from `tabHns Provisional GL Entry` as t \
					left join tabAccount as account on t.account = account.name \
					where t.company = '{mfilt_company}'  {where_root_filter} {where_parent}\
					group by account.root_type,account.parent_account, account.account_name,t.account,t.voucher_type \
					order by root_type,parent_account, account_name,account,voucher_type"
					
		else : 
			sql_post1 = f" \
					from `tabHns Provisional GL Entry` as t \
					left join tabAccount as account on t.account = account.name \
					where t.company = '{mfilt_company}'  {where_root_filter} {where_parent}\
					group by account.root_type,account.parent_account, account.account_name,t.account \
					order by root_type,parent_account, account_name,account"
	elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee') and minclude_provisional_transactions == 1: 
		if mshow_voucher_type == 1 : 
			sql_post1 = f" \
					from `tabHns Provisional GL Entry` as t \
					where t.company = '{mfilt_company}' and party_type = '{mfilt_mode}' \
					group by party,voucher_type \
					order by party,voucher_type "
		else  : 
			sql_post1 = f" \
					from `tabHns Provisional GL Entry` as t \
					where t.company = '{mfilt_company}'  and party_type = '{mfilt_mode}' \
					group by party  \
					order by party  "

	#-----  
	if mfilt_mode == 'GL Account' and minclude_provisional_transactions == 1 :
		sql = " select root_type,parent_account, account,account_name, sum(op_dr) op_dr, sum(op_cr) op_cr, sum(dr_tot) dr_tot, sum(cr_tot) cr_tot, sum(dr_bal) dr_bal, sum(cr_bal) cr_bal from ( "+sql_flds+sql_amt+sql_post + " union all "+sql_flds1+sql_amt1+sql_post1 + " ) xyz group by root_type,parent_account, account,account_name order by root_type,parent_account, account,account_name"

	elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee') and minclude_provisional_transactions == 1 :
		sql = " select party, sum(op_dr) op_dr, sum(op_cr) op_cr, sum(dr_tot) dr_tot, sum(cr_tot) cr_tot, sum(dr_bal) dr_bal, sum(cr_bal) cr_bal from ( "+sql_flds+sql_amt+sql_post + " union all "+sql_flds1+sql_amt1+sql_post1 + " ) xyz group by party order by party"


	#-----
	###---------------------------------------------------------------------------------------------------------------------
	if minclude_provisional_transactions == 1 :
		report_data = frappe.db.sql(sql, as_dict=True);
		ledger_rep_name = 'General Ledger - HnsReport'
		ledger_url=f"{site_url}/app/query-report/{ledger_rep_name}"
		for row in report_data : 
			acc_details = '' 
			mparty_name = ''
			if mfilt_mode == 'GL Account' and minclude_provisional_transactions == 1 : 
				mparty = ''
				maccount  = '' if row.get('account') == None else row.get('account')
				mparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				mparent_account = hns.hns_mn(mparent_account,'Account')
				
				if len(maccount) >0 :
					filter_url =  f"{ledger_url}?filt_company={mfilt_company}&filt_mode={mfilt_mode}&filt_account={maccount}&filt_fdat={mfilt_fdat}&filt_tdat={mfilt_tdat}&show_anote=1"
					
					sql_det = f"select against,credit,debit,date_format(posting_date,'%d-%b-%y') as mdate \
									from`tabGL Entry` \
									where is_cancelled = 0 \
										and account = '{maccount}' \
										and posting_date >='{mfilt_fdat}'  \
										and posting_date<='{mfilt_tdat}'  \
										union all \
									select against,credit,debit,date_format(posting_date,'%d-%b-%y') as mdate \
									from `tabHns Provisional GL Entry` \
									where is_cancelled = 0 \
										and account = '{maccount}' \
										and posting_date >='{mfilt_fdat}'  \
										and posting_date<='{mfilt_tdat}'  \
									order by mdate "
		
					
			elif (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee') and minclude_provisional_transactions == 1: 
				mparty  = '' if row.get('party') == None else row.get('party')
				if len(mparty) >0 :
					#----- 
					mparty_name= hns.hns_mn(mparty,mfilt_mode)
					
					#filter_field = 'filt_cust' if mfilt_mode == 'Customer' else 'filt_supp'
					filter_field = 'filt_cust' if mfilt_mode == 'Customer' else 'filt_supp'  if mfilt_mode == 'Supplier' else 'filt_emp' 
					
					

					filter_url =  f"{ledger_url}?filt_company={mfilt_company}&filt_mode={mfilt_mode}&{filter_field}={mparty}&filt_fdat={mfilt_fdat}&filt_tdat={mfilt_tdat}&show_anote=1"
					#----- 
					sql_det = f"select against,credit,debit,date_format(posting_date,'%d-%b-%y') as mdate \
									from`tabGL Entry` \
									where is_cancelled = 0 \
										and party = '{mparty}' \
										and posting_date >='{mfilt_fdat}'  \
										and posting_date<='{mfilt_tdat}'  \
										union all \
								select against,credit,debit,date_format(posting_date,'%d-%b-%y') as mdate \
									from `tabHns Provisional GL Entry` \
									where is_cancelled = 0 \
										and party = '{mparty}' \
										and posting_date >='{mfilt_fdat}'  \
										and posting_date<='{mfilt_tdat}'  \
									order by mdate "

			if mshow_anote == 1 :
				det_data = frappe.db.sql(sql_det, as_dict=True);
				retval = '' 
				for row_det in det_data : 
					posting_date = '' if row_det.get('mdate') == None else row_det.get('mdate')
					against = '' if row_det.get('against') == None else row_det.get('against')[0:20]
					credit = 0 if row_det.get('credit') == None else row_det.get('credit')
					debit = 0 if row_det.get('debit') == None else row_det.get('debit')
					camt = hns.hns_cstr(debit,0,'comma')+'(Dr)' if debit >0 else hns.hns_cstr(credit,0,'comma')+'(Cr)'
					retval = retval+f"{camt}=>{against} {posting_date} <br>"
				acc_details = acc_details+retval
			#-------------- 
			op_dr_bal = row.get('op_dr') - row.get('op_cr')  if row.get('op_dr')>row.get('op_cr') else 0 
			op_cr_bal = row.get('op_cr') - row.get('op_dr')  if row.get('op_cr')>row.get('op_dr') else 0
			op_bal = op_dr_bal if op_dr_bal>0 else (-1)*op_cr_bal
			op_drcr = 'Dr' if op_dr_bal>0 else 'Cr'
			#--- 
			cl_dr_bal = row.get('dr_bal') - row.get('cr_bal')  if row.get('dr_bal')>row.get('cr_bal') else 0 
			cl_cr_bal = row.get('cr_bal') - row.get('dr_bal')  if row.get('cr_bal')>row.get('dr_bal') else 0
			cl_bal = cl_dr_bal if cl_dr_bal>0 else (-1)*cl_cr_bal
			cl_drcr = 'Dr' if cl_dr_bal>0 else 'Cr'
			###ref_link = f'<h5><a href= "{filter_url}"   target= "_blank"  ><u>Ledger</u></a></h5> ' 
			
			mstd='Standard'
			msyn='Yes'
			mled_url=f" {ledger_url}?filt_company={mfilt_company}&filt_doctype={mfilt_mode}&account={mparty}&filt_fdat={mfilt_fdat}&filt_tdat={mfilt_tdat}&filt_repo_type={mstd}&ledger_summary=No"
			###ref_link = f'<h5><a href= "{filter_url}"   target= "_blank"  ><u>Ledger</u></a></h5> ' +mled_url
			

			
			ref_link = f'<h5><a href= "{mled_url}"   target= "_blank"  ><u>Ledger</u></a></h5> ' 

			op_bal = abs(op_bal)
			cl_bal = abs(cl_bal)
			row.update({'party':mparty_name,'op_dr_bal':op_dr_bal,'op_cr_bal':op_cr_bal,'op_bal':op_bal,'op_drcr':op_drcr,\
						'cl_dr_bal':cl_dr_bal,'cl_cr_bal':cl_cr_bal,'cl_bal':cl_bal,'cl_drcr':cl_drcr,\
						'acc_details':acc_details,'ref_link':ref_link})
			

	#============================================Close Provisional Entry=====================================================

	### START Add OPN and CLS with +/- 24/09/2024=================================================
	for row in report_data :
		row.update({'opn':float(row.get('op_dr'))-float(row.get('op_cr'))})
		row.update({'cls':float(row.get('dr_bal'))-float(row.get('cr_bal'))})

	### START Add OPN and CLS with +/- 24/09/2024=================================================



	#-------------- 
	if mfilt_mode == 'GL Account' : 
		grp_subgrp_option = '~show_report_summary'  if mshow_grp_subgrp_summary == 1 else ''
		merged_separate = 'merged' if mshow_separate_grp_subgrp == 0 else 'separate'
		merged_separate = merged_separate+grp_subgrp_option
		if mfilt_sort == 'Group Wise'    :
		###parameters = f"{merged_separate},root_type,parent_account,account_name,op_bal,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal,opn,cls"
			parameters = f"{merged_separate},root_type,parent_account,account_name,opn,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal,opn,cls"
		else :
			mshow_grp_subgrp_summary = 0
			grp_subgrp_option = '~show_report_summary'  if mshow_grp_subgrp_summary == 1 else ''
			merged_separate = 'merged' if mshow_separate_grp_subgrp == 0 else 'separate'
			merged_separate = merged_separate+grp_subgrp_option
			###parameters = f"{merged_separate}~no_sub_totals,,,account_name,op_bal,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal"
			parameters = f"{merged_separate}~no_sub_totals,,,account_name,opn,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal,cls"
		report_data = hns.hns_report_grp_subgrp(report_data,parameters)

	#-------------------------------
	if mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' : 
		grp_subgrp_option = '~show_report_summary'  if mshow_grp_subgrp_summary == 1 else ''
		merged_separate = 'merged' if mshow_separate_grp_subgrp == 0 else 'separate'
		merged_separate = merged_separate+grp_subgrp_option
		if mfilt_sort == 'Group Wise'    :
			###parameters = f"{merged_separate},root_type,party_group,party,op_bal,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal"
			parameters = f"{merged_separate},root_type,party_group,party,opn,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal,cls"
		else :
			mshow_grp_subgrp_summary = 0
			grp_subgrp_option = '~show_report_summary'  if mshow_grp_subgrp_summary == 1 else ''
			merged_separate = 'merged' if mshow_separate_grp_subgrp == 0 else 'separate'
			merged_separate = merged_separate+grp_subgrp_option
			###parameters = f"{merged_separate}~~no_sub_totals,,,party,op_bal,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal"
			parameters = f"{merged_separate}~~no_sub_totals,,,party,opn,dr_tot,cr_tot,cl_bal,op_dr_bal,op_cr_bal,cl_dr_bal,cl_cr_bal,cls"
			
		report_data = hns.hns_report_grp_subgrp(report_data,parameters)

	#---------
	report_columns=[]
	if mfilt_mode == 'GL Account' :
		if mshow_separate_grp_subgrp == 1 and mshow_group == 1:
			report_columns=report_columns+hns.create_cols("root_type","Account Type",'Data','left',150)
			report_columns=report_columns+hns.create_cols("parent_account","Account Group",'Data','left',200)
		report_columns=report_columns+hns.create_cols("account_name","Account Name",'Data','left',300)
		if mshow_voucher_type == 1 :
			report_columns=report_columns+hns.create_cols("voucher_type","Voucher Type",'Data','left',150)

	elif mfilt_mode == 'Customer' or mfilt_mode == 'Supplier' or mfilt_mode == 'Employee':
		if mshow_separate_grp_subgrp == 1 :
			if (mfilt_mode == 'Customer' or mfilt_mode == 'Supplier') and mshow_group == 1 :
				###report_columns=report_columns+hns.create_cols("root_type","Party Type",'Data','left',150)
				report_columns=report_columns+hns.create_cols("party_group","Party Group",'Data','left',150)
			report_columns=report_columns+hns.create_cols("party","Party Name",'Data','left',300)
			if mshow_voucher_type == 1 :
				report_columns=report_columns+hns.create_cols("voucher_type","Voucher Type",'Data','left',150)
	#---
	if mshow_opbal == 1 :
		if mshow_compact == 1 :
			###report_columns=report_columns+hns.create_cols("op_bal","Opening Bal",'Float','right',150,2)
			report_columns=report_columns+hns.create_cols("opn","Opening Bal",'Float','right',150,2)
			
			report_columns=report_columns+hns.create_cols("op_drcr"," Dr/Cr ",'Data','right',65,0)
		else : 
			report_columns=report_columns+hns.create_cols("op_dr_bal","Dr Opening Bal",'Float','right',150,2)
			report_columns=report_columns+hns.create_cols("op_cr_bal","Cr Opening Bal",'Float','right',150,2)
	#--- 
	report_columns=report_columns+hns.create_cols("dr_tot","Dr Amt",'Float','right',150,2)
	report_columns=report_columns+hns.create_cols("cr_tot","Cr Amt",'Float','right',150,2)

	#---
	if mshow_compact == 1 :
		###report_columns=report_columns+hns.create_cols("cl_bal","Closing Bal",'Float','right',150,2)
		report_columns=report_columns+hns.create_cols("cls","Closing Bal",'Float','right',150,2)
		
		report_columns=report_columns+hns.create_cols("cl_drcr"," Dr/Cr ",'Data','right',65,0)
	else : 
		report_columns=report_columns+hns.create_cols("cl_dr_bal","Dr Closing Bal",'Float','right',150,2)
		report_columns=report_columns+hns.create_cols("cl_cr_bal","Cr Closing Bal",'Float','right',150,2)
	#---
	report_columns=report_columns+hns.create_cols("ref_link","Link",'Data','left',75)
	#---
	if mshow_anote == 1 :
		report_columns=report_columns+hns.create_cols("acc_details","Account Details",'Data','left',200)

	if mshow_misc_cols == 1 :
		#---
		report_columns=report_columns+hns.create_cols("op_dr","Opn Dr Tot",'Float','right',120,2)
		report_columns=report_columns+hns.create_cols("op_cr","Opn Cr Tot",'Float','right',120,2)
		#---
		report_columns=report_columns+hns.create_cols("dr_bal","Dr Tot",'Float','right',120,2)
		report_columns=report_columns+hns.create_cols("cr_bal","Cr Tot",'Float','right',120,2)
	#=================================================================================================
	"""
	###---Update For Closing Stock
	if msave_trbal_data == 1 : 
		sql_cstk=" select sum(stock_value) cl_stk \
					from \
					( \
					select row_number()  over(partition by item_code,warehouse order by item_code,warehouse,creation desc) as Xsrno, \
					name,item_code,warehouse,actual_qty,valuation_rate,posting_date,qty_after_transaction,stock_value \
					from `tabStock Ledger Entry` \
					) xyz \
					where Xsrno=1 "   

		cl_stk = frappe.db.sql(sql_cstk, as_dict=True);
		if cl_stk == [{'cl_stk': None}] :
			cl_stk_val = 1223334444
		else :
			#cl_stk_val = cl_stk
			cl_stk_val = cl_stk[0].cl_stk        
	###---Closing Stock Close
	"""



	#=================================================================================
	if msave_trbal_data == 1 : 
		fmt_fdat = hns.hns_date_2_fmtdate(mfilt_fdat,'ddmmmyy')
		fmt_tdat = hns.hns_date_2_fmtdate(mfilt_tdat,'ddmmmyy')
			
		mtrbal_period = f"{fmt_fdat} to {fmt_tdat}"
		muser = frappe.session.user
		mtoday= hns.hns_today('now_formatted')
		mtb_generation_details = mtoday+'~'+muser
		###mtrbal_name = f"{mtrbal_period}~{mfilt_company}~TB"
		if minclude_provisional_transactions == 1 :
			mtrbal_name = f"{mtrbal_period}~{mfilt_company}~Prov~TB"
		else :
			mtrbal_name = f"{mtrbal_period}~{mfilt_company}~TB"
		
		mdoctype = "Hns Trial Balance"
		frappe.delete_doc(mdoctype, mtrbal_name)
		frappe.db.commit()
		#---- 
		trbal_doc = frappe.get_doc({
			"doctype": mdoctype,
			"trbal_name": mtrbal_name,
			"company" : mfilt_company,
			"closing_stock_value" : mfilt_clos_stk_val,
			"include_provisional" : minclude_provisional_transactions,
			"period_code" : mtrbal_period,
			"tb_generation_details":mtb_generation_details,
			"from_date":mfilt_fdat,
			"upto_date":mfilt_tdat
			})
		trbal_doc.insert()
		trbal_doc.save()
		frappe.db.commit()
		

		doc = frappe.get_doc("Hns Trial Balance",{"trbal_name":mtrbal_name})
		for row in report_data : 
			maccount = '' if row.get('account') == None else row.get('account')
			if len(maccount)>0 : 
				doc.append("trial_bal_detail",{
					"account":maccount,
					"opening_dr_bal": row.get('op_dr_bal'),
					"opening_cr_bal": row.get('op_cr_bal'),
					"period_dr_tot": row.get('dr_tot'),
					"period_cr_tot": row.get('cr_tot'),
					"closing_cr_bal": row.get('cl_cr_bal'),
					"closing_dr_bal": row.get('cl_dr_bal')
					}
				)
		doc.save()
		frappe.db.commit()





	### START Special update for negative sign removal 25/04/2024 ======================================== 
	report_data1=[{}]
	for row in report_data :
		if row.get('opn') :
			row.update({'opn':abs(row.get('opn'))})
		if row.get('cls') :
			row.update({'cls':abs(row.get('cls'))})
	### END Special update for negative sign removal 25/04/2024 ========================================

	
	data = report_columns,report_data,report_header,chart,report_card_summary
	return data