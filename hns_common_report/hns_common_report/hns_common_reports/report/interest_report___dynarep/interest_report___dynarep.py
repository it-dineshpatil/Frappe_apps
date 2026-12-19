# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#=================================
# 27 Feb 26
# New Dynarep functions implemented to avoide old 
## and new function conflict and Prepared report non working issue.
# 12 Feb 26
# Posting bug rectified it was due to Hns Reort choice 
## does not defined account as a group with Total.
# 02 Feb 26
# Extra filter and blank tds bug rectified# 
# Account filter for Interest modified for company wise 
# 21 Jan 26
# Company filter not working on TDS corrected
# 09 Dec 25
# external doctype join function added
# 06 Nov 25
# Posting of TDS for Supplier included
# 3 stage wise reports Optimised i.e. unnessary columns removed
## Only That partticular stage related fields will show.
## 1] Interest Calculation view stage detaild
## 2] Pre Posting Information stage 
## 3] Post Posting Information stage 
# 05 Sep 25
# Note: 8 filters conbined to 3 filters (Type,Account,Customer,Supplier with their groups and Employee )
# 04 Sep 25
# Bug rectified for Account code and Interest posting
# 28 Aug 25
# Account/Party name added in report part in place of code
# Interest amount rounded
# Rounded Interest amount will be posted in Journal Entry
# 07 jul 25
# Bug rectified in posting voucher series error
# ver 19 jun 25
# Auto account group in report choice bug rectified
# ver 29 apr 25
# Auto Interest posting in Journal Entry
# ver 12 apr 25
# Customer, Supplier and Employee wise options added.
# ver 06 Jan 25
# Report name corrected
# Updated to Standard
#=================================
global mfilt_repo_type,mcolor1,mfilt_fdat,mfilt_tdat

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
	report_header = '<b>Interest Report - DynaRep</b>'
	mreport_name = "Interest Report - DynaRep"
	report_name = mreport_name
	chart = None
	report_card_summary = None

	mfilt_repo_type = filters.filt_repo_type
	mfilt_period = filters.filt_period
	mfilt_fdat = filters.from_date
	mfilt_tdat = filters.to_date
	mfilt_company = filters.company
	mfilt_exaccount = filters.exaccount
	mfilt_paidrate = filters.paidrate
	mfilt_recrate = filters.recrate
	mfilt_year_days = filters.year_days
	mrate_from_master = 0 if filters.rate_from_master == None else filters.rate_from_master

	#---12/04/2024
	mfilt_type = '' if filters.filt_type == None else filters.filt_type
	if mfilt_type == 'GL Account' :
		maccount = 'account'
		where_party_type =f""
	elif mfilt_type == 'Customer' :
		maccount = 'party'
		where_party_type =f" and party_type = '{mfilt_type}' "
	elif mfilt_type == 'Supplier' :
		maccount = 'party'
		where_party_type =f" and party_type = '{mfilt_type}'" 
	elif mfilt_type == 'Employee' :
		maccount = 'party'
		where_party_type =f" and party_type = '{mfilt_type}'"   



	mfilt_account ='' if filters.filt_account == None else filters.filt_account
	mfilt_accountgrps = '' if filters.account_grp == None else filters.account_grp


	mfilt_against_account = '' if filters.filt_against_account == None else filters.filt_against_account
	mfilt_against_account = ", ".join([f"'{code}'" for code in mfilt_against_account])
	where_filter_against_ac =  f" and  ifnull(against,'') not IN ({mfilt_against_account})" if mfilt_against_account else ""

	#---


	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice





	where7 =  f" and posting_date >= '{mfilt_fdat}'" if mfilt_fdat else ""
	where8 =  f" and posting_date <= '{mfilt_tdat}'" if mfilt_tdat else ""

	where7_f =  f" and  '{mfilt_fdat}' >= from_date " if mfilt_fdat else ""
	where8_t =  f" and  '{mfilt_tdat}' <= to_date " if mfilt_tdat else ""

	fromdate =  f" and posting_date <'{mfilt_fdat}'" if mfilt_fdat else ""

	where9 =  f" '{mfilt_fdat}'"
	where10 = f"'{mfilt_tdat}'"



	#---27/05/2025
	if mrate_from_master == 1 and mfilt_type == 'GL Account':
		where11 = f" (select custom_int_rate from `tabAccount` where name=z.account) " 
	elif mrate_from_master == 1 and mfilt_type == 'Customer':
		where11 = f" (select custom_int_rate from `tabCustomer` where name=z.account)  "
	elif mrate_from_master == 1 and mfilt_type == 'Supplier':
		where11 = f" (select custom_int_rate from `tabSupplier` where name=z.account)  " 
	else :
		where11 = str(mfilt_paidrate) if mfilt_paidrate else "18"
	#---

	#---28/01/26
	mdays_incl_ldt = 0 if filters.days_incl_ldt == None else filters.days_incl_ldt

	#===

	###where12 = str(mfilt_recrate) if mfilt_recrate else "18"
	where13 = str(mfilt_year_days) if mfilt_year_days else "360"


	#---12/04/2025
	accountfilter_g = f""
	accountfilter = f""
	if mfilt_type == "GL Account" :
		if mfilt_accountgrps :
			accountfil_g = ", ".join([f"'{code}'" for code in mfilt_accountgrps])
			accountfilter_g =  f" and  account IN (select name from `tabAccount`\
			where parent_account in ({accountfil_g}))" if mfilt_accountgrps else ""
		if mfilt_account :
			accountfil = ", ".join([f"'{code}'" for code in mfilt_account])
			accountfilter =  f" and  account IN ({accountfil})" if mfilt_account else ""
	
	elif mfilt_type == "Customer" :
		if mfilt_accountgrps :
			accountfil_g = ", ".join([f"'{code}'" for code in mfilt_accountgrps])
			accountfilter_g =  f" and party_type = 'Customer' and party IN (select name from `tabCustomer`\
								where customer_group in ({accountfil_g}))" if mfilt_accountgrps else ""
		if mfilt_account :
			accountfil = ", ".join([f"'{code}'" for code in mfilt_account])
			accountfilter =  f" and party_type = 'Customer' and party IN ({accountfil})" if mfilt_account else ""        

	elif mfilt_type == "Supplier" :
		if mfilt_accountgrps :
			accountfil_g = ", ".join([f"'{code}'" for code in mfilt_accountgrps])
			accountfilter_g =  f" and party_type = 'Supplier' and party IN (select name from `tabSupplier`\
								where supplier_group in ({accountfil_g}))" if mfilt_accountgrps else ""
		if mfilt_account :
			accountfil = ", ".join([f"'{code}'" for code in mfilt_account])
			accountfilter =  f" and party_type = 'Supplier' and  party IN ({accountfil})" if mfilt_account else ""  

	elif mfilt_type == "Employee" :
		#if mfilt_employee :
		accountfil = ", ".join([f"'{code}'" for code in mfilt_account])
		accountfilter =  f" and party_type = 'Employee' and  party IN ({accountfil})" if mfilt_account else ""
	else :
		accountfilter =""
	#---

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

	sql = None 
	#--- 12/04/2025
	sql = f"with intcalc as  \
				(  \
					Select  \
						row_number() over(partition by account order by account,dat) id ,T0.* \
					from ( \
					Select  \
						{maccount} account \
						,(case when sum(debit-credit)<0 then abs(sum(debit-credit)) else 0 end) credit   \
						,(case when sum(debit-credit)>0 then abs(sum(debit-credit)) else 0 end)  debit \
						,"+ where9 +" dat,0 voucher_no, 'Opening' voucher_subtype  \
						,( \
							CASE \
									WHEN SUM(debit - credit) > 0 THEN ABS(SUM(debit - credit)) \
									ELSE 0 \
								END \
								- \
								CASE \
									WHEN SUM(debit - credit) < 0 THEN ABS(SUM(debit - credit)) \
									ELSE 0 \
								END \
							) AS difference \
							"+hns.set_additional_fields(filters.filt_repo_choice)+ f" \
					From `tabGL Entry`  \
					Where  company = '{mfilt_company}' and docstatus=1  and is_cancelled !=1 " + fromdate +where_party_type + accountfilter_g + accountfilter + where_filter_against_ac \
					+ hns.set_preset_filters(filters.filt_repo_choice)+ f" \
					group by account \
				union all \
					Select  \
						{maccount} account ,round(credit,2),round(debit,2) \
						,posting_date dat,voucher_no,ifnull(voucher_subtype,'') voucher_subtype  \
						,debit - credit as credebit \
						"+ hns.set_additional_fields(filters.filt_repo_choice)+ f" \
					From `tabGL Entry`  \
					Where company = '{mfilt_company}' and docstatus=1 and is_cancelled !=1 " + where7 + where8 +where_party_type + accountfilter_g + accountfilter + where_filter_against_ac \
					+ hns.set_preset_filters(filters.filt_repo_choice)+ f" \
					) T0 \
				)  \
				\
				Select \
					z.* ,round((z.days*z.balance* " +where11+")/("+where13+" * 100 ),0) intamt,  \
					round((z.days*z.balance* " +where11+")/("+where13+" * 100 )*tax_withholding_rate/100,0)  tds_amt_d \
				From  \
					(  \
						Select ifnull(c.tax_withholding_category,'') tax_withholding_category,ifnull(xx.tax_withholding_rate,0)tax_withholding_rate,\
						ifnull(xx.account,'') tds_account,\
							x.* ,case when ifnull(DATEDIFF(y.dat, x.dat),-1)=-1 then DATEDIFF(" + where10 + f",x.dat)+ {mdays_incl_ldt}  else DATEDIFF(y.dat, x.dat)  end days  \
							,(select sum(debit-credit) from intcalc where account=x.account and id<=x.id ) balance  \
							,(case when a.account_name is not null then a.account_name \
							when b.customer_name is not null then b.customer_name  \
							when c.supplier_name is not null then c.supplier_name   \
							when d.employee_name is not null then d.employee_name   \
							else '' end) account_name  \
						From intcalc x  \
					left JOIN intcalc y ON y.account=x.account and x.id = y.id - 1  \
						left join `tabAccount` a on x.account =a.name \
						left join `tabCustomer` b on x.account =b.name \
						left join `tabSupplier` c on x.account =c.name \
						left join `tabEmployee` d on x.account =d.name \
						left join (select aa.name,bb.tax_withholding_rate,cc.account \
							from `tabTax Withholding Category` aa \
							left join `tabTax Withholding Rate` bb on aa.name=bb.parent "+ where7_f + where8_t +f"\
							left join `tabTax Withholding Account` cc on aa.name=cc.parent \
							where cc.company = '{mfilt_company}' ) xx \
							on c.tax_withholding_category = xx.name " \
						+hns.add_join_table(filters.filt_repo_choice)+ f" \
				) z "
	#---


	###frappe.msgprint(msg=f" sql-000:  {sql}      ",title='Debug !!! ' )
	det_report_data = frappe.db.sql(sql, as_dict=True);
	###frappe.msgprint(msg=f" sql:223-0000  {det_report_data}      ",title='Debug !!! ' )
	###frappe.log_error("256",det_report_data) 

	report_data = det_report_data
	col_string = []
	col_string = hns.set_df_column("voucher_subtype","Vocuher Type","Data",'left',200)
	col_string = col_string+hns.set_df_column("voucher_no","Voucher No","Data",'left',200)
	col_string = col_string+hns.set_df_column("account","Account","Data",'left',200,0,'',1,'1','1')
	col_string = col_string+hns.set_df_column("dat","Date","Date",'left',150)
	col_string =col_string+hns.set_df_column("days","Days","Data",'left',120)
	col_string =col_string+hns.set_df_column("credit","Credit","Float",'left',150)
	col_string =col_string+hns.set_df_column("debit","Debit","Float",'right',100)
	col_string =col_string+hns.set_df_column("balance","Balance","Float",'right',100)
	col_string =col_string+hns.set_df_column("intamt","Interest Amt","Float",'right',100)
	col_string = col_string+hns.set_df_column("id","Id","Data",'left',200)
	col_string =col_string+hns.set_df_column("difference","Bal Amt","Float",'right',100)
	#col_string =col_string+hns.set_df_column("chk_data","Already Entered Tag","Data",'left',200,0,"",0)


	col_string =col_string+hns.set_df_column("account_name","Account Name","Data",'left',200)

	#col_string =col_string+hns.set_df_column("party_dr","Debit Party","Data",'left',200)
	#col_string =col_string+hns.set_df_column("party_cr","Credit Party","Data",'left',200)
	#col_string =col_string+hns.set_df_column("account_dr","Debit Ac","Data",'left',200)
	#col_string =col_string+hns.set_df_column("account_cr","Credit Ac","Data",'left',200)

	if mfilt_type == 'Supplier' :
		col_string =col_string+hns.set_df_column("tax_withholding_category","TDS Category","Data",'left',200)
		col_string =col_string+hns.set_df_column("tds_account","TDS Account","Data",'left',200)
		col_string =col_string+hns.set_df_column("tax_withholding_rate","TDS Rate","Float",'right',100)
		col_string =col_string+hns.set_df_column("tds_amt_d","TDS Amt","Float",'right',100)

	#col_string =col_string+hns.set_df_column("dr_tds_party","Dr TDS Party","Data",'left',200)
	#col_string =col_string+hns.set_df_column("tds_debit","TDS Debit","Data",'left',200)
	#col_string =col_string+hns.set_df_column("cr_tds_ac","Cr TDS Ac","Data",'left',200)
	#col_string =col_string+hns.set_df_column("tds_credit","TDS Credit","Data",'left',200)
	#col_string =col_string+hns.set_df_column("cr_tds_party","Cr TDS Party","Data",'left',200)
	#col_string =col_string+hns.set_df_column("dr_tds_ac","Dr TDS Ac","Data",'left',200)



	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1



	###result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
	#result = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
	result = hns.gen_report(report_data,'Interest Report - DynaRep',filters.filt_repo_choice,col_string)


	display_data = result[1]
	column = result[0]

	#frappe.log_error("309",display_data) 
	#frappe.log_error("310",column) 

	""" # START 27/02/2026--------------------------------------------------------------------------------------------
	for row in display_data :
		mac_name = ''
		if 'aa' in row.get('sort_order') :
			mparty_ac = row.get('voucher_subtype')
			mparty_ac = mparty_ac.replace('=','')
			mparty_ac = mparty_ac.replace('/','')
			mparty_ac = mparty_ac.replace('>','')
			mparty_ac = mparty_ac.replace('<','')

			if mfilt_type == 'GL Account' :
				mac_name = frappe.db.get_value('Account',mparty_ac.strip(),'account_name')
			elif mfilt_type == 'Customer' :
				mac_name = frappe.db.get_value('Customer',mparty_ac.strip(),'customer_name')
			elif mfilt_type == 'Supplier' :
				mac_name = frappe.db.get_value('Supplier',mparty_ac.strip(),'supplier_name')
			elif mfilt_type == 'Employee' :
				mac_name = frappe.db.get_value('Employee',mparty_ac.strip(),'employee_name')
			if mac_name :
				row.update({'voucher_subtype':'<b>'+mac_name+'</b>'})

	""" # END 27/02/2026 ===========================================================================================       
	#---27/02/2026
	
	for row in display_data :
		mac_name = ''
		if row.get('formatter') :			
		
			mparty_ac = row.get('voucher_subtype')
			mparty_ac = mparty_ac.replace('=','')
			mparty_ac = mparty_ac.replace('/','')
			mparty_ac = mparty_ac.replace('>','')
			mparty_ac = mparty_ac.replace('<','')

			if mfilt_type == 'GL Account' :
				mac_name = frappe.db.get_value('Account',mparty_ac.strip(),'account_name')
			elif mfilt_type == 'Customer' :
				mac_name = frappe.db.get_value('Customer',mparty_ac.strip(),'customer_name')
			elif mfilt_type == 'Supplier' :
				mac_name = frappe.db.get_value('Supplier',mparty_ac.strip(),'supplier_name')
			elif mfilt_type == 'Employee' :
				mac_name = frappe.db.get_value('Employee',mparty_ac.strip(),'employee_name')
			if mac_name :
				row.update({'voucher_subtype':'<b>'+mac_name+'</b>'})
	#===
			

	#frappe.log_error("361",display_data)        
	#frappe.log_error("362",column) 
	#frappe.log_error("363",report_header) 

	#data = para[2],display_data,report_header 
	data = column,display_data,report_header 












	#--- START 04/09/2025
	###frappe.msgprint(msg=f" sql-333:  {sql}      ",title='Debug !!! ' )
	posting_data = frappe.db.sql(sql, as_dict=True);

	posting_data_set = hns.gen_report(posting_data,'Interest Report - DynaRep',filters.filt_repo_choice,col_string)
	report_data = posting_data_set[1]
	#--- END 04/09/2025



	#frappe.throw(msg=f" sql-390-:  {report_data}      ",title='Debug !!! ' )  
	#---27/02/2026
	for row in report_data :
		if row.get('formatter') and 'Sub Total' not in row.get('voucher_subtype') and 'Grand Total' not in row.get('voucher_subtype'):
			row.update({'sort_order':'faa'})
		elif row.get('formatter') and ('Sub Total' in row.get('voucher_subtype') or 'Grand Total' in row.get('voucher_subtype')):  
			row.update({'sort_order':'fzz'})
		else :
			row.update({'sort_order':'fbbb'})
	#===



	#--- 27/04/2025 Data Posting section starts ========================================================================================
	if filters.post_to_journal == 1 :
		mposting_series =filters.posting_series if filters.posting_series else filters.posting_series_a

		if filters.int_account and mposting_series and filters.filt_type and filters.posting_date :
			mpost_type = filters.post_type
			mposting_date = filters.posting_date

			mparty_type = mfilt_type
			mint_account = filters.int_account
			
			mtds_ac = ''
			mtds_amt = 0
			
			#--- Summary dictionery creation for posting
			mposting_doctype = filters.posting_doctype if filters.posting_doctype else 'Hns Provisional Entry'
			post_report_data = []
			mparty = ''
			mint_amt = 0 

			
			for row in report_data :
				if 'aa' in row.get('sort_order') :
					mparty = row.get('voucher_subtype')
					mparty = mparty.replace('=','')
					mparty = mparty.strip()
				
				if 'aa' not in row.get('sort_order') and 'fzz' not in row.get('sort_order'):
					mtds_ac = row.get('tds_account')
				
				#--- 02/02/2026
				if 'fzz' in row.get('sort_order') :
					if row.get('intamt') :
						mint_amt = abs(row.get('intamt'))
					if row.get('tds_amt_d') :    
						mtds_amt = abs(row.get('tds_amt_d'))
				#===    
				
				if mparty_type != 'GL Account' and mparty_type != 'Supplier' and 'Grand Total' not in row.get('voucher_subtype')  :    
				###if mparty_type != 'GL Account' and 'Grand Total' not in row.get('voucher_no')  :  
					
					
					if 'fzz' in row.get('sort_order') and float(row.get('intamt')) < 0 :
						post_report_data.append({'account_cr':'','party_type_cr':mparty_type,'party_cr': mparty,\
						'credit':mint_amt,\
						'account_dr':mint_account,'party_type_dr':'','party_dr':'',\
						'debit':mint_amt,'chk_data' :'', \
						'voucher_type':mpost_type,'naming_series':mposting_series,'company':mfilt_company,'posting_date':mposting_date })
						mparty = ''
					
					elif 'fzz' in row.get('sort_order') and float(row.get('intamt')) > 0 :
						
						post_report_data.append({'account_dr':'','party_type_dr':mparty_type,'party_dr':mparty,\
						'debit':mint_amt,\
						'account_cr':mint_account,'party_type_cr':'','party_cr':'',\
						'credit':mint_amt,'chk_data' :'',
						'voucher_type':mpost_type,'naming_series':mposting_series,'company':mfilt_company,'posting_date':mposting_date }) 
					
				
					
				elif mparty_type == 'GL Account' and 'Grand Total' not in row.get('voucher_subtype')  :
				###elif mparty_type == 'GL Account' and 'Grand Total' not in row.get('voucher_no')  :
					if 'fzz' in row.get('sort_order') and float(row.get('intamt')) < 0 :
						
						post_report_data.append({'account_cr':mparty,'party_type_cr':'','party_cr': '',\
						'credit':mint_amt,\
						'account_dr':mint_account,'party_type_dr':'','party_dr':'',\
						'debit':mint_amt,'chk_data' :'', \
						'voucher_type':mpost_type,'naming_series':mposting_series,'company':mfilt_company,'posting_date':mposting_date })
						
						mparty = ''
						
					elif 'fzz' in row.get('sort_order') and float(row.get('intamt')) > 0 :
						
						post_report_data.append({'account_dr':mparty,'party_type_dr':'','party_dr':'',\
						'debit':mint_amt,\
						'account_cr':mint_account,'party_type_cr':'','party_cr':'',\
						'credit':mint_amt,'chk_data' :'', \
						'voucher_type':mpost_type,'naming_series':mposting_series,'company':mfilt_company,'posting_date':mposting_date }) 
							
						mparty = ''
					
	#--- START 06/11/2025 -------------------------------------------------------------------------------
				elif mparty_type == 'Supplier' and 'Grand Total' not in row.get('voucher_subtype')  : 
					
					if 'fzz' in row.get('sort_order') and float(row.get('intamt')) < 0 :
						post_report_data.append({'account_cr':'','party_type_cr':mparty_type,'party_cr': mparty,\
						'credit':mint_amt,\
						'account_dr':mint_account,'party_type_dr':'','party_dr':'',\
						'debit':mint_amt,'chk_data' :'', \
						'dr_tds_party': mparty,'tds_debit':mtds_amt,'cr_tds_ac':mtds_ac,'tds_credit': mtds_amt, \
						'cr_tds_party':'','dr_tds_ac':'','tds_debit': mtds_amt, \
						'voucher_type':mpost_type,'naming_series':mposting_series,'company':mfilt_company,'posting_date':mposting_date })
						mparty = ''
					
					elif 'fzz' in row.get('sort_order') and float(row.get('intamt')) > 0 :
						
						post_report_data.append({'account_dr':'','party_type_dr':mparty_type,'party_dr':mparty,\
						'debit':mint_amt,\
						'account_cr':mint_account,'party_type_cr':'','party_cr':'',\
						'credit':mint_amt,'chk_data' :'', \
						'cr_tds_party': mparty,'tds_credit':mtds_amt,'dr_tds_ac':mtds_ac,'tds_debit': mtds_amt, \
						'dr_tds_party':'','cr_tds_ac':'', \
						'voucher_type':mpost_type,'naming_series':mposting_series,'company':mfilt_company,'posting_date':mposting_date }) 
					
	#--- END 06/11/2025 ---------------------------------------------------------------------------------
				mtds_amt = 0
				mint_amt = 0
			
			
			
				
			#==========================================
			#--- Check Field to avoide re-entry
			for i in post_report_data:
				if mparty_type != 'GL Account' :
					mdata = f"""select group_concat(a.name,' / ',a.parent separator '||') matching_entry_id from `tabJournal Entry Account` a
							left join `tabJournal Entry` b on b.name=a.parent
							where ifnull(a.party,'')=(case when '{i.get('party_cr')}' is not null and '{i.get('party_cr')}' != '' then '{i.get('party_cr')}'
							else '{i.get('party_dr')}' end)
							and b.posting_date='{i.get('posting_date')}' """
				
					mmdata = frappe.db.sql(mdata,as_list=1)

					if mmdata :
						i.update({'chk_data': mmdata[0][0]})
					
					
					
					#~~~
					if i.get('party_cr') :
						mdata = f"""select a.account matching_entry_id from `tabParty Account` a
						where (a.parent='{i.get('party_cr')}')
						and a.company='{i.get('company')}' """
						mmdata = frappe.db.sql(mdata,as_list=1)
						if mmdata :
							i.update({'account_cr': mmdata[0][0],'dr_tds_ac':mmdata[0][0]})               
					if i.get('party_dr') :
						mdata = f"""select a.account matching_entry_id from `tabParty Account` a
						where (a.parent='{i.get('party_dr')}')
						and a.company='{i.get('company')}' """
						mmdata = frappe.db.sql(mdata,as_list=1)
						if mmdata :
							i.update({'account_dr': mmdata[0][0],'cr_tds_ac':mmdata[0][0]})    
					#~~~
				else :
				
					mdata = f"""select group_concat(a.name,' / ',a.parent separator '||') matching_entry_id from `tabJournal Entry Account` a
					left join `tabJournal Entry` b on b.name=a.parent
					where a.account=(case when a.account is not null and a.account !='' then '{i.get('account_dr')}' else '{i.get('account_cr')}' end)
					and b.posting_date='{i.get('posting_date')}' """

					mmdata = frappe.db.sql(mdata,as_list=1)
					if mmdata :
						i.update({'chk_data': mmdata[0][0]})
				
			
				
	#--- START 06/11/2025 ----------------------------------------------------------------------------------------        
			
			col_string = []
			col_string =col_string+hns.set_df_column("chk_data","Already Entered Tag","Data",'left',200)
			col_string =col_string+hns.set_df_column("credit","Credit","Float",'left',150)
			col_string =col_string+hns.set_df_column("debit","Debit","Float",'right',100)        
			col_string =col_string+hns.set_df_column("party_dr","Debit Party","Data",'left',200)
			col_string =col_string+hns.set_df_column("party_cr","Credit Party","Data",'left',200)
			col_string =col_string+hns.set_df_column("account_dr","Debit Ac","Data",'left',200)
			col_string =col_string+hns.set_df_column("account_cr","Credit Ac","Data",'left',200)
			
			if mfilt_type == 'Supplier' :
				col_string =col_string+hns.set_df_column("dr_tds_party","Dr TDS Party","Data",'left',200)
				col_string =col_string+hns.set_df_column("tds_debit","TDS Debit","Data",'left',200)
				col_string =col_string+hns.set_df_column("cr_tds_ac","Cr TDS Ac","Data",'left',200)
				col_string =col_string+hns.set_df_column("tds_credit","TDS Credit","Data",'left',200)
				col_string =col_string+hns.set_df_column("cr_tds_party","Cr TDS Party","Data",'left',200)
				col_string =col_string+hns.set_df_column("dr_tds_ac","Dr TDS Ac","Data",'left',200)         
			
					
			
		
	#--- END 06/11/2025 ------------------------------------------------------------------------------------------         
			###data = para[2],post_report_data 
			data = col_string,post_report_data 
			
			
			
	
			
			
			#==========================================
			if filters.final_posting_conf == "YES" :
	#--- Final Data Posting area starts ================================================================================
				
			
				for row in post_report_data:
					
					if row.get('chk_data') :
						frappe.msgprint(msg=f" Entry Sames Account/Party Same Date Already Exists {row.get('chk_data')}||{row}     ",title='Alert !!! ' )
					else :    
						# Part-A: Document Initialization
						mdoctype = mposting_doctype

						journal_posting = frappe.get_doc({
							"doctype": mdoctype,
							"voucher_type": row.get('voucher_type'),
							"naming_series": row.get('naming_series'),
							"company": row.get('company'),
							"posting_date": row.get('posting_date'),
						})
		
						# Part-B: Debit Line Entry
						journal_posting.append("accounts", {
							"account": row.get('account_dr'),
							"party_type": row.get('party_type_dr') or '',
							"party": row.get('party_dr') or '',
							"debit_in_account_currency": row.get('debit'),
							"credit_in_account_currency": 0
						})
						

						# Part-C: Credit Line Entry
						journal_posting.append("accounts", {
							"account": row.get('account_cr'),
							"party_type": row.get('party_type_cr') or '',
							"party": row.get('party_cr') or '',
							"credit_in_account_currency": row.get('credit'),
							"debit_in_account_currency": 0
						})
	#--- START 06/11/2025 ---------------------------------------------------------------------------------------------------
						#---02/02/2026
						if (row.get('tds_credit') or row.get('tds_debit')) and   row.get('tds_credit')>0 and row.get('tds_debit')>0 :
						#===    
							# Part-BB: Debit Line Entry
							journal_posting.append("accounts", {
								"account": row.get('dr_tds_ac'),
								"party_type": row.get('party_type_cr') or '',
								"party": row.get('dr_tds_party') or '',
								"debit_in_account_currency": row.get('tds_debit'),
								"credit_in_account_currency": 0
							})
							

							# Part-CC: Credit Line Entry
							journal_posting.append("accounts", {
								"account": row.get('cr_tds_ac'),
								"party_type": row.get('party_type_dr') or '',
								"party": row.get('cr_tds_party') or '',
								"credit_in_account_currency": row.get('tds_credit'),
								"debit_in_account_currency": 0
							})
										
	#--- END 06/11/2025 -----------------------------------------------------------------------------------------------------
						
						
						# Save and commit
						journal_posting.insert()
						frappe.db.commit()
		
					
			
	#--- Posting area end ==============================================================================================        
			
			
			
		
		else :
			frappe.msgprint(msg=f" Provide all posting filters...!!! ",title='<b>Mandatory Altert !!! <b>' ) 





	return data


