# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
#===================================
# 06 Jul 26
# Multi Company Group added
# 23 Jun 26
# Converted to STANDARD
# Option added to show / hide summary
# 16 May 26
# Summary added
# 12 May 26
# Renamed the report
# Earlier name: Script Multi Company Multi Ledger - DynaRep
# Summary names update e.g. Opening changed to Opening Balance etc.
# 28 Mar 26
# Development compleated
# 24 Mar 26
# Development Started.
#===================================
import frappe
import frappe.utils
from frappe.core.doctype.report import report 
report_columns = None
report_data  = None
report_header = 'Ledger '
chart = None
report_card_summary = None
from hns_common_report.utils.report import hns_common_report as hns
#---


def execute(filters=None):

	#z = report_name
	#frappe.log_error("1",z)
	#frappe.throw(msg=f" ln-000 = {report_name}   ",title='debug ' )
	report_name = "Multi Company Multi Ledger - DynaRep"



	global hns_trn_link,minfo_pi,minfo,minfo_pit,mbill_amt,m_cost_center_a,m_cost_center



	if filters.filt_company and filters.filt_mode \
		and ((filters.filt_account_grp or filters.filt_account ) or \
		(filters.filt_customer_group or filters.filt_hns_party_group or filters.filt_cust or filters.filt_party_account or filters.filt_emp) or \
		( filters.filt_supp_grp or filters.filt_hns_party_group or filters.filt_supp  or filters.filt_emp) ):
		akb = 'ok'
	else :
		frappe.throw(msg=f" Please provide Company, Mode, Party/Account or Party Group or Party account ...!!!  ",title="<b style='color:red;'> Alert </b>" )

	report_name = report_name or 'Multi Company Multi Ledger - DynaRep'

	report_columns = None
	report_data  = None
	report_header = 'Ledger '
	chart = None
	report_card_summary = None
	###======================================================================================

	#*****************
	# Filters 
	#*****************
	mfilt_company = '' if filters.filt_company == None else filters.filt_company
	mfilt_company = ", ".join([f'"{code}"' for code in mfilt_company])
	where_company = f" and a.company in ({mfilt_company}) "  if mfilt_company else ""
	#------------
	mfilt_fdat = '' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat = '' if filters.filt_tdat == None else filters.filt_tdat

	#---13/03/2026
	mfilt_cost_center = '' if filters.filt_cost_center == None else filters.filt_cost_center
	mfilt_cost_center = ", ".join([f"'{code}'" for code in mfilt_cost_center])
	where_cost_center = f" and cost_center in ({mfilt_cost_center}) "  if mfilt_cost_center else ""

	mshow_cost_center = 0 if filters.show_cost_center == None else filters.show_cost_center
	m_cost_center_a = 'a.cost_center,' if mshow_cost_center else ''
	m_cost_center = 'cost_center,' if mshow_cost_center else ''

	mwith_summary = 0 if filters.with_summary == None else filters.with_summary

	mwith_company = 0 if filters.with_company == None else filters.with_company 

	#===



	mfilt_period=''
	if filters.filt_fdat == None and filters.filt_tdat == None :
		mfilt_period = 'YTD'
	#-
	if len(mfilt_period) >0 :
		period_data = frappe.get_doc('Hns Period Master',mfilt_period)
		mfilt_fdat = period_data.from_date
		mfilt_tdat = period_data.upto_date
		mperiod_keyword = period_data.keyword
		if len(mperiod_keyword)>0 : 
			mdates = hns.spl_period(mperiod_keyword)
			mfilt_fdat = mdates[0]
			mfilt_tdat = mdates[1]
	else :
		mfilt_fdat = filters.filt_fdat
		mfilt_tdat = filters.filt_tdat
	#-


	#---13/05/2026
	mshow_vno_in_anote = 0 if filters.show_vno_in_anote== None else filters.show_vno_in_anote       
	mshow_tds_in_anote = 0 if filters.show_tds_in_anote == None else filters.show_tds_in_anote
	mshow_item_dtl_anote = 0 if filters.show_item_dtl_anote == None else filters.show_item_dtl_anote
	mshow_tax_dtl_anote = 0 if filters.show_tax_dtl_anote == None else filters.show_tax_dtl_anote
	mshow_hns_notes_anote = 0 if filters.show_hns_notes_anote == None else filters.show_hns_notes_anote
	mshow_remark_anote = 0 if filters.show_remark_anote == None else filters.show_remark_anote
	mshow_gl_posting_dtl = 0 if filters.show_gl_posting_dtl == None else filters.show_gl_posting_dtl
	mshow_referance = 0 if filters.show_referance == None else filters.show_referance
	mshow_address = 0 if filters.show_address == None else filters.show_address
	mpage_eject = 0 if filters.page_eject == None else filters.page_eject

	#===



	mshow_anote = 0 if filters.show_anote == None else filters.show_anote
	mrepla_code_with_name = 0 if filters.repla_code_with_name == None else filters.repla_code_with_name
	mshow_currency = 0 if filters.show_currency == None else filters.show_currency
	if mshow_currency == 1 :
		mdr_amt = f" debit_in_transaction_currency "
		mcr_amt = f" credit_in_transaction_currency "
	else :
		mdr_amt = f" debit "
		mcr_amt = f" credit "


	mfilt_mode = '' if filters.filt_mode == None else filters.filt_mode
	mshow_party_ac = 0 if filters.show_party_ac == None else filters.show_party_ac

	mfilt_party_account = '' if filters.filt_party_account == None else filters.filt_party_account
	mfilt_party_account = ", ".join([f"'{code}'" for code in mfilt_party_account])
	where_party_account = f" and tpa.account in ({mfilt_party_account}) "  if mfilt_party_account else ""
	where_party_account_a = f" and party_ac in ({mfilt_party_account}) "  if mfilt_party_account else ""


	mfilt_account_grp = '' if filters.filt_account_grp == None else filters.filt_account_grp
	mfilt_account_grp = ", ".join([f"'{code}'" for code in mfilt_account_grp])
	where_account_grp = f" and b.parent_account in ({mfilt_account_grp}) " if mfilt_account_grp else ""

	mfilt_hns_party_group = '' if filters.filt_hns_party_group == None else filters.filt_hns_party_group
	mfilt_hns_party_group =  ", ".join([f"'{code}'" for code in mfilt_hns_party_group])
	where_hns_party_group = f" and b.custom_hns_party_group in ({mfilt_hns_party_group}) "  if mfilt_hns_party_group else ""

	mfilt_customer_group = '' if filters.filt_customer_group == None else filters.filt_customer_group
	mfilt_customer_group =  ", ".join([f"'{code}'" for code in mfilt_customer_group])
	where_customer_group = f" and b.customer_group in ({mfilt_customer_group}) "  if mfilt_customer_group else ""

	mfilt_supplier_group = '' if filters.filt_supp_grp == None else filters.filt_supp_grp
	mfilt_supplier_group =  ", ".join([f"'{code}'" for code in mfilt_supplier_group])
	where_supplier_group = f" and b.customer_group in ({mfilt_supplier_group}) "  if mfilt_supplier_group else ""


	mfilt_cust  = '' if filters.filt_cust  == None else filters.filt_cust 
	mfilt_cust =  ", ".join([f"'{code}'" for code in mfilt_cust])
	where_customer = f" and party in ({mfilt_cust}) "  if mfilt_cust else ""

	mfilt_hns_party_group = '' if filters.filt_hns_party_group == None else filters.filt_hns_party_group
	mfilt_hns_party_group = ", ".join([f"'{code}'" for code in mfilt_hns_party_group])
	where_hns_customer_grp = f" and custom_hns_party_group in ({mfilt_hns_party_group}) "  if mfilt_hns_party_group else ""
	where_hns_supplier_grp = f" and custom_hns_party_group in ({mfilt_hns_party_group}) "  if mfilt_hns_party_group else ""

	#mfilt_supp_grp = '' if filters.filt_supp_grp == None else filters.filt_supp_grp
	#mfilt_supp_grp = ", ".join([f"'{code}'" for code in mfilt_supp_grp])
	#where_supp_group = f" and b.supplier_group in ({mfilt_supp_grp}) "  if mfilt_supp_grp else ""

	mfilt_supp = '' if filters.filt_supp == None else filters.filt_supp 
	mfilt_supp = ", ".join([f"'{code}'" for code in mfilt_supp])
	where_supplier = f" and party in ({mfilt_supp}) " if mfilt_supp else ""

	mfilt_emp = '' if filters.filt_emp == None else filters.filt_emp
	mfilt_emp = ", ".join([f"'{code}'" for code in mfilt_emp])
	where_emp = f" and party in ({mfilt_emp}) " if mfilt_emp else ""

	mfilt_account = '' if filters.filt_account == None else filters.filt_account
	mfilt_account = ", ".join([f"'{code}'" for code in mfilt_account])
	where_account = f" and account in ({mfilt_account}) " if mfilt_account else ""

	mrepeated_account_party = 0 if filters.repeated_account_party == None else filters.repeated_account_party
	#mfilt_save = '' if filters.filt_save == None  else filters.filt_save

	#---09/05/2025
	mfilt_excl_account = '' if filters.filt_excl_account == None else filters.filt_excl_account
	mfilt_excl_account = ", ".join([f"'{code}'" for code in mfilt_excl_account])
	where_excl_account = f" and account not in ({mfilt_excl_account}) " if mfilt_excl_account else ""

	mfilt_excl_customer = '' if filters.filt_excl_customer == None else filters.filt_excl_customer
	mfilt_excl_customer = ", ".join([f"'{code}'" for code in mfilt_excl_customer])
	where_excl_customer = f" and account not in ({mfilt_excl_customer}) " if mfilt_excl_customer else ""

	mfilt_excl_supplier = '' if filters.filt_excl_supplier == None else filters.filt_excl_supplier
	mfilt_excl_supplier = ", ".join([f"'{code}'" for code in mfilt_excl_supplier])
	where_excl_supplier = f" and account not in ({mfilt_excl_supplier}) " if mfilt_excl_supplier else ""

	mfilt_excl_employee = '' if filters.filt_excl_employee == None else filters.filt_excl_employee
	mfilt_excl_employee = ", ".join([f"'{code}'" for code in mfilt_excl_employee])
	where_excl_employee = f" and account not in ({mfilt_excl_employee}) " if mfilt_excl_employee else ""


	mfilt_excl_acgrp = '' if filters.filt_excl_acgrp == None else filters.filt_excl_acgrp
	mfilt_excl_acgrp = ", ".join([f"'{code}'" for code in mfilt_excl_acgrp])
	where_excl_acgrp = f" and parent_account not in ({mfilt_excl_acgrp}) " if mfilt_excl_acgrp else ""

	mfilt_excl_customergroup = '' if filters.filt_excl_customergroup == None else filters.filt_excl_customergroup
	mfilt_excl_customergroup = ", ".join([f"'{code}'" for code in mfilt_excl_customergroup])
	where_excl_customergroup = f" and parent_account not in ({mfilt_excl_customergroup}) " if mfilt_excl_customergroup else ""

	mfilt_excl_suppliergroup = '' if filters.filt_excl_suppliergroup == None else filters.filt_excl_suppliergroup
	mfilt_excl_suppliergroup = ", ".join([f"'{code}'" for code in mfilt_excl_suppliergroup])
	where_excl_suppliergroup = f" and parent_account not in ({mfilt_excl_suppliergroup}) " if mfilt_excl_suppliergroup else ""
	#---


	mfdate = frappe.utils.formatdate(mfilt_fdat, "dd MMMM YYYY")
	mtdate = frappe.utils.formatdate(mfilt_tdat, "dd MMMM YYYY")

	###mshow_anote =  0 if filters.show_anote == None else filters.show_anote
	mfilt_repo_type = '' if filters.filt_repo_type == None else filters.filt_repo_type
	mshow_interest =  0 if filters.show_interest == None else filters.show_interest

	mshow_cancelled =  0 if filters.show_cancelled == None else filters.show_cancelled
	where_show_cancelled = f" and is_cancelled != 1 " if mshow_cancelled == 0 else ""

	mshow_system_jv = 0 if filters.show_system_jv == None else filters.show_system_jv
	where_system_jv = f" and concat(is_opening,ifnull(against,'')) != 'No'  " if mshow_system_jv == 0 else ""

	mshow_zero_party_account = 0 if filters.show_zero_party_account == None else filters.show_zero_party_account
	"""
	where_zero_party_account = "" if mshow_zero_party_account == 1  else f" and account not in \
						(select account from (select account,sum(ifnull(credit,0))+sum(ifnull(debit,0)) \
						from  dynamic_gl where 1=1 "+ where_show_cancelled +\
						f" group by company,account having sum(ifnull(credit,0))+sum(ifnull(debit,0))=0)aaa) "
	"""
	where_zero_party_account = "" if mshow_zero_party_account == 1  else f" AND NOT EXISTS ( \
								SELECT 1 FROM dynamic_gl dg \
								WHERE dg.account = X0.account AND dg.company = X0.company AND dg.is_cancelled != 1 \
								GROUP BY dg.company, dg.account \
								HAVING SUM(IFNULL(dg.credit,0)) + SUM(IFNULL(dg.debit,0)) = 0  ) "






	#---19/01/2026
	mhide_zero_clbal_ledger = 0 if filters.hide_zero_clbal_ledger == None else filters.hide_zero_clbal_ledger
	where_hide_zero_clbal_ledger = f" and account not in (select account from (select account,sum(ifnull(credit, 0))- sum(ifnull(debit, 0)) bal_amt from dynamic_gl where 1 = 1 and is_cancelled != 1 group by account having sum(ifnull(credit, 0))- sum(ifnull(debit, 0)) = 0) xyz    )" if mhide_zero_clbal_ledger else ""
	#===		



	##=========================================================================================================================
	###fy_strt_dt = frappe.db.get_value("Fiscal Year",{"year_end_date":(">=",filters.filt_fdat),"year_start_date":("<=",filters.filt_fdat)},"year_start_date")
	fy_strt_dt = hns.acyr_fdat(mfilt_fdat)


	### START Data Query ===================================================================================









	if mwith_company !=1 :


	# [1] Without Company i.e. Date wise =======================================================================================

		#---13/03/2026
		multi_gl_sql_account = f" with dynamic_gl as \
								( \
			Select row_number() over(partition by company,parent_account,account order by company,parent_account,account,dat) id \
								,T0.* ,'Account' gl_type,T1.company \
								from ( \
								Select {m_cost_center_a} b.parent_account,account, \
				(case when \
					sum(CASE \
					WHEN b.report_type = 'Balance Sheet' and  a.posting_date < '{mfilt_fdat}'  then debit \
					when b.report_type != 'Balance Sheet' and a.posting_date >= '{fy_strt_dt}' AND a.posting_date < '{mfilt_fdat}'  \
						then debit else 0 end)       \
					- sum(CASE \
					WHEN b.report_type = 'Balance Sheet' and  a.posting_date < '{mfilt_fdat}' then credit \
					when b.report_type != 'Balance Sheet' and a.posting_date >= '{fy_strt_dt}' AND a.posting_date < '{mfilt_fdat}'  \
						then credit else 0 end) \
				>0 then \
					sum(CASE \
					WHEN b.report_type = 'Balance Sheet' and  a.posting_date < '{mfilt_fdat}'  then debit \
					when b.report_type != 'Balance Sheet' and a.posting_date >= '{fy_strt_dt}' AND a.posting_date < '{mfilt_fdat}'  \
						then debit else 0 end)       \
					- sum(CASE \
					WHEN b.report_type = 'Balance Sheet' and  a.posting_date < '{mfilt_fdat}' then credit \
					when b.report_type != 'Balance Sheet' and a.posting_date >= '{fy_strt_dt}' AND a.posting_date < '{mfilt_fdat}'  \
						then credit else 0 end) else 0 end)debit ,    \
				(case when \
					sum(CASE \
					WHEN b.report_type = 'Balance Sheet' and  a.posting_date < '{mfilt_fdat}'  then debit \
					when b.report_type != 'Balance Sheet' and a.posting_date >= '{fy_strt_dt}' AND a.posting_date < '{mfilt_fdat}'  \
						then debit else 0 end)       \
					- sum(CASE \
					WHEN b.report_type = 'Balance Sheet' and  a.posting_date < '{mfilt_fdat}' then credit \
					when b.report_type != 'Balance Sheet' and a.posting_date >= '{fy_strt_dt}' AND a.posting_date < '{mfilt_fdat}'  \
						then credit else 0 end) \
				<=0 then \
					sum(CASE \
					WHEN b.report_type = 'Balance Sheet' and  a.posting_date < '{mfilt_fdat}'  then debit \
					when b.report_type != 'Balance Sheet' and a.posting_date >= '{fy_strt_dt}' AND a.posting_date < '{mfilt_fdat}'  \
						then debit else 0 end)       \
					- sum(CASE \
					WHEN b.report_type = 'Balance Sheet' and  a.posting_date < '{mfilt_fdat}' then credit \
					when b.report_type != 'Balance Sheet' and a.posting_date >= '{fy_strt_dt}' AND a.posting_date < '{mfilt_fdat}'  \
						then credit else 0 end) else 0 end)*(-1) credit  \
								,'{mfilt_fdat}' dat,0 voucher_no, '' voucher_subtype,'Opening' against,voucher_type,'' fmt_date,'' is_cancelled, transaction_currency  \
								From `tabGL Entry` a left join `tabAccount`b  on a.account=b.name \
								Where a.docstatus=1 {where_account_grp} {where_account} \
								{where_system_jv} {where_show_cancelled} {where_cost_center} \
									\
													{where_company} \
			group by a.company,b.parent_account,account \
								union all \
					Select {m_cost_center_a} b.parent_account,account, round({mdr_amt},2) debit,round({mcr_amt},2) credit \
								,posting_date dat,voucher_no,voucher_subtype,against,voucher_type,date_format(posting_date,'%d-%b-%Y') fmt_date,is_cancelled, transaction_currency  \
								From `tabGL Entry` a left join `tabAccount` b on a.account=b.name \
								Where a.docstatus=1 {where_company} {where_account_grp} {where_account} {where_system_jv} and posting_date >= '{mfilt_fdat}' and posting_date <= '{mfilt_tdat}' {where_cost_center} \
								) T0 left join `tabAccount` T1 on T0.account=T1.name \
								where T1.company in ({mfilt_company}) \
								) \
								\
								select case when id=0 then \
									DENSE_RANK() OVER (ORDER BY X0.parent_account,X0.account) \
								else null \
								end AS account_index_no,X0.*,0 opening, 0 balance \
							"+hns.set_additional_fields(filters.filt_repo_choice,report_name)+f" \
								from \
								( \
								Select x.* From dynamic_gl x where 1=1 {where_cost_center}  \
								union all \
								Select 0 id, \
								{m_cost_center}                 \
								parent_account,account \
								,0 credit   \
								,0 debit \
								,'' dat,'' voucher_no, '' voucher_subtype,account against,voucher_type,'' fmt_date,'' is_cancelled,\
								'' transaction_currency ,'Account' gl_type,'' company \
								From dynamic_gl \
								Where 1=1 and company in ({mfilt_company}) "+ where_show_cancelled+f" {where_cost_center}  \
			group by company,parent_account,account \
								union all \
								Select 999997 id, \
								{m_cost_center} \
								parent_account, account, ifnull(round(sum(credit),2),0) credit,ifnull(round(sum(debit),2),0) debit, '' dat,\
								'' voucher_no, '' voucher_subtype,'Period Totals : ' against,voucher_type,'' fmt_date,is_cancelled, \
								'' transaction_currency,'' gl_type,'' company \
								From dynamic_gl \
								Where 1 = 1 and company in ({mfilt_company}) and is_cancelled != 1 \
								and dat >= '{mfilt_fdat}' and dat <= '{mfilt_tdat}' and against != 'Opening' {where_cost_center}  \
			group by company,parent_account, account         \
								union all \
								Select 999998 id, \
								{m_cost_center}                 \
								parent_account,account \
								,ifnull(round(sum(credit),2),0) credit   \
								,ifnull(round(sum(debit),2),0) debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Totals : ' against,voucher_type,'' fmt_date, \
								is_cancelled, '' transaction_currency ,'' gl_type,'' company \
								From dynamic_gl \
								Where 1=1 and company in ({mfilt_company}) "+ where_show_cancelled+f" {where_cost_center}   \
			group by  company,{m_cost_center} parent_account,account \
								union all \
								Select 999999 id, \
								{m_cost_center}                 \
								b.parent_account,account \
								,case when sum({mdr_amt}-{mcr_amt})<0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end credit  \
								,case when sum({mdr_amt}-{mcr_amt})>0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Closing' against,'' voucher_type,'' fmt_date,\
								'' is_cancelled ,'' transaction_currency ,'' gl_type,'' company \
								From `tabGL Entry` a left join `tabAccount`b  on a.account=b.name  \
								Where a.docstatus=1   {where_account_grp} {where_account} {where_system_jv}  and (case when b.report_type='Balance Sheet' then a.posting_date <='{mfilt_tdat}' \
													else a.posting_date>='{fy_strt_dt}' and a.posting_date <='{mfilt_tdat}' end) \
								{where_company} "+ where_show_cancelled+f" {where_cost_center}  \
			group by a.company,b.parent_account,account \
								) X0 \
							"+hns.add_join_table(filters.filt_repo_choice,report_name)+ f" \
								where 1=1"+ where_show_cancelled+ where_zero_party_account + where_excl_account+ where_excl_acgrp + where_hide_zero_clbal_ledger \
							+ hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
							hns.add_custom_filters(report_name,filters) \
								+f" order by  parent_account,account,id " 
		
		
		
		if mshow_party_ac :   
			mparty_index = f" select case when id=0 then DENSE_RANK() OVER (ORDER BY X0.parent_account,X0.account,X0.party_ac) else null end AS account_index_no,X0.*,0 opening,0 balance "
		else :
			mparty_index = f" select case when id=0 then DENSE_RANK() OVER (ORDER BY X0.parent_account,X0.account) else null end AS account_index_no,X0.*,0 opening,0 balance "
		
		multi_gl_sql_customer = f" with dynamic_gl as \
								( \
								Select row_number() over(partition by parent_account,account order by parent_account,account,dat) id ,T0.* \
								,'Customer' gl_type \
								from ( \
				Select a.account party_ac,{m_cost_center_a} b.customer_group parent_account,party account, \
				(case when \
					sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
					- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) \
				>0 then \
				sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
					- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) else 0 end) debit ,    \
				(case when \
					sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
					- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) \
				<=0 then \
				sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
					- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) else 0 end)*(-1) credit  \
								,'{mfilt_fdat}' dat,0 voucher_no, '' voucher_subtype,'Opening' against,\
								'' voucher_type,'' fmt_date,'' is_cancelled,transaction_currency,a.company \
								From `tabGL Entry` a left join `tabCustomer`b  on a.party=b.name \
								Where a.docstatus=1 {where_show_cancelled} {where_hns_customer_grp} {where_customer_group} {where_customer} {where_system_jv}   \
								and a.party_type='Customer' {where_company} {where_cost_center} \
								group by b.customer_group,party \
								union all \
				Select a.account party_ac,{m_cost_center_a} b.customer_group parent_account,party account ,round({mdr_amt},2) debit,round({mcr_amt},2) credit \
								,posting_date dat,voucher_no,voucher_subtype,against,voucher_type,\
								date_format(posting_date,'%d-%b-%Y') fmt_date,is_cancelled,\
								transaction_currency,a.company  \
								From `tabGL Entry` a left join `tabCustomer` b on a.party=b.name \
								Where a.docstatus=1 {where_hns_customer_grp}  {where_customer_group} {where_customer} {where_system_jv}  and posting_date >= '{mfilt_fdat}' and posting_date <= '{mfilt_tdat}' {where_cost_center} \
								and party_type = 'Customer' {where_company} \
								) T0 left join `tabCustomer` T1 on T0.account=T1.name \
								left join `tabParty Account` tpa on tpa.parent=T1.name and parenttype = 'Customer' \
								where T0.company in ({mfilt_company}) {where_party_account} \
								) \
								\
								{mparty_index} \
								from \
								( \
				select party_ac,id,parent_account,account,credit,debit,dat,voucher_no,voucher_subtype, against,voucher_type,fmt_date, \
					is_cancelled,transaction_currency, gl_type,company \
								From dynamic_gl x {where_cost_center} \
								union all \
				Select  party_ac,0 id, \
								{m_cost_center} \
								parent_account,account \
								,0 credit   \
								,0 debit \
								,'' dat,'' voucher_no, '' voucher_subtype,account against,voucher_type,'' fmt_date,'' is_cancelled, \
								'' transaction_currency ,'Account' gl_type,'' company\
								From dynamic_gl \
								Where 1=1 and company in ({mfilt_company}) "+ where_show_cancelled+f" {where_cost_center}  \
								group by parent_account,account \
								union all \
				Select  party_ac, 999997 id, \
								{m_cost_center}                \
								parent_account, account, ifnull(round(sum(credit),2),0) credit,ifnull(round(sum(debit),2),0) debit, '' dat,\
								'' voucher_no, '' voucher_subtype,'Period Totals : ' against,voucher_type,'' fmt_date,is_cancelled, \
								'' transaction_currency,'' gl_type,'' company \
								From dynamic_gl \
								Where 1 = 1 and company in ({mfilt_company}) and is_cancelled != 1 \
								and dat >= '{mfilt_fdat}' and dat <= '{mfilt_tdat}' and against != 'Opening' {where_cost_center}\
								group by parent_account, account         \
								union all \
				Select  party_ac,999998 id, \
								{m_cost_center} \
								parent_account,account \
								,ifnull(round(sum(credit),2),0) credit   \
								,ifnull(round(sum(debit),2),0) debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Totals : ' against,voucher_type,'' fmt_date,\
								is_cancelled ,'' transaction_currency ,'' gl_type,'' company  \
								From dynamic_gl \
								Where 1=1  and company in ({mfilt_company}) "+ where_show_cancelled+f" {where_cost_center} \
								group by {m_cost_center} parent_account,account \
								union all \
				Select  a.account party_ac,999999 id, \
								{m_cost_center} \
								customer_group parent_account,party account \
								,case when sum({mdr_amt}-{mcr_amt})<0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end credit  \
								,case when sum({mdr_amt}-{mcr_amt})>0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Closing' against,voucher_type,'' fmt_date,'' is_cancelled ,\
								'' transaction_currency ,'' gl_type, \
				a.company \
								From `tabGL Entry` a left join `tabCustomer`b  on a.party=b.name  \
								left join `tabParty Account` tpa on tpa.parent=b.name and tpa.parenttype = 'Customer' \
								Where a.docstatus=1  {where_hns_customer_grp}  {where_customer_group} {where_customer} {where_system_jv} and a.posting_date <='{mfilt_tdat}'  \
													and a.party_type = 'Customer' \
								{where_party_account} \
								{where_company} "+ where_show_cancelled+f"  {where_cost_center}  \
				group by company,customer_group,party \
								) X0 \
				where 1=1 {where_party_account_a} "+ where_show_cancelled+ where_zero_party_account+ where_excl_customer+ where_excl_customergroup + where_hide_zero_clbal_ledger  
								###+f" order by parent_account,account,id "
		
		
		
		multi_gl_sql_supplier = f" with dynamic_gl as \
								( \
								Select row_number() over(partition by T0.parent_account,account order by T0.parent_account,account,dat) id ,T0.* \
								,'Supplier' gl_type \
								from ( \
				Select a.account party_ac,{m_cost_center_a} supplier_group parent_account,party account, \
				(case when \
					sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
					- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) \
				>0 then \
				sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
					- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) else 0 end) debit ,    \
				(case when \
					sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
					- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) \
				<=0 then \
				sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
					- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) else 0 end)*(-1) credit  \
								,'{mfilt_fdat}' dat,0 voucher_no, '' voucher_subtype,'Opening' against,'' voucher_type,'' fmt_date,\
								'' is_cancelled,transaction_currency,a.company \
								From `tabGL Entry` a left join `tabSupplier`b  on a.party=b.name \
								Where a.docstatus=1 {where_show_cancelled} {where_company} {where_emp} {where_system_jv}  \
								and a.party_type='Supplier' {where_cost_center} \
								group by supplier_group, party \
								union all \
				Select a.account party_ac,{m_cost_center_a} supplier_group parent_account,party account,round({mdr_amt},2) debit ,round({mcr_amt},2) credit \
								,posting_date dat,voucher_no,voucher_subtype,against,voucher_type,date_format(posting_date,'%d-%b-%Y') fmt_date,\
								is_cancelled,transaction_currency,a.company  \
								From `tabGL Entry` a left join `tabSupplier` b on a.party=b.name \
								Where a.docstatus=1 {where_emp} {where_system_jv} and posting_date >= '{mfilt_fdat}' and posting_date <= '{mfilt_tdat}'  {where_cost_center} \
								and party_type = 'Supplier' {where_company} \
								) T0 left join `tabSupplier` T1 on T0.account=T1.name \
								left join `tabParty Account` tpa on tpa.parent=T1.name and parenttype = 'Supplier' \
								where T0.company in ({mfilt_company}) {where_party_account}  \
								) \
								\
								{mparty_index}  \
								from \
								( \
				select party_ac,id,parent_account,account,credit,debit,dat,voucher_no,voucher_subtype, against,voucher_type,fmt_date, \
					is_cancelled,transaction_currency, gl_type,company \
								From dynamic_gl x {where_cost_center} \
								union all \
				Select party_ac,0 id, \
								{m_cost_center} \
								parent_account,account \
								,0 credit   \
								,0 debit \
								,'' dat,'' voucher_no, '' voucher_subtype,account against,voucher_type,'' fmt_date,'' is_cancelled,\
								'' transaction_currency ,'Account' gl_type,company \
								From dynamic_gl \
								Where 1=1 and company in ({mfilt_company}) "+ where_show_cancelled+f" {where_cost_center} \
								group by parent_account,account \
								union all \
				Select party_ac,999997 id, \
								{m_cost_center} \
								parent_account,account \
									,ifnull(round(sum(credit),2),0) credit   \
									,ifnull(round(sum(debit),2),0) debit \
									,'' dat,'' voucher_no, '' voucher_subtype,'Period Totals : ' against,voucher_type,'' fmt_date,\
									is_cancelled ,'' transaction_currency ,'' gl_type,company \
								From dynamic_gl \
								Where 1 = 1 and company in ({mfilt_company}) and is_cancelled != 1 \
				and dat >= '{mfilt_fdat}' and dat <= '{mfilt_tdat}' and against != 'Opening' {where_cost_center} \
								group by parent_account, account         \
								union all \
				Select party_ac,999998 id, \
								{m_cost_center} \
								parent_account,account \
								,ifnull(round(sum(credit),2),0) credit   \
								,ifnull(round(sum(debit),2),0) debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Totals : ' against,voucher_type,'' fmt_date,\
								is_cancelled ,'' transaction_currency ,'' gl_type,company \
								From dynamic_gl \
								Where 1=1 and company in ({mfilt_company}) "+ where_show_cancelled+f"  {where_cost_center}  \
								group by {m_cost_center} parent_account,account \
								union all \
				Select a.account party_ac,999999 id, \
								{m_cost_center} \
								supplier_group parent_account,party account \
								,case when sum({mdr_amt}-{mcr_amt})<0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end credit  \
								,case when sum({mdr_amt}-{mcr_amt})>0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Closing' against,voucher_type,'' fmt_date,\
								'' is_cancelled ,'' transaction_currency ,'' gl_type,a.company \
								From `tabGL Entry` a left join `tabSupplier`b  on a.party=b.name  \
								left join `tabParty Account` tpa on tpa.parent=b.name and tpa.parenttype = 'Supplier' \
								Where a.docstatus=1  {where_emp} {where_system_jv} and a.posting_date <='{mfilt_tdat}'  \
													and a.party_type = 'Supplier' \
								{where_company} "+ where_show_cancelled+f" {where_cost_center}  \
								{where_party_account} \
								group by supplier_group, party \
								) X0 \
								where 1=1 "+ where_show_cancelled+ where_zero_party_account + where_excl_supplier+ where_excl_suppliergroup + where_hide_zero_clbal_ledger  
								###+f" order by parent_account,account,id "
								
								
								
		
		multi_gl_sql_employee =  f" with dynamic_gl as \
								( \
								Select row_number() over(partition by account order by account,dat) id ,T0.* \
								,'Employee' gl_type,'' parent_account \
								from ( \
				Select a.account party_ac,{m_cost_center_a} party account, \
				(case when \
					sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
					- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) \
				>0 then \
				sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
					- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) else 0 end) debit ,    \
				(case when \
					sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
					- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) \
				<=0 then \
				sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
					- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) else 0 end) *(-1) credit  \
								,'{mfilt_fdat}' dat,0 voucher_no, '' voucher_subtype,'Opening' against,'' voucher_type,'' fmt_date,\
								'' is_cancelled,transaction_currency,a.company \
								From `tabGL Entry` a left join `tabEmployee`b  on a.party=b.name \
								Where a.docstatus=1 {where_show_cancelled} {where_company} {where_emp} {where_system_jv}  \
								and a.party_type='Employee' {where_cost_center} \
								group by party \
								union all \
				Select  a.account party_ac,{m_cost_center_a} party account ,round(debit,2),round(credit,2) credit \
								,posting_date dat,voucher_no,voucher_subtype,against,voucher_type,date_format(posting_date,'%d-%b-%Y') fmt_date,is_cancelled  \
								,transaction_currency,a.company \
								From `tabGL Entry` a \
								Where docstatus=1  {where_emp} {where_system_jv} and posting_date >= '{mfilt_fdat}' and posting_date <= '{mfilt_tdat}'  {where_cost_center}  \
								and party_type = 'Employee' {where_company} \
								) T0 left join `tabEmployee` T1 on T0.account=T1.name  where  T1.company in ({mfilt_company}) \
								) \
								\
								select case when id=0 then \
									DENSE_RANK() OVER (ORDER BY X0.parent_account,X0.account) \
								else null \
								end AS account_index_no,X0.*,0 opening, 0 balance \
								from \
								( \
				select party_ac,id,parent_account,account,credit,debit,dat,voucher_no,voucher_subtype, against,voucher_type,fmt_date, \
					is_cancelled,transaction_currency, gl_type,company \
								From dynamic_gl x {where_cost_center} \
								union all \
				Select party_ac,0 id, \
								{m_cost_center} \
								account \
								,0 credit   \
								,0 debit \
								,'' dat,'' voucher_no, '' voucher_subtype,account against,voucher_type,'' fmt_date,'' is_cancelled ,\
								'' transaction_currency,'Account' gl_type, parent_account,'' company \
								From dynamic_gl \
								Where 1=1 and company in ({mfilt_company}) "+ where_show_cancelled+f" {where_cost_center} \
								group by parent_account,account \
								union all \
				Select party_ac, 999997 id, \
								{m_cost_center} \
								account \
									,ifnull(round(sum(credit),2),0) credit   \
									,ifnull(round(sum(debit),2),0) debit \
									,'' dat,'' voucher_no, '' voucher_subtype,'Period Totals : ' against,voucher_type,'' fmt_date, is_cancelled ,\
									'' transaction_currency,'' gl_type,'' parent_account,'' company \
								From dynamic_gl \
								Where 1 = 1 and company in ({mfilt_company}) and is_cancelled != 1 \
								and dat >= '{mfilt_fdat}' and dat <= '{mfilt_tdat}' and against != 'Opening' {where_cost_center} \
								group by parent_account, account         \
								union all \
				Select party_ac, 999998 id, \
								{m_cost_center} \
								account \
								,ifnull(round(sum(credit),2),0) credit   \
								,ifnull(round(sum(debit),2),0) debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Totals : ' against,voucher_type,'' fmt_date, is_cancelled ,\
								'' transaction_currency,'' gl_type,'' parent_account,'' company \
								From dynamic_gl \
								Where 1=1  and company in ({mfilt_company}) "+ where_show_cancelled+f" {where_cost_center}  \
								group by {m_cost_center} account \
								union all \
				Select a.account party_ac, 999999 id, \
								{m_cost_center} \
								party account \
								,case when sum(debit-credit)<0 then abs(round(sum(debit-credit),2)) else 0 end credit  \
								,case when sum(debit-credit)>0 then abs(round(sum(debit-credit),2)) else 0 end debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Closing' against,voucher_type,'' fmt_date,'' is_cancelled ,\
								''transaction_currency, '' gl_type,'' parent_account, '' company \
								From `tabGL Entry` a left join `tabEmployee`b  on a.party=b.name  \
								Where a.docstatus=1  {where_emp} {where_system_jv} and a.posting_date <='{mfilt_tdat}'  \
								and a.party_type = 'Employee'  {where_company} "+ where_show_cancelled+f" {where_cost_center}  \
								group by party \
								) X0 \
								where 1=1 "+ where_show_cancelled+ where_zero_party_account+ where_excl_employee + where_hide_zero_clbal_ledger +f" \
								order by account,id "
		
		#===
		
		
		
		
		
		
		
		
		
		multi_gl_sql = ''
		
		if mfilt_mode == 'GL Account' :
			multi_gl_sql= multi_gl_sql_account     
		
		elif mfilt_mode == 'Customer' and mshow_party_ac == 1 :
			multi_gl_sql= multi_gl_sql_customer +f" order by  parent_account,account,id,party_ac "
		elif mfilt_mode == 'Customer' and (mshow_party_ac == 0 or mshow_party_ac == None) :
			multi_gl_sql= multi_gl_sql_customer +f" order by  parent_account,account,id "
			
		elif mfilt_mode == 'Supplier' and mshow_party_ac == 1 :
			multi_gl_sql= multi_gl_sql= multi_gl_sql_supplier +f" order by  parent_account,account,id,party_ac "
		elif mfilt_mode == 'Supplier' and (mshow_party_ac == 0 or mshow_party_ac == None) :
			multi_gl_sql= multi_gl_sql= multi_gl_sql_supplier +f" order by parent_account, account,id "
			
		elif mfilt_mode == 'Employee' :
			multi_gl_sql= multi_gl_sql_employee 
		
				
		#---13/03/2026
		###Summary data:------------------------------------------------------------
		multi_gl_sql_summary =  f" select {m_cost_center} '' account_index_no, '' id,'' parent_account,'' account, '' dat,'' voucher_no,'' voucher_subtype, \
						'' voucher_type,'' fmt_date,'' is_cancelled,'' transaction_currency,'' company,'' gl_type, \
						(case when w.account_name is not null then w.account_name \
							when x.customer_name is not null then x.customer_name \
							when y.supplier_name is not null then y.supplier_name \
							when z.employee_name is not null then z.employee_name else '' end) against, \
						sum(case when against='Opening' then debit-credit else 0 end) opening , \
						sum(case when against != 'Opening' and against != 'Totals :' and against != 'Closing' then debit else 0 end) debit, \
						sum(case when against != 'Opening' and against != 'Totals :' and against != 'Closing'  then credit else 0 end) credit, \
						sum( \
						(case when against = 'Opening' then debit - credit else 0 end)+ \
						(case when against != 'Opening' and against != 'Totals :' and against != 'Closing' then debit else 0 end)- \
						(case when against != 'Opening' and against != 'Totals :' and against != 'Closing' then credit else 0 end)) balance \
									from \
												("+multi_gl_sql+f"         ) xyz \
						left join tabAccount w on xyz.account=w.name \
						left join tabCustomer x on xyz.account=x.name \
						left join tabSupplier y on xyz.account=y.name \
						left join tabEmployee z on xyz.account=z.name  \
						where 1=1 {where_cost_center} \
								group by account  "
		###=========================================================================
		
		heading_ob_footer_tot_cb = f" select round((sum(balance)+sum(opening))/2,2) closing_overall,\
										round(sum(debit)/2,2) period_dr_overall,\
										round(sum(credit)/2,2) period_cr_overall, \
										round(sum(opening),2) opening_overall from ("\
										+multi_gl_sql_summary+f") xyz "
		#===
		
		
		# frappe.msgprint(msg=f" ln-11111 = {multi_gl_sql}   ",title='debug ' )
		report_data_ob_tot_cb = frappe.db.sql(heading_ob_footer_tot_cb,as_dict=True);
		report_data = frappe.db.sql(multi_gl_sql,as_dict=True);
		
		report_data_summary = []
		if mwith_summary == 1 :
			report_data_summary = frappe.db.sql(multi_gl_sql_summary,as_dict=True);
		### frappe.msgprint(msg=f" ln-22222 = {report_data}   ",title='debug ' )
		
		hns.show_report_query(report_name,multi_gl_sql) 
		
		#if mfilt_repo_type == 'Summary' :
		#    report_data = report_data_summary
		
		
		### Column Creation ====================================================================================
		col_string = []
		col_string = col_string+hns.set_df_column("account","Account","Link",'left',200,0,"Account",0)
		mcol_set = frappe.db.get_value('Hns Report Choice Details',{'report_name':report_name,'variant':'Account/Party Date wise'},'report_columns')
		
		
		
		if mcol_set :
			"""
			if mfilt_mode != 'Employee' and mshow_grp == 1 and 'Group' in mcol_set:
				col_string = col_string+hns.set_df_column("parent_account","Group","Data",'left',250)  
			else :
				col_string = col_string
			"""
			if filters.with_company == 1:
				col_string = col_string+hns.set_df_column("company","Company","Data",'left',150)
				
			if mshow_party_ac==1 and mfilt_mode != 'Account' and 'Party Account' in mcol_set:
				col_string = col_string+hns.set_df_column("party_ac","Party GL Account","Data",'left',250)
			
			if 'Date' in mcol_set:
				col_string = col_string+hns.set_df_column("fmt_date","Date","Data",'left',125)
			if 'Against' in mcol_set:        
				col_string = col_string+hns.set_df_column("against","Against","Data",'left',250,0,'',1,'','')
			if 'Debit' in mcol_set:        
				col_string = col_string+hns.set_df_column("debit","Debit","Float",'right',120,2)
			if 'Credit' in mcol_set:        
				col_string = col_string+hns.set_df_column("credit","Credit","Float",'right',120,2)
			if 'Running Balance' in mcol_set:        
				col_string = col_string+hns.set_df_column("running_balance","Running Balance","Float",'right',120,2)
			if 'Referance No.' in mcol_set:       
				col_string = col_string+hns.set_df_column("ref_no","Referance No.","Data",'left',150)
			if 'Voucher Sub Type' in mcol_set:        
				col_string = col_string+hns.set_df_column("voucher_subtype","Voucher Sub Type","Data",'left',150)
			if 'Voucher No.' in mcol_set:        
				col_string = col_string+hns.set_df_column("voucher_no","Voucher No.","Dynamic Link",'left',150,0,"voucher_type")
			if 'Remark' in mcol_set:       
				col_string = col_string+hns.set_df_column("remark","Remark","Data",'left',250)
			if 'Referance Dt.' in mcol_set:        
				col_string = col_string+hns.set_df_column("ref_date","Referance Dt.","Data",'left',100)
			if 'Index No.' in mcol_set:        
				col_string = col_string+hns.set_df_column("account_index_no","Index No.","Data",'left',100,'',1,'','')
			
			#if 'TDS Amount' in mcol_set :
			#    col_string = col_string+hns.set_df_column("tds_amt","TDS Amount","Float",'right',150,2)
			if mshow_anote == 1  :
				col_string = col_string+hns.set_df_column("anote","Anote","Data",'left',350,0,'',1)
			
			if mshow_currency == 1 and 'Currency' in mcol_set :
				col_string = col_string+hns.set_df_column("transaction_currency","Currency","Data",'left',100)  
		else :
		
			"""
			if mfilt_mode != 'Employee' and mshow_grp == 1 :
				col_string = col_string+hns.set_df_column("parent_account","Group","Data",'left',250)  
			else :
				col_string = col_string
			""" 
		
			if filters.with_company == 1:
				col_string = col_string+hns.set_df_column("company","Company","Data",'left',150)
			
			if mshow_party_ac == 1 and mfilt_mode != 'Account' :
				col_string = col_string+hns.set_df_column("party_ac","Party GL Account","Data",'left',250)
			
			
		
			col_string = col_string+hns.set_df_column("parent_account","Group","Data",'left',125)
			col_string = col_string+hns.set_df_column("fmt_date","Date","Data",'left',125)
			col_string = col_string+hns.set_df_column("against","Against","Data",'left',350,0,'',1,'','')
			
			col_string = col_string+hns.set_df_column("debit","Debit","Float",'right',120,2)
			col_string = col_string+hns.set_df_column("credit","Credit","Float",'right',120,2)
			
			col_string = col_string+hns.set_df_column("running_balance","Running Balance","Float",'right',120,2)
			col_string = col_string+hns.set_df_column("tds_amt","TDS Amount","Float",'right',150,2)
			col_string = col_string+hns.set_df_column("ref_no","Referance No.","Data",'left',150)
			col_string = col_string+hns.set_df_column("voucher_subtype","Voucher Sub Type","Data",'left',150)
			col_string = col_string+hns.set_df_column("voucher_no","Voucher No.","Dynamic Link",'left',150,0,"voucher_type")
			col_string = col_string+hns.set_df_column("remark","Remark","Data",'left',250)
			col_string = col_string+hns.set_df_column("ref_date","Referance Dt.","Data",'left',100)
			col_string = col_string+hns.set_df_column("account_index_no","Index No.","Data",'left',100,'',1,'','')
			col_string = col_string+hns.set_df_column("opening","Opening","Float",'right',120,2)
			col_string = col_string+hns.set_df_column("balance","Balance","Float",'right',120,2)
		
		#---13/03/2026  
			if mshow_cost_center == 1:
				col_string = col_string+hns.set_df_column("cost_center","Cost Center","Data",'left',150,2)
		#===    
			if mshow_anote == 1 :
			#    col_string = col_string+hns.set_df_column("tds_amt","TDS Amount","Float",'right',150,2)
				col_string = col_string+hns.set_df_column("anote","Anote","Data",'left',350)
			
			if mshow_currency == 1 :
				col_string = col_string+hns.set_df_column("transaction_currency","Currency","Data",'left',100)  
				
			
			#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
			#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1
		
		###frappe.msgprint(msg=f" ln-000 = {col_string}   ",title='debug ' )     
		
		#--- START 02/09/2025 ===========================================================================================
		"""
		if mcol_set :
			mcol = mcol_set.split(',')
			mcol_len = len(mcol)
			n=0
			new_col_string = []
			while mcol_len>n :
				mlabel = mcol[n].strip()
				for row in col_string :
					if row.get('label') == mlabel :
						new_col_string.append(row)
				n=n+1    
		
			col_string = new_col_string
		"""    
		#--- END 02/09/2025 ===========================================================================================
		
		#---
		#frappe.msgprint(msg=f" ln-000 = {col_string}   ",title='debug ' )  
		
		###hns.gen_default_report_choice(col_string,report_name,"MGL Standard") 
		#para = hns.get_report_col_list(report_data,report_name,filters.filt_repo_type)
		#---
		
		
		
		
		
		#========================================================================================================
		#Create referance Dictioneries ========================================================================== 
		#--------------------------------------------------------------------------------------------------------
		###--- Payment Entry ---
		#---Data generation
		info_from_paynebt_entry_sql = f"SELECT name, custom_hns_notes, reference_no, reference_date, remarks \
											FROM `tabPayment Entry` \
											WHERE docstatus = 1 AND posting_date BETWEEN '{mfilt_fdat}' AND '{mfilt_tdat}' \
											and company in ({mfilt_company}) "
		
		info_from_paynebt_entry_data = frappe.db.sql(info_from_paynebt_entry_sql,as_dict=1);
		
		#---key link with data and final Dictionary creation==================================
		key_paynebt_entry_data = {}
		for i in info_from_paynebt_entry_data:
			if i.name:
				key_paynebt_entry_data[i.name] = i
		
		###frappe.throw(msg=f" ln-832 = {key_paynebt_entry_data}   ",title='debug ' )
		
		###--- Purchase Invoice and Tax Details ---
		"""
		info_from_purchase_invoice = frappe.db.get_all(
					"Purchase Invoice",
					fields=["name","bill_no", "bill_date", "grand_total", "total","remarks"],
					filters={"posting_date": ("between",(mfdate,mtdate)),"docstatus":1,"company": mfilt_company})
		"""
		
		info_from_purchase_invoice_sql = f"SELECT name, bill_no, bill_date, grand_total, total, remarks \
											FROM `tabPurchase Invoice` \
											WHERE docstatus = 1 AND posting_date BETWEEN '{mfilt_fdat}' AND '{mfilt_tdat}' \
											and company in ({mfilt_company}) "
		
		info_from_purchase_invoice = frappe.db.sql(info_from_purchase_invoice_sql,as_dict=1);
		
		key_purchase_invoice = {}
		for i in info_from_purchase_invoice:
			if i.name :
				key_purchase_invoice[i.name] = i			
		
		
		
		###--- Sales Invoice and -----
		"""
		info_from_sales_invoice = frappe.db.get_all(
					"Sales Invoice",
					fields=["name","po_no", "po_date", "grand_total", "total","remarks","posting_date"],
					filters={"posting_date": ("between",(mfdate,mtdate)),"docstatus":1,"company": mfilt_company})
		"""
		info_from_sales_invoice_sql = f"SELECT name,po_no, po_date, grand_total, total,remarks,posting_date \
											FROM `tabSales Invoice` \
											WHERE docstatus = 1 AND posting_date BETWEEN '{mfilt_fdat}' AND '{mfilt_tdat}' \
											and company in ({mfilt_company}) "
		
		info_from_sales_invoice = frappe.db.sql(info_from_sales_invoice_sql,as_dict=1);
		
		#---key link with data and final Dictionary creation==================================
		key_sales_invoice = {}
		for i in info_from_sales_invoice:
			if i.name :
				key_sales_invoice[i.name] = i
		
		
		
		
		###--- Journal Entry ---
		"""
		info_from_journal_entry = frappe.db.get_all(
					"Journal Entry",
					fields=["name","cheque_no", "cheque_date", "user_remark","custom_linked_tds_invoice_type","custom_linked_tds_invoice"],
					filters={"posting_date": ("between",(mfdate,mtdate)),"docstatus":1,"company": mfilt_company})
		"""
		info_from_journal_entry_sql = f"SELECT name,cheque_no, cheque_date, user_remark,custom_linked_tds_invoice_type,custom_linked_tds_invoice \
											FROM `tabJournal Entry` \
											WHERE docstatus = 1 AND posting_date BETWEEN '{mfilt_fdat}' AND '{mfilt_tdat}' \
											and company in ({mfilt_company}) "
		
		info_from_journal_entry = frappe.db.sql(info_from_journal_entry_sql,as_dict=1);
		
		#---key link with data and final Dictionary creation==================================
		key_journal_entry = {}
		for i in info_from_journal_entry:
			if i.name :
				key_journal_entry[i.name] = i
		
		
		
		
		
		payment_entry_anote = []
		if mshow_anote == 1  :   
			#---Annote Creation------------
			#Payment
			payment_entry_anote = dict(frappe.db.sql("""select a.parent,GROUP_CONCAT((case when a.mvalue like '%@%' then '<b>Invoice Taxes Details</b> <br>' 
				when a.mvalue like '%(TDS)%' then '<b>TDS Analysis</b> <br>'
				else '<b>Advance Taxes and Charges</b> <br>' end ),a.mvalue SEPARATOR '<br>') mvalue 
				from (
				SELECT parent, GROUP_CONCAT(round(base_total,2),' = ',ROUND(tax_amount+base_total,2),' - ',ROUND(tax_amount,2),' (TDS) ',account_head SEPARATOR "<br>" ) mvalue 
				FROM `tabAdvance Taxes and Charges` 
				where docstatus = 1 and account_head like '%TDS%'   
				GROUP BY parent
				) a group by a.parent """, as_list=1))
			
			##TDS Amount from Payment Entry:
			payment_entry_tds_amount = dict(frappe.db.sql("""select parent, round(sum(tax_amount),2) mvalue 
										FROM `tabAdvance Taxes and Charges` 
										where docstatus = 1 and account_head like '%TDS%'   
										GROUP BY parent """, as_list=1))
		
		#--- START 13/05/2026 ------------------------------------------------------------------------------------------------------------------------------    
		# #PURCHASE
		#     purchase_invoice_anote = dict(frappe.db.sql("""select a.parent,GROUP_CONCAT((case when a.mvalue like '%@%' 
		#             then '<b>Invoice Taxes Details</b> <br>' 
		#         when a.mvalue like '%(TDS)%' then '<b>TDS Analysis</b> <br>'
		#         else '<b>Invoice Item Details</b> <br>' end ),a.mvalue SEPARATOR '<br>') mvalue 
		#         from (
		#         SELECT parent, GROUP_CONCAT(round(b1.grand_total,2),' = ',ROUND(a1.tax_amount+a1.base_total,2),' - ',
		#             ROUND(a1.tax_amount,2),' (TDS) ' SEPARATOR "<br>" ) mvalue 
		#         FROM `tabPurchase Taxes and Charges` a1 
		#         left join `tabPurchase Invoice` b1 on a1.parent=b1.name
		#         where a1.docstatus = 1 and a1.account_head like '%TDS%'   
		#         GROUP BY parent
		#         union all
		#         SELECT parent, GROUP_CONCAT(ROUND(base_amount,2),'=>',item_name SEPARATOR "<br>") mvalue FROM `tabPurchase Invoice Item`
		#         where docstatus = 1
		#         GROUP BY parent
		#         union all
		#         SELECT parent, GROUP_CONCAT(account_head,'@',ROUND(rate,2),'=',ROUND(tax_amount,2),(case when account_head like '%TDS%' 
		#             then concat('<br> TDS Cat: ',tax_withholding_category) else '' end) SEPARATOR "<br>" ) mvalue 
		#         FROM `tabPurchase Taxes and Charges` a1 
		#         left join `tabPurchase Invoice` b1 on a1.parent=b1.name
		#         where a1.docstatus = 1   
		#         GROUP BY parent
		#         ) a group by a.parent """, as_list=1))
		
			#PURCHASE
			tds_sql = " select '' parent,'' mvalue"
			inv_item_sql = " select '' parent,'' mvalue"
			inv_tax_sql = " select '' parent,'' mvalue"
			if mshow_tds_in_anote == 1 : 
				tds_sql = f"""SELECT parent, GROUP_CONCAT(round(b1.grand_total,2),' = ',ROUND(a1.tax_amount+a1.base_total,2),' - ',
									ROUND(a1.tax_amount,2),' (TDS) ' SEPARATOR "<br>" ) mvalue 
								FROM `tabPurchase Taxes and Charges` a1 
								left join `tabPurchase Invoice` b1 on a1.parent=b1.name
								where a1.docstatus = 1 and a1.account_head like '%TDS%'   
								GROUP BY parent"""
			if mshow_item_dtl_anote == 1 :
				inv_item_sql = f"""SELECT parent, GROUP_CONCAT(ROUND(base_amount,2),'=>',item_name SEPARATOR "<br>") mvalue FROM `tabPurchase Invoice Item`
										where docstatus = 1
										GROUP BY parent"""
			
			if mshow_tax_dtl_anote == 1 :
				inv_tax_sql = f"""SELECT parent, GROUP_CONCAT(account_head,'@',ROUND(rate,2),'=',ROUND(tax_amount,2),(case when account_head like '%TDS%' 
									then concat('<br> TDS Cat: ',tax_withholding_category) else '' end) SEPARATOR "<br>" ) mvalue 
								FROM `tabPurchase Taxes and Charges` a1 
								left join `tabPurchase Invoice` b1 on a1.parent=b1.name
								where a1.docstatus = 1   
								GROUP BY parent   """        
			
			
			if inv_tax_sql != " select '' parent,'' mvalue" or inv_item_sql != " select '' parent,'' mvalue" or tds_sql != " select '' parent,'' mvalue" :
				purchase_invoice_anote = dict(frappe.db.sql(f"""select a.parent,GROUP_CONCAT((case when a.mvalue like '%@%' 
						then '<b>Invoice Taxes Details</b> <br>' 
					when a.mvalue like '%(TDS)%' then '<b>TDS Analysis</b> <br>'
					else '<b>Invoice Item Details</b> <br>' end ),a.mvalue SEPARATOR '<br>') mvalue 
					from ({tds_sql}
					union all
					{inv_item_sql}
					union all
					{inv_tax_sql}
					) a group by a.parent """, as_list=1))   
			else :
				purchase_invoice_anote = None
			
			###    frappe.msgprint(msg=f" ln-988 = {purchase_invoice_anote}   ",title='debug ' )
			
		#=== END 13/05/2026==========================================================================================================================
		
		
		
		
		
			##TDS Amount from Purchase Entry:
			
			purchase_entry_tds_amount = dict(frappe.db.sql("""select parent, round(sum(tax_amount),2) mvalue 
										FROM `tabPurchase Taxes and Charges` 
										where docstatus = 1 and account_head like '%TDS%'   
										GROUP BY parent """, as_list=1))
			
			purchase_entry_sub_type = dict(frappe.db.sql("""select name, (case when is_return = 1 then 'Debit Note' when custom_is_credit_note = 1 then 'Credit Note' else 'Purchase Invoice' end) mvalue 
										FROM `tabPurchase Invoice` 
										where docstatus = 1  """, as_list=1))
		
		
		#--- START 13/05/2026 ------------------------------------------------------------------------------------------------------------------------------    
			#SALE
			
			# sales_invoice_anote = dict(frappe.db.sql("""select a.parent,GROUP_CONCAT((case when a.mvalue like '%@%' then '<b>Invoice Taxes Details</b> <br>' else '<b>Invoice Item Details</b> <br>' end ),a.mvalue SEPARATOR '<br>') mvalue 
			#     from (
			#     SELECT parent, GROUP_CONCAT(ROUND(base_amount,2),'=>',item_name SEPARATOR "<br>") mvalue FROM `tabSales Invoice Item`
			#     where docstatus = 1
			#     GROUP BY parent
			#     union all
			#     SELECT parent, GROUP_CONCAT(account_head,'@',ROUND(rate,2),'=',ROUND(tax_amount,2) SEPARATOR "<br>") mvalue FROM `tabSales Taxes and Charges`
			#     where docstatus = 1    
			#     GROUP BY parent
			#     ) a group by a.parent """, as_list=1))
			
			inv_item_sql = " select '' parent,'' mvalue"
			inv_tax_sql = " select '' parent,'' mvalue"
			
			if mshow_item_dtl_anote == 1 :
				inv_item_sql = f"""SELECT parent, GROUP_CONCAT(ROUND(base_amount,2),'=>',item_name SEPARATOR "<br>") mvalue FROM `tabSales Invoice Item`
									where docstatus = 1
									GROUP BY parent  """
			
			if mshow_tax_dtl_anote == 1 :
				inv_tax_sql = f"""SELECT parent, GROUP_CONCAT(account_head,'@',ROUND(rate,2),'=',ROUND(tax_amount,2) SEPARATOR "<br>") mvalue FROM `tabSales Taxes and Charges`
									where docstatus = 1    
									GROUP BY parent """  
			
			if inv_item_sql != " select '' parent,'' mvalue" or  inv_tax_sql != " select '' parent,'' mvalue" :
				sales_invoice_anote = dict(frappe.db.sql(f"""select a.parent,GROUP_CONCAT((case when a.mvalue like '%@%' then '<b>Invoice Taxes Details</b> <br>' else '<b>Invoice Item Details</b> <br>' end ),a.mvalue SEPARATOR '<br>') mvalue 
					from (
					{inv_item_sql}
					union all
					{inv_tax_sql}
					) a group by a.parent """, as_list=1))
			else:
				sales_invoice_anote = None
			###frappe.throw(msg=f" ln-0000 = {sales_invoice_anote}   ",title='debug ' )
			
		#=== END 13/05/2026==========================================================================================================================
		
		
		
		
		
			sale_entry_sub_type = dict(frappe.db.sql("""select name, (case when is_return = 1 then 'Credit Note' when is_debit_note = 1 then 'Debit Note' else 'Sales Invoice' end) mvalue 
										FROM `tabSales Invoice` 
										where docstatus = 1  """, as_list=1))
		
			#JOURNAL
			journal_entry_anote = dict(frappe.db.sql("""select a.parent,GROUP_CONCAT((case when mvalue like '%User%' then '' else '<b>GL Posting Details</b> <br>' end),a.mvalue SEPARATOR '<br>') mvalue 
				from (
				SELECT parent, GROUP_CONCAT('Amt: ',ROUND(debit_in_account_currency+credit_in_account_currency,2),(case when debit>credit then '(Dr)' else '(Cr)' end),'=>',account SEPARATOR "<br>") mvalue FROM `tabJournal Entry Account`
				where docstatus = 1
				GROUP BY parent
				union all
				SELECT parent, GROUP_CONCAT('<b>User: </b>',owner SEPARATOR "<br>") mvalue FROM `tabJournal Entry Account`
				where docstatus = 1 and idx=1
				GROUP BY parent
				) a group by a.parent """, as_list=1))
		
		
			#---
		
		# #================================================================
		
		purchase_entry_sub_type = [] 
		sale_entry_sub_type = [] 
		
		mref_no =''
		mref_date = ''
		mob = 'bold~blue'
		
		if mpage_eject == 1 :
			mcb = 'bold~red~page_eject'                  #Page break 
		else:
			mcb = 'bold~red'
			
		mtot = 'bold~green'
		mhdr = 'bold~normal'
		mrunning_balance = 0
		for row in report_data:
			manote = ''
			mremark = ''
			panote = ''
			mbill_amt = 0
			mtds = 0
			msub_type = ''
			minfo_pi = [{}]
			minfo_pit = [{}]
			#--- Formating of the ledger ========================================================================
			if row.get('id') == 0 :
				row.update({'formatter':mhdr})
			if row.get('against') and 'Opening' in row.get('against') :
				row.update({'formatter':mob})
			if row.get('against') and 'Totals' in row.get('against') :
				row.update({'formatter':mtot})
			if row.get('against') and 'Closing' in row.get('against') :
				row.update({'formatter':mcb})
			
			
			
			#--- Annote, Remark, referances etc. ================================================================
			if row.get('voucher_no') and row.get('voucher_type') == 'Payment Entry' :
				if key_paynebt_entry_data.get(row.get('voucher_no')) :
					minfo = key_paynebt_entry_data.get(row.get('voucher_no'))
					if mshow_anote == 1 :                                                                   
						if mshow_vno_in_anote == 1 :                                                        #---13/05/2026
							manote = '<b>Payment Entry</b> V.No: '+ ('<b>'+minfo.name+'</b><br>' if minfo.name else '')
					
					if mshow_remark_anote == 1 :
						mremark = "<b>Remark: </b>" +minfo.remarks+" <br> " if minfo.remarks else ''
					
					if mshow_hns_notes_anote == 1 and row.get('voucher_no') and row.get('voucher_no') != "0" and key_paynebt_entry_data and key_paynebt_entry_data.get(row.get('voucher_no')):
						###mremark = mremark if mremark else "" + ("<b>Notes: </b>"+minfo.custom_hns_notes if minfo.custom_hns_notes else "") 
						mremark = (mremark if mremark else "") + ("<b>Notes: </b>"+minfo.custom_hns_notes if minfo.custom_hns_notes else "")
						
						manote = manote + mremark if mremark else ""  
						
					mref_no = minfo.reference_no
					mref_date = frappe.utils.formatdate(minfo.reference_date,"dd-MM-YY") 
					
					if mshow_referance == 1 :
						manote = manote + "<br><b>Referance: </b><br>"+mref_no+' Dt: '+ mref_date
						
					if payment_entry_anote and mshow_anote == 1 and frappe.db.get_value('Advance Taxes and Charges',{'parent':row.get('voucher_no')},'account_head') :
						manote =(manote if manote else "") + (payment_entry_anote[row.get('voucher_no')] if payment_entry_anote else "" ) 
						if '(TDS)' in manote and mshow_vno_in_anote == 1 :                                  #---13/05/2026                               
							mtds = payment_entry_tds_amount[row.get('voucher_no')]   
					
			
		
			#---  
			
			if row.get('voucher_type') == 'Purchase Invoice' : 
				if key_purchase_invoice.get(row.get('voucher_no')) :
					
					minfo_pi = key_purchase_invoice.get(row.get('voucher_no'))
					if mshow_anote == 1 :                                                                   
						if mshow_vno_in_anote == 1 :                                                        #---13/05/2026
							panote = ('<b>Purchase Invoice</b> V.No: '+ '<b>'+minfo_pi.name+'</b><br>' if minfo_pi.name else '')
		
					#panote = panote + (' Bill No: '+ minfo_pi.bill_no if minfo_pi.bill_no else '')
					#panote = panote + (' Bill Dt: '+ str(frappe.utils.formatdate(minfo_pi.bill_date,"dd-MM-YY")) +'<br>'  if minfo_pi.bill_date else '<br>')
					mref_no = minfo_pi.bill_no
					mref_date = frappe.utils.formatdate(minfo_pi.bill_date,"dd-MM-YY") 
					mbill_amt = minfo_pi.grand_total
					
					if mshow_remark_anote == 1 :
						mremark = "<br><b>Remark:</b> "+minfo_pi.remarks if minfo_pi.remarks else ''
		
					if mshow_anote == 1 :
		
						if row.get('voucher_no') in purchase_invoice_anote :
							manote =  (panote if panote else "") + (purchase_invoice_anote[row.get('voucher_no')] if purchase_invoice_anote[row.get('voucher_no')] else "") +mremark 
		
						if '(TDS)' in manote : 
							mtds = purchase_entry_tds_amount[row.get('voucher_no')]              
					if purchase_entry_sub_type :
						msub_type = purchase_entry_sub_type[row.get('voucher_no')] 
						
			
			if row.get('voucher_type') == 'Sales Invoice' :
				if key_sales_invoice.get(row.get('voucher_no')) :
					minfo_pi = key_sales_invoice.get(row.get('voucher_no'))
					if mshow_vno_in_anote == 1 :
						panote = '<b>Sales Invoice</b> V.No: '+ ('<b>'+minfo_pi.name+'</b><br>' if minfo_pi.name else '')
					#panote = panote + (' PO No: '+ minfo_pi.po_no if minfo_pi.po_no else '')
					#panote = panote + (' PO Dt: '+ str(frappe.utils.formatdate(minfo_pi.po_date,"dd-MM-YY")) +'<br>'  if minfo_pi.po_date else '<br>')
					mref_no = minfo_pi.name
					mref_date = frappe.utils.formatdate(minfo_pi.posting_date,"dd-MM-YY") 
					mbill_amt = minfo_pi.grand_total
					
					if mshow_remark_anote == 1 :
						mremark = minfo_pi.remarks if minfo_pi.remarks else ''
		
					if mshow_anote == 1 :
						manote = panote if panote else "" + sales_invoice_anote[row.get('voucher_no')] if sales_invoice_anote else "" 
					if sale_entry_sub_type and mshow_vno_in_anote == 1:            
						msub_type = sale_entry_sub_type[row.get('voucher_no')]    
		
				
					
			if row.get('voucher_type') == 'Journal Entry' : 
				if key_journal_entry.get(row.get('voucher_no')) :
					minfo_pi = key_journal_entry.get(row.get('voucher_no'))
					panote = '<b>Journal Entry</b> V.No: '+ ('<b>'+minfo_pi.name+'</b><br>' if minfo_pi.name else '')
					#panote = panote + (' Ref.No.: '+ minfo_pi.cheque_no if minfo_pi.cheque_no else '')
					#panote = panote + (' Ref.Dt.: '+ str(frappe.utils.formatdate(minfo_pi.cheque_date,"dd-MM-YY")) +'<br>'  if minfo_pi.cheque_date else '<br>')
					mref_no = minfo_pi.cheque_no if minfo_pi.cheque_no else ''
					mref_date = frappe.utils.formatdate(minfo_pi.cheque_date,"dd-MM-YY")
					mbill_amt = minfo_pi.grand_total if minfo_pi.grand_total else ''
					
					if mshow_remark_anote == 1 :
						mremark = minfo_pi.user_remark if minfo_pi.user_remark else ''
					
					if mshow_anote == 1 :
						if mshow_vno_in_anote == 1 :                                                        #---13/05/2026
							manote = panote 
						if mshow_gl_posting_dtl == 1  :
							manote = manote + journal_entry_anote[row.get('voucher_no')] 
		
			if row.get('against') == 'Closing' or row.get('against') == 'Totals : ' or row.get('against') == 'Period Totals : ' :
				mrunning_balance = 0
			else :
				mrunning_balance = mrunning_balance + row.get('debit') - row.get('credit')
			
			
			
			row.update({'ref_no':mref_no,'ref_date':mref_date,'remark':mremark,'anote':manote,'running_balance':mrunning_balance,'tds_amt':mtds})
			if row.get('voucher_type') == 'Sales Invoice' or  row.get('voucher_type') == 'Purchase Invoice' :
				row.update({'voucher_subtype':msub_type})
			
			
			
			mref_no =''
			mref_date = ''
		
		#--- 14/04/2025
			if mrepla_code_with_name == 1 :
				mname_against_ac = frappe.db.get_value('Account',row.get('against'),'account_name')
				mname_against_cust = frappe.db.get_value('Customer',row.get('against'),'customer_name')    
				mname_against_sup = frappe.db.get_value('Supplier',row.get('against'),'supplier_name')
				mname_against_emp = frappe.db.get_value('Employee',row.get('against'),'employee_name')  
				if mname_against_ac:
					row.update({'against':mname_against_ac})
				if mname_against_cust :
					row.update({'against':mname_against_cust})
				if mname_against_sup :
					row.update({'against':mname_against_sup}) 
				if mname_against_emp :
					row.update({'against':mname_against_emp})  
			if row.get('id') != 0 :
				row.update({'parent_account':''}) 
		
		#---
		
		
		""" #----------------------------------------------------------------------------------------------------------------------
		### NOTE: To check and correct later ==================================================================================
		#---29/05/2025
		if mfilt_party_account and mfilt_mode != 'Account':
			#Party Account
			info_from_party_account_sql = f"SELECT company,account,parent,parenttype \
												FROM `tabParty Account` \
												WHERE account in ({mfilt_party_account}) \
												and company in ({mfilt_company}) "    
			
			#---key link with data and final Dictionary creation==================================
			info_from_party_account = frappe.db.sql(info_from_party_account_sql,as_dict=1);
			
			key_party_account = {}
			for i in info_from_party_account:
				if i.parent:
					key_party_account[i.parent] = i
			
			report_data_aaa=[]    
			
			
			for row in report_data :
				#if key_party_account and key_party_account.get(row.get('account')) :
				###frappe.msgprint(msg=f" ln-1111 = {key_party_account.get(row.get('account')).get('account')}||{row}   ",title='debug ' )
				
				if key_party_account and key_party_account.get(row.get('account')).get('account') :
					row.update({'party_ac':key_party_account.get(row.get('account')).get('account')})
					report_data_aaa.append(row)
				
			report_data =  report_data_aaa
		
			
			#ab=['party_ac', 'account','id']
			ab=['account','party_ac','id']
			report_data = hns.hns_sort_data(report_data_aaa,ab)
		
			for row in report_data :
				if mshow_party_ac == 1 :
					if row.get('id') != 0 :
						row.update({'party_ac':''})
				else :
					row.update({'party_ac':''})  
			#---
		else :
			if mshow_party_ac==1 and mfilt_mode != 'Account' :
				for row in report_data :
					#mparty_account = frappe.db.get_value('Party Account',{'company':mfilt_company,'parent':row.get('account'),'parenttype':mfilt_mode},'account')
					mparty_account = '' if row.get('party_ac') == None else row.get('party_ac')
					row.update({'party_ac':mparty_account})
			
				#ab=['party_ac', 'account','id']
				ab=['account','party_ac','id']
				report_data_a = hns.hns_sort_data(report_data,ab)
				report_data = report_data_a
				
				for row in report_data :
					if mshow_party_ac == 1 :
						if row.get('id') != 0 :
							row.update({'party_ac':''})
					else :
						row.update({'party_ac':''})
						
			else :          #mshow_party_ac==0 and mfilt_mode != 'Account'  :
				ab=['account','id']
				report_data_a = hns.hns_sort_data(report_data,ab)    
				report_data = report_data_a
		""" #==========================================================================================================================       
		### end of NOTE: To check and correct later ==================================================================================        
		#---
		if len(report_data) == 0 or report_data == None :
			frappe.throw(msg=f" No Data Found in Sql query...",title='debug ' )
		
		#---30/05/2025 : Update for row wise zero removal
		n=0
		for row in  report_data :
			if row.get('id') == 0 :
				n=n+1
				row.update({'formatter':'maroon~bold~large~merge_print_colx-formatter_col:1','account_index_no':n})
				#frappe.msgprint(f'{report_data}')
		
		
		filt_repo_choice = filters.filt_repo_type
		
		for row in report_data :
			if mshow_party_ac == 1 :
				if row.get('id') != 0 :
					row.update({'party_ac':''})
			else :
				row.update({'party_ac':''})
		
			if mshow_currency == 1 :
				akb= 'ok'
			else :
				row.update({'transaction_currency':''})
		
			if mshow_cost_center == 1 :
				if (row.get('debit') == 0  and row.get('credit') == 0) or(row.get('id') == 0 or row.get('id') == 999997 or row.get('id') == 999998 or row.get('id') == 999999) :
					row.update({'cost_center':''})
		
		
			
		###result  = hns.gen_report(report_data,report_name,filt_repo_choice,col_string)
		
		if report_data_ob_tot_cb[0].get('opening_overall') > 0 :
			overall_top = [{'against':'Overall OB','debit':abs(report_data_ob_tot_cb[0].get('opening_overall')),'formatter':'blue~bold'}]
		else :
			overall_top = [{'against':'Overall OB','credit':abs(report_data_ob_tot_cb[0].get('opening_overall')),'formatter':'blue~bold'}]
		
		overall_total = [{'against':'Overall Period Total','debit':report_data_ob_tot_cb[0].get('period_dr_overall'),'credit':report_data_ob_tot_cb[0].get('period_cr_overall'),'formatter':'green~bold'}]
		
		if report_data_ob_tot_cb[0].get('closing_overall') > 0 :
			overall_bottom = [{'against':'Overall CB','debit':abs(report_data_ob_tot_cb[0].get('closing_overall')),'formatter':'red~bold'}]
		else :
			overall_bottom = [{'against':'Overall CB','credit':abs(report_data_ob_tot_cb[0].get('closing_overall')),'formatter':'red~bold'}]
		
		
		report_data =  overall_top + report_data + overall_total + overall_bottom
		
		
		
		result = hns.gen_report(report_data,report_name,filt_repo_choice,col_string)
			
		
		
		
		for row in result[1][:]:  # iterate over a copy
			if row.get('parent_account') and 'Grand Total' in row.get('parent_account'):
				result[1].remove(row)
		
		
		#--- 24/03/2026
		if mfilt_mode == 'Customer' :
			#Address
			party_address = dict(frappe.db.sql("""select a.link_name , 
													ifnull(concat(address_line1,',',address_line2,',', 
														(case when city is not null then city else ifnull(town,'') end),',',
														state,',',country ),'') addres
												from `tabDynamic Link` a
												left join `tabAddress` b on b.name=a.parent
												where #b.idx = 1 and 
													link_doctype='Customer' 
												group by a.link_doctype ,a.link_name , 
													concat(address_line1,',',address_line2,',', 
														(case when city is not null then city else ifnull(town,'') end),
														',',state,',',country
														)
												order by a.link_name
													""", as_list=1))                              
			
		
		if mfilt_mode == 'Supplier' :
			#Address
			party_address = dict(frappe.db.sql("""select a.link_name , 
													ifnull(concat(address_line1,', ',address_line2,', ', 
														(case when city is not null then city else ifnull(town,'') end),', ',
														state,', ',country ),'') addres
												from `tabDynamic Link` a
												left join `tabAddress` b on b.name=a.parent
												where #b.idx = 1 and 
													link_doctype='Supplier' 
												group by a.link_doctype ,a.link_name , 
													concat(address_line1,',',address_line2,',', 
														(case when city is not null then city else ifnull(town,'') end),
														',',state,',',country
														)
												order by a.link_name
													""", as_list=1))                              
			
		
			
		if mshow_address == 1 and (mfilt_mode == 'Supplier' or mfilt_mode == 'Customer')    :
			m_addr=''
			for row in result[1] :
				if row.get('account') and row.get('account') in party_address :
					m_addr = party_address[row.get('account')]
					if row.get('id')== 0 :
						row.update({'fmt_date':m_addr})
		
		
		mprv_group = ''
		for row in result[1]:
			if row.get('against')  and 'Opening' in row.get('against') :
				row.update({'against':'Opening Balance'})
			if row.get('against')  and 'Closing' in row.get('against') :
				row.update({'against':'Closing Balance'})    
			if row.get('against')  and  row.get('id') == 999998 and 'Total' in row.get('against') :
				row.update({'against':'Total (including opening)'})  
		
			if mprv_group and mprv_group == row.get('parent_account'):
				row.update({'parent_account':''})
			elif row.get('parent_account') :
				mprv_group = row.get('parent_account')
		
		
		
		
		#frappe.msgprint(msg=f" ln-000 = {result[1]}   ",title='debug ' )      
		#frappe.msgprint(msg=f" ln-111 = {result[0]}   ",title='debug ' )  
		
		msummary_data = []
		for row in result[1] :
			if row.get('against') and 'Overall OB' in row.get('against') and row.get('formatter') == 'blue~bold' :
				msummary_data.append(row)
			
			if row.get('against') and row.get('account_index_no') and row.get('id') == 0.0 and row.get('formatter') == 'maroon~bold~large~merge_print_colx-formatter_col:1' :
				msummary_data.append(row) 
			if row.get('against') and 'Opening Balance' in row.get('against') and row.get('formatter') == 'bold~blue' and row.get('id') == 1.0 :
				msummary_data.append(row)
			if row.get('against') and 'Period Totals' in row.get('against') and row.get('formatter') == 'bold~green' and row.get('id') == 999997.0 :
				msummary_data.append(row)
			if row.get('against') and 'Total (including opening)' in row.get('against') and row.get('formatter') == 'bold~green' and row.get('id') == 999998.0 :
				msummary_data.append(row)
			if row.get('against') and 'Closing Balance' in row.get('against') and row.get('formatter') == 'bold~red' and row.get('id') == 999999.0 :
				msummary_data.append(row)        
		
		
			if row.get('against') and 'Overall Period Total' in row.get('against') and row.get('formatter') == 'green~bold'  :
				msummary_data.append(row)         
			if row.get('against') and 'Overall CB' in row.get('against') and row.get('formatter') == 'red~bold'  :
				msummary_data.append(row)           
		
		
		#frappe.msgprint(msg=f" ln-111 = {result[1]}   ",title='debug ' )
		
		if mwith_summary == 1 :
			m_result = result[1] +[]+[{'against':'SUMMARY','formatter':'bold~large~maroon'}]+ msummary_data
		else :    
			m_result = result[1] 
		#===
		
		
		for row in m_result :
			if row.get('voucher_type') == 'Payment Entry' :
				##frappe.msgprint(msg=f" ln-9999 = {row.get('voucher_subtype')}||{row}   ",title='debug ' )
				ma = row.get('voucher_subtype')
				m_ru = row.get('anote').replace('Payment Entry',ma)
				row.update({'anote':m_ru})
			#if row.get('id') != 1 :
			#    row.update({'company':''})
				
		#frappe.msgprint(msg=f" ln-000 = {filters}   ",title='debug ' )  
		
		
		
		
		
		
		
	#==========================================================================================
	#==========================================================================================
		
	
	
	
	
	
		
		
	else:      
		
	# [2] With Company i.e. Company wise =======================================================================================      
		
		#---13/03/2026
		multi_gl_sql_account = f" with dynamic_gl as \
								( \
			Select row_number() over(partition by company,parent_account,account order by company,parent_account,account,dat) id \
								,T0.* ,'Account' gl_type,T1.company \
								from ( \
								Select {m_cost_center_a} b.parent_account,account, \
								(case when \
									sum(CASE \
									WHEN b.report_type = 'Balance Sheet' and  a.posting_date < '{mfilt_fdat}'  then debit \
									when b.report_type != 'Balance Sheet' and a.posting_date >= '{fy_strt_dt}' AND a.posting_date < '{mfilt_fdat}'  \
										then debit else 0 end)       \
									- sum(CASE \
									WHEN b.report_type = 'Balance Sheet' and  a.posting_date < '{mfilt_fdat}' then credit \
									when b.report_type != 'Balance Sheet' and a.posting_date >= '{fy_strt_dt}' AND a.posting_date < '{mfilt_fdat}'  \
										then credit else 0 end) \
								>0 then \
									sum(CASE \
									WHEN b.report_type = 'Balance Sheet' and  a.posting_date < '{mfilt_fdat}'  then debit \
									when b.report_type != 'Balance Sheet' and a.posting_date >= '{fy_strt_dt}' AND a.posting_date < '{mfilt_fdat}'  \
										then debit else 0 end)       \
									- sum(CASE \
									WHEN b.report_type = 'Balance Sheet' and  a.posting_date < '{mfilt_fdat}' then credit \
									when b.report_type != 'Balance Sheet' and a.posting_date >= '{fy_strt_dt}' AND a.posting_date < '{mfilt_fdat}'  \
										then credit else 0 end) else 0 end)debit ,    \
								(case when \
									sum(CASE \
									WHEN b.report_type = 'Balance Sheet' and  a.posting_date < '{mfilt_fdat}'  then debit \
									when b.report_type != 'Balance Sheet' and a.posting_date >= '{fy_strt_dt}' AND a.posting_date < '{mfilt_fdat}'  \
										then debit else 0 end)       \
									- sum(CASE \
									WHEN b.report_type = 'Balance Sheet' and  a.posting_date < '{mfilt_fdat}' then credit \
									when b.report_type != 'Balance Sheet' and a.posting_date >= '{fy_strt_dt}' AND a.posting_date < '{mfilt_fdat}'  \
										then credit else 0 end) \
								<= 0 then \
									sum(CASE \
									WHEN b.report_type = 'Balance Sheet' and  a.posting_date < '{mfilt_fdat}'  then debit \
									when b.report_type != 'Balance Sheet' and a.posting_date >= '{fy_strt_dt}' AND a.posting_date < '{mfilt_fdat}'  \
										then debit else 0 end)       \
									- sum(CASE \
									WHEN b.report_type = 'Balance Sheet' and  a.posting_date < '{mfilt_fdat}' then credit \
									when b.report_type != 'Balance Sheet' and a.posting_date >= '{fy_strt_dt}' AND a.posting_date < '{mfilt_fdat}'  \
										then credit else 0 end) else 0 end)*(-1) credit  \
								,'{mfilt_fdat}' dat,0 voucher_no, '' voucher_subtype,'Opening' against,voucher_type,'' fmt_date,'' is_cancelled, transaction_currency  \
								From `tabGL Entry` a left join `tabAccount`b  on a.account=b.name \
								Where a.docstatus=1 {where_account_grp} {where_account} \
								{where_system_jv} {where_show_cancelled} {where_cost_center} \
									\
													{where_company} \
			group by a.company,b.parent_account,account \
						union all \
								Select {m_cost_center_a} b.parent_account,account, round({mdr_amt},2) debit,round({mcr_amt},2) credit \
								,posting_date dat,voucher_no,voucher_subtype,against,voucher_type,date_format(posting_date,'%d-%b-%Y') fmt_date,is_cancelled, transaction_currency  \
								From `tabGL Entry` a left join `tabAccount` b on a.account=b.name \
								Where a.docstatus=1 {where_company} {where_account_grp} {where_account} {where_system_jv} and posting_date >= '{mfilt_fdat}' and posting_date <= '{mfilt_tdat}' {where_cost_center} \
								) T0 left join `tabAccount` T1 on T0.account=T1.name \
								where T1.company in ({mfilt_company}) \
								) \
								\
								select case when id=0 then \
									DENSE_RANK() OVER (ORDER BY X0.company,X0.parent_account,X0.account) \
								else null \
								end AS account_index_no,X0.*,0 opening, 0 balance \
							"+hns.set_additional_fields(filters.filt_repo_choice,report_name)+f" \
								from \
								( \
								Select id,parent_account,account,ifnull(round((credit),2),0) credit,ifnull(round((debit),2),0) debit, \
									dat, voucher_no, voucher_subtype, against, voucher_type, fmt_date, is_cancelled, transaction_currency,gl_type, \
									company \
								From dynamic_gl x where 1=1 {where_cost_center}  \
								union all \
								Select 0 id, \
								{m_cost_center}                 \
								parent_account,account \
								,0 credit   \
								,0 debit \
								,'' dat,'' voucher_no, '' voucher_subtype,account against,voucher_type,'' fmt_date,'' is_cancelled,\
								'' transaction_currency ,'Account' gl_type,\
			company \
								From dynamic_gl \
								Where 1=1 and company in ({mfilt_company}) "+ where_show_cancelled+f" {where_cost_center}  \
			group by company,parent_account,account \
								union all \
								Select 999997 id, \
								{m_cost_center} \
								parent_account, account, ifnull(round(sum(credit),2),0) credit,ifnull(round(sum(debit),2),0) debit, '' dat,\
								'' voucher_no, '' voucher_subtype,'Period Totals : ' against,voucher_type,'' fmt_date,is_cancelled, \
								'' transaction_currency,'' gl_type,\
			company \
								From dynamic_gl \
								Where 1 = 1 and company in ({mfilt_company}) and is_cancelled != 1 \
								and dat >= '{mfilt_fdat}' and dat <= '{mfilt_tdat}' and against != 'Opening' {where_cost_center}  \
			group by company,parent_account, account         \
								union all \
								Select 999998 id, \
								{m_cost_center}                 \
								parent_account,account \
								,ifnull(round(sum(credit),2),0) credit   \
								,ifnull(round(sum(debit),2),0) debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Totals : ' against,voucher_type,'' fmt_date, \
								is_cancelled, '' transaction_currency ,'' gl_type,\
			company \
								From dynamic_gl \
								Where 1=1 and company in ({mfilt_company}) "+ where_show_cancelled+f" {where_cost_center}   \
			group by  company,{m_cost_center} parent_account,account \
						union all \
								Select 999999 id, \
								{m_cost_center}                 \
								b.parent_account,account \
								,case when sum({mdr_amt}-{mcr_amt})<0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end credit  \
								,case when sum({mdr_amt}-{mcr_amt})>0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Closing' against,'' voucher_type,'' fmt_date,\
								'' is_cancelled ,'' transaction_currency ,'' gl_type, \
			a.company \
								From `tabGL Entry` a left join `tabAccount`b  on a.account=b.name  \
								Where a.docstatus=1   {where_account_grp} {where_account} {where_system_jv}  and (case when b.report_type='Balance Sheet' then a.posting_date <='{mfilt_tdat}' \
													else a.posting_date>='{fy_strt_dt}' and a.posting_date <='{mfilt_tdat}' end) \
								{where_company} "+ where_show_cancelled+f" {where_cost_center}  \
			group by a.company,b.parent_account,account \
								) X0 \
							"+hns.add_join_table(filters.filt_repo_choice,report_name)+ f" \
								where 1=1"+ where_show_cancelled+ where_zero_party_account + where_excl_account+ where_excl_acgrp + \
								where_hide_zero_clbal_ledger \
							+ hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
							hns.add_custom_filters(report_name,filters) \
								+f" order by  company,parent_account,account,id " 
		
		
		
		if mshow_party_ac :   
			mparty_index = f" select case when id=0 then DENSE_RANK() OVER (ORDER BY X0.company,X0.parent_account,X0.account,X0.party_ac) else null end AS account_index_no,X0.*,0 opening,0 balance "
		else :
			mparty_index = f" select case when id=0 then DENSE_RANK() OVER (ORDER BY X0.company,X0.parent_account,X0.account) else null end AS account_index_no,X0.*,0 opening,0 balance "
		
		multi_gl_sql_customer = f" with dynamic_gl as \
								( \
								Select row_number() over(partition by company,parent_account,account order by parent_account,account,dat) id ,T0.* \
								,'Customer' gl_type \
								from ( \
									Select a.account party_ac,{m_cost_center_a} b.customer_group parent_account,party account, \
									(case when \
										sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
										- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) \
						>0 then \
									sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
										- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) else 0 end) debit ,    \
									(case when \
										sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
										- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) \
						<=0 then \
									sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
										- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) else 0 end) *(-1) credit  \
								,'{mfilt_fdat}' dat,0 voucher_no, '' voucher_subtype,'Opening' against,\
								'' voucher_type,'' fmt_date,'' is_cancelled,transaction_currency,a.company \
								From `tabGL Entry` a left join `tabCustomer`b  on a.party=b.name \
								Where a.docstatus=1 {where_show_cancelled} {where_hns_customer_grp} {where_customer_group} {where_customer} {where_system_jv}   \
								and a.party_type='Customer' {where_company} {where_cost_center} \
				group by a.company,b.customer_group,party \
						union all \
								Select a.account party_ac,{m_cost_center_a} b.customer_group parent_account,party account ,round({mdr_amt},2) debit,round({mcr_amt},2) credit \
								,posting_date dat,voucher_no,voucher_subtype,against,voucher_type,\
								date_format(posting_date,'%d-%b-%Y') fmt_date,is_cancelled,\
								transaction_currency,a.company  \
								From `tabGL Entry` a left join `tabCustomer` b on a.party=b.name \
								Where a.docstatus=1 {where_hns_customer_grp}  {where_customer_group} {where_customer} {where_system_jv}  and posting_date >= '{mfilt_fdat}' and posting_date <= '{mfilt_tdat}' {where_cost_center} \
								and party_type = 'Customer' {where_company} \
								) T0 left join `tabCustomer` T1 on T0.account=T1.name \
								left join `tabParty Account` tpa on tpa.parent=T1.name and parenttype = 'Customer' \
								where T0.company in ({mfilt_company}) {where_party_account} \
								) \
								\
								{mparty_index} \
								from \
								( \
							select party_ac,id,parent_account,account,credit,debit,dat,voucher_no,voucher_subtype, against,voucher_type,fmt_date, \
							is_cancelled,transaction_currency, gl_type,company \
								From dynamic_gl x {where_cost_center} \
						union all \
				Select  party_ac,0 id, \
								{m_cost_center} \
								parent_account,account \
								,0 credit   \
								,0 debit \
								,'' dat,'' voucher_no, '' voucher_subtype,account against,voucher_type,'' fmt_date,'' is_cancelled, \
								'' transaction_currency ,'Account' gl_type,\
				company\
								From dynamic_gl \
								Where 1=1 and company in ({mfilt_company}) "+ where_show_cancelled+f" {where_cost_center}  \
				group by company,parent_account,account \
						union all \
				Select  party_ac, 999997 id, \
								{m_cost_center}                \
								parent_account, account, ifnull(round(sum(credit),2),0) credit,ifnull(round(sum(debit),2),0) debit, '' dat,\
								'' voucher_no, '' voucher_subtype,'Period Totals : ' against,voucher_type,'' fmt_date,is_cancelled, \
								'' transaction_currency,'' gl_type,\
				company \
								From dynamic_gl \
								Where 1 = 1 and company in ({mfilt_company}) and is_cancelled != 1 \
								and dat >= '{mfilt_fdat}' and dat <= '{mfilt_tdat}' and against != 'Opening' {where_cost_center}\
				group by company,parent_account, account         \
						union all \
				Select  party_ac,999998 id, \
								{m_cost_center} \
								parent_account,account \
								,ifnull(round(sum(credit),2),0) credit   \
								,ifnull(round(sum(debit),2),0) debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Totals : ' against,voucher_type,'' fmt_date,\
								is_cancelled ,'' transaction_currency ,'' gl_type,\
						company  \
								From dynamic_gl \
								Where 1=1  and company in ({mfilt_company}) "+ where_show_cancelled+f" {where_cost_center} \
								group by company,{m_cost_center} parent_account,account \
						union all \
				Select  a.account party_ac,999999 id, \
								{m_cost_center} \
								customer_group parent_account,party account \
								,case when sum({mdr_amt}-{mcr_amt})<0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end credit  \
								,case when sum({mdr_amt}-{mcr_amt})>0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Closing' against,voucher_type,'' fmt_date,'' is_cancelled ,\
								'' transaction_currency ,'' gl_type, \
				a.company \
								From `tabGL Entry` a left join `tabCustomer`b  on a.party=b.name  \
								left join `tabParty Account` tpa on tpa.parent=b.name and tpa.parenttype = 'Customer' \
								Where a.docstatus=1  {where_hns_customer_grp}  {where_customer_group} {where_customer} {where_system_jv} and a.posting_date <='{mfilt_tdat}'  \
													and a.party_type = 'Customer' \
								{where_party_account} \
								{where_company} "+ where_show_cancelled+f"  {where_cost_center}  \
				group by company,customer_group,party \
								) X0 \
				where 1=1 {where_party_account_a} "+ where_show_cancelled+ where_zero_party_account+ where_excl_customer+ \
								where_excl_customergroup + where_hide_zero_clbal_ledger  
								###+f" order by company,parent_account,account,id "
		
		
		"""
		multi_gl_sql_supplier = f" with dynamic_gl as \
								( \
								Select row_number() over(partition by T0.company,T0.parent_account,account order by T0.parent_account,account,dat) id ,T0.* \
								,'Supplier' gl_type \
								from ( \
									Select a.account party_ac,{m_cost_center_a} supplier_group parent_account,party account, \
									(case when \
										sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
										- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) \
							>0 then \
									sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
										- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) else 0 end) debit ,    \
									(case when \
										sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
										- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) \
							<=0 then \
									sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
										- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) else 0 end) *(-1) credit  \
								,'{mfilt_fdat}' dat,0 voucher_no, '' voucher_subtype,'Opening' against,'' voucher_type,'' fmt_date,\
								'' is_cancelled,transaction_currency,a.company \
								From `tabGL Entry` a left join `tabSupplier`b  on a.party=b.name \
								Where a.docstatus=1 {where_show_cancelled} {where_company} {where_emp} {where_system_jv}  \
								and a.party_type='Supplier' {where_cost_center} {where_hns_supplier_grp} {where_supp_group} {where_supp}\
				group by a.company,supplier_group, party \
						union all \
								Select a.account party_ac,{m_cost_center_a} supplier_group parent_account,party account,round({mdr_amt},2) debit ,round({mcr_amt},2) credit \
								,posting_date dat,voucher_no,voucher_subtype,against,voucher_type,date_format(posting_date,'%d-%b-%Y') fmt_date,\
								is_cancelled,transaction_currency,a.company  \
								From `tabGL Entry` a left join `tabSupplier` b on a.party=b.name \
								Where a.docstatus=1 {where_emp} {where_system_jv} and posting_date >= '{mfilt_fdat}' and posting_date <= '{mfilt_tdat}'  {where_cost_center} \
								and party_type = 'Supplier' {where_company} {where_hns_supplier_grp} {where_supp_group} {where_supp} \
								) T0 left join `tabSupplier` T1 on T0.account=T1.name \
								left join `tabParty Account` tpa on tpa.parent=T1.name and parenttype = 'Supplier' \
								where T0.company in ({mfilt_company}) {where_party_account}  \
								) \
								\
								{mparty_index}  \
								from \
								( \
								select party_ac,id,parent_account,account,credit,debit,dat,voucher_no,voucher_subtype, against,\
								voucher_type,fmt_date, is_cancelled,transaction_currency, gl_type,company \
								From dynamic_gl x {where_cost_center} \
						union all \
								Select party_ac,0 id, \
								{m_cost_center} \
								parent_account,account \
								,0 credit   \
								,0 debit \
								,'' dat,'' voucher_no, '' voucher_subtype,account against,voucher_type,'' fmt_date,'' is_cancelled,\
								'' transaction_currency ,'Account' gl_type,company \
								From dynamic_gl \
								Where 1=1 and company in ({mfilt_company}) "+ where_show_cancelled+f" {where_cost_center} \
				group by company,parent_account,account \
						union all \
								Select party_ac,999997 id, \
								{m_cost_center} \
								parent_account,account \
									,ifnull(round(sum(credit),2),0) credit   \
									,ifnull(round(sum(debit),2),0) debit \
									,'' dat,'' voucher_no, '' voucher_subtype,'Period Totals : ' against,voucher_type,'' fmt_date,\
									is_cancelled ,'' transaction_currency ,'' gl_type,company \
								From dynamic_gl \
								Where 1 = 1 and company in ({mfilt_company}) and is_cancelled != 1 \
									and dat >= '{mfilt_fdat}' and dat <= '{mfilt_tdat}' and against != 'Opening' {where_cost_center} \
				group by company,parent_account, account         \
						union all \
								Select party_ac,999998 id, \
								{m_cost_center} \
								parent_account,account \
								,ifnull(round(sum(credit),2),0) credit   \
								,ifnull(round(sum(debit),2),0) debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Totals : ' against,voucher_type,'' fmt_date,\
								is_cancelled ,'' transaction_currency ,'' gl_type,company \
								From dynamic_gl \
								Where 1=1 and company in ({mfilt_company}) "+ where_show_cancelled+f"  {where_cost_center}  \
				group by company,{m_cost_center} parent_account,account \
						union all \
				Select a.account party_ac,999999 id, \
								{m_cost_center} \
								supplier_group parent_account,party account \
								,case when sum({mdr_amt}-{mcr_amt})<0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end credit  \
								,case when sum({mdr_amt}-{mcr_amt})>0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Closing' against,voucher_type,'' fmt_date,\
								'' is_cancelled ,'' transaction_currency ,'' gl_type,a.company \
								From `tabGL Entry` a left join `tabSupplier`b  on a.party=b.name  \
								left join `tabParty Account` tpa on tpa.parent=b.name and tpa.parenttype = 'Supplier' \
								Where a.docstatus=1  {where_emp} {where_system_jv} and a.posting_date <='{mfilt_tdat}'  \
													and a.party_type = 'Supplier' \
								{where_company} "+ where_show_cancelled+f" {where_cost_center}  \
								{where_party_account} \
				group by a.company,supplier_group, party \
								) X0 \
								where 1=1 "+ where_show_cancelled+ where_zero_party_account + where_excl_supplier+ where_excl_suppliergroup + where_hide_zero_clbal_ledger  
								###+f" order by parent_account,account,id "
								
			"""                    
	#---
		multi_gl_sql_supplier = f" with dynamic_gl as \
								( \
								Select row_number() over(partition by company,parent_account,account order by parent_account,account,dat) id ,T0.* \
								,'Supplier' gl_type \
								from ( \
									Select a.account party_ac,{m_cost_center_a} b.supplier_group parent_account,party account, \
									(case when \
										sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
										- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) \
								>0 then \
									sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
										- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) else 0 end) debit ,    \
									(case when \
										sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
										- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) \
								<=0 then \
									sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
										- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) else 0 end) *(-1) credit  \
								,'{mfilt_fdat}' dat,0 voucher_no, '' voucher_subtype,'Opening' against,\
								'' voucher_type,'' fmt_date,'' is_cancelled,transaction_currency,a.company \
								From `tabGL Entry` a left join `tabSupplier`b  on a.party=b.name \
								Where a.docstatus=1 {where_show_cancelled} {where_hns_supplier_grp} {where_supplier_group} {where_supplier} {where_system_jv}   \
								and a.party_type='Supplier' {where_company} {where_cost_center} \
				group by a.company,b.supplier_group,party \
						union all \
								Select a.account party_ac,{m_cost_center_a} b.supplier_group parent_account,party account ,round({mdr_amt},2) debit,round({mcr_amt},2) credit \
								,posting_date dat,voucher_no,voucher_subtype,against,voucher_type,\
								date_format(posting_date,'%d-%b-%Y') fmt_date,is_cancelled,\
								transaction_currency,a.company  \
								From `tabGL Entry` a left join `tabSupplier` b on a.party=b.name \
								Where a.docstatus=1 {where_hns_supplier_grp}  {where_supplier_group} {where_supplier} {where_system_jv}  and posting_date >= '{mfilt_fdat}' and posting_date <= '{mfilt_tdat}' {where_cost_center} \
								and party_type = 'Supplier' {where_company} \
								) T0 \
								where T0.company in ({mfilt_company}) {where_party_account} \
								) \
								\
								{mparty_index} \
								from \
								( \
							select party_ac,id,parent_account,account,credit,debit,dat,voucher_no,voucher_subtype, \
								against,voucher_type,fmt_date, \
							is_cancelled,transaction_currency, gl_type,company \
								From dynamic_gl x {where_cost_center} \
						union all \
				Select  party_ac,0 id, \
								{m_cost_center} \
								parent_account,account \
								,0 credit   \
								,0 debit \
								,'' dat,'' voucher_no, '' voucher_subtype,account against,voucher_type,'' fmt_date,'' is_cancelled, \
								'' transaction_currency ,'Account' gl_type,\
				company\
								From dynamic_gl \
								Where 1=1 and company in ({mfilt_company}) "+ where_show_cancelled+f" {where_cost_center}  \
				group by company,parent_account,account \
						union all \
				Select  party_ac, 999997 id, \
								{m_cost_center}                \
								parent_account, account, ifnull(round(sum(credit),2),0) credit,ifnull(round(sum(debit),2),0) debit, '' dat,\
								'' voucher_no, '' voucher_subtype,'Period Totals : ' against,voucher_type,'' fmt_date,is_cancelled, \
								'' transaction_currency,'' gl_type,\
				company \
								From dynamic_gl \
								Where 1 = 1 and company in ({mfilt_company}) and is_cancelled != 1 \
								and dat >= '{mfilt_fdat}' and dat <= '{mfilt_tdat}' and against != 'Opening' {where_cost_center}\
				group by company,parent_account, account         \
						union all \
				Select  party_ac,999998 id, \
								{m_cost_center} \
								parent_account,account \
								,ifnull(round(sum(credit),2),0) credit   \
								,ifnull(round(sum(debit),2),0) debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Totals : ' against,voucher_type,'' fmt_date,\
								is_cancelled ,'' transaction_currency ,'' gl_type,\
						company  \
								From dynamic_gl \
								Where 1=1  and company in ({mfilt_company}) "+ where_show_cancelled+f" {where_cost_center} \
								group by company,{m_cost_center} parent_account,account \
						union all \
				Select  a.account party_ac,999999 id, \
								{m_cost_center} \
								supplier_group parent_account,party account \
								,case when sum({mdr_amt}-{mcr_amt})<0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end credit  \
								,case when sum({mdr_amt}-{mcr_amt})>0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Closing' against,voucher_type,'' fmt_date,'' is_cancelled ,\
								'' transaction_currency ,'' gl_type, \
				a.company \
								From `tabGL Entry` a left join `tabSupplier`b  on a.party=b.name  \
								Where a.docstatus=1  {where_hns_supplier_grp}  {where_supplier_group} {where_supplier} {where_system_jv} and a.posting_date <='{mfilt_tdat}'  \
													and a.party_type = 'Supplier' \
								{where_party_account} \
								{where_company} "+ where_show_cancelled+f"  {where_cost_center}  \
				group by company,supplier_group,party \
								) X0 \
				where 1=1 {where_party_account_a} "+ where_show_cancelled+ where_zero_party_account+ where_excl_supplier+ \
								where_excl_suppliergroup + where_hide_zero_clbal_ledger  
								###+f" order by company,parent_account,account,id "
	
	#===                           
		
		multi_gl_sql_employee =  f" with dynamic_gl as \
								( \
								Select row_number() over(partition by account order by company,account,dat) id ,T0.* \
								,'Employee' gl_type,'' parent_account \
								from ( \
									Select a.account party_ac,{m_cost_center_a} party account, \
									(case when \
										sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
										- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) \
							>0 then \
									sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
										- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) else 0 end) debit ,    \
									(case when \
										sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
										- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) \
							<=0 then \
									sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then debit else 0 end)       \
										- sum(CASE WHEN a.posting_date < '{mfilt_fdat}' then credit else 0 end) else 0 end) *(-1) credit  \
								,'{mfilt_fdat}' dat,0 voucher_no, '' voucher_subtype,'Opening' against,'' voucher_type,'' fmt_date,\
								'' is_cancelled,transaction_currency,a.company \
								From `tabGL Entry` a left join `tabEmployee`b  on a.party=b.name \
								Where a.docstatus=1 {where_show_cancelled} {where_company} {where_emp} {where_system_jv}  \
								and a.party_type='Employee' {where_cost_center} \
				group by a.company,party \
						union all \
								Select  a.account party_ac,{m_cost_center_a} party account ,round(debit,2),round(credit,2) credit \
								,posting_date dat,voucher_no,voucher_subtype,against,voucher_type,date_format(posting_date,'%d-%b-%Y') fmt_date,is_cancelled  \
								,transaction_currency,a.company \
								From `tabGL Entry` a \
								Where docstatus=1  {where_emp} {where_system_jv} and posting_date >= '{mfilt_fdat}' and posting_date <= '{mfilt_tdat}'  {where_cost_center}  \
								and party_type = 'Employee' {where_company} \
								) T0 left join `tabEmployee` T1 on T0.account=T1.name  where  T1.company in ({mfilt_company}) \
								) \
								\
								select case when id=0 then \
									DENSE_RANK() OVER (ORDER BY X0.company,X0.parent_account,X0.account) \
								else null \
								end AS account_index_no,X0.*,0 opening, 0 balance \
								from \
								( \
								select party_ac,id,parent_account,account,credit,debit,dat,voucher_no,voucher_subtype, against,voucher_type,fmt_date, \
									is_cancelled,transaction_currency, gl_type,company \
								From dynamic_gl x {where_cost_center} \
						union all \
								Select party_ac,0 id, \
								{m_cost_center} \
								account \
								,0 credit   \
								,0 debit \
								,'' dat,'' voucher_no, '' voucher_subtype,account against,voucher_type,'' fmt_date,'' is_cancelled ,\
								'' transaction_currency,'Account' gl_type, parent_account, \
				company \
								From dynamic_gl \
								Where 1=1 and company in ({mfilt_company}) "+ where_show_cancelled+f" {where_cost_center} \
				group by company,parent_account,account \
						union all \
								Select party_ac, 999997 id, \
								{m_cost_center} \
								account \
									,ifnull(round(sum(credit),2),0) credit   \
									,ifnull(round(sum(debit),2),0) debit \
									,'' dat,'' voucher_no, '' voucher_subtype,'Period Totals : ' against,voucher_type,'' fmt_date, is_cancelled ,\
									'' transaction_currency,'' gl_type,'' parent_account, \
				company \
								From dynamic_gl \
								Where 1 = 1 and company in ({mfilt_company}) and is_cancelled != 1 \
								and dat >= '{mfilt_fdat}' and dat <= '{mfilt_tdat}' and against != 'Opening' {where_cost_center} \
				group by company,parent_account, account         \
						union all \
				Select party_ac, 999998 id, \
								{m_cost_center} \
								account \
								,ifnull(round(sum(credit),2),0) credit   \
								,ifnull(round(sum(debit),2),0) debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Totals : ' against,voucher_type,'' fmt_date, is_cancelled ,\
								'' transaction_currency,'' gl_type,'' parent_account, \
				company \
								From dynamic_gl \
								Where 1=1  and company in ({mfilt_company}) "+ where_show_cancelled+f" {where_cost_center}  \
				group by company,{m_cost_center} account \
						union all \
				Select a.account party_ac, 999999 id, \
								{m_cost_center} \
								party account \
								,case when sum(debit-credit)<0 then abs(round(sum(debit-credit),2)) else 0 end credit  \
								,case when sum(debit-credit)>0 then abs(round(sum(debit-credit),2)) else 0 end debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Closing' against,voucher_type,'' fmt_date,'' is_cancelled ,\
								''transaction_currency, '' gl_type,'' parent_account, \
				a.company \
								From `tabGL Entry` a left join `tabEmployee`b  on a.party=b.name  \
								Where a.docstatus=1  {where_emp} {where_system_jv} and a.posting_date <='{mfilt_tdat}'  \
								and a.party_type = 'Employee'  {where_company} "+ where_show_cancelled+f" {where_cost_center}  \
				group by  company,party \
								) X0 \
								where 1=1 "+ where_show_cancelled+ where_zero_party_account+ where_excl_employee + where_hide_zero_clbal_ledger +f" \
								order by  company,account,id "
			
		#===
		
		
		
		
		
		
		
		
		
		multi_gl_sql = ''
		
		if mfilt_mode == 'GL Account' :
			multi_gl_sql= multi_gl_sql_account     
		
		elif mfilt_mode == 'Customer' and mshow_party_ac == 1 :
			multi_gl_sql= multi_gl_sql_customer +f" order by  company,parent_account,account,id,party_ac "
		elif mfilt_mode == 'Customer' and (mshow_party_ac == 0 or mshow_party_ac == None) :
			multi_gl_sql= multi_gl_sql_customer +f" order by  company,parent_account,account,id "
			
		elif mfilt_mode == 'Supplier' and mshow_party_ac == 1 :
			multi_gl_sql= multi_gl_sql= multi_gl_sql_supplier +f" order by  company,parent_account,account,id,party_ac "
		elif mfilt_mode == 'Supplier' and (mshow_party_ac == 0 or mshow_party_ac == None) :
			multi_gl_sql= multi_gl_sql= multi_gl_sql_supplier +f" order by company,parent_account, account,id "
			
		elif mfilt_mode == 'Employee' :
			multi_gl_sql= multi_gl_sql_employee 
		
				
		#---13/03/2026
		###Summary data:------------------------------------------------------------
		multi_gl_sql_summary =  f" select {m_cost_center} '' account_index_no, '' id,'' parent_account,'' account, '' dat,'' voucher_no,'' voucher_subtype, \
						'' voucher_type,'' fmt_date,'' is_cancelled,'' transaction_currency,'' company,'' gl_type, \
						(case when w.account_name is not null then w.account_name \
							when x.customer_name is not null then x.customer_name \
							when y.supplier_name is not null then y.supplier_name \
							when z.employee_name is not null then z.employee_name else '' end) against, \
						sum(case when against='Opening' then debit-credit else 0 end) opening , \
						sum(case when against != 'Opening' and against != 'Totals :' and against != 'Closing' then debit else 0 end) debit, \
						sum(case when against != 'Opening' and against != 'Totals :' and against != 'Closing'  then credit else 0 end) credit, \
						sum( \
						(case when against = 'Opening' then debit - credit else 0 end)+ \
						(case when against != 'Opening' and against != 'Totals :' and against != 'Closing' then debit else 0 end)- \
						(case when against != 'Opening' and against != 'Totals :' and against != 'Closing' then credit else 0 end)) balance \
									from \
												("+multi_gl_sql+f"         ) xyz \
						left join tabAccount w on xyz.account=w.name \
						left join tabCustomer x on xyz.account=x.name \
						left join tabSupplier y on xyz.account=y.name \
						left join tabEmployee z on xyz.account=z.name  \
						where 1=1 {where_cost_center} \
								group by account  "
		###=========================================================================
		
		heading_ob_footer_tot_cb = f" select round((sum(balance)+sum(opening))/2,2) closing_overall,\
										round(sum(debit)/2,2) period_dr_overall,\
										round(sum(credit)/2,2) period_cr_overall, \
										round(sum(opening),2) opening_overall from ("\
										+multi_gl_sql_summary+f") xyz "
		#===
		
		
		#frappe.msgprint(msg=f" ln-00000 = {multi_gl_sql}   ",title='debug ' )
		# frappe.msgprint(msg=f" ln-11111:Summary = {multi_gl_sql_summary}   ",title='debug ' )
		report_data_ob_tot_cb = frappe.db.sql(heading_ob_footer_tot_cb,as_dict=True);
		report_data = frappe.db.sql(multi_gl_sql,as_dict=True);

		# frappe.msgprint(msg=f" ln-11111:Hdr-Ftr = {heading_ob_footer_tot_cb}   ",title='debug ' )
		###frappe.msgprint(msg=f" ln-11111:Detail-data = {report_data}   ",title='debug ' )
		
		#frappe.throw(msg=f" tmp-...-2425 : {multi_gl_sql} ",title='debug ' ) 
		
		
		report_data_summary = []
		if mwith_summary == 1 :
			report_data_summary = frappe.db.sql(multi_gl_sql_summary,as_dict=True);
		### frappe.msgprint(msg=f" ln-22222 = {report_data}   ",title='debug ' )
		
		hns.show_report_query(report_name,multi_gl_sql) 
		
		#if mfilt_repo_type == 'Summary' :
		#    report_data = report_data_summary
		
		
		### Column Creation ====================================================================================
		col_string = []
		col_string = col_string+hns.set_df_column("account","Account","Link",'left',200,0,"Account",0)
		mcol_set = frappe.db.get_value('Hns Report Choice Details',{'report_name':report_name,'variant':'Account/Party Date wise'},'report_columns')
		
		
		
		if mcol_set :
			"""
			if mfilt_mode != 'Employee' and mshow_grp == 1 and 'Group' in mcol_set:
				col_string = col_string+hns.set_df_column("parent_account","Group","Data",'left',250)  
			else :
				col_string = col_string
			"""
			if filters.with_company == 1:
				col_string = col_string+hns.set_df_column("company","Company","Data",'left',150)
				
			if mshow_party_ac==1 and mfilt_mode != 'Account' and 'Party Account' in mcol_set:
				col_string = col_string+hns.set_df_column("party_ac","Party GL Account","Data",'left',250)
			
			if 'Date' in mcol_set:
				col_string = col_string+hns.set_df_column("fmt_date","Date","Data",'left',125)
			if 'Against' in mcol_set:        
				col_string = col_string+hns.set_df_column("against","Against","Data",'left',250,0,'',1,'','')
			if 'Debit' in mcol_set:        
				col_string = col_string+hns.set_df_column("debit","Debit","Float",'right',120,2)
			if 'Credit' in mcol_set:        
				col_string = col_string+hns.set_df_column("credit","Credit","Float",'right',120,2)
			if 'Running Balance' in mcol_set:        
				col_string = col_string+hns.set_df_column("running_balance","Running Balance","Float",'right',120,2)
			if 'Referance No.' in mcol_set:       
				col_string = col_string+hns.set_df_column("ref_no","Referance No.","Data",'left',150)
			if 'Voucher Sub Type' in mcol_set:        
				col_string = col_string+hns.set_df_column("voucher_subtype","Voucher Sub Type","Data",'left',150)
			if 'Voucher No.' in mcol_set:        
				col_string = col_string+hns.set_df_column("voucher_no","Voucher No.","Dynamic Link",'left',150,0,"voucher_type")
			if 'Remark' in mcol_set:       
				col_string = col_string+hns.set_df_column("remark","Remark","Data",'left',250)
			if 'Referance Dt.' in mcol_set:        
				col_string = col_string+hns.set_df_column("ref_date","Referance Dt.","Data",'left',100)
			if 'Index No.' in mcol_set:        
				col_string = col_string+hns.set_df_column("account_index_no","Index No.","Data",'left',100,'',1,'','')
			
			#if 'TDS Amount' in mcol_set :
			#    col_string = col_string+hns.set_df_column("tds_amt","TDS Amount","Float",'right',150,2)
			if mshow_anote == 1  :
				col_string = col_string+hns.set_df_column("anote","Anote","Data",'left',350,0,'',1)
			
			if mshow_currency == 1 and 'Currency' in mcol_set :
				col_string = col_string+hns.set_df_column("transaction_currency","Currency","Data",'left',100)  
		else :
		
			"""
			if mfilt_mode != 'Employee' and mshow_grp == 1 :
				col_string = col_string+hns.set_df_column("parent_account","Group","Data",'left',250)  
			else :
				col_string = col_string
			""" 
		
			if filters.with_company == 1:
				col_string = col_string+hns.set_df_column("company","Company","Data",'left',150)
			
			if mshow_party_ac == 1 and mfilt_mode != 'Account' :
				col_string = col_string+hns.set_df_column("party_ac","Party GL Account","Data",'left',250)
			
			
		
			col_string = col_string+hns.set_df_column("parent_account","Group","Data",'left',125)
			col_string = col_string+hns.set_df_column("fmt_date","Date","Data",'left',125)
			col_string = col_string+hns.set_df_column("against","Against","Data",'left',350,0,'',1,'','')
			
			col_string = col_string+hns.set_df_column("debit","Debit","Float",'right',120,2)
			col_string = col_string+hns.set_df_column("credit","Credit","Float",'right',120,2)
			
			col_string = col_string+hns.set_df_column("running_balance","Running Balance","Float",'right',120,2)
			col_string = col_string+hns.set_df_column("tds_amt","TDS Amount","Float",'right',150,2)
			col_string = col_string+hns.set_df_column("ref_no","Referance No.","Data",'left',150)
			col_string = col_string+hns.set_df_column("voucher_subtype","Voucher Sub Type","Data",'left',150)
			col_string = col_string+hns.set_df_column("voucher_no","Voucher No.","Dynamic Link",'left',150,0,"voucher_type")
			col_string = col_string+hns.set_df_column("remark","Remark","Data",'left',250)
			col_string = col_string+hns.set_df_column("ref_date","Referance Dt.","Data",'left',100)
			col_string = col_string+hns.set_df_column("account_index_no","Index No.","Data",'left',100,'',1,'','')
			col_string = col_string+hns.set_df_column("opening","Opening","Float",'right',120,2)
			col_string = col_string+hns.set_df_column("balance","Balance","Float",'right',120,2)
		
		#---13/03/2026  
			if mshow_cost_center == 1:
				col_string = col_string+hns.set_df_column("cost_center","Cost Center","Data",'left',150,2)
		#===    
			if mshow_anote == 1 :
			#    col_string = col_string+hns.set_df_column("tds_amt","TDS Amount","Float",'right',150,2)
				col_string = col_string+hns.set_df_column("anote","Anote","Data",'left',350)
			
			if mshow_currency == 1 :
				col_string = col_string+hns.set_df_column("transaction_currency","Currency","Data",'left',100)  
				
			
			#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
			#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1
		
		###frappe.msgprint(msg=f" ln-000 = {col_string}   ",title='debug ' )     
		
			#---
		#frappe.msgprint(msg=f" ln-000 = {col_string}   ",title='debug ' )  
		
		###hns.gen_default_report_choice(col_string,report_name,"MGL Standard") 
		#para = hns.get_report_col_list(report_data,report_name,filters.filt_repo_type)
		#---
		
		
		
		
		
		#========================================================================================================
		#Create referance Dictioneries ========================================================================== 
		#--------------------------------------------------------------------------------------------------------
		###--- Payment Entry ---
		#---Data generation
		info_from_paynebt_entry_sql = f"SELECT name, custom_hns_notes, reference_no, reference_date, remarks \
											FROM `tabPayment Entry` \
											WHERE docstatus = 1 AND posting_date BETWEEN '{mfilt_fdat}' AND '{mfilt_tdat}' \
											and company in ({mfilt_company}) "
		
		info_from_paynebt_entry_data = frappe.db.sql(info_from_paynebt_entry_sql,as_dict=1);
		
		#---key link with data and final Dictionary creation==================================
		key_paynebt_entry_data = {}
		for i in info_from_paynebt_entry_data:
			if i.name:
				key_paynebt_entry_data[i.name] = i
		
		###frappe.throw(msg=f" ln-832 = {key_paynebt_entry_data}   ",title='debug ' )
		
		###--- Purchase Invoice and Tax Details ---
		"""
		info_from_purchase_invoice = frappe.db.get_all(
					"Purchase Invoice",
					fields=["name","bill_no", "bill_date", "grand_total", "total","remarks"],
					filters={"posting_date": ("between",(mfdate,mtdate)),"docstatus":1,"company": mfilt_company})
		"""
		
		info_from_purchase_invoice_sql = f"SELECT name, bill_no, bill_date, grand_total, total, remarks \
											FROM `tabPurchase Invoice` \
											WHERE docstatus = 1 AND posting_date BETWEEN '{mfilt_fdat}' AND '{mfilt_tdat}' \
											and company in ({mfilt_company}) "
		
		info_from_purchase_invoice = frappe.db.sql(info_from_purchase_invoice_sql,as_dict=1);
		
		key_purchase_invoice = {}
		for i in info_from_purchase_invoice:
			if i.name :
				key_purchase_invoice[i.name] = i			
		
		
		
		###--- Sales Invoice and -----
		"""
		info_from_sales_invoice = frappe.db.get_all(
					"Sales Invoice",
					fields=["name","po_no", "po_date", "grand_total", "total","remarks","posting_date"],
					filters={"posting_date": ("between",(mfdate,mtdate)),"docstatus":1,"company": mfilt_company})
		"""
		info_from_sales_invoice_sql = f"SELECT name,po_no, po_date, grand_total, total,remarks,posting_date \
											FROM `tabSales Invoice` \
											WHERE docstatus = 1 AND posting_date BETWEEN '{mfilt_fdat}' AND '{mfilt_tdat}' \
											and company in ({mfilt_company}) "
		
		info_from_sales_invoice = frappe.db.sql(info_from_sales_invoice_sql,as_dict=1);
		
		#---key link with data and final Dictionary creation==================================
		key_sales_invoice = {}
		for i in info_from_sales_invoice:
			if i.name :
				key_sales_invoice[i.name] = i
		
		
		
		
		###--- Journal Entry ---
		"""
		info_from_journal_entry = frappe.db.get_all(
					"Journal Entry",
					fields=["name","cheque_no", "cheque_date", "user_remark","custom_linked_tds_invoice_type","custom_linked_tds_invoice"],
					filters={"posting_date": ("between",(mfdate,mtdate)),"docstatus":1,"company": mfilt_company})
		"""
		info_from_journal_entry_sql = f"SELECT name,cheque_no, cheque_date, user_remark,custom_linked_tds_invoice_type,custom_linked_tds_invoice \
											FROM `tabJournal Entry` \
											WHERE docstatus = 1 AND posting_date BETWEEN '{mfilt_fdat}' AND '{mfilt_tdat}' \
											and company in ({mfilt_company}) "
		
		info_from_journal_entry = frappe.db.sql(info_from_journal_entry_sql,as_dict=1);
		
		#---key link with data and final Dictionary creation==================================
		key_journal_entry = {}
		for i in info_from_journal_entry:
			if i.name :
				key_journal_entry[i.name] = i
		
		
		

		
		payment_entry_anote = []
		if mshow_anote == 1  :   
			#---Annote Creation------------
			#Payment
			payment_entry_anote = dict(frappe.db.sql("""select a.parent,GROUP_CONCAT((case when a.mvalue like '%@%' then '<b>Invoice Taxes Details</b> <br>' 
				when a.mvalue like '%(TDS)%' then '<b>TDS Analysis</b> <br>'
				else '<b>Advance Taxes and Charges</b> <br>' end ),a.mvalue SEPARATOR '<br>') mvalue 
				from (
				SELECT parent, GROUP_CONCAT(round(base_total,2),' = ',ROUND(tax_amount+base_total,2),' - ',ROUND(tax_amount,2),' (TDS) ',account_head SEPARATOR "<br>" ) mvalue 
				FROM `tabAdvance Taxes and Charges` 
				where docstatus = 1 and account_head like '%TDS%'   
				GROUP BY parent
				) a group by a.parent """, as_list=1))
			
			##TDS Amount from Payment Entry:
			payment_entry_tds_amount = dict(frappe.db.sql("""select parent, round(sum(tax_amount),2) mvalue 
										FROM `tabAdvance Taxes and Charges` 
										where docstatus = 1 and account_head like '%TDS%'   
										GROUP BY parent """, as_list=1))
		
		#--- START 13/05/2026 ------------------------------------------------------------------------------------------------------------------------------    

		
			#PURCHASE
			tds_sql = " select '' parent,'' mvalue"
			inv_item_sql = " select '' parent,'' mvalue"
			inv_tax_sql = " select '' parent,'' mvalue"
			if mshow_tds_in_anote == 1 : 
				tds_sql = f"""SELECT parent, GROUP_CONCAT(round(b1.grand_total,2),' = ',ROUND(a1.tax_amount+a1.base_total,2),' - ',
									ROUND(a1.tax_amount,2),' (TDS) ' SEPARATOR "<br>" ) mvalue 
								FROM `tabPurchase Taxes and Charges` a1 
								left join `tabPurchase Invoice` b1 on a1.parent=b1.name
								where a1.docstatus = 1 and a1.account_head like '%TDS%'   
								GROUP BY parent"""
			if mshow_item_dtl_anote == 1 :
				inv_item_sql = f"""SELECT parent, GROUP_CONCAT(ROUND(base_amount,2),'=>',item_name SEPARATOR "<br>") mvalue FROM `tabPurchase Invoice Item`
										where docstatus = 1
										GROUP BY parent"""
			
			if mshow_tax_dtl_anote == 1 :
				inv_tax_sql = f"""SELECT parent, GROUP_CONCAT(account_head,'@',ROUND(rate,2),'=',ROUND(tax_amount,2),(case when account_head like '%TDS%' 
									then concat('<br> TDS Cat: ',tax_withholding_category) else '' end) SEPARATOR "<br>" ) mvalue 
								FROM `tabPurchase Taxes and Charges` a1 
								left join `tabPurchase Invoice` b1 on a1.parent=b1.name
								where a1.docstatus = 1   
								GROUP BY parent   """        
			
			
			if inv_tax_sql != " select '' parent,'' mvalue" or inv_item_sql != " select '' parent,'' mvalue" or tds_sql != " select '' parent,'' mvalue" :
				purchase_invoice_anote = dict(frappe.db.sql(f"""select a.parent,GROUP_CONCAT((case when a.mvalue like '%@%' 
						then '<b>Invoice Taxes Details</b> <br>' 
					when a.mvalue like '%(TDS)%' then '<b>TDS Analysis</b> <br>'
					else '<b>Invoice Item Details</b> <br>' end ),a.mvalue SEPARATOR '<br>') mvalue 
					from ({tds_sql}
					union all
					{inv_item_sql}
					union all
					{inv_tax_sql}
					) a group by a.parent """, as_list=1))   
			else :
				purchase_invoice_anote = None
			
			###    frappe.msgprint(msg=f" ln-988 = {purchase_invoice_anote}   ",title='debug ' )
			
		#=== END 13/05/2026==========================================================================================================================
		

		
			##TDS Amount from Purchase Entry:
			
			purchase_entry_tds_amount = dict(frappe.db.sql("""select parent, round(sum(tax_amount),2) mvalue 
										FROM `tabPurchase Taxes and Charges` 
										where docstatus = 1 and account_head like '%TDS%'   
										GROUP BY parent """, as_list=1))
			
			purchase_entry_sub_type = dict(frappe.db.sql("""select name, (case when is_return = 1 then 'Debit Note' when custom_is_credit_note = 1 then 'Credit Note' else 'Purchase Invoice' end) mvalue 
										FROM `tabPurchase Invoice` 
										where docstatus = 1  """, as_list=1))
		
		
		#--- START 13/05/2026 ------------------------------------------------------------------------------------------------------------------------------    
			#SALE
			
			# sales_invoice_anote = dict(frappe.db.sql("""select a.parent,GROUP_CONCAT((case when a.mvalue like '%@%' then '<b>Invoice Taxes Details</b> <br>' else '<b>Invoice Item Details</b> <br>' end ),a.mvalue SEPARATOR '<br>') mvalue 
			#     from (
			#     SELECT parent, GROUP_CONCAT(ROUND(base_amount,2),'=>',item_name SEPARATOR "<br>") mvalue FROM `tabSales Invoice Item`
			#     where docstatus = 1
			#     GROUP BY parent
			#     union all
			#     SELECT parent, GROUP_CONCAT(account_head,'@',ROUND(rate,2),'=',ROUND(tax_amount,2) SEPARATOR "<br>") mvalue FROM `tabSales Taxes and Charges`
			#     where docstatus = 1    
			#     GROUP BY parent
			#     ) a group by a.parent """, as_list=1))
			
			inv_item_sql = " select '' parent,'' mvalue"
			inv_tax_sql = " select '' parent,'' mvalue"
			
			if mshow_item_dtl_anote == 1 :
				inv_item_sql = f"""SELECT parent, GROUP_CONCAT(ROUND(base_amount,2),'=>',item_name SEPARATOR "<br>") mvalue FROM `tabSales Invoice Item`
									where docstatus = 1
									GROUP BY parent  """
			
			if mshow_tax_dtl_anote == 1 :
				inv_tax_sql = f"""SELECT parent, GROUP_CONCAT(account_head,'@',ROUND(rate,2),'=',ROUND(tax_amount,2) SEPARATOR "<br>") mvalue FROM `tabSales Taxes and Charges`
									where docstatus = 1    
									GROUP BY parent """  
			
			if inv_item_sql != " select '' parent,'' mvalue" or  inv_tax_sql != " select '' parent,'' mvalue" :
				sales_invoice_anote = dict(frappe.db.sql(f"""select a.parent,GROUP_CONCAT((case when a.mvalue like '%@%' then '<b>Invoice Taxes Details</b> <br>' else '<b>Invoice Item Details</b> <br>' end ),a.mvalue SEPARATOR '<br>') mvalue 
					from (
					{inv_item_sql}
					union all
					{inv_tax_sql}
					) a group by a.parent """, as_list=1))
			else:
				sales_invoice_anote = None
			###frappe.throw(msg=f" ln-0000 = {sales_invoice_anote}   ",title='debug ' )
			
		#=== END 13/05/2026==========================================================================================================================
		
		
		
		
		
			sale_entry_sub_type = dict(frappe.db.sql("""select name, (case when is_return = 1 then 'Credit Note' when is_debit_note = 1 then 'Debit Note' else 'Sales Invoice' end) mvalue 
										FROM `tabSales Invoice` 
										where docstatus = 1  """, as_list=1))
		
			#JOURNAL
			journal_entry_anote = dict(frappe.db.sql("""select a.parent,GROUP_CONCAT((case when mvalue like '%User%' then '' else '<b>GL Posting Details</b> <br>' end),a.mvalue SEPARATOR '<br>') mvalue 
				from (
				SELECT parent, GROUP_CONCAT('Amt: ',ROUND(debit_in_account_currency+credit_in_account_currency,2),(case when debit>credit then '(Dr)' else '(Cr)' end),'=>',account SEPARATOR "<br>") mvalue FROM `tabJournal Entry Account`
				where docstatus = 1
				GROUP BY parent
				union all
				SELECT parent, GROUP_CONCAT('<b>User: </b>',owner SEPARATOR "<br>") mvalue FROM `tabJournal Entry Account`
				where docstatus = 1 and idx=1
				GROUP BY parent
				) a group by a.parent """, as_list=1))
		
		
			#---

		# #================================================================
		
		purchase_entry_sub_type = [] 
		sale_entry_sub_type = [] 
		
		mref_no =''
		mref_date = ''
		mob = 'bold~blue'
		
		if mpage_eject == 1 :
			mcb = 'bold~red~page_eject'                  #Page break 
		else:
			mcb = 'bold~red'
			
		mtot = 'bold~green'
		mhdr = 'bold~normal'
		mrunning_balance = 0
		
		
		
		for row in report_data:
			manote = ''
			mremark = ''
			panote = ''
			mbill_amt = 0
			mtds = 0
			msub_type = ''
			minfo_pi = [{}]
			minfo_pit = [{}]
			#--- Formating of the ledger ========================================================================
			if row.get('id') == 0 :
				row.update({'formatter':mhdr})
			if row.get('against') and 'Opening' in row.get('against') :
				row.update({'formatter':mob})
			if row.get('against') and 'Totals' in row.get('against') :
				row.update({'formatter':mtot})
			if row.get('against') and 'Closing' in row.get('against') :
				row.update({'formatter':mcb})
			
			
			
			#--- Annote, Remark, referances etc. ================================================================
			if row.get('voucher_no') and row.get('voucher_type') == 'Payment Entry' :
				if key_paynebt_entry_data.get(row.get('voucher_no')) :
					minfo = key_paynebt_entry_data.get(row.get('voucher_no'))
					if mshow_anote == 1 :                                                                   
						if mshow_vno_in_anote == 1 :                                                        #---13/05/2026
							manote = '<b>Payment Entry</b> V.No: '+ ('<b>'+minfo.name+'</b><br>' if minfo.name else '')
					
					if mshow_remark_anote == 1 :
						mremark = "<b>Remark: </b>" +minfo.remarks+" <br> " if minfo.remarks else ''
					
					if mshow_hns_notes_anote == 1 and row.get('voucher_no') and row.get('voucher_no') != "0" and key_paynebt_entry_data and key_paynebt_entry_data.get(row.get('voucher_no')):
						###mremark = mremark if mremark else "" + ("<b>Notes: </b>"+minfo.custom_hns_notes if minfo.custom_hns_notes else "") 
						mremark = (mremark if mremark else "") + ("<b>Notes: </b>"+minfo.custom_hns_notes if minfo.custom_hns_notes else "")
						
						manote = manote + mremark if mremark else ""  
						
					mref_no = minfo.reference_no
					mref_date = frappe.utils.formatdate(minfo.reference_date,"dd-MM-YY") 
					
					if mshow_referance == 1 :
						manote = manote + "<br><b>Referance: </b><br>"+mref_no+' Dt: '+ mref_date
						
					if payment_entry_anote and mshow_anote == 1 and frappe.db.get_value('Advance Taxes and Charges',{'parent':row.get('voucher_no')},'account_head') :
						manote =(manote if manote else "") + (payment_entry_anote[row.get('voucher_no')] if payment_entry_anote else "" ) 
						if '(TDS)' in manote and mshow_vno_in_anote == 1 :                                  #---13/05/2026                               
							mtds = payment_entry_tds_amount[row.get('voucher_no')]   
					
			
		
			#---  
			
			if row.get('voucher_type') == 'Purchase Invoice' : 
				if key_purchase_invoice.get(row.get('voucher_no')) :
					
					minfo_pi = key_purchase_invoice.get(row.get('voucher_no'))
					if mshow_anote == 1 :                                                                   
						if mshow_vno_in_anote == 1 :                                                        #---13/05/2026
							panote = ('<b>Purchase Invoice</b> V.No: '+ '<b>'+minfo_pi.name+'</b><br>' if minfo_pi.name else '')
		
					#panote = panote + (' Bill No: '+ minfo_pi.bill_no if minfo_pi.bill_no else '')
					#panote = panote + (' Bill Dt: '+ str(frappe.utils.formatdate(minfo_pi.bill_date,"dd-MM-YY")) +'<br>'  if minfo_pi.bill_date else '<br>')
					mref_no = minfo_pi.bill_no
					mref_date = frappe.utils.formatdate(minfo_pi.bill_date,"dd-MM-YY") 
					mbill_amt = minfo_pi.grand_total
					
					if mshow_remark_anote == 1 :
						mremark = "<br><b>Remark:</b> "+minfo_pi.remarks if minfo_pi.remarks else ''
		
					if mshow_anote == 1 :
		
						if row.get('voucher_no') in purchase_invoice_anote :
							manote =  (panote if panote else "") + (purchase_invoice_anote[row.get('voucher_no')] if purchase_invoice_anote[row.get('voucher_no')] else "") +mremark 
		
						if '(TDS)' in manote : 
							mtds = purchase_entry_tds_amount[row.get('voucher_no')]              
					if purchase_entry_sub_type :
						msub_type = purchase_entry_sub_type[row.get('voucher_no')] 
						
			
			if row.get('voucher_type') == 'Sales Invoice' :
				if key_sales_invoice.get(row.get('voucher_no')) :
					minfo_pi = key_sales_invoice.get(row.get('voucher_no'))
					if mshow_vno_in_anote == 1 :
						panote = '<b>Sales Invoice</b> V.No: '+ ('<b>'+minfo_pi.name+'</b><br>' if minfo_pi.name else '')
					#panote = panote + (' PO No: '+ minfo_pi.po_no if minfo_pi.po_no else '')
					#panote = panote + (' PO Dt: '+ str(frappe.utils.formatdate(minfo_pi.po_date,"dd-MM-YY")) +'<br>'  if minfo_pi.po_date else '<br>')
					mref_no = minfo_pi.name
					mref_date = frappe.utils.formatdate(minfo_pi.posting_date,"dd-MM-YY") 
					mbill_amt = minfo_pi.grand_total
					
					if mshow_remark_anote == 1 :
						mremark = minfo_pi.remarks if minfo_pi.remarks else ''
		
					if mshow_anote == 1 :
						manote = panote if panote else "" + sales_invoice_anote[row.get('voucher_no')] if sales_invoice_anote else "" 
					if sale_entry_sub_type and mshow_vno_in_anote == 1:            
						msub_type = sale_entry_sub_type[row.get('voucher_no')]    
		
				
					
			if row.get('voucher_type') == 'Journal Entry' : 
				if key_journal_entry.get(row.get('voucher_no')) :
					minfo_pi = key_journal_entry.get(row.get('voucher_no'))
					panote = '<b>Journal Entry</b> V.No: '+ ('<b>'+minfo_pi.name+'</b><br>' if minfo_pi.name else '')
					#panote = panote + (' Ref.No.: '+ minfo_pi.cheque_no if minfo_pi.cheque_no else '')
					#panote = panote + (' Ref.Dt.: '+ str(frappe.utils.formatdate(minfo_pi.cheque_date,"dd-MM-YY")) +'<br>'  if minfo_pi.cheque_date else '<br>')
					mref_no = minfo_pi.cheque_no if minfo_pi.cheque_no else ''
					mref_date = frappe.utils.formatdate(minfo_pi.cheque_date,"dd-MM-YY")
					mbill_amt = minfo_pi.grand_total if minfo_pi.grand_total else ''
					
					if mshow_remark_anote == 1 :
						mremark = minfo_pi.user_remark if minfo_pi.user_remark else ''
					
					if mshow_anote == 1 :
						if mshow_vno_in_anote == 1 :                                                        #---13/05/2026
							manote = panote 
						if mshow_gl_posting_dtl == 1  :
							manote = manote + journal_entry_anote[row.get('voucher_no')] 
		
			if row.get('against') == 'Closing' or row.get('against') == 'Totals : ' or row.get('against') == 'Period Totals : ' :
				mrunning_balance = 0
			else :
				mrunning_balance = mrunning_balance + row.get('debit') - row.get('credit')
			
			
			
			row.update({'ref_no':mref_no,'ref_date':mref_date,'remark':mremark,'anote':manote,'running_balance':mrunning_balance,'tds_amt':mtds})
			if row.get('voucher_type') == 'Sales Invoice' or  row.get('voucher_type') == 'Purchase Invoice' :
				row.update({'voucher_subtype':msub_type})
			
			
			
			mref_no =''
			mref_date = ''
		
		#--- 14/04/2025
			if mrepla_code_with_name == 1 :
				mname_against_ac = frappe.db.get_value('Account',row.get('against'),'account_name')
				mname_against_cust = frappe.db.get_value('Customer',row.get('against'),'customer_name')    
				mname_against_sup = frappe.db.get_value('Supplier',row.get('against'),'supplier_name')
				mname_against_emp = frappe.db.get_value('Employee',row.get('against'),'employee_name')  
				if mname_against_ac:
					row.update({'against':mname_against_ac})
				if mname_against_cust :
					row.update({'against':mname_against_cust})
				if mname_against_sup :
					row.update({'against':mname_against_sup}) 
				if mname_against_emp :
					row.update({'against':mname_against_emp})  
			if row.get('id') != 0 :
				row.update({'parent_account':''}) 
		
		#---
			
		
			
		#---
		if len(report_data) == 0 or report_data == None :
			frappe.throw(msg=f" No Data Found in Sql query...",title='debug ' )
		
		#---30/05/2025 : Update for row wise zero removal
		n=0
		for row in  report_data :
			if row.get('id') == 0 :
				n=n+1
				row.update({'formatter':'maroon~bold~large~merge_print_colx-formatter_col:1','account_index_no':n})
				#frappe.msgprint(f'{report_data}')
		
		
		filt_repo_choice = filters.filt_repo_type
		
		
		
		for row in report_data :
			if mshow_party_ac == 1 :
				if row.get('id') != 0 :
					row.update({'party_ac':''})
			else :
				row.update({'party_ac':''})
		
			if mshow_currency == 1 :
				akb= 'ok'
			else :
				row.update({'transaction_currency':''})
		
			if mshow_cost_center == 1 :
				if (row.get('debit') == 0  and row.get('credit') == 0) or(row.get('id') == 0 or row.get('id') == 999997 or row.get('id') == 999998 or row.get('id') == 999999) :
					row.update({'cost_center':''})
		
			
		last_company = None
		for row in report_data:
			company = row.get("company")
			if row.get("id") == 0:
				last_company = company
				continue
			if row.get("id") in (999997, 999998, 999999):
				row["company"] = ""
				continue
			if company == last_company:
				row["company"] = ""
			else:
				last_company = company
		
		#frappe.msgprint(f"{report_data}")
			
		###result  = hns.gen_report(report_data,report_name,filt_repo_choice,col_string)
		
		if report_data_ob_tot_cb[0].get('opening_overall') > 0 :
			overall_top = [{'against':'Overall OB','debit':abs(report_data_ob_tot_cb[0].get('opening_overall')),'formatter':'blue~bold'}]
		else :
			overall_top = [{'against':'Overall OB','credit':abs(report_data_ob_tot_cb[0].get('opening_overall')),'formatter':'blue~bold'}]
		
		overall_total = [{'against':'Overall Period Total','debit':report_data_ob_tot_cb[0].get('period_dr_overall'),'credit':report_data_ob_tot_cb[0].get('period_cr_overall'),'formatter':'green~bold'}]
		
		if report_data_ob_tot_cb[0].get('closing_overall') > 0 :
			overall_bottom = [{'against':'Overall CB','debit':report_data_ob_tot_cb[0].get('closing_overall'),'formatter':'red~bold'}]
		else :
			overall_bottom = [{'against':'Overall CB','credit':report_data_ob_tot_cb[0].get('closing_overall'),'formatter':'red~bold'}]
		
		
		
		report_data =  overall_top + report_data + overall_total + overall_bottom
		
		
		
		
		result = hns.gen_report(report_data,report_name,filt_repo_choice,col_string)
			
		
		
		
		
		for row in result[1][:]:  # iterate over a copy
			if row.get('parent_account') and 'Grand Total' in row.get('parent_account'):
				result[1].remove(row)
		
		
		#--- 24/03/2026
		if mfilt_mode == 'Customer' :
			#Address
			party_address = dict(frappe.db.sql("""select a.link_name , 
													ifnull(concat(address_line1,',',address_line2,',', 
														(case when city is not null then city else ifnull(town,'') end),',',
														state,',',country ),'') addres
												from `tabDynamic Link` a
												left join `tabAddress` b on b.name=a.parent
												where #b.idx = 1 and 
													link_doctype='Customer' 
												group by a.link_doctype ,a.link_name , 
													concat(address_line1,',',address_line2,',', 
														(case when city is not null then city else ifnull(town,'') end),
														',',state,',',country
														)
												order by a.link_name
													""", as_list=1))                              
			
		
		if mfilt_mode == 'Supplier' :
			#Address
			party_address = dict(frappe.db.sql("""select a.link_name , 
													ifnull(concat(address_line1,', ',address_line2,', ', 
														(case when city is not null then city else ifnull(town,'') end),', ',
														state,', ',country ),'') addres
												from `tabDynamic Link` a
												left join `tabAddress` b on b.name=a.parent
												where #b.idx = 1 and 
													link_doctype='Supplier' 
												group by a.link_doctype ,a.link_name , 
													concat(address_line1,',',address_line2,',', 
														(case when city is not null then city else ifnull(town,'') end),
														',',state,',',country
														)
												order by a.link_name
													""", as_list=1))                              
			
		
			
		if mshow_address == 1 and (mfilt_mode == 'Supplier' or mfilt_mode == 'Customer')    :
			m_addr=''
			for row in result[1] :
				if row.get('account') and row.get('account') in party_address :
					m_addr = party_address[row.get('account')]
					if row.get('id')== 0 :
						row.update({'fmt_date':m_addr})
		
		
		mprv_group = ''
		for row in result[1]:
			if row.get('against')  and 'Opening' in row.get('against') :
				row.update({'against':'Opening Balance'})
			if row.get('against')  and 'Closing' in row.get('against') :
				row.update({'against':'Closing Balance'})    
			if row.get('against')  and  row.get('id') == 999998 and 'Total' in row.get('against') :
				row.update({'against':'Total (including opening)'})  
		
			if mprv_group and mprv_group == row.get('parent_account'):
				row.update({'parent_account':''})
			elif row.get('parent_account') :
				mprv_group = row.get('parent_account')
			

		
		
		
		#frappe.msgprint(msg=f" ln-000 = {result[1]}   ",title='debug ' )      
		#frappe.msgprint(msg=f" ln-111 = {result[0]}   ",title='debug ' )  
		
		msummary_data = []
		for row in result[1] :
			if row.get('against') and 'Overall OB' in row.get('against') and row.get('formatter') == 'blue~bold' :
				msummary_data.append(row)
			
			if row.get('against') and row.get('account_index_no') and row.get('id') == 0.0 and row.get('formatter') == 'maroon~bold~large~merge_print_colx-formatter_col:1' :
				msummary_data.append(row) 
			if row.get('against') and 'Opening Balance' in row.get('against') and row.get('formatter') == 'bold~blue' and row.get('id') == 1.0 :
				msummary_data.append(row)
			if row.get('against') and 'Period Totals' in row.get('against') and row.get('formatter') == 'bold~green' and row.get('id') == 999997.0 :
				msummary_data.append(row)
			if row.get('against') and 'Total (including opening)' in row.get('against') and row.get('formatter') == 'bold~green' and row.get('id') == 999998.0 :
				msummary_data.append(row)
			if row.get('against') and 'Closing Balance' in row.get('against') and row.get('formatter') == 'bold~red' and row.get('id') == 999999.0 :
				msummary_data.append(row)        
		
		
			if row.get('against') and 'Overall Period Total' in row.get('against') and row.get('formatter') == 'green~bold'  :
				msummary_data.append(row)         
			if row.get('against') and 'Overall CB' in row.get('against') and row.get('formatter') == 'red~bold'  :
				msummary_data.append(row)           
		
		
		#frappe.msgprint(msg=f" ln-111 = {result[1]}   ",title='debug ' )
		
		if mwith_summary == 1 :
			m_result = result[1] +[]+[{'against':'SUMMARY','formatter':'bold~large~maroon'}]+ msummary_data
		else :    
			m_result = result[1] 
		#===
		
		
		for row in m_result :
			if row.get('voucher_type') == 'Payment Entry' :
				##frappe.msgprint(msg=f" ln-9999 = {row.get('voucher_subtype')}||{row}   ",title='debug ' )
				ma = row.get('voucher_subtype')
				m_ru = row.get('anote').replace('Payment Entry',ma)
				row.update({'anote':m_ru})
			#if row.get('id') != 1 :
			#    row.update({'company':''})
				
		#frappe.msgprint(msg=f" ln-000 = {m_result}   ",title='debug ' )        

		
		
	#data = result[0],result[1]
	data = result[0], m_result


	return  data
