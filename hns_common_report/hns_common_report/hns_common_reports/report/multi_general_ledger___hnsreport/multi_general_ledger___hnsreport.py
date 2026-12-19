# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#===================================
# 21 May 26
# MSME filter and Column both added
# In case of Account mode Lageger, Party column included 
# 13 Mar 26
# Cost Center Column and filter added.
# 03 Mar 26
# Period totals added for each party/account
# 20 Feb 26
## Tentative Summary added separate report choice which need to add in hook.
## Hns customer/Supplier group fieler added
## Report converted 60% in Dynarep form
# 19 Jan 26
# Option provided for Zero closing balance ledger hide (default show)
# 01 Oct 25
# Bug in case of employee solved. (also in STANDARD)
# 02 Sep 25
# Column sequence as per report choice user defined columns 
## and their sequence in field "Report Columns"
#
# 25 Aug 25
# Report choice based report column selection implmented 
#
# 23 jun 25
# Account/Party serial number added.
# 09 jun 25
# Party Account filter implemented
# 06 jun 2025
# Party account bug rectified
#
# 29 may 2025
# Opening calculation bug rectified 
# Party account wise grouping implemented
# 22 may 2025
# Option for No Transaction Ledger.
# report updated for parent a/c or customer/supplier group,
# Filter updated,
# Group updated,
# Zero balance account updated,
# New document type udf bug for field custom_hns_notes solution added
# Group and Party or Account by exclude filter added
# 09 may 2025
# Multiple Selection for non required account/party: Working
# 08 may 2025
# account filter updated for compnay wise listing
# account group filter updated for compnay wise listing
# group wise sorting impemented
# optional zero transaction account visibility provided
#
# ver 17 May 24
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
	global hns_trn_link,minfo_pi,minfo,minfo_pit,mbill_amt,m_cost_center_a,m_cost_center

	report_name = frappe.form_dict.report_name or 'Multi General Ledger - HnsReport'
	#report_name = 'Multi General Ledger - HnsReport'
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
	mfilt_fdat = '' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat = '' if filters.filt_tdat == None else filters.filt_tdat
	mshow_grp = 0 if filters.show_grp == None else filters.show_grp



	#---21/05/2026
	mfilt_msme_type = '' if filters.filt_msme_type == None else filters.filt_msme_type
	mfilt_msme_type = ", ".join([f"'{code}'" for code in mfilt_msme_type])
	where_msme = f" and custom_enterprise_type in ({mfilt_msme_type}) "  if mfilt_msme_type else ""
	where_msme_a = f" and b.custom_enterprise_type in ({mfilt_msme_type}) "  if mfilt_msme_type else ""
	where_msme_b = f" and T1.custom_enterprise_type in ({mfilt_msme_type}) "  if mfilt_msme_type else ""
	#===



	#---13/03/2026
	mfilt_cost_center = '' if filters.filt_cost_center == None else filters.filt_cost_center
	mfilt_cost_center = ", ".join([f"'{code}'" for code in mfilt_cost_center])
	where_cost_center = f" and cost_center in ({mfilt_cost_center}) "  if mfilt_cost_center else ""

	mshow_cost_center = 0 if filters.show_cost_center == None else filters.show_cost_center
	m_cost_center_a = 'a.cost_center,' if mshow_cost_center else ''
	m_cost_center = 'cost_center,' if mshow_cost_center else ''
	#===


	#--- START 21/03/2025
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
	#---END 21/03/2025

	### frappe.throw(msg=f" ln-000 = {mfilt_fdat,mfilt_tdat}   ",title='debug ' )

	mshow_anote = 0 if filters.show_anote == None else filters.show_anote
	mrepla_code_with_name = 0 if filters.repla_code_with_name == None else filters.repla_code_with_name
	mshow_currency = 0 if filters.show_currency == None else filters.show_currency
	if mshow_currency == 1 :
		mdr_amt = f" debit_in_transaction_currency "
		mcr_amt = f" credit_in_transaction_currency "
	else :
		mdr_amt = f" debit "
		mcr_amt = f" credit "


	mfilt_doctype = '' if filters.filt_doctype == None else filters.filt_doctype
	mshow_party_ac = 0 if filters.show_party_ac == None else filters.show_party_ac
	###where_doctype = f" and gl_type = '{mfilt_doctype}' "  if mfilt_doctype else ""

	mfilt_party_account = '' if filters.filt_party_account == None else filters.filt_party_account

	mfilt_party_gl_account = mfilt_party_account
	mfilt_party_gl_account = ", ".join([f"'{code}'" for code in mfilt_party_gl_account])
	where_party_account = f" and tpa.account in ({mfilt_party_gl_account}) "  if mfilt_party_gl_account else ""



	mfilt_ac_grp = '' if filters.filt_ac_grp == None else filters.filt_ac_grp
	in_ac_group = ", ".join([f"'{code}'" for code in mfilt_ac_grp])
	where_in_ac_group = f" and b.parent_account in ({in_ac_group}) " if in_ac_group else ""

	mfilt_customer_group = '' if filters.filt_customer_group == None else filters.filt_customer_group
	where_customer = f" and customer_group = '{mfilt_customer_group}' "  if mfilt_customer_group else ""

	mfilt_hns_customer_group = '' if filters.filt_hns_customer_group == None else filters.filt_hns_customer_group
	mfilt_hns_customer_group = ", ".join([f"'{code}'" for code in mfilt_hns_customer_group])
	where_hns_customer_grp = f" and custom_hns_party_group in ({mfilt_hns_customer_group}) "  if mfilt_hns_customer_group else ""

	mfilt_supplier_group = '' if filters.filt_supplier_group == None else filters.filt_supplier_group
	where_supplier = f" and customer_group = '{mfilt_supplier_group}' "  if mfilt_supplier_group else ""

	mfilt_hns_supplier_group = '' if filters.filt_hns_supplier_group == None else filters.filt_hns_supplier_group
	mfilt_hns_supplier_group = ", ".join([f"'{code}'" for code in mfilt_hns_supplier_group])
	where_hns_supplier_grp = f" and custom_hns_party_group in ({mfilt_hns_supplier_group}) "  if mfilt_hns_supplier_group else ""

	mfilt_customer = '' if filters.filt_customer == None else filters.filt_customer
	in_customer = ", ".join([f"'{code}'" for code in mfilt_customer])
	where_in_costomer = f" and party in ({in_customer}) " if in_customer else ""

	mfilt_supplier = '' if filters.filt_supplier == None else filters.filt_supplier 
	in_supplier = ", ".join([f"'{code}'" for code in mfilt_supplier])
	where_in_supplier = f" and party in ({in_supplier}) " if in_supplier else ""

	mfilt_employee = '' if filters.filt_employee == None else filters.filt_employee
	in_employee = ", ".join([f"'{code}'" for code in mfilt_employee])
	where_in_employee = f" and party in ({in_employee}) " if in_employee else ""

	mfilt_account = '' if filters.filt_account == None else filters.filt_account
	in_account = ", ".join([f"'{code}'" for code in mfilt_account])
	where_in_account = f" and account in ({in_account}) " if in_account else ""


	mrepeated_account_party = 0 if filters.repeated_account_party == None else filters.repeated_account_party
	#mfilt_save = '' if filters.filt_save == None  else filters.filt_save
	mfilt_actype = '' if filters.filt_actype == None else filters.filt_actype
	where_actype = f" and b.root_type = '{mfilt_actype}' " if mfilt_actype else ""

	mfilt_customer_group = '' if filters.filt_customer_group == None else filters.filt_customer_group
	where_customer_group = f" and b.customer_group = '{mfilt_customer_group}' " if mfilt_customer_group else ""

	mfilt_supplier_group = '' if filters.filt_supplier_group == None else filters.filt_supplier_group
	where_supplier_group = f" and b.supplier_group = '{mfilt_supplier_group}' " if mfilt_supplier_group else ""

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

	mshow_anote =  0 if filters.show_anote == None else filters.show_anote
	mfilt_repo_type = '' if filters.filt_repo_type == None else filters.filt_repo_type
	mshow_interest =  0 if filters.show_interest == None else filters.show_interest

	mshow_cancelled =  0 if filters.show_cancelled == None else filters.show_cancelled
	where_show_cancelled = f" and is_cancelled != 1 " if mshow_cancelled == 0 else ""

	mshow_system_jv = 0 if filters.show_system_jv == None else filters.show_system_jv
	where_system_jv = f" and concat(is_opening,ifnull(against,'')) != 'No'  " if mshow_system_jv == 0 else ""

	mshow_zero_party_account = 0 if filters.show_zero_party_account == None else filters.show_zero_party_account
	where_zero_party_account = "" if mshow_zero_party_account == 1  else f" and account not in \
						(select account from (select account,sum(ifnull(credit,0))+sum(ifnull(debit,0)) \
						from  intcalc where 1=1 "+ where_show_cancelled +\
						f" group by account having sum(ifnull(credit,0))+sum(ifnull(debit,0))=0)aaa) "
	#---19/01/2026
	mhide_zero_clbal_ledger = 0 if filters.hide_zero_clbal_ledger == None else filters.hide_zero_clbal_ledger
	where_hide_zero_clbal_ledger = f" and account not in (select account from (select account,sum(ifnull(credit, 0))- sum(ifnull(debit, 0)) bal_amt from intcalc where 1 = 1 and is_cancelled != 1 group by account having sum(ifnull(credit, 0))- sum(ifnull(debit, 0)) = 0) xyz    )" if mhide_zero_clbal_ledger else ""
	#===		

	##=========================================================================================================================
	###fy_strt_dt = frappe.db.get_value("Fiscal Year",{"year_end_date":(">=",filters.filt_fdat),"year_start_date":("<=",filters.filt_fdat)},"year_start_date")
	fy_strt_dt = hns.acyr_fdat(mfilt_fdat)
	###frappe.msgprint(msg=f" ln-00000 = {hns.acyr_fdat(mfilt_fdat)}   ",title='debug ' )

	### START Data Query ===================================================================================
	#---13/03/2026 and 20/05/2026
	multi_gl_sql_account = f" with intcalc as \
							( \
							Select row_number() over(partition by parent_account,account order by parent_account,account,dat) id ,T0.* \
							,'Account' gl_type,T1.company \
							from ( \
				Select ifnull(party,'') party,{m_cost_center_a} b.parent_account,account \
							,case when sum({mdr_amt}-{mcr_amt})<0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end credit  \
							,case when sum({mdr_amt}-{mcr_amt})>0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end debit \
							,'{mfilt_fdat}' dat,0 voucher_no, '' voucher_subtype,'Opening' against,voucher_type,'' fmt_date,'' is_cancelled, transaction_currency  \
							From `tabGL Entry` a left join `tabAccount`b  on a.account=b.name \
							Where a.docstatus=1 {where_actype} {where_in_ac_group} {where_in_account} \
							{where_system_jv} {where_show_cancelled} {where_cost_center} \
								and (case when b.report_type='Balance Sheet' then a.posting_date <'{mfilt_fdat}' \
												else a.posting_date>='{fy_strt_dt}' and a.posting_date <'{mfilt_fdat}' end) \
												and a.company='{mfilt_company}' \
							group by b.parent_account,account \
							union all \
				Select ifnull(party,'') party,{m_cost_center_a} b.parent_account,account ,round({mcr_amt},2) credit,round({mdr_amt},2) \
							,posting_date dat,voucher_no,voucher_subtype,against,voucher_type,date_format(posting_date,'%d-%b-%Y') fmt_date,is_cancelled, transaction_currency  \
							From `tabGL Entry` a left join `tabAccount` b on a.account=b.name \
							Where a.docstatus=1 and a.company='{mfilt_company}' {where_actype} {where_in_ac_group} {where_in_account} {where_system_jv} and posting_date >= '{mfilt_fdat}' and posting_date <= '{mfilt_tdat}' {where_cost_center} \
							) T0 left join `tabAccount` T1 on T0.account=T1.name \
							where T1.company= '{mfilt_company}' \
							) \
							\
							select case when id=0 then \
								DENSE_RANK() OVER (ORDER BY X0.parent_account,X0.account) \
							else null \
							end AS account_index_no,X0.*,0 opening, 0 balance \
						"+hns.set_additional_fields(filters.filt_repo_choice,frappe.form_dict.report_name)+f" \
							from \
							( \
			Select party, id,parent_account,account, credit, debit, dat, voucher_no, voucher_subtype, account against, \
				voucher_type,fmt_date, is_cancelled, transaction_currency, gl_type, company  \
							From intcalc x where 1=1 {where_cost_center}  \
						union all \
			Select '' party, 0 id, \
							{m_cost_center}                 \
							parent_account,account \
							,0 credit   \
							,0 debit \
							,'' dat,'' voucher_no, '' voucher_subtype,account against,voucher_type,'' fmt_date,'' is_cancelled,\
							'' transaction_currency ,'Account' gl_type,'' company \
							From intcalc \
							Where 1=1 and company= '{mfilt_company}' "+ where_show_cancelled+f" {where_cost_center}  \
							group by parent_account,account \
						union all \
			Select '' party, 999997 id, \
							{m_cost_center} \
							parent_account, account, round(sum(credit),2) credit,round(sum(debit),2) debit, '' dat,\
							'' voucher_no, '' voucher_subtype,'Period Totals : ' against,voucher_type,'' fmt_date,is_cancelled, \
							'' transaction_currency,'' gl_type,'' company \
							From intcalc \
							Where 1 = 1 and company = '{mfilt_company}' and is_cancelled != 1 \
							and dat >= '{mfilt_fdat}' and dat <= '{mfilt_tdat}' and against != 'Opening' {where_cost_center}  \
							group by parent_account, account         \
							union all \
			Select   '' party, 999998 id, \
							{m_cost_center}                 \
							parent_account,account \
							,round(sum(credit),2) credit   \
							,round(sum(debit),2) debit \
							,'' dat,'' voucher_no, '' voucher_subtype,'Totals : ' against,voucher_type,'' fmt_date, \
							is_cancelled, '' transaction_currency ,'' gl_type,'' company \
							From intcalc \
							Where 1=1  and company= '{mfilt_company}' "+ where_show_cancelled+f" {where_cost_center}   \
							group by  {m_cost_center} parent_account,account \
						union all \
			Select  '' party, 999999 id, \
							{m_cost_center}                 \
							b.parent_account,account \
							,case when sum({mdr_amt}-{mcr_amt})<0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end credit  \
							,case when sum({mdr_amt}-{mcr_amt})>0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end debit \
							,'' dat,'' voucher_no, '' voucher_subtype,'Closing' against,'' voucher_type,'' fmt_date,\
							'' is_cancelled ,'' transaction_currency ,'' gl_type,'' company \
							From `tabGL Entry` a left join `tabAccount`b  on a.account=b.name  \
							Where a.docstatus=1  {where_actype} {where_in_ac_group} {where_in_account} {where_system_jv}  and (case when b.report_type='Balance Sheet' then a.posting_date <='{mfilt_tdat}' \
												else a.posting_date>='{fy_strt_dt}' and a.posting_date <='{mfilt_tdat}' end) \
								and a.company= '{mfilt_company}' "+ where_show_cancelled+f" {where_cost_center}  \
							group by b.parent_account,account \
							) X0 \
						"+hns.add_join_table(filters.filt_repo_choice,frappe.form_dict.report_name)+ f" \
							where 1=1"+ where_show_cancelled+ where_zero_party_account + where_excl_account+ where_excl_acgrp + where_hide_zero_clbal_ledger \
						+ hns.set_preset_filters(filters.filt_repo_choice,frappe.form_dict.report_name)+ \
						hns.add_custom_filters(frappe.form_dict.report_name,filters) \
							+f" order by  parent_account,account,id " 
							

	#===End 20/05/2026

	if mshow_party_ac :   
		mparty_index = f" select case when id=0 then DENSE_RANK() OVER (ORDER BY X0.parent_account,X0.account) else null end AS account_index_no,X0.*,0 opening,0 balance "
	else :
		mparty_index = f" select case when id=0 then DENSE_RANK() OVER (ORDER BY X0.account) else null end AS account_index_no,X0.*,0 opening,0 balance "




	#---Start 21/05/2026    
	multi_gl_sql_customer = f" with intcalc as \
							( \
							Select row_number() over(partition by parent_account,account order by parent_account,account,dat) id ,T0.* \
							,'Customer' gl_type \
							from ( \
			Select b.custom_msme_type,{m_cost_center_a} b.customer_group parent_account,party account \
							,case when sum({mdr_amt}-{mcr_amt})<0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end credit  \
							,case when sum({mdr_amt}-{mcr_amt})>0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end debit \
							,'{mfilt_fdat}' dat,0 voucher_no, '' voucher_subtype,'Opening' against,\
							'' voucher_type,'' fmt_date,'' is_cancelled,transaction_currency,a.company \
							From `tabGL Entry` a left join `tabCustomer`b  on a.party=b.name \
							Where a.docstatus=1 {where_show_cancelled} {where_hns_customer_grp} {where_customer_group} {where_in_costomer} {where_system_jv}  and a.posting_date <'{mfilt_fdat}' \
			and a.party_type='Customer' and a.company='{mfilt_company}' {where_cost_center} \
							group by b.customer_group,party \
							union all \
			Select b.custom_msme_type,{m_cost_center_a} b.customer_group parent_account,party account ,round({mcr_amt},2) credit,round({mdr_amt},2) \
							,posting_date dat,voucher_no,voucher_subtype,against,voucher_type,\
							date_format(posting_date,'%d-%b-%Y') fmt_date,is_cancelled,\
							transaction_currency,a.company  \
							From `tabGL Entry` a left join `tabCustomer` b on a.party=b.name \
							Where a.docstatus=1 {where_hns_customer_grp}  {where_customer_group} {where_in_costomer} {where_system_jv}  and posting_date >= '{mfilt_fdat}' and posting_date <= '{mfilt_tdat}' {where_cost_center} \
			and party_type = 'Customer' and a.company='{mfilt_company}'  \
							) T0 left join `tabCustomer` T1 on T0.account=T1.name \
							left join `tabParty Account` tpa on tpa.parent=T1.name and parenttype = 'Customer' \
			where T0.company= '{mfilt_company}' {where_party_account}  \
							) \
							\
							{mparty_index} \
							from \
							( \
			Select custom_msme_type, id, {m_cost_center}  parent_account,account,credit, debit \
				,dat,voucher_no, voucher_subtype, against, voucher_type, fmt_date, is_cancelled, \
				transaction_currency , gl_type,company\
							From intcalc x {where_cost_center} \
					union all \
			Select '' custom_msme_type, 0 id, \
							{m_cost_center} \
							parent_account,account \
							,0 credit   \
							,0 debit \
							,'' dat,'' voucher_no, '' voucher_subtype,account against,voucher_type,'' fmt_date,'' is_cancelled, \
							'' transaction_currency ,'Account' gl_type,'' company\
							From intcalc \
							Where 1=1 and company = '{mfilt_company}' "+ where_show_cancelled+f" {where_cost_center}  \
							group by parent_account,account \
					union all \
			Select '' custom_msme_type, 999997 id, \
							{m_cost_center}                \
							parent_account, account, round(sum(credit),2) credit,round(sum(debit),2) debit, '' dat,\
							'' voucher_no, '' voucher_subtype,'Period Totals : ' against,voucher_type,'' fmt_date,is_cancelled, \
							'' transaction_currency,'' gl_type,'' company \
							From intcalc \
							Where 1 = 1 and company = '{mfilt_company}' and is_cancelled != 1 \
								and dat >= '{mfilt_fdat}' and dat <= '{mfilt_tdat}' and against != 'Opening' {where_cost_center}\
							group by parent_account, account         \
					union all \
			Select '' custom_msme_type, 999998 id, \
							{m_cost_center} \
							parent_account,account \
							,round(sum(credit),2) credit   \
							,round(sum(debit),2) debit \
							,'' dat,'' voucher_no, '' voucher_subtype,'Totals : ' against,voucher_type,'' fmt_date,\
							is_cancelled ,'' transaction_currency ,'' gl_type,'' company  \
							From intcalc \
							Where 1=1  and company = '{mfilt_company}' "+ where_show_cancelled+f" {where_cost_center} \
							group by {m_cost_center} parent_account,account \
					union all \
			Select '' custom_msme_type, 999999 id, \
							{m_cost_center} \
							customer_group parent_account,party account \
							,case when sum({mdr_amt}-{mcr_amt})<0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end credit  \
							,case when sum({mdr_amt}-{mcr_amt})>0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end debit \
							,'' dat,'' voucher_no, '' voucher_subtype,'Closing' against,voucher_type,'' fmt_date,'' is_cancelled ,\
							'' transaction_currency ,'' gl_type, '' company \
							From `tabGL Entry` a left join `tabCustomer`b  on a.party=b.name  \
							left join `tabParty Account` tpa on tpa.parent=b.name and tpa.parenttype = 'Customer' \
							Where a.docstatus=1  {where_hns_customer_grp}  {where_customer_group} {where_in_costomer} {where_system_jv} and a.posting_date <='{mfilt_tdat}'  \
												and a.party_type = 'Customer' \
							{where_party_account}  \
			and a.company= '{mfilt_company}' "+ where_show_cancelled+f"  {where_cost_center}  \
							group by customer_group,party \
							) X0 \
							where 1=1 "+ where_show_cancelled+ where_zero_party_account+ where_excl_customer+ where_excl_customergroup \
							+ where_hide_zero_clbal_ledger  
							###+f" order by parent_account,account,id "




	multi_gl_sql_supplier = f" with intcalc as \
							( \
							Select row_number() over(partition by T0.parent_account,account order by T0.parent_account,account,dat) id ,T0.* \
							,'Supplier' gl_type \
							from ( \
			Select b.custom_enterprise_type, {m_cost_center_a} supplier_group parent_account,party account \
							,case when sum({mdr_amt}-{mcr_amt})<0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end credit  \
							,case when sum({mdr_amt}-{mcr_amt})>0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end debit \
							,'{mfilt_fdat}' dat,0 voucher_no, '' voucher_subtype,'Opening' against,'' voucher_type,'' fmt_date,\
							'' is_cancelled,transaction_currency,a.company \
							From `tabGL Entry` a left join `tabSupplier`b  on a.party=b.name \
							Where a.docstatus=1 {where_show_cancelled} and a.company='{mfilt_company}' {where_hns_supplier_grp} {where_supplier_group} {where_in_supplier} {where_system_jv} and a.posting_date <'{mfilt_fdat}'  \
			and a.party_type='Supplier' {where_cost_center} {where_msme_a} \
							group by supplier_group, party \
					union all \
			Select b.custom_enterprise_type, {m_cost_center_a} supplier_group parent_account,party account ,round({mcr_amt},2) credit,round({mdr_amt},2) \
							,posting_date dat,voucher_no,voucher_subtype,against,voucher_type,date_format(posting_date,'%d-%b-%Y') fmt_date,\
							is_cancelled,transaction_currency,a.company  \
							From `tabGL Entry` a left join `tabSupplier` b on a.party=b.name \
							Where a.docstatus=1 {where_hns_supplier_grp} {where_supplier_group} {where_in_supplier} {where_system_jv} and posting_date >= '{mfilt_fdat}' and posting_date <= '{mfilt_tdat}'  {where_cost_center} \
			and party_type = 'Supplier' and a.company='{mfilt_company}' {where_msme_a} \
							) T0 left join `tabSupplier` T1 on T0.account=T1.name \
							left join `tabParty Account` tpa on tpa.parent=T1.name and parenttype = 'Supplier' \
			where T0.company= '{mfilt_company}' {where_party_account} {where_msme_b} \
							) \
							\
							{mparty_index}  \
							from \
							( \
			Select  custom_enterprise_type, id, {m_cost_center}  parent_account,account ,credit  , debit \
					, dat, voucher_no,  voucher_subtype, against,voucher_type,\
					fmt_date, is_cancelled, transaction_currency , gl_type,company \
							From intcalc x {where_cost_center} \
					union all \
			Select '' custom_enterprise_type, 0 id, \
							{m_cost_center} \
							parent_account,account \
							,0 credit   \
							,0 debit \
							,'' dat,'' voucher_no, '' voucher_subtype,account against,voucher_type,'' fmt_date,'' is_cancelled,\
							'' transaction_currency ,'Account' gl_type,company \
							From intcalc \
							Where 1=1 and company= '{mfilt_company}' "+ where_show_cancelled+f" {where_cost_center} \
							group by parent_account,account \
					union all \
			Select '' custom_enterprise_type, 999997 id, \
							{m_cost_center} \
							parent_account,account \
								,round(sum(credit),2) credit   \
								,round(sum(debit),2) debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Period Totals : ' against,voucher_type,'' fmt_date,\
								is_cancelled ,'' transaction_currency ,'' gl_type,company \
							From intcalc \
							Where 1 = 1 and company = '{mfilt_company}' and is_cancelled != 1 \
							and dat >= '{mfilt_fdat}' and dat <= '{mfilt_tdat}' and against != 'Opening' {where_cost_center} \
							group by parent_account, account         \
					union all \
			Select '' custom_enterprise_type, 999998 id, \
							{m_cost_center} \
							parent_account,account \
							,round(sum(credit),2) credit   \
							,round(sum(debit),2) debit \
							,'' dat,'' voucher_no, '' voucher_subtype,'Totals : ' against,voucher_type,'' fmt_date,\
							is_cancelled ,'' transaction_currency ,'' gl_type,company \
							From intcalc \
							Where 1=1 and company= '{mfilt_company}' "+ where_show_cancelled+f"  {where_cost_center}  \
							group by {m_cost_center} parent_account,account \
					union all \
			Select '' custom_enterprise_type, 999999 id, \
							{m_cost_center} \
							supplier_group parent_account,party account \
							,case when sum({mdr_amt}-{mcr_amt})<0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end credit  \
							,case when sum({mdr_amt}-{mcr_amt})>0 then abs(round(sum({mdr_amt}-{mcr_amt}),2)) else 0 end debit \
							,'' dat,'' voucher_no, '' voucher_subtype,'Closing' against,voucher_type,'' fmt_date,\
							'' is_cancelled ,'' transaction_currency ,'' gl_type,a.company \
							From `tabGL Entry` a left join `tabSupplier`b  on a.party=b.name  \
							left join `tabParty Account` tpa on tpa.parent=b.name and tpa.parenttype = 'Supplier' \
							Where a.docstatus=1  {where_hns_supplier_grp} {where_supplier_group} {where_in_supplier} {where_system_jv} and a.posting_date <='{mfilt_tdat}'  \
												and a.party_type = 'Supplier' \
							and a.company= '{mfilt_company}' "+ where_show_cancelled+f" {where_cost_center}  \
			{where_party_account}  {where_msme_a} \
							group by supplier_group, party \
							) X0 \
							where 1=1 "+ where_show_cancelled+ where_zero_party_account + where_excl_supplier+ where_excl_suppliergroup + where_hide_zero_clbal_ledger  
							###+f" order by parent_account,account,id "

	#===End 21/05/2026



	multi_gl_sql_employee =  f" with intcalc as \
							( \
							Select row_number() over(partition by account order by account,dat) id ,T0.* \
							,'Employee' gl_type,'' parent_account,T1.company \
							from ( \
			Select {m_cost_center_a} party account \
							,case when sum(debit-credit)<0 then abs(round(sum(debit-credit),2)) else 0 end credit  \
							,case when sum(debit-credit)>0 then abs(round(sum(debit-credit),2)) else 0 end debit \
							,'{mfilt_fdat}' dat,0 voucher_no, '' voucher_subtype,'Opening' against,'' voucher_type,'' fmt_date,\
							'' is_cancelled \
							From `tabGL Entry` a left join `tabEmployee`b  on a.party=b.name \
							Where a.docstatus=1 {where_show_cancelled} and a.company='{mfilt_company}' {where_in_employee} {where_system_jv} and a.posting_date <'{mfilt_fdat}' \
			and a.party_type='Employee' {where_cost_center} \
							group by party \
							union all \
			Select  {m_cost_center_a} party account ,round(credit,2) credit,round(debit,2) \
							,posting_date dat,voucher_no,voucher_subtype,against,voucher_type,date_format(posting_date,'%d-%b-%Y') fmt_date,is_cancelled  \
							From `tabGL Entry` a \
			Where docstatus=1  {where_in_employee} {where_system_jv} and posting_date >= '{mfilt_fdat}' and posting_date <= '{mfilt_tdat}'  {where_cost_center}  \
							and party_type = 'Employee' and a.company='{mfilt_company}' \
							) T0 left join `tabEmployee` T1 on T0.account=T1.name  where  T1.company = '{mfilt_company}' \
							) \
							\
							select case when id=0 then \
								DENSE_RANK() OVER (ORDER BY X0.parent_account,X0.account) \
							else null \
							end AS account_index_no,X0.*,0 opening, 0 balance \
							from \
							( \
			Select x.* From intcalc x {where_cost_center} \
							union all \
							Select 0 id, \
			{m_cost_center} \
							account \
							,0 credit   \
							,0 debit \
							,'' dat,'' voucher_no, '' voucher_subtype,account against,voucher_type,'' fmt_date,'' is_cancelled ,\
							'Account' gl_type, parent_account,'' company \
							From intcalc \
							Where 1=1 and company = '{mfilt_company}' "+ where_show_cancelled+f" {where_cost_center} \
							group by parent_account,account \
							union all \
							Select 999997 id, \
			{m_cost_center} \
							account \
								,round(sum(credit),2) credit   \
								,round(sum(debit),2) debit \
								,'' dat,'' voucher_no, '' voucher_subtype,'Period Totals : ' against,voucher_type,'' fmt_date, is_cancelled ,\
								'' gl_type,'' parent_account,'' company \
							From intcalc \
							Where 1 = 1 and company = '{mfilt_company}' and is_cancelled != 1 \
			and dat >= '{mfilt_fdat}' and dat <= '{mfilt_tdat}' and against != 'Opening' {where_cost_center} \
							group by parent_account, account         \
							union all \
							Select 999998 id, \
			{m_cost_center} \
							account \
							,round(sum(credit),2) credit   \
							,round(sum(debit),2) debit \
							,'' dat,'' voucher_no, '' voucher_subtype,'Totals : ' against,voucher_type,'' fmt_date, is_cancelled ,\
							'' gl_type,'' parent_account,'' company \
							From intcalc \
			Where 1=1  and company = '{mfilt_company}' "+ where_show_cancelled+f" {where_cost_center}  \
			group by {m_cost_center} account \
							union all \
							Select 999999 id, \
			{m_cost_center} \
							party account \
							,case when sum(debit-credit)<0 then abs(round(sum(debit-credit),2)) else 0 end credit  \
							,case when sum(debit-credit)>0 then abs(round(sum(debit-credit),2)) else 0 end debit \
							,'' dat,'' voucher_no, '' voucher_subtype,'Closing' against,voucher_type,'' fmt_date,'' is_cancelled ,\
							'' gl_type,'' parent_account, '' company \
							From `tabGL Entry` a left join `tabEmployee`b  on a.party=b.name  \
							Where a.docstatus=1  {where_in_employee} {where_system_jv} and a.posting_date <='{mfilt_tdat}'  \
			and a.party_type = 'Employee'  and a.company = '{mfilt_company}' "+ where_show_cancelled+f" {where_cost_center}  \
							group by party \
							) X0 \
							where 1=1 "+ where_show_cancelled+ where_zero_party_account+ where_excl_employee + where_hide_zero_clbal_ledger +f" \
							order by account,id "
	#===


	if mfilt_doctype == 'Account' :
		multi_gl_sql= multi_gl_sql_account     

	elif mfilt_doctype == 'Customer' and mshow_party_ac == 1 :
		multi_gl_sql= multi_gl_sql_customer +f" order by  parent_account,account,id "
	elif mfilt_doctype == 'Customer' and (mshow_party_ac == 0 or mshow_party_ac == None) :
		multi_gl_sql= multi_gl_sql_customer +f" order by  account,id "
		
	elif mfilt_doctype == 'Supplier' and mshow_party_ac == 1 :
		multi_gl_sql= multi_gl_sql= multi_gl_sql_supplier +f" order by  parent_account,account,id "
	elif mfilt_doctype == 'Supplier' and (mshow_party_ac == 0 or mshow_party_ac == None) :
		multi_gl_sql= multi_gl_sql= multi_gl_sql_supplier +f" order by  account,id "
		
	elif mfilt_doctype == 'Employee' :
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
	#===


	### frappe.msgprint(msg=f" ln-625 = {multi_gl_sql}   ",title='debug ' )
	report_data = frappe.db.sql(multi_gl_sql,as_dict=True);
	report_data_summary = frappe.db.sql(multi_gl_sql_summary,as_dict=True);
	###frappe.msgprint(msg=f" ln-22222 = {report_data_summary}   ",title='debug ' )

	if mfilt_repo_type == 'Summary' :
		report_data = report_data_summary




	### Column Creation ====================================================================================
	col_string = []
	col_string = col_string+hns.set_df_column("account","Account","Link",'left',200,0,"Account",0)
	mcol_set = frappe.db.get_value('Hns Report Choice Details',{'report_name':report_name,'variant':'Account/Party Date wise'},'report_columns')
	###frappe.msgprint(msg=f" ln-0000-0 = {mcol_set}   ",title='debug ' ) 

	if mcol_set :
		if mfilt_doctype != 'Employee' and mshow_grp == 1 and 'Group' in mcol_set:
			col_string = col_string+hns.set_df_column("parent_account","Group","Data",'left',250)  
		else :
			col_string = col_string
		
		if mshow_party_ac==1 and mfilt_doctype != 'Account' and 'Party Account' in mcol_set:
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
			col_string = col_string+hns.set_df_column("voucher_subtype","Voucher Type","Data",'left',150)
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
			col_string = col_string+hns.set_df_column("anote","Anote","Data",'left',350)
		
		if mshow_currency == 1 and 'Currency' in mcol_set :
			col_string = col_string+hns.set_df_column("transaction_currency","Currency","Data",'left',100)  
	else :
		if mfilt_doctype != 'Employee' and mshow_grp == 1 :
			col_string = col_string+hns.set_df_column("parent_account","Group","Data",'left',250)  
		else :
			col_string = col_string
		
		if mshow_party_ac==1 and mfilt_doctype != 'Account' :
			col_string = col_string+hns.set_df_column("party_ac","Party GL Account","Data",'left',250)

	#---20/05/2026    
		col_string = col_string+hns.set_df_column("party","Party","Data",'left',250)
		col_string = col_string+hns.set_df_column("custom_enterprise_type","Enterprise Type","Data",'left',250)
	#===End 20/05/2026

		col_string = col_string+hns.set_df_column("parent_account","Group","Data",'left',125)
		col_string = col_string+hns.set_df_column("fmt_date","Date","Data",'left',125)
		col_string = col_string+hns.set_df_column("against","Against","Data",'left',350,0,'',1,'','')
		col_string = col_string+hns.set_df_column("debit","Debit","Float",'right',120,2)
		col_string = col_string+hns.set_df_column("credit","Credit","Float",'right',120,2)
		col_string = col_string+hns.set_df_column("running_balance","Running Balance","Float",'right',120,2)
		col_string = col_string+hns.set_df_column("tds_amt","TDS Amount","Float",'right',150,2)
		col_string = col_string+hns.set_df_column("ref_no","Referance No.","Data",'left',150)
		col_string = col_string+hns.set_df_column("voucher_subtype","Voucher Type","Data",'left',150)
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

	###frappe.msgprint(msg=f" chk:0000 : {col_string} ",title='debug ' )    

	#--- START 02/09/2025 ===========================================================================================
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
	#--- END 02/09/2025 ===========================================================================================

	#---


	###hns.gen_default_report_choice(col_string,report_name,"MGL Standard") 
	#para = hns.get_report_col_list(report_data,report_name,filters.filt_repo_type)
	#---





	#========================================================================================================
	#Create referance Dictioneries ========================================================================== 
	#--------------------------------------------------------------------------------------------------------
	###--- Payment Entry ---
	#---Data generation
	info_from_paynebt_entry_data = frappe.db.get_all(
				"Payment Entry",
				fields=["name","custom_hns_notes", "reference_no", "reference_date","remarks"],
				filters={"posting_date": ("between",(mfdate,mtdate)),"docstatus":1,"company": mfilt_company})
	#---key link with data and final Dictionary creation==================================
	key_paynebt_entry_data = {}
	for i in info_from_paynebt_entry_data:
		if i.name:
			key_paynebt_entry_data[i.name] = i



	###--- Purchase Invoice and Tax Details ---
	info_from_purchase_invoice = frappe.db.get_all(
				"Purchase Invoice",
				fields=["name","bill_no", "bill_date", "grand_total", "total","remarks"],
				filters={"posting_date": ("between",(mfdate,mtdate)),"docstatus":1,"company": mfilt_company})
	key_purchase_invoice = {}
	for i in info_from_purchase_invoice:
		if i.name :
			key_purchase_invoice[i.name] = i			

	###--- Sales Invoice and ... ---
	info_from_sales_invoice = frappe.db.get_all(
				"Sales Invoice",
				fields=["name","po_no", "po_date", "grand_total", "total","remarks","posting_date"],
				filters={"posting_date": ("between",(mfdate,mtdate)),"docstatus":1,"company": mfilt_company})
	#---key link with data and final Dictionary creation==================================
	key_sales_invoice = {}
	for i in info_from_sales_invoice:
		if i.name :
			key_sales_invoice[i.name] = i



	###--- Journal Entry ---
	info_from_journal_entry = frappe.db.get_all(
				"Journal Entry",
				fields=["name","cheque_no", "cheque_date", "user_remark","custom_linked_tds_invoice_type","custom_linked_tds_invoice"],
				filters={"posting_date": ("between",(mfdate,mtdate)),"docstatus":1,"company": mfilt_company})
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
		
		#PURCHASE
		purchase_invoice_anote = dict(frappe.db.sql("""select a.parent,GROUP_CONCAT((case when a.mvalue like '%@%' then '<b>Invoice Taxes Details</b> <br>' 
			when a.mvalue like '%(TDS)%' then '<b>TDS Analysis</b> <br>'
			else '<b>Invoice Item Details</b> <br>' end ),a.mvalue SEPARATOR '<br>') mvalue 
			from (
			SELECT parent, GROUP_CONCAT(round(b1.grand_total,2),' = ',ROUND(a1.tax_amount+a1.base_total,2),' - ',ROUND(a1.tax_amount,2),' (TDS) ' SEPARATOR "<br>" ) mvalue FROM `tabPurchase Taxes and Charges` a1 left join `tabPurchase Invoice` b1 on a1.parent=b1.name
			where a1.docstatus = 1 and a1.account_head like '%TDS%'   
			GROUP BY parent
			union all
			SELECT parent, GROUP_CONCAT(ROUND(base_amount,2),'=>',item_name SEPARATOR "<br>") mvalue FROM `tabPurchase Invoice Item`
			where docstatus = 1
			GROUP BY parent
			union all
			SELECT parent, GROUP_CONCAT(account_head,'@',ROUND(rate,2),'=',ROUND(tax_amount,2),(case when account_head like '%TDS%' then concat('<br> TDS Cat: ',tax_withholding_category) else '' end) SEPARATOR "<br>" ) mvalue FROM `tabPurchase Taxes and Charges` a1 left join `tabPurchase Invoice` b1 on a1.parent=b1.name
			where a1.docstatus = 1   
			GROUP BY parent
			) a group by a.parent """, as_list=1))

		##TDS Amount from Purchase Entry:
		
		purchase_entry_tds_amount = dict(frappe.db.sql("""select parent, round(sum(tax_amount),2) mvalue 
									FROM `tabPurchase Taxes and Charges` 
									where docstatus = 1 and account_head like '%TDS%'   
									GROUP BY parent """, as_list=1))
		
		purchase_entry_sub_type = dict(frappe.db.sql("""select name, (case when is_return = 1 then 'Debit Note' when custom_is_credit_note = 1 then 'Credit Note' else 'Purchase Invoice' end) mvalue 
									FROM `tabPurchase Invoice` 
									where docstatus = 1  """, as_list=1))

		#SALE
		
		sales_invoice_anote = dict(frappe.db.sql("""select a.parent,GROUP_CONCAT((case when a.mvalue like '%@%' then '<b>Invoice Taxes Details</b> <br>' else '<b>Invoice Item Details</b> <br>' end ),a.mvalue SEPARATOR '<br>') mvalue 
			from (
			SELECT parent, GROUP_CONCAT(ROUND(base_amount,2),'=>',item_name SEPARATOR "<br>") mvalue FROM `tabSales Invoice Item`
			where docstatus = 1
			GROUP BY parent
			union all
			SELECT parent, GROUP_CONCAT(account_head,'@',ROUND(rate,2),'=',ROUND(tax_amount,2) SEPARATOR "<br>") mvalue FROM `tabSales Taxes and Charges`
			where docstatus = 1    
			GROUP BY parent
			) a group by a.parent """, as_list=1))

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
		#---24/07/2026
		#GL Entry
		# gl_entry_anote = dict(frappe.db.sql("""select a.voucher_no,GROUP_CONCAT((case when mvalue like '%User%' then '' else '<b>GL Posting Details</b> <br>' end),
		#     a.mvalue SEPARATOR '<br>') mvalue 
		#     from (
		#     SELECT voucher_no, GROUP_CONCAT(account ,' : ₹ ',ROUND(debit_in_account_currency+credit_in_account_currency,2),
		#     (case when debit>credit then '(Dr)' else '(Cr)' end) SEPARATOR "<br>") mvalue 
		#     FROM `tabGL Entry`
		#     where docstatus = 1
		#     GROUP BY voucher_no
		#     union all
		#     SELECT distinct voucher_no, CONCAT('<b>User: </b>',owner) mvalue 
		#     FROM `tabGL Entry`
		#     GROUP BY voucher_no
		#     ) a group by a.voucher_no """, as_list=1))
		
		
		gl_entry_anote = dict(frappe.db.sql("""select a.voucher_no,GROUP_CONCAT((case when mvalue like '%User%' then '' else '<b>GL Posting Details</b> <br>' end),
			a.mvalue SEPARATOR '<br>') mvalue 
			from (
			SELECT voucher_no, GROUP_CONCAT(account ,' : ₹ ',ROUND(debit_in_account_currency+credit_in_account_currency,2),
			(case when debit>credit then '(Dr)' else '(Cr)' end) SEPARATOR "<br>") mvalue 
			FROM `tabGL Entry`
			where docstatus = 1
			GROUP BY voucher_no
			) a group by a.voucher_no """, as_list=1))    
		#=== 
	
	# frappe.msgprint(msg=f" chk:0000 : {payment_entry_anote,payment_entry_tds_amount,purchase_invoice_anote,purchase_entry_tds_amount,purchase_entry_sub_type,sales_invoice_anote,sale_entry_sub_type,journal_entry_anote,gl_entry_anote} ",title='debug ' ) 

	# #================================================================

	purchase_entry_sub_type = [] 
	sale_entry_sub_type = [] 

	mref_no =''
	mref_date = ''
	mob = 'bold~blue'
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
		#---
		test_anote = ''
		#===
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
				manote = '<b>Payment Entry</b> V.No: '+ ('<b>'+minfo.name+'</b><br>' if minfo.name else '')
				mremark = "<b>Remark: </b>" +minfo.remarks+" <br> " if minfo.remarks else ''
				mremark = mremark + ("<b>Notes: </b>"+minfo.custom_hns_notes if minfo.custom_hns_notes else '')
				mref_no = minfo.reference_no
				mref_date = frappe.utils.formatdate(minfo.reference_date,"dd-MM-YY") 

				if payment_entry_anote and mshow_anote == 1 and frappe.db.get_value('Advance Taxes and Charges',{'parent':row.get('voucher_no')},'account_head') :
					manote = manote + payment_entry_anote[row.get('voucher_no')]        
					if '(TDS)' in manote :
						mtds = payment_entry_tds_amount[row.get('voucher_no')]   
		#--- 
		


		
		if row.get('voucher_type') == 'Purchase Invoice' : 
			if key_purchase_invoice.get(row.get('voucher_no')) :
				minfo_pi = key_purchase_invoice.get(row.get('voucher_no'))
				panote = '<b>Purchase Invoice</b> V.No: '+ ('<b>'+minfo_pi.name+'</b><br>' if minfo_pi.name else '')
				#panote = panote + (' Bill No: '+ minfo_pi.bill_no if minfo_pi.bill_no else '')
				#panote = panote + (' Bill Dt: '+ str(frappe.utils.formatdate(minfo_pi.bill_date,"dd-MM-YY")) +'<br>'  if minfo_pi.bill_date else '<br>')
				mref_no = minfo_pi.bill_no
				mref_date = frappe.utils.formatdate(minfo_pi.bill_date,"dd-MM-YY") 
				mbill_amt = minfo_pi.grand_total
				mremark = minfo_pi.remarks if minfo_pi.remarks else ''
				if mshow_anote == 1 :
					manote = panote + purchase_invoice_anote[row.get('voucher_no')]
					if '(TDS)' in manote :
						mtds = purchase_entry_tds_amount[row.get('voucher_no')]              
				if purchase_entry_sub_type :
					msub_type = purchase_entry_sub_type[row.get('voucher_no')] 


		if row.get('voucher_type') == 'Sales Invoice' : 
			if key_sales_invoice.get(row.get('voucher_no')) :
				minfo_pi = key_sales_invoice.get(row.get('voucher_no'))
				panote = '<b>Sales Invoice</b> V.No: '+ ('<b>'+minfo_pi.name+'</b><br>' if minfo_pi.name else '')
				#panote = panote + (' PO No: '+ minfo_pi.po_no if minfo_pi.po_no else '')
				#panote = panote + (' PO Dt: '+ str(frappe.utils.formatdate(minfo_pi.po_date,"dd-MM-YY")) +'<br>'  if minfo_pi.po_date else '<br>')
				mref_no = minfo_pi.name
				mref_date = frappe.utils.formatdate(minfo_pi.posting_date,"dd-MM-YY") 
				mbill_amt = minfo_pi.grand_total
				mremark = minfo_pi.remarks if minfo_pi.remarks else ''
				if mshow_anote == 1 :
					manote = panote + sales_invoice_anote[row.get('voucher_no')]
				if sale_entry_sub_type :            
					msub_type = sale_entry_sub_type[row.get('voucher_no')]    
	
		if row.get('voucher_type') == 'Journal Entry' : 
			if key_journal_entry.get(row.get('voucher_no')) :
				minfo_pi = key_journal_entry.get(row.get('voucher_no'))
				panote = '<b>Journal Entry</b> V.No: '+ ('<b>'+minfo_pi.name+'</b><br>' if minfo_pi.name else '')
				#panote = panote + (' Ref.No.: '+ minfo_pi.cheque_no if minfo_pi.cheque_no else '')
				#panote = panote + (' Ref.Dt.: '+ str(frappe.utils.formatdate(minfo_pi.cheque_date,"dd-MM-YY")) +'<br>'  if minfo_pi.cheque_date else '<br>')
				mref_no = minfo_pi.cheque_no
				mref_date = frappe.utils.formatdate(minfo_pi.cheque_date,"dd-MM-YY")
				mbill_amt = minfo_pi.grand_total
				mremark = minfo_pi.user_remark if minfo_pi.user_remark else ''
				if mshow_anote == 1 :
					manote == panote + journal_entry_anote[row.get('voucher_no')]
			
		
	
	#---24/07/2026
		if row.get('voucher_type') == 'Sales Invoice' or row.get('voucher_type') == 'Purchase Invoice' : 
				if mshow_anote == 1 and row.get('voucher_no') and row.get('voucher_no') != '0':
					manote =  gl_entry_anote[row.get('voucher_no')] 
		else :
			manote = '' 
	#===
		
		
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
		
		###frappe.msgprint(msg=f" chk-2222 : {row} ",title='debug ' )      
		
	#---
		

	#---29/05/2025
	if mfilt_party_account and mfilt_doctype != 'Account':
		#Party Account
		info_from_party_account = frappe.db.get_all( 
					"Party Account",
					fields=["company","account","parent","parenttype"],
					filters={'company':mfilt_company,'account': ['in', mfilt_party_account]})
		
		#---key link with data and final Dictionary creation==================================
		key_party_account = {}
		for i in info_from_party_account:
			if i.parent:
				key_party_account[i.parent] = i
		report_data_aaa=[]    
		
		for row in report_data :
			#frappe.msgprint(msg=f" ln-767 = {row.get('account')}||{mfilt_doctype}|{mfilt_company}|{mfilt_party_account}||{info_from_party_account}|||{key_party_account}   ",title='debug ' )    

			if key_party_account and key_party_account.get(row.get('account')) :
				row.update({'party_ac':key_party_account.get(row.get('account')).get('account')})
				report_data_aaa.append(row)
			
		report_data =  report_data_aaa

		ab=['party_ac', 'account','id']
		report_data = hns.hns_sort_data(report_data_aaa,ab)

		for row in report_data :
			if row.get('id') != 0 :
				row.update({'party_ac':''})
		#---
	else :
		if mshow_party_ac==1 and mfilt_doctype != 'Account' :
			for row in report_data :
				mparty_account = frappe.db.get_value('Party Account',{'company':mfilt_company,'parent':row.get('account'),'parenttype':mfilt_doctype},'account')
				mparty_account = '' if mparty_account == None else mparty_account
				row.update({'party_ac':mparty_account})
		
			ab=['party_ac', 'account','id']
			report_data_a = hns.hns_sort_data(report_data,ab)
			report_data = report_data_a
			
			for row in report_data :
				if row.get('id') != 0 :
					row.update({'party_ac':''})
			
		elif mshow_party_ac==0 and mfilt_doctype != 'Account'  :
			ab=['account','id']
			report_data_a = hns.hns_sort_data(report_data,ab)    
			report_data = report_data_a
			
			
	#---


	#---30/05/2025 : Update for row wise zero removal
	n=0
	for row in  report_data :
		if row.get('id') == 0 :
			n=n+1
			row.update({'formatter':'bold~merge_print_colx-formatter_col:1','account_index_no':n})
			#frappe.msgprint(f'{report_data}')


	filt_repo_choice = filters.filt_repo_type


	###result  = hns.gen_report(report_data,frappe.form_dict.report_name,filt_repo_choice,col_string)
	result  = hns.gen_report(report_data,report_name,filt_repo_choice,col_string)
		


	for row in result[1][:]:  # iterate over a copy
		if row.get('parent_account') and 'Grand Total' in row.get('parent_account'):
			result[1].remove(row)


	#--- 24/03/2026
	if mfilt_doctype == 'Customer' :
		#Address
		party_address = dict(frappe.db.sql("""select a.link_name , 
												ifnull(concat(address_line1,'<br>',address_line2,'<br>', 
													(case when city is not null then city else ifnull(town,'') end),'<br>',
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

	

	if mfilt_doctype == 'Supplier' :
		#Address
		party_address = dict(frappe.db.sql("""select a.link_name , 
												ifnull(concat(address_line1,'<br>',address_line2,'<br>', 
													(case when city is not null then city else ifnull(town,'') end),'<br>',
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
		
		
		###    frappe.msgprint(msg=f" ln-1113 = {party_address}   ",title='debug ' )  

	

	if mfilt_doctype == 'Supplier' or mfilt_doctype == 'Customer'    :
		m_addr=''
		for row in result[1] :

			if row.get('account') and row.get('account') in party_address :
				
				m_addr = party_address[row.get('account')]
				if row.get('id')== 0 :
					row.update({'fmt_date':m_addr})
				
					#frappe.msgprint(msg=f" ln-1127 = {party_address[row.get('account')],row}   ",title='debug ' )     
	#===
	#---20/05/2026
	msupplier =''
	mcustomer = ''
	for row in result[1] :
		msupplier =''
		mcustomer = ''
		if row.get('party') :
			msupplier = frappe.db.get_value("Supplier",row.get('party'),'supplier_name')
			mcustomer = frappe.db.get_value("Customer",row.get('party'),'customer_name')
		if msupplier :
			row.update({'party':msupplier})
		if mcustomer :
			row.update({'party':mcustomer})  

		#---17/08/2026
		if row.get('voucher_type') :
			mak= ''
			if row.get('voucher_subtype') :
				mak='ok'
			else :	
				# frappe.msgprint(msg=f" ln-000 = {row.get('fmt_date')}||{row.get('voucher_type')}|{row}  ",title='debug ' ) 
				if row.get('fmt_date') and row.get('id') != 0 :
					mak=row.get('voucher_type')
					row.update({'voucher_subtype':mak})			
        #===
		#---START 20/08/2026 Onrequest of Dainik and confirmation of Bhomik: Address field changed
		mtext=''
		maddress=''
		if row.get('id') == 0 and row.get('fmt_date'):
			mtext = row.get('against')
			maddress = row.get('fmt_date')
			row.update({'against':mtext+'<br>'+maddress,'fmt_date':''}) 
			
		#===END 20/08/2026 Onrequest of Dainik and confirmation of Bhomik: Address field changed        
	#===End 20/05/2026


	data = result              

	###frappe.msgprint(msg=f" ln-000 = {data}||{data.formatter}   ",title='debug ' ) 

	return data









