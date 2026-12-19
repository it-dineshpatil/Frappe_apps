# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt

#===========================================================================================
# 31 Oct 26
# Closing stock effect in T format blance sheet
# T format trial Balance missing balance rectified
# 22 Aug 26
# Option added for Is Previous Year Closed, Default 0 i.e. not closed.
# In unclosed previous year system will calculate Net Profit or Loss 
## and put it at top of Balancesheet.
# 21 Aug 26
# Compact Balance option make hiddedn for non compliance options 
## e.g. T format reports etc.
# 27 Jul 26
# Updated T format trading and PnL for Sorting 
## and wrong account shifting bug corrected. 
# 30 Jun 26
# Sorting added for Dr / Cr Bifurcation
# 21 May 26
# Bug due to numbering of accounts rectified.
# 05 May 26
# Shorting implemented for Accouts also. 
##Now system will order on parent account+account based on sort_order in Account master
##Account sort order will be 001 to 999 
##Account group sort order will be 00 to 99
# 22 Apr 26
# Account linked to General Ledger using option: Link to Ledger=1
# 23 Mar 26
# Dr / Cr bug rectified for account group wise report
# Bug rectified for Balance sheet mentioned in account name (ID)
# 26 Feb 26
# Hide Dr/Cr option updated : 
##In case Liability and balance Dr then show in negative at left side
##In case Asset and balance Cr then show in negative at right side
# 16 Jan 26
# Parent account wise Sorting bug solved
# Closing stock attached with Trading in all cases 
# 22 Dec 25
# Decimal places option added :
## as per system settings
## or selection among 0-9 decimal places
# 12 Dec 25
# T Format Trading and PnL (combined) report bug rectified
# T Formatat Trading summary bug rectified.
# Un-available logic message incorporated.
# 10 Dec 25
# In case of any single entry of year closing in Period Closing Voucher (doctype) 
## Balance sheet will hide the Net Profit or Loss
# 09 Dec 25
# Account master Sorting bug in combined Trading and Pnl based on custom_sort_order rectified for Income side
# 06 Dec 25
# Acount group wise sorting bug rectified.
# 03 Sep 25
# Note : Due to structural changes may be at Hns Common Old generated Trial Balance would not work
# T format trading and PnL separate and combined also updated for account group sorting
# 02 Sep 25
# Potrain and Landscap option provided for T format balance sheet fornt size control
## It works based on Hns Parameters => Report-Financial Reporting iDashboard - HnsReport
# T format balance sheet can be parent account wise sorted
## for this need to give sort order number in parent accounts in Account master
# 01 Sep 25
# New format of Trading, PL and Balance Sheet
# based on options Hide Dr/Cr
#----------------------------
# Ver 27 Aug 25
# Profit sharing shifted from Balance Sheet to PnL 
# "T Format Options" and "Add A/c with A/c Group" made by default active 
# Ver 26 aug 25
# For separate Trading and PnL Closing stock value will be in end of Trading
# And In combined Trading and PnL Closing stock value will be in end of PnL
# Ver 22 Aug 25
# Export in excel updated without special cherecters
# Profit sharing included in T Format Balance sheet
# Ver 27 Aug 25
# Profit sharing shifted from Balance Sheet to PnL 
# "T Format Options" and "Add A/c with A/c Group" made by default active 
# Ver 26 aug 25
# For separate Trading and PnL Closing stock value will be in end of Trading
# And In combined Trading and PnL Closing stock value will be in end of PnL
# Ver 22 Aug 25
# Export in excel updated without special cherecters
# Profit sharing included in T Format Balance sheet
# ver 19 Aug 25
# Profit sharing included in T Format Balance sheet
#----------------
# ver 19 apr 25
# New report added : Combined Trdading and PnL
#----------------
# ver 24 feb 25
# T format Trading
# T Format PnL
# T Format Balance Sheet  
# Option for Account Group wise or with account wise detail included
# One side only DR and One side only CR option provided (Applicable for T Formats Trading,PnL 
# 	and Balance shee # only)
#----------------
# ver 14 nov 24
# T Format Group along with account included
#----------------
# ver 15 oct 24
# Closing Stock Value implemented in T Format PnL and Balance Sheet 
#-----------------
# ver 20 sep 24
# Parameter bug for Non compact / Compact corrected
# Url Link for ledger corrected
#============================================================================================


import frappe
import frappe.utils
from hns_common_report.utils.report import hns_common_report as hns
global trading_gross, pnl_net, api_token, headers,api_url,hns_str,mbold_on,mbold_off,mdefa_grand_total_format,\
		mdefa_group_total_format,mdefa_subgroup_total_format,h4_on,h4_off,show_compact, mfilt_profit_share, mselect_base_trbal, \
		mfilt_tdat, mfilt_fdat
#---22/04/2025
"""
mbold_on='<b>'       
mbold_off='</b>' 

report_name = "Financial Reporting iDashboard - HnsReport"


site_url= frappe.utils.get_url()
report_columns = None
report_data  = None
report_header = 'Trial Balance - HnsRep'
chart = None
report_card_summary = None
#-------------    
"""
#---
 
def execute(filters=None):

	#--- 
	mbold_on='<b>'       
	mbold_off='</b>' 
	mselect_base_trbal  = '' if filters.select_base_trbal == None else filters.select_base_trbal
	mselect_cmp_trbal  = '' if filters.select_cmp_trbal == None else filters.select_cmp_trbal
	mfor_data_export = 0 if filters.for_data_export == None else filters.for_data_export
	#---- 
	base_company = mbold_on+'Company : '+mselect_base_trbal.split('~')[1]+mbold_off
	base_period = mbold_on+'Period : '+mselect_base_trbal.split('~')[0]+mbold_off
	mbase_generation_details = frappe.db.get_value("Hns Trial Balance",mselect_base_trbal,"tb_generation_details")
	mbase_generation_on = mbold_on+'Generated On : '+mbase_generation_details.split('~')[0]+mbold_off
	mbase_generation_by = mbold_on+'Generated By : '+mbase_generation_details.split('~')[1]+mbold_off
	base_report_header = [{'account':base_company}]+[{'account':base_period}]+[{'account':mbase_generation_on}]+[{'account':mbase_generation_by}]+[{}]

	mfilt_profit_share = 0 if filters.filt_profit_share == None else filters.filt_profit_share          
	mfilt_fdat = '1900-04-01' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat = frappe.utils.today() if filters.filt_tdat == None else filters.filt_tdat

	###mclosing_stock_value_top = 0 if filters.closing_stock_value_top == None else filters.closing_stock_value_top
	mclosing_stock_value_top = 0     #Note this veriable generated by mistake but is useful for future the use of this variable so maintained
	mtformat_hide_drcr = 0 if filters.tformat_hide_drcr == None else filters.tformat_hide_drcr
	mtformat_page_orientation = 'Potrait' if filters.tformat_page_orientation == None else filters.tformat_page_orientation
	#---
	mdecimal_on_float_precision = 0 if filters.decimal_on_float_precision == None else filters.decimal_on_float_precision
	mnumber_of_decimals = 0 if filters.number_of_decimals == None else filters.number_of_decimals

	if mdecimal_on_float_precision == 1 :
		mdecimal = frappe.db.get_value('System Settings', 'System Settings','float_precision') if frappe.db.get_value('System Settings', 'System Settings','float_precision') else 2
	else :
		mdecimal = mnumber_of_decimals
		
	###frappe.msgprint(msg=f" ln-118 = {mdecimal}|{mdecimal_on_float_precision}|{mnumber_of_decimals}   ",title='debug ' ) 
	#---

	report_name = 'Financial Reporting iDashboard - HnsReport'
	mfilt_repo_type = filters.select_report

	mselect_report = '' if filters.select_report == None else filters.select_report


	### 01
	#======


	def hns_trading_gross(company,parent) :
		mcomp = company
		mparent = parent
		trad_sql = f''
		trad_cary_fwd = []
		
		
		
		###if mselect_report == 'T Format Trading' or mselect_report == 'T Format PnL':
		if mselect_report == 'T Format Trading' or mselect_report == 'T Format PnL' or mselect_report == 'T Format Trading and PnL' :
			trad_sql = f"select 'Trading ' type,(case when sum(bal)- closing_stock_value>0 then 'Gross Loss' else 'Gross Profit' end) gross_profit_loss, \
							abs(round(sum(bal)- closing_stock_value,{mdecimal})) trading_amt \
							from \
								(select aa.account,aa.closing_dr_bal-aa.closing_cr_bal bal,aa_a.closing_stock_value \
								from `tabHns Trial Balance Detail` aa \
								left join `tabHns Trial Balance` aa_a on aa.parent=aa_a.name \
								left join `tabAccount` bb on aa.account=bb.name \
								left join `tabAccount` cc on bb.parent_account=cc.name \
								where aa.parent='{mparent}' and bb.company= '{mcomp}' \
								and ((bb.report_type = 'Profit and Loss' and ifnull(bb.custom_hns_report_sub_type,'') = 'Gross Profit') \
								or (cc.report_type = 'Profit and Loss' and ifnull(cc.custom_hns_report_sub_type,'') = 'Gross Profit')) )  xyz "
		"""
		if mselect_report == 'T Format Trading and PnL' :
			trad_sql = f"select 'Trading ' type,(case when sum(bal)>0 then 'Gross Loss' else 'Gross Profit' end) gross_profit_loss, \
							abs(round(sum(bal),{mdecimal})) trading_amt \
							from \
								(select aa.account,aa.closing_dr_bal-aa.closing_cr_bal bal,aa_a.closing_stock_value \
								from `tabHns Trial Balance Detail` aa \
								left join `tabHns Trial Balance` aa_a on aa.parent=aa_a.name \
								left join `tabAccount` bb on aa.account=bb.name \
								left join `tabAccount` cc on bb.parent_account=cc.name \
								where aa.parent='{mparent}' and bb.company= '{mcomp}' \
								and ((bb.report_type = 'Profit and Loss' and ifnull(bb.custom_hns_report_sub_type,'') = 'Gross Profit') \
								or (cc.report_type = 'Profit and Loss' and ifnull(cc.custom_hns_report_sub_type,'') = 'Gross Profit')) )  xyz "        
		"""
		
		###        frappe.msgprint(msg=f" ln-165 = {trad_sql}   ",title='debug ' ) 
		
		if trad_sql : 
			trad_cary_fwd = frappe.db.sql(trad_sql,as_dict=True);
		if trad_cary_fwd :
			return trad_cary_fwd
		
		
		
		#--------------------------------------------------------
	### 02
	#======
	def hns_pnl_net(company,parent) :
		mcomp = company
		mparent = parent
		
		pnl_sql = f"select 'Pnl ' type,(case when sum(pnl_amt)- closing_stock_value>0 then 'Net Loss' else 'Net Profit' end) 'gross_profit_loss', \
						abs(round(sum(pnl_amt)- closing_stock_value,{mdecimal})) pnl_amt \
						from \
							(select aa.account,aa.closing_dr_bal-aa.closing_cr_bal pnl_amt,aa_a.closing_stock_value \
							from `tabHns Trial Balance Detail` aa \
							left join `tabHns Trial Balance` aa_a on aa.parent=aa_a.name \
							left join `tabAccount` bb on aa.account=bb.name \
							left join `tabAccount` cc on bb.parent_account=cc.name \
							where aa.parent='{mparent}' and bb.company= '{mcomp}' \
							and bb.report_type = 'Profit and Loss' )  xyz "    
		
		pnl_cary_fwd = frappe.db.sql(pnl_sql,as_dict=True);
		
		###            frappe.msgprint(msg=f" ln-222 = {pnl_cary_fwd} ||{pnl_sql}  ",title='debug ' )  
		
			
	#---START 11/08/2025 
		if mfilt_profit_share == 1 :
			
			profit_share_sql = f" select b.company,b.year_code,a.gl_account,round(a.share,{mdecimal}) share,c.year_start_date,c.year_end_date \
									from `tabHns Profit Share Item` a \
									left join `tabHns Profit Share` b on a.parent=b.name \
									left join `tabFiscal Year` c on b.year_code = c.name \
									left join `tabHns Trial Balance` d on d.from_date>= c.year_start_date \
									and d.upto_date<=c.year_end_date \
									where d.name = '{mselect_base_trbal}' and d.name is not null and c.year_start_date>='{mfilt_fdat}' \
									and c.year_end_date <= '{mfilt_tdat}'  "
			
			###frappe.msgprint(msg=f" ln-87 = {profit_share_sql}   ",title='debug ' ) 
			profit_share_data = frappe.db.sql(profit_share_sql,as_dict=1); 
			###frappe.msgprint(msg=f" ln-92 = {profit_share_data}   ",title='debug ' ) 
			
			n=0
			m_gpl = pnl_cary_fwd[0]['gross_profit_loss']
			m_pnl_amt = pnl_cary_fwd[0]['pnl_amt']
			
			for row in profit_share_data :
			
				###frappe.msgprint(msg=f" ln-0000 = {m_pnl_amt,row.get('share')}||{row}  ",title='debug ' ) 
				
				m_amt = m_pnl_amt*row.get('share')/100 
				
				m_gpl = m_gpl +'-:-'+row.get('gl_account')
				pnl_cary_fwd.append({'type': 'Pnl', 'gross_profit_loss': m_gpl, 'pnl_amt':m_amt})
				m_gpl = pnl_cary_fwd[0]['gross_profit_loss']
				
			
			###    frappe.msgprint(msg=f" ln-222 = {pnl_cary_fwd}   ",title='debug ' )
	#---END 11/08/2025  
		return pnl_cary_fwd
		
		
	#=--------------------------------------------------------------------------------------------------------------  
	def level_two_dict(left_dict,rite_dict,left_fld='',left_text='',rite_fld='',rite_text='') :
		left_level = []
		rite_level = []

		mn = len(rite_dict) - len(left_dict)
		if len(rite_dict) > len(left_dict)  :
			for row in left_dict :
				if row.get('account1') and left_text not in row.get(left_fld)  :
					left_level.append(row)
				else :
					row.update({'formatter':'bold'})
					mrow = row
					while mn :
						left_level.append({'': 0})
						mn = mn - 1
					left_level.append(mrow)
			left_dict = left_level
		
		#print(left_dict)           
		
		rite_level = []
		if len(left_dict) > len(rite_dict)  :
			mn = len(left_dict) - len(rite_dict)        
			for row in rite_dict :
				if row.get('account2') and  rite_text not in row.get(rite_fld) :                
					rite_level.append(row)
				else :
					row.update({'formatter':'bold'})                
					mrow = row
					while mn :
						rite_level.append({'': 0})
						mn = mn - 1
					rite_level.append(mrow)
			rite_dict = rite_level
		
		return left_dict, rite_dict
		#--- 
		#example:
		#x= level_two_dict(left_cc,rite_ee)
		#print(x[0],x[1])
	#---=======================================================================================  


	#===<<< End of Functions >>>============================================================================================================






	report_name = "Financial Reporting iDashboard - HnsReport"
	site_url= frappe.utils.get_url()
	report_columns = None
	report_data  = None
	report_header = 'Financial Reporting iDashboard - HnsReport'
	chart = None
	report_card_summary = None
	#-------------    





	#columns, data = [], []
	#return columns, data

	#-------------
	#-------------
	mbold_on='<b>' if filters.for_data_export == None else ''       
	mbold_off='</b>' if filters.for_data_export == None else ''   
	h4_on = '<h4>' if filters.for_data_export == None else ''       
	h4_off = '</h4>' if filters.for_data_export == None else ''       
	#--- 
	mreport_header_prefix = '<h3><span style="color:red;">' 
	mreport_header_suffix =   '</h3> </span> <b>'
	#-------------    
	mwhite_on =  '<span style="color: white; background-color :white;">' 
	mwhite_off =  '</span>' 
	#--------
	###mselect_report = filters.select_report
	mtformat_dr_cr = 0 if filters.tformat_dr_cr == None else filters.tformat_dr_cr

	#00
	minclude_ac_with_group = 0 if filters.include_ac_with_group== None else filters.include_ac_with_group
	##00


	#--- 

	if mselect_report ==  'Compare Trial Balance' and mselect_cmp_trbal == '' : 
		frappe.msgprint(msg=f" Please Select the Comparison Trial Balance !!!    ",title='Mandatory Field Not Selected' )                      
	else :
		if mselect_report ==  'Compare Trial Balance' : 
			cmp_company = mbold_on+'Company : '+mselect_cmp_trbal.split('~')[1]+mbold_off
			cmp_period = mbold_on+'Period : '+mselect_cmp_trbal.split('~')[0]+mbold_off
			mcmp_generation_details = frappe.db.get_value("Hns Trial Balance",mselect_cmp_trbal,"tb_generation_details")
			mcmp_generation_on = mbold_on+'Generated On : '+mcmp_generation_details.split('~')[0]+mbold_off
			mcmp_generation_by = mbold_on+'Generated By : '+mcmp_generation_details.split('~')[1]+mbold_off
			cmp_report_header = [{'account':cmp_company}]+[{'account':cmp_period}]+[{'account':mcmp_generation_on}]+[{'account':mcmp_generation_by}]+[{}]
		#--- 
		mshow_anote =  0 if filters.show_anote == None else filters.show_anote
		mshow_misc_cols =  0 if filters.show_misc_cols == None else filters.show_misc_cols
		#---- 
		mshow_voucher_type =  0 if filters.show_voucher_type == None else filters.show_voucher_type
		#---- 
		mshow_separate_grp_subgrp  =  0 if filters.show_separate_grp_subgrp == None else filters.show_separate_grp_subgrp
		mshow_grp_subgrp_summary =  0 if filters.show_grp_subgrp_summary == None else filters.show_grp_subgrp_summary
		#--- 
		mshow_income =  0 if filters.show_income == None else filters.show_income
		mshow_expenses =  0 if filters.show_expenses == None else filters.show_expenses
		mshow_assets =  0 if filters.show_assets == None else filters.show_assets
		mshow_liabilities =  0 if filters.show_liabilities == None else filters.show_liabilities
		#--- 
		mclosing_stock_val = 0
		#---- 
		mshow_opbal =  0 if filters.show_opbal == None else filters.show_opbal
		mselect_compare_mode =  'Closing Balance' if filters.select_compare_mode == None else filters.select_compare_mode
		mshow_compact =  0  if filters.show_compact == None else filters.show_compact
		#--------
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
		
		#=============   pick trial balance header info 
		sql = f"select company,from_date,upto_date,period_code from `tabHns Trial Balance` where name = '{mselect_base_trbal}' "
		trbal_hdr_data = frappe.db.sql(sql, as_dict=True);
		for row in trbal_hdr_data : 
			mfilt_company = row.get('company')
			mfilt_period = row.get('period_code')
			mfilt_fdat = row.get('from_date')
			mfilt_tdat = row.get('upto_date')
			break 
		#-------
		#==========================================================================================================================
		if mselect_report ==  'Trial Balance' : 
			mfrom = "  FROM `tabHns Trial Balance Detail` as t "
			mjoin = " left join tabAccount as account on t.account=account.name  "
			#-------
			where1 = f"  t.parent = '{mselect_base_trbal}' "
			where2 = ""
			order_by = f" order by account.root_type, account.parent_account "
			sql_det = f"select account.root_type,account.parent_account,account.account_name as account, \
								round(t.opening_dr_bal,{mdecimal}) opening_dr_bal,round(t.opening_cr_bal,{mdecimal}) opening_cr_bal, \
								round(t.period_dr_tot,{mdecimal}) period_dr_tot,round(t.period_cr_tot,{mdecimal}) period_cr_tot,\
								round(t.closing_dr_bal,{mdecimal}) closing_dr_bal,round(t.closing_cr_bal,{mdecimal}) closing_cr_bal \
						{mfrom} {mjoin} where {where1} {where_root_filter} {order_by} "
		
			det_data = frappe.db.sql(sql_det, as_dict=True);
			report_data = det_data
			
			#------------- to compute & update the opeining & closing balances 

			for row in report_data : 
				### START New Development 20/09/2024  ============================================================
				ledger_rep_name = 'General Ledger - HnsReport'
				ledger_url=f"{site_url}/app/query-report/{ledger_rep_name}"
				mstd='Standard'
				msyn='Yes'
				maccount=row.get('account')+' - '+frappe.db.get_value('Company',mfilt_company,'abbr')
				mled_url=f" {ledger_url}?filt_company={mfilt_company}&filt_doctype=Account&account={maccount}&filt_fdat={mfilt_fdat}&filt_tdat={mfilt_tdat}&filt_repo_type={mstd}&ledger_summary=No"
				ref_link = f'<h5><a href= "{mled_url}"   target= "_blank"  ><u>Ledger</u></a></h5> ' 

				### END New Development 20/09/2024  ==============================================================








				cparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				copening_dr_bal = 0 if row.get('opening_dr_bal') == None else row.get('opening_dr_bal')
				copening_cr_bal = 0 if row.get('opening_cr_bal') == None else row.get('opening_cr_bal')
				cclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
				cclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
				copening_bal = copening_dr_bal-copening_cr_bal
				cclosing_bal = cclosing_dr_bal-cclosing_cr_bal
				copn_crdr = 'Cr' if copening_bal <0 else 'Dr'
				ccl_crdr = 'Cr' if cclosing_bal <0 else 'Dr'
				#--- 
				row.update({'parent_account':hns.hns_mn(cparent_account,'Account'),'opening_bal':abs(copening_bal),'closing_bal':abs(cclosing_bal),'opn_crdr':copn_crdr,'cl_crdr':ccl_crdr,'ref_link':ref_link})
			#-------- 
			
			grp_subgrp_option = ''  if mshow_grp_subgrp_summary == 1 else ''
			merged_separate = 'merged' if mshow_separate_grp_subgrp == 0 else 'separate'
			merged_separate = merged_separate+grp_subgrp_option

			###parameters = f"{merged_separate},root_type,parent_account,account,opening_bal,closing_bal"
			parameters = f"{merged_separate},root_type,parent_account,account,opening_bal,closing_bal,opening_dr_bal,opening_cr_bal,closing_dr_bal,closing_cr_bal,period_dr_tot,period_cr_tot"
						
			report_data = hns.hns_report_grp_subgrp(report_data,parameters)

		#==========================================================================================================================
		if mselect_report ==  'Compare Trial Balance' : 
			mfrom = "  FROM `tabHns Trial Balance Detail` as t "
			mjoin = " left join tabAccount as account on t.account=account.name  "
			#-------
			where_base = f"  t.parent = '{mselect_base_trbal}' "
			where_cmp = f"  t.parent = '{mselect_cmp_trbal}' "
			order_by = f" order by account.root_type, account.parent_account "
			sql_base_det = f"select account.root_type,account.parent_account,account.account_name as account, \
								round(t.opening_dr_bal,{mdecimal}) opening_dr_bal,round(t.opening_cr_bal,{mdecimal}) opening_cr_bal, \
								round(t.period_dr_tot,{mdecimal}) period_dr_tot,round(t.period_cr_tot,{mdecimal}) period_cr_tot,\
								round(t.closing_dr_bal,{mdecimal}) closing_dr_bal,round(t.closing_cr_bal,{mdecimal}) closing_cr_bal \
						{mfrom} {mjoin} where {where_base} {where_root_filter} {order_by} "
			sql_cmp_det = f"select account.root_type,account.parent_account,account.account_name as account, \
								round(t.opening_dr_bal,{mdecimal}) opening_dr_bal,round(t.opening_cr_bal,{mdecimal}) opening_cr_bal, \
								round(t.period_dr_tot,{mdecimal}) period_dr_tot,round(t.period_cr_tot,{mdecimal}) period_cr_tot,\
								round(t.closing_dr_bal,{mdecimal}) closing_dr_bal,round(t.closing_cr_bal,{mdecimal}) closing_cr_bal \
						{mfrom} {mjoin} where {where_cmp} {where_root_filter} {order_by} "
		
			base_det_data = frappe.db.sql(sql_base_det, as_dict=True);
			cmp_det_data = frappe.db.sql(sql_cmp_det, as_dict=True);
						
			#---------------------  to compute & update the opeining & closing balances 
			base_report_data = base_det_data
			for row in base_report_data : 
				cparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				copening_dr_bal = 0 if row.get('opening_dr_bal') == None else row.get('opening_dr_bal')
				copening_cr_bal = 0 if row.get('opening_cr_bal') == None else row.get('opening_cr_bal')
				cclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
				cclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
				#
				cperiod_dr_tot = 0 if row.get('period_dr_tot') == None else row.get('period_dr_tot')
				cperiod_cr_tot = 0 if row.get('period_cr_tot') == None else row.get('period_cr_tot')
				cperiod_tot = cperiod_dr_tot-cperiod_cr_tot
				#
				copening_bal = copening_dr_bal-copening_cr_bal
				cclosing_bal = cclosing_dr_bal-cclosing_cr_bal
				copn_crdr = 'Cr' if copening_bal <0 else 'Dr'
				ccl_crdr = 'Cr' if cclosing_bal <0 else 'Dr'
				#--- 
				row.update({'parent_account':hns.hns_mn(cparent_account,'Account'),'opening_bal':abs(copening_bal),'closing_bal':abs(cclosing_bal),'opn_crdr':copn_crdr,'cl_crdr':ccl_crdr,'period_tot':cperiod_tot})
			#-----------   to compute & update the opeining & closing balances 
			cmp_report_data = cmp_det_data
			for row in cmp_report_data : 
				cparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				copening_dr_bal = 0 if row.get('opening_dr_bal') == None else row.get('opening_dr_bal')
				copening_cr_bal = 0 if row.get('opening_cr_bal') == None else row.get('opening_cr_bal')
				cclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
				cclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
				#
				cperiod_dr_tot = 0 if row.get('period_dr_tot') == None else row.get('period_dr_tot')
				cperiod_cr_tot = 0 if row.get('period_cr_tot') == None else row.get('period_cr_tot')
				cperiod_tot = cperiod_dr_tot-cperiod_cr_tot
				#
				copening_bal = copening_dr_bal-copening_cr_bal
				cclosing_bal = cclosing_dr_bal-cclosing_cr_bal
				copn_crdr = 'Cr' if copening_bal <0 else 'Dr'
				ccl_crdr = 'Cr' if cclosing_bal <0 else 'Dr'
				#--- 
				row.update({'parent_account':hns.hns_mn(cparent_account,'Account'),'opening_bal':abs(copening_bal),'closing_bal':abs(cclosing_bal),'opn_crdr':copn_crdr,'cl_crdr':ccl_crdr,'period_tot':cperiod_tot})
			#-------- 
			grp_subgrp_option = ''  if mshow_grp_subgrp_summary == 1 else ''
			merged_separate = 'merged'  
			###parameters = f"{merged_separate},root_type,parent_account,account,opening_bal,closing_bal"
			parameters = f"{merged_separate},root_type,parent_account,account,opening_bal,closing_bal,opening_dr_bal,opening_cr_bal,closing_dr_bal,closing_cr_bal,period_dr_tot,period_cr_tot"
			#---- 

			base_report_data = hns.hns_report_grp_subgrp(base_report_data,parameters)
			cmp_report_data = hns.hns_report_grp_subgrp(cmp_report_data,parameters)
			#---- 
			base_report_data = base_report_header+base_report_data
			cmp_report_data = cmp_report_header+cmp_report_data
			#-------- 
			if mselect_compare_mode == 'Closing Balance' : 
				fld_list = 'account,closing_bal'
			elif mselect_compare_mode == 'Period Net Amount' : 
				fld_list = 'account,period_tot'
			
			new_report_data = hns.hns_join_dict(base_report_data,cmp_report_data,fld_list,fld_list)
			report_data = new_report_data
		
		
		#=========================================================
		if mselect_report ==  'Trial Balance with Gross/Net Profit' : 
			#==========================================================================================================================
			# With Additional Columns for Sub Type : Gross / Net Profit 
			#==========================================================================================================================         
			
			#mfrom = "  FROM `tabHns Trial Balance Detail` as t "
			mfrom = "  FROM `tabHns Trial Balance Detail` as t left join `tabHns Trial Balance` t1 on t.parent=t1.name"

			mjoin = " left join tabAccount as account on t.account=account.name  "
			#-------
			where1 = f"  t.parent = '{mselect_base_trbal}' "
			where2 = ""
			order_by = f" order by account.root_type,account.custom_hns_report_sub_type, account.parent_account "
			sql_det = f"select account.root_type,account.parent_account,custom_hns_report_sub_type,account.account_name as account, \
								round(t.opening_dr_bal,{mdecimal}) opening_dr_bal,round(t.opening_cr_bal,{mdecimal}) opening_cr_bal, \
								round(t.period_dr_tot,{mdecimal}) period_dr_tot,round(t.period_cr_tot,{mdecimal}) period_cr_tot,\
								round(t.closing_dr_bal,{mdecimal}) closing_dr_bal,round(t.closing_cr_bal,{mdecimal}) closing_cr_bal \
						{mfrom} {mjoin} where {where1} {where_root_filter} {order_by} "
		
			det_data = frappe.db.sql(sql_det, as_dict=True);
			report_data = det_data
			for row in report_data : 
				cparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				copening_dr_bal = 0 if row.get('opening_dr_bal') == None else row.get('opening_dr_bal')
				copening_cr_bal = 0 if row.get('opening_cr_bal') == None else row.get('opening_cr_bal')
				cclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
				cclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
				copening_bal = copening_dr_bal-copening_cr_bal
				cclosing_bal = cclosing_dr_bal-cclosing_cr_bal
				copn_crdr = 'Cr' if copening_bal <0 else 'Dr'
				ccl_crdr = 'Cr' if cclosing_bal <0 else 'Dr'
				#--- 
				row.update({'parent_account':hns.hns_mn(cparent_account,'Account'),'opening_bal':abs(copening_bal),'closing_bal':abs(cclosing_bal),'opn_crdr':copn_crdr,'cl_crdr':ccl_crdr})
			#-------- 
			grp_subgrp_option = ''  if mshow_grp_subgrp_summary == 1 else ''
			merged_separate = 'merged' if mshow_separate_grp_subgrp == 0 else 'separate'
			merged_separate = merged_separate+grp_subgrp_option
			#parameters = f"{merged_separate},root_type,parent_account,account,opening_bal,closing_bal"
			parameters = f"{merged_separate},root_type,parent_account,account,opening_bal,closing_bal,opening_dr_bal,opening_cr_bal,closing_dr_bal,closing_cr_bal,period_dr_tot,period_cr_tot"
			report_data = hns.hns_report_grp_subgrp(report_data,parameters)
			
		#==========================================================================================================================
		elif mselect_report == 'Pnl & Balance Sheet' : 

			#mfrom = f"  FROM `tabHns Trial Balance Detail` as t "
			mfrom = f"  FROM `tabHns Trial Balance Detail` as t join `tabHns Trial Balance` t1 on t.parent=t1.name "

			mjoin = f"  join `tabAccount` as account  on  t.account  = account.name and t.parent = '{mselect_base_trbal}'     "
			#-------
			where1 = f" account.company = '{mfilt_company}'  "
			where2 = ""
			order_by = f" order by account.root_type, account.parent_account "
			#------------
			op_profit = 0
			cl_profit = 0
			#--- 
			op_income = 0
			cl_income = 0 
			op_exp = 0    
			cl_exp = 0   
			#--- 
			op_asset = 0
			cl_asset = 0 
			op_liab = 0
			cl_liab = 0 
			#---- 
			inc_hdr = []
			exp_hdr = []
			asset_hdr = []
			liab_hdr = []
			#------------
			where_root_types = f" and account.root_type  = 'Expense'  "

			sql_summ = f"select account.root_type,account.parent_account,closing_stock_value, \
								round(sum(t.opening_dr_bal),{mdecimal}) as opening_dr_bal,round(sum(t.opening_cr_bal),{mdecimal}) as opening_cr_bal,\
								round(sum(t.period_dr_tot),{mdecimal}) as period_dr_tot,round(sum(t.period_cr_tot),{mdecimal}) as period_cr_tot,\
								round(sum(t.closing_dr_bal),{mdecimal}) as closing_dr_bal,round(sum(t.closing_cr_bal),{mdecimal}) as closing_cr_bal \
						{mfrom} {mjoin} where {where1}   {where_root_types}  group by account.root_type,parent_account order by account.root_type,parent_account "
			exp_data = frappe.db.sql(sql_summ, as_dict=True);
			#---- 
			where_root_types = f" and account.root_type  = 'Income'  "
			sql_summ = f"select account.root_type,account.parent_account,closing_stock_value, \
								round(sum(t.opening_dr_bal),{mdecimal}) as opening_dr_bal,round(sum(t.opening_cr_bal),{mdecimal}) as opening_cr_bal,\
								round(sum(t.period_dr_tot),{mdecimal}) as period_dr_tot,round(sum(t.period_cr_tot),{mdecimal}) as period_cr_tot,\
								round(sum(t.closing_dr_bal),{mdecimal}) as closing_dr_bal,round(sum(t.closing_cr_bal),{mdecimal}) as closing_cr_bal \
						{mfrom} {mjoin} where {where1}   {where_root_types}  group by account.root_type,parent_account order by account.root_type,parent_account "
			inc_data = frappe.db.sql(sql_summ, as_dict=True);
			#---- 
			where_root_types = f" and account.root_type  = 'Asset'  "
			sql_summ = f"select account.root_type,account.parent_account,closing_stock_value, \
								round(sum(t.opening_dr_bal),{mdecimal}) as opening_dr_bal,round(sum(t.opening_cr_bal),{mdecimal}) as opening_cr_bal,\
								round(sum(t.period_dr_tot),{mdecimal}) as period_dr_tot,round(sum(t.period_cr_tot),{mdecimal}) as period_cr_tot,\
								round(sum(t.closing_dr_bal),{mdecimal}) as closing_dr_bal,round(sum(t.closing_cr_bal),{mdecimal}) as closing_cr_bal \
						{mfrom} {mjoin} where {where1}   {where_root_types}  group by account.root_type,parent_account order by account.root_type,parent_account "
			asset_data = frappe.db.sql(sql_summ, as_dict=True);
			#---- 
			where_root_types = f" and account.root_type  = 'Liability'  "
			sql_summ = f"select account.root_type,account.parent_account,closing_stock_value, \
								round(sum(t.opening_dr_bal),{mdecimal}) as opening_dr_bal,round(sum(t.opening_cr_bal),{mdecimal}) as opening_cr_bal,\
								round(sum(t.period_dr_tot),{mdecimal}) as period_dr_tot,round(sum(t.period_cr_tot),{mdecimal}) as period_cr_tot,\
								round(sum(t.closing_dr_bal),{mdecimal}) as closing_dr_bal,round(sum(t.closing_cr_bal),{mdecimal}) as closing_cr_bal \
						{mfrom} {mjoin} where {where1}   {where_root_types}  group by account.root_type,parent_account order by account.root_type,parent_account "
			liab_data = frappe.db.sql(sql_summ, as_dict=True);
		
			#----- 
			inc_hdr.append({'parent_account':mbold_on+'INCOME '+mbold_off})
			for row in inc_data : 
				cparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				copening_dr_bal = 0 if row.get('opening_dr_bal') == None else row.get('opening_dr_bal')
				copening_cr_bal = 0 if row.get('opening_cr_bal') == None else row.get('opening_cr_bal')
				cclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
				cclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
				copening_bal = copening_dr_bal-copening_cr_bal
				cclosing_bal = cclosing_dr_bal-cclosing_cr_bal
				copn_crdr = 'Cr' if copening_bal <0 else 'Dr'
				ccl_crdr = 'Cr' if cclosing_bal <0 else 'Dr'
				op_income = op_income+copening_bal
				cl_income = cl_income+cclosing_bal
				row.update({'parent_account':hns.hns_mn(cparent_account,'Account'),'opening_bal':abs(copening_bal),'closing_bal':abs(cclosing_bal),'opn_crdr':copn_crdr,'cl_crdr':ccl_crdr})
			#---- 
			ccl_crdr = 'Dr' if mclosing_stock_val <0 else 'Cr'
			#inc_data.append({'parent_account':'Closing Stock Value ','closing_bal':abs(mclosing_stock_val),'cl_crdr':ccl_crdr})
			#----
			#cl_income = cl_income+(-1)*mclosing_stock_val


			###frappe.msgprint(msg=f" ln-0000-0 = {inc_data}   ",title='debug ' )
			for row in inc_data :
				if row.get('closing_stock_value') :
					mclosing_stock_val = row.get('closing_stock_value')
			if mclosing_stock_val :
				ccl_crdr = 'Dr' if float(mclosing_stock_val) <0 else 'Cr'
				mclosing_stock_val = abs(float(mclosing_stock_val))
				inc_data.append({'parent_account':'Closing Stock Value ','closing_bal':mclosing_stock_val,'cl_crdr':ccl_crdr})
			#----
				cl_income = cl_income+(-1)*mclosing_stock_val


			ccl_crdr = 'Cr' if cl_income <0 else 'Dr'
			cop_crdr = 'Cr' if op_income <0 else 'Dr'
			inc_data.append({'parent_account':mbold_on+'Total Income =>'+mbold_off,'opening_bal':abs(op_income),'closing_bal':abs(cl_income),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			#-------------- 
			exp_hdr.append({'parent_account':mbold_on+'EXPENSES '+mbold_off})
			for row in exp_data : 
				cparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				copening_dr_bal = 0 if row.get('opening_dr_bal') == None else row.get('opening_dr_bal')
				copening_cr_bal = 0 if row.get('opening_cr_bal') == None else row.get('opening_cr_bal')
				cclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
				cclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
				copening_bal = copening_dr_bal-copening_cr_bal
				cclosing_bal = cclosing_dr_bal-cclosing_cr_bal
				copn_crdr = 'Cr' if copening_bal <0 else 'Dr'
				ccl_crdr = 'Cr' if cclosing_bal <0 else 'Dr'
				op_exp = op_exp+copening_bal
				cl_exp = cl_exp+cclosing_bal
				row.update({'parent_account':hns.hns_mn(cparent_account,'Account'),'opening_bal':abs(copening_bal),'closing_bal':abs(cclosing_bal),'opn_crdr':copn_crdr,'cl_crdr':ccl_crdr})
			#----
			ccl_crdr = 'Cr' if cl_exp <0 else 'Dr'
			cop_crdr = 'Cr' if op_exp <0 else 'Dr'
			exp_data.append({'parent_account':mbold_on+'Total Expenses =>'+mbold_off,'opening_bal':abs(op_exp),'closing_bal':abs(cl_exp),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			#-- 
			cl_profit = cl_income+cl_exp
			op_profit = op_income+op_exp
			pnl_rmk = 'Net Profit' if cl_profit<0 else 'Net Loss' 
			#pnl_rmk = mbold_on+'Net Profit '+mbold_off 
			ccl_crdr = 'Dr' if cl_profit <0 else 'Cr'
			cop_crdr = 'Dr' if op_profit <0 else 'Cr'
			exp_data.append({'parent_account':pnl_rmk,'closing_bal':abs(cl_profit),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			exp_data.append({'parent_account':mbold_on+'Total =>'+mbold_off,'closing_bal':abs(cl_exp+(-1)*cl_profit),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
		
		
			#----- 
			asset_hdr.append({'parent_account':mbold_on+'ASSETS '+mbold_off})
			for row in asset_data : 
				cparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				copening_dr_bal = 0 if row.get('opening_dr_bal') == None else row.get('opening_dr_bal')
				copening_cr_bal = 0 if row.get('opening_cr_bal') == None else row.get('opening_cr_bal')
				cclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
				cclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
				copening_bal = copening_dr_bal-copening_cr_bal
				cclosing_bal = cclosing_dr_bal-cclosing_cr_bal
				copn_crdr = 'Cr' if copening_bal <0 else 'Dr'
				ccl_crdr = 'Cr' if cclosing_bal <0 else 'Dr'
				op_asset = op_asset+copening_bal
				cl_asset = cl_asset+cclosing_bal
				row.update({'parent_account':hns.hns_mn(cparent_account,'Account'),'opening_bal':abs(copening_bal),'closing_bal':abs(cclosing_bal),'opn_crdr':copn_crdr,'cl_crdr':ccl_crdr})
			#---- 
			#ccl_crdr = 'Dr' if mclosing_stock_val >0 else 'Cr'
			#asset_data.append({'parent_account':'Closing Stock Value ','closing_bal':abs(mclosing_stock_val),'cl_crdr':ccl_crdr})
			#---- 
			#cl_asset = cl_asset+mclosing_stock_val
		#---- 

			for row in asset_data :
				if row.get('closing_stock_value') :
					mclosing_stock_val = row.get('closing_stock_value')
			

   	
			if mclosing_stock_val :        
				ccl_crdr = 'Dr' if float(mclosing_stock_val) >0 else 'Cr'
				mclosing_stock_val = abs(float(mclosing_stock_val))
				asset_data.append({'parent_account':'Closing Stock Value ','closing_bal':mclosing_stock_val,'cl_crdr':ccl_crdr})

				
			#---- 
				cl_asset = cl_asset+mclosing_stock_val      

			ccl_crdr = 'Cr' if cl_asset <0 else 'Dr'
			cop_crdr = 'Cr' if op_asset <0 else 'Dr'
			asset_data.append({'parent_account':mbold_on+'Total =>'+mbold_off,'opening_bal':abs(op_asset),'closing_bal':abs(cl_asset),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
		
				
			#----- 
			liab_hdr.append({'parent_account':mbold_on+'LIABILITIES '+mbold_off})
			for row in liab_data : 
				cparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				copening_dr_bal = 0 if row.get('opening_dr_bal') == None else row.get('opening_dr_bal')
				copening_cr_bal = 0 if row.get('opening_cr_bal') == None else row.get('opening_cr_bal')
				cclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
				cclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
				copening_bal = copening_dr_bal-copening_cr_bal
				cclosing_bal = cclosing_dr_bal-cclosing_cr_bal
				copn_crdr = 'Cr' if copening_bal <0 else 'Dr'
				ccl_crdr = 'Cr' if cclosing_bal <0 else 'Dr'
				op_liab = op_liab+copening_bal
				cl_liab = cl_liab+cclosing_bal
				row.update({'parent_account':hns.hns_mn(cparent_account,'Account'),'opening_bal':abs(copening_bal),'closing_bal':abs(cclosing_bal),'opn_crdr':copn_crdr,'cl_crdr':ccl_crdr})
			#--------------------- 
			ccl_crdr = 'Cr' if cl_profit <0 else 'Dr'
			cop_crdr = 'Cr' if op_profit <0 else 'Dr'
			liab_data.append({'parent_account':'Net Profit C/F','opening_bal':abs(op_profit),'closing_bal':abs(cl_profit),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			#---- 
			cl_liab = cl_liab+cl_profit
			ccl_crdr = 'Cr' if cl_liab <0 else 'Dr'
			cop_crdr = 'Cr' if op_liab <0 else 'Dr'
			liab_data.append({'parent_account':mbold_on+'Total =>'+mbold_off,'opening_bal':abs(op_liab),'closing_bal':abs(cl_liab),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			#------
			fdat_fmt = hns.hns_date_2_fmtdate(mfilt_fdat,mode='ddmmmyy') 
			tdat_fmt = hns.hns_date_2_fmtdate(mfilt_tdat,mode='ddmmmyy') 
			#------
			pnl_hdr = [{'parent_account':h4_on+f'Profit & Loss Statement '+h4_off}]
			pnl_hdr = pnl_hdr+[{'parent_account':mbold_on+f'For the period  : {fdat_fmt} to {tdat_fmt}'+mbold_off}]
			bs_hdr = [{'parent_account':h4_on+f'Balance Sheet '+h4_off}]
			bs_hdr = bs_hdr+[{'parent_account':mbold_on+f'As on  : {tdat_fmt}'+mbold_off}]
			#------
			blank_line = [{}]
			report_data = pnl_hdr+blank_line+inc_hdr+inc_data+blank_line+exp_hdr+exp_data+\
						blank_line+bs_hdr+blank_line+asset_hdr+asset_data +blank_line+liab_hdr+liab_data  #------ +asset_data+liab_data
		#==========================================================================================================================





		#==========================================================================================================================
		### START T FORMAT ========================================================================================
		#elif mselect_report == 'T Format Balance Sheet' :
		###  ========================================================================================





		### START New Development 16/08/2024 ========================================================================================
		elif mselect_report == 'T Format PnL and Balance Sheet' or mselect_report == 'T Format Balance Sheet'  or mselect_report == 'T Format PnL' or mselect_report == 'T Format Trading' or mselect_report == 'T Format Trading and PnL' :
			
			#mfrom = f"  FROM `tabHns Trial Balance Detail` as t "
			mfrom = f"  FROM `tabHns Trial Balance Detail` as t join `tabHns Trial Balance` t1 on t.parent=t1.name "

			mjoin = f"  join `tabAccount` as account  on  t.account  = account.name and t.parent = '{mselect_base_trbal}'     "
			#-------
			where1 = f" account.company = '{mfilt_company}'  "
			where2 = ""
			order_by = f" order by account.root_type, account.parent_account "
			#------------
			op_profit = 0
			cl_profit = 0
			#--- 
			op_income = 0
			cl_income = 0 
			op_exp = 0    
			cl_exp = 0   
			#--- 
			op_asset = 0
			cl_asset = 0 
			op_liab = 0
			cl_liab = 0 
			#---- 
			inc_hdr = []
			exp_hdr = []
			asset_hdr = []
			liab_hdr = []

	#--- 23/04/2025 : =============================================================================================
			
			if mselect_report == 'T Format Trading and PnL' :
				where_root_types = f" and account.root_type  = 'Expense'  "
				mjoin_trad_grgp = f" join `tabAccount` as grp_ac on account.parent_account = grp_ac.name "          

				#---START 27/07/2026
				#sql_summ = f"select concat(account.root_type,' - ',(case when account.custom_hns_report_sub_type is not null then account.custom_hns_report_sub_type  else ifnull(grp_ac.custom_hns_report_sub_type,'Net Profit')  end ) ) root_type, \
				sql_summ = f"select CONCAT(account.root_type, ' - ', \
					CASE WHEN account.custom_hns_report_sub_type !='' and account.custom_hns_report_sub_type is not null \
							THEN account.custom_hns_report_sub_type else \
						(case WHEN grp_ac.custom_hns_report_sub_type is null or grp_ac.custom_hns_report_sub_type = '' \
							THEN 'Net Profit' else grp_ac.custom_hns_report_sub_type end)  END) AS root_type,  \
					account.parent_account,closing_stock_value,\
							(case when '{minclude_ac_with_group}'=1 then t.account else '' end) account, \
									round(sum(t.opening_dr_bal),{mdecimal}) as opening_dr_bal,round(sum(t.opening_cr_bal),{mdecimal}) as opening_cr_bal,\
								round(sum(t.period_dr_tot),{mdecimal}) as period_dr_tot,round(sum(t.period_cr_tot),{mdecimal}) as period_cr_tot,\
								round(sum(t.closing_dr_bal),{mdecimal}) as closing_dr_bal,round(sum(t.closing_cr_bal),{mdecimal}) as closing_cr_bal \
							{mfrom} {mjoin} {mjoin_trad_grgp} where {where1}   {where_root_types} \
							group by account.root_type,parent_account,\
							(case when '{minclude_ac_with_group}'=1 then t.account else '' end) \
							having abs(sum(t.closing_cr_bal))+abs(sum(t.closing_dr_bal))>0 \
							order by account.root_type,parent_account,account "
				exp_data = frappe.db.sql(sql_summ, as_dict=True);
				
				###     frappe.msgprint(msg=f" ln 850 = {exp_data}    ",title='debug ' )
				
				
				#---- 
				where_root_types = f" and account.root_type  = 'Income'  "
				sql_summ = f"select CONCAT(account.root_type, ' - ', \
					CASE WHEN account.custom_hns_report_sub_type !='' and account.custom_hns_report_sub_type is not null \
							THEN account.custom_hns_report_sub_type else \
						(case WHEN grp_ac.custom_hns_report_sub_type is null or grp_ac.custom_hns_report_sub_type = '' \
							THEN 'Net Profit' else grp_ac.custom_hns_report_sub_type end)  END) AS root_type,  \
							account.parent_account,closing_stock_value,\
							(case when '{minclude_ac_with_group}'=1 then t.account else '' end) account, \
								round(sum(t.opening_dr_bal),{mdecimal}) as opening_dr_bal,round(sum(t.opening_cr_bal),{mdecimal}) as opening_cr_bal,\
								round(sum(t.period_dr_tot),{mdecimal}) as period_dr_tot,round(sum(t.period_cr_tot),{mdecimal}) as period_cr_tot,\
								round(sum(t.closing_dr_bal),{mdecimal}) as closing_dr_bal,round(sum(t.closing_cr_bal),{mdecimal}) as closing_cr_bal \
							{mfrom} {mjoin} {mjoin_trad_grgp} where {where1} {where_root_types}  \
							group by account.root_type,parent_account,\
							(case when '{minclude_ac_with_group}'=1 then t.account else '' end) \
							having abs(sum(t.closing_cr_bal))+abs(sum(t.closing_dr_bal))>0  \
							order by account.root_type,parent_account,account "
				inc_data = frappe.db.sql(sql_summ, as_dict=True);
	#---
				### OK :frappe.msgprint(msg=f" ln 886 = {sql_summ}    ",title='debug ' )
				
				#===END 27/07/2026
				
				
				# START Closing Stock value in PnL==========================================================================================
				if mselect_report ==  'T Format Trading and PnL'  :
					for row in inc_data :
						if row.get('closing_stock_value') :
							mclosing_stock_val = row.get('closing_stock_value')
					if mclosing_stock_val :
						ccl_crdr = 'Dr' if float(mclosing_stock_val) <0 else 'Cr'
						mclosing_stock_val = abs(float(mclosing_stock_val))
						
						inc_data.append({'parent_account':'Closing Stock Value ','closing_cr_bal':mclosing_stock_val,'root_type':'Income','account':'Closing Stock Value '})                     
					#----
						cl_income = cl_income+(-1)*mclosing_stock_val           
							
			#  END Closing Stock value in PnL ==========================================================================================
				###     frappe.msgprint(msg=f" ln-865-inc_data =  {exp_data} || {inc_data} ",title='debug ' )    
					
				
	#---
			else :
				inc_data=[]
				exp_data=[]

			###             frappe.msgprint(msg=f" ln-813 = {inc_data}   ",title='debug ' )     
	#---=========================================================================================================



			if mselect_report == 'T Format PnL and Balance Sheet' or mselect_report == 'T Format Balance Sheet' or mselect_report == 'T Format PnL' :
				where_root_types = f" and account.root_type  = 'Expense'  "
				mjoin_trad_grgp = f" join `tabAccount` as grp_ac on account.parent_account = grp_ac.name "          
				sql_summ = f"select account.root_type,account.parent_account,closing_stock_value,\
							(case when '{minclude_ac_with_group}'=1 then t.account else '' end) account, \
								round(sum(t.opening_dr_bal),{mdecimal}) as opening_dr_bal,round(sum(t.opening_cr_bal),{mdecimal}) as opening_cr_bal,\
								round(sum(t.period_dr_tot),{mdecimal}) as period_dr_tot,round(sum(t.period_cr_tot),{mdecimal}) as period_cr_tot,\
								round(sum(t.closing_dr_bal),{mdecimal}) as closing_dr_bal,round(sum(t.closing_cr_bal),{mdecimal}) as closing_cr_bal \
							{mfrom} {mjoin} {mjoin_trad_grgp} where {where1}   {where_root_types} and \
							grp_ac.report_type = 'Profit and Loss' and  ifnull(grp_ac.custom_hns_report_sub_type,'') != 'Gross Profit'  \
							and ifnull(account.custom_hns_report_sub_type,'') != 'Gross Profit' \
							group by account.root_type,parent_account,\
							(case when '{minclude_ac_with_group}'=1 then t.account else '' end) \
							having abs(sum(t.closing_cr_bal))+abs(sum(t.closing_dr_bal))>0 \
							order by account.root_type,parent_account,account "
				exp_data = frappe.db.sql(sql_summ, as_dict=True);
				###frappe.msgprint(msg=f" ln-625 = {sql_summ}   ",title='debug ' )              
				#---- 
				where_root_types = f" and account.root_type  = 'Income'  "
				sql_summ = f"select account.root_type,account.parent_account,closing_stock_value,\
							(case when '{minclude_ac_with_group}'=1 then t.account else '' end) account, \
								round(sum(t.opening_dr_bal),{mdecimal}) as opening_dr_bal,round(sum(t.opening_cr_bal),{mdecimal}) as opening_cr_bal,\
								round(sum(t.period_dr_tot),{mdecimal}) as period_dr_tot,round(sum(t.period_cr_tot),{mdecimal}) as period_cr_tot,\
								round(sum(t.closing_dr_bal),{mdecimal}) as closing_dr_bal,round(sum(t.closing_cr_bal),{mdecimal}) as closing_cr_bal \
							{mfrom} {mjoin} {mjoin_trad_grgp} where {where1}   {where_root_types} and \
							grp_ac.report_type = 'Profit and Loss' and  ifnull(grp_ac.custom_hns_report_sub_type,'') != 'Gross Profit' \
							and ifnull(account.custom_hns_report_sub_type,'') != 'Gross Profit' \
							group by account.root_type,parent_account,\
							(case when '{minclude_ac_with_group}'=1 then t.account else '' end) \
							having abs(sum(t.closing_cr_bal))+abs(sum(t.closing_dr_bal))>0  \
							order by account.root_type,parent_account,account "
				inc_data = frappe.db.sql(sql_summ, as_dict=True);
			elif mselect_report != 'T Format Trading and PnL':
				inc_data=[]
				exp_data=[]

			###       frappe.msgprint(msg=f" ln-914 = {inc_data}||{exp_data}   ",title='debug ' )      
			
			
			
			
			
			
			
			
			
			

			
	#--------------------------------------------------------------------------------------------------------------------------    
			#--- START Patch 28/06/2026 ------------------------------------------------------------------
			if mtformat_dr_cr == 1  :
				exp_data_x = []
				inc_data_x = []

				for row in exp_data :
					if row.get('closing_cr_bal') and row.get('closing_cr_bal') > 0 :
						exp_data_x.append(row)
					else :
						inc_data_x.append(row)
				for row in inc_data :
					if row.get('closing_cr_bal')and row.get('closing_cr_bal') > 0 :
						exp_data_x.append(row)
					else :
						inc_data_x.append(row)                    
				
				exp_data = exp_data_x
				inc_data = inc_data_x

			#frappe.msgprint(msg=f" ln-980 = dr - Left | liab_data => {exp_data}  ",title='debug ' )
			#frappe.msgprint(msg=f" ln-981 = cr - Right | asset_data =>{inc_data}  ",title='debug ' )            
			
			#=== END =====================================================================================
	#========================================================================================================================





			
		
			
			
			
			#--- START 03/09/2025 account sorting prefix ==========================================================================================
			if mselect_report == "T Format PnL":
				for row in exp_data :
					mac_code = row.get('account')
					mac_name = frappe.db.get_value('Account',{'name':mac_code,'is_group':0},'account_name')
					
					if mac_name :
						row.update({'account':mac_name})
					
					if row.get('parent_account') and 'Total =>' not in row.get('parent_account'):
						macg = row.get('parent_account')
						mprefix = frappe.db.get_value('Account',{'name':macg,'is_group':1,'company':filters.filt_company},'custom_sort_order')


	#---New Start 06/05/2026 
						
						mac_ = row.get('account')
						if mac_ :
							mprefix_ac = frappe.db.get_value('Account',{'name':mac_code,'is_group':0,'company':filters.filt_company},'custom_sort_order')
							if mprefix_ac :
								mac_ = mprefix_ac + '~' + mac_
							else :
								mac_ = '89' + '~' + mac_
						row.update({'account':mac_})
						
	#===New End                    


						### frappe.msgprint(msg=f" ln-9999 = {macg,row.get('parent_account'),mprefix,base_company}||{row}    ",title='debug ' ) 
						if mprefix == None and  'Closing Stock Value' in row.get('parent_account'):
							mprefix = '99'
						if mprefix == None and  'Closing Stock Value' not in row.get('parent_account'):
							mprefix = '89'
							

						macg = mprefix + '~' + macg
						row.update({'parent_account':macg})
						
						#   frappe.msgprint(msg=f" ln-972 = {row}   ",title='debug ' )
				#---START:28/06/2026        
				if mtformat_dr_cr == 1 :
					exp_data_a =  sorted(exp_data, key=lambda x: (x['parent_account'],x['account']), reverse=False)
				else :
					exp_data_a =  sorted(exp_data, key=lambda x: (x['root_type'],x['parent_account'],x['account']), reverse=False)
				exp_data = exp_data_a
				#===END
				##frappe.msgprint(msg=f" grid_sql-1028 = {exp_data}   ",title='debug ' )
				
				
				#---
				for row in inc_data :
					mac_code = row.get('account')
					mac_name = frappe.db.get_value('Account',{'name':mac_code,'is_group':0},'account_name')
					if mac_name :
						row.update({'account':mac_name})
					
					if row.get('parent_account') and 'Total =>' not in row.get('parent_account'):
						macg = row.get('parent_account')
						mprefix = frappe.db.get_value('Account',{'name':macg,'is_group':1,'company':filters.filt_company},'custom_sort_order')


	#---New Start 06/05/2026 
						
						mac_ = row.get('account')
						if mac_ :
							mprefix_ac = frappe.db.get_value('Account',{'name':mac_code,'is_group':0,'company':filters.filt_company},'custom_sort_order')
							if mprefix_ac :
								mac_ = mprefix_ac + '~' + mac_
							else :
								mac_ = '89' + '~' + mac_
						row.update({'account':mac_})
						
	#===New End   

						
						###frappe.msgprint(msg=f" ln-9999 = {macg}||{row}    ",title='debug ' ) 
						if mprefix == None and  'Closing Stock Value' in row.get('parent_account'):
							mprefix = '99'
						if mprefix == None and  'Closing Stock Value' not in row.get('parent_account'):
							mprefix = '89'
						macg = mprefix + '~' + macg
						row.update({'parent_account':macg})
						
						###     frappe.msgprint(msg=f" grid_sql-1159 = {row}   ",title='debug ' )
				#---START:28/06/2026  
				if mtformat_dr_cr == 1 :
					inc_data_a =  sorted(inc_data, key=lambda x: (x['parent_account'],x['account']), reverse=False)
				else :        
					inc_data_a =  sorted(inc_data, key=lambda x: (x['root_type'],x['parent_account'],x['account']), reverse=False)
				#===END
				inc_data = inc_data_a

				##frappe.msgprint(msg=f" grid_sql-1072 = {inc_data}   ",title='debug ' )
			#---

			#frappe.msgprint(msg=f" ln-1069 = {exp_data}  ",title='debug ' )
			#frappe.msgprint(msg=f" ln-1069 = {inc_data}  ",title='debug ' )   


	#---Update Start 06/05/2026  Sort remuval -------------------------------------------------------------

			for row in exp_data :
				if row.get('parent_account') and '~' in row.get('parent_account') :
					mac_1 = row.get('parent_account').split('~')[1]
					row.update({'parent_account':mac_1})                                    # New added line
				if row.get('account') and '~' in row.get('account') :			            # New added line       
					mac_2 = row.get('account').split('~')[1]                                #New added line
					#row.update({'parent_account':mac_1,'account':mac_2})                   #New updated line
					row.update({'account':mac_2})                                           #New updated line
			#---       
			for row in inc_data :
				if row.get('parent_account') and '~' in row.get('parent_account') :
					mac_1 = row.get('parent_account').split('~')[1]
					row.update({'parent_account':mac_1})                                    # New added line
				if row.get('account') and '~' in row.get('account') :			            # New added line       
					#row.update({'parent_account':mac_1})
					mac_2 = row.get('account').split('~')[1]                                #New added line
					#row.update({'parent_account':mac_1,'account':mac_2})                   #New updated line    
					row.update({'account':mac_2})                                           #New updated line
	#===Update End                
			#--- END 03/09/2025 ==========================================================================================








	### <<< TRADING >>>==============================================================================================================
			tr_exp_data = []
			tr_inc_data = []
			if mselect_report == 'T Format Trading'  :
				where_root_types = f" and account.root_type  = 'Expense'  "
				mjoin_trad_grgp = f" join `tabAccount` as grp_ac on account.parent_account = grp_ac.name "
				sql_summ = f"select account.root_type,account.parent_account,closing_stock_value,\
							(case when '{minclude_ac_with_group}'=1 then t.account else '' end) account, \
								round(sum(t.opening_dr_bal),{mdecimal}) as opening_dr_bal,round(sum(t.opening_cr_bal),{mdecimal}) as opening_cr_bal,\
								round(sum(t.period_dr_tot),{mdecimal}) as period_dr_tot,round(sum(t.period_cr_tot),{mdecimal}) as period_cr_tot,\
								round(sum(t.closing_dr_bal),{mdecimal}) as closing_dr_bal,round(sum(t.closing_cr_bal),{mdecimal}) as closing_cr_bal \
							{mfrom} {mjoin} {mjoin_trad_grgp} where {where1}   \
							{where_root_types} and ((grp_ac.report_type = 'Profit and Loss' and  \
							ifnull(grp_ac.custom_hns_report_sub_type,'') = 'Gross Profit' )\
							\
							or (account.report_type = 'Profit and Loss' and  \
							ifnull(account.custom_hns_report_sub_type,'') = 'Gross Profit' ))\
							\
							group by account.root_type,parent_account,\
							(case when '{minclude_ac_with_group}'=1 then t.account else '' end) \
							having abs(sum(t.closing_cr_bal))+abs(sum(t.closing_dr_bal))>0 \
							order by account.root_type,parent_account,account "

				tr_exp_data = frappe.db.sql(sql_summ, as_dict=True);
				###         frappe.msgprint(msg=f" ln-651 = {tr_exp_data}   ",title='debug ' )  
				
				
				#---- 
				
				where_root_types = f" and account.root_type  = 'Income'  "
				sql_summ = f"select account.root_type,account.parent_account,closing_stock_value,\
							(case when '{minclude_ac_with_group}'=1 then t.account else '' end) account, \
								round(sum(t.opening_dr_bal),{mdecimal}) as opening_dr_bal,round(sum(t.opening_cr_bal),{mdecimal}) as opening_cr_bal,\
								round(sum(t.period_dr_tot),{mdecimal}) as period_dr_tot,round(sum(t.period_cr_tot),{mdecimal}) as period_cr_tot,\
								round(sum(t.closing_dr_bal),{mdecimal}) as closing_dr_bal,round(sum(t.closing_cr_bal),{mdecimal}) as closing_cr_bal \
							{mfrom} {mjoin} {mjoin_trad_grgp}  where {where1}   {where_root_types} and \
							grp_ac.report_type = 'Profit and Loss' and  \
							((ifnull(grp_ac.custom_hns_report_sub_type,'') = 'Gross Profit')\
							\
							or (account.report_type = 'Profit and Loss' and  \
							ifnull(account.custom_hns_report_sub_type,'') = 'Gross Profit' ))\
							\
							group by account.root_type,parent_account,\
							(case when '{minclude_ac_with_group}'=1 then t.account else '' end) \
							having abs(sum(t.closing_cr_bal))+abs(sum(t.closing_dr_bal))>0  \
							order by account.root_type,parent_account,account "

				tr_inc_data = frappe.db.sql(sql_summ, as_dict=True);

			elif mselect_report != 'T Format Trading and PnL' :
				tr_inc_data=[]
				tr_exp_data=[]
				
			###  :               frappe.msgprint(msg=f" ln 854-tr_inc_data = {tr_exp_data}    ",title='debug ' )
			
			
			# START Closing Stock value in PnL==========================================================================================
			if mselect_report == 'T Format Trading'  :
				for row in tr_inc_data :
					if row.get('closing_stock_value') :
						mclosing_stock_val = row.get('closing_stock_value')
				if mclosing_stock_val :
					ccl_crdr = 'Dr' if float(mclosing_stock_val) <0 else 'Cr'
					mclosing_stock_val = abs(float(mclosing_stock_val))
					#inc_data.append({'parent_account':'Closing Stock Value ','closing_bal':mclosing_stock_val,'cl_crdr':ccl_crdr,'root_type':'Income','account':'Closing Stock Value '})
					###frappe.msgprint(msg=f" chk915 = {inc_data}   ",title='debug ' )

					tr_inc_data.append({'parent_account':'Closing Stock Value ','closing_cr_bal':mclosing_stock_val,'root_type':'Income','account':'Closing Stock Value '})                  
				#----
					cl_income = cl_income+(-1)*mclosing_stock_val  
			#  END Closing Stock value in PnL ==========================================================================================
			###            frappe.msgprint(msg=f" ln-870-tr_inc_data = {tr_inc_data}||{tr_exp_data}   ",title='debug ' )       
			





	#--------------------------------------------------------------------------------------------------------------------------    
			#--- START Patch 29/06/2026 ------------------------------------------------------------------
			if mtformat_dr_cr == 1  :
				tr_exp_data_x = []
				tr_inc_data_x = []

				for row in tr_exp_data :
					if row.get('closing_cr_bal') and row.get('closing_cr_bal') > 0 :
						tr_exp_data_x.append(row)
					else :
						tr_inc_data_x.append(row)
				for row in tr_inc_data :
					if row.get('closing_cr_bal')and row.get('closing_cr_bal') > 0 :
						tr_exp_data_x.append(row)
					else :
						tr_inc_data_x.append(row)                    
				
				tr_exp_data = tr_exp_data_x
				tr_inc_data = tr_inc_data_x

			#frappe.msgprint(msg=f" ln-980 = dr - Left | liab_data => {tr_exp_data}  ",title='debug ' )
			#frappe.msgprint(msg=f" ln-981 = cr - Right | asset_data =>{tr_inc_data}  ",title='debug ' )            
			
			#=== END =====================================================================================
	#========================================================================================================================






			
			#--- START 03/09/2025 account sorting prefix ==========================================================================================
			if mselect_report == "T Format Trading":
				for row in tr_exp_data :
					###frappe.msgprint(msg=f" grid_sql-00000 = {row}   ",title='debug ' )
				
					mac_code = row.get('account')
					mac_name = frappe.db.get_value('Account',{'name':mac_code,'is_group':0},'account_name')
					if mac_name :
						row.update({'account':mac_name})
					
					if row.get('parent_account') and 'Total =>' not in row.get('parent_account'):
						macg = row.get('parent_account')
						mprefix = frappe.db.get_value('Account',{'name':macg,'is_group':1,'company':filters.filt_company},'custom_sort_order')


	#---New Start 06/05/2026 
						
						mac_ = row.get('account')
						if mac_ :
							mprefix_ac = frappe.db.get_value('Account',{'name':mac_code,'is_group':0,'company':filters.filt_company},'custom_sort_order')
							if mprefix_ac :
								mac_ = mprefix_ac + '~' + mac_
							else :
								mac_ = '89' + '~' + mac_
						row.update({'account':mac_})
						
	#===New End   


						###frappe.msgprint(msg=f" ln-9999 = {macg,row.get('parent_account'),mprefix,base_company}||{row}    ",title='debug ' ) 
						if mprefix == None and  'Closing Stock Value' in row.get('parent_account'):
							mprefix = '99'
						if mprefix == None and  'Closing Stock Value' not in row.get('parent_account'):
							mprefix = '89'
						macg = mprefix + '~' + macg
						row.update({'parent_account':macg})
						
						###frappe.msgprint(msg=f" grid_sql-11111 = {row}   ",title='debug ' )
				
				tr_exp_data_a =  sorted(tr_exp_data, key=lambda x: (x['root_type'],x['parent_account'],x['account']), reverse=False)
				tr_exp_data = tr_exp_data_a
				###     frappe.msgprint(msg=f" grid_sql-960 = {tr_exp_data}   ",title='debug ' )
				#---
				for row in tr_inc_data :
					mac_code = row.get('account')
					mac_name = frappe.db.get_value('Account',{'name':mac_code,'is_group':0},'account_name')
					if mac_name :
						row.update({'account':mac_name})
					
					if row.get('parent_account') and 'Total =>' not in row.get('parent_account'):
						macg = row.get('parent_account')
						mprefix = frappe.db.get_value('Account',{'name':macg,'is_group':1,'company':filters.filt_company},'custom_sort_order')


	#---New Start 06/05/2026 
						
						mac_ = row.get('account')
						if mac_ :
							mprefix_ac = frappe.db.get_value('Account',{'name':mac_code,'is_group':0,'company':filters.filt_company},'custom_sort_order')
							if mprefix_ac :
								mac_ = mprefix_ac + '~' + mac_
							else :
								mac_ = '89' + '~' + mac_
						row.update({'account':mac_})
						
	#===New End   

						
						###frappe.msgprint(msg=f" ln-9999 = {macg}||{row}    ",title='debug ' ) 
						if mprefix == None and  'Closing Stock Value' in row.get('parent_account'):
							mprefix = '99'
						if mprefix == None and  'Closing Stock Value' not in row.get('parent_account'):
							mprefix = '89'
						macg = mprefix + '~' + macg
						row.update({'parent_account':macg})
						
						###frappe.msgprint(msg=f" grid_sql-1159 = {row}   ",title='debug ' )
						
				tr_inc_data_a =  sorted(tr_inc_data, key=lambda x: (x['root_type'],x['parent_account'],x['account']), reverse=False)
				tr_inc_data = tr_inc_data_a
				###             frappe.msgprint(msg=f" grid_sql-1154 = {tr_exp_data}   ",title='debug ' )
			#---
			#frappe.msgprint(msg=f" grid_sql-00000 = {tr_exp_data}   ",title='debug ' )
			#frappe.msgprint(msg=f" grid_sql-11111 = {tr_inc_data}   ",title='debug ' )

	#---Update Start 06/05/2026 Removal of Sorting number ----------------------
			for row in tr_exp_data :
				if row.get('parent_account') and '~' in row.get('parent_account') :
					mac_1 = row.get('parent_account').split('~')[1]
					row.update({'parent_account':mac_1})                                    # New added line
				if row.get('account') and '~' in row.get('account') :			            # New added line       
					#row.update({'parent_account':mac_1})
					mac_2 = row.get('account').split('~')[1]                            #New added line
					#row.update({'parent_account':mac_1,'account':mac_2})                #New updated line
					row.update({'account':mac_2})                                           #New updated line
			#---       
			for row in tr_inc_data :
				if row.get('parent_account') and '~' in row.get('parent_account') :
					mac_1 = row.get('parent_account').split('~')[1]
					row.update({'parent_account':mac_1})                                    # New added line
				if row.get('account') and '~' in row.get('account') :			            # New added line       
					#row.update({'parent_account':mac_1})
					mac_2 = row.get('account').split('~')[1]                            #New added line
					#row.update({'parent_account':mac_1,'account':mac_2})                #New updated line
					row.update({'account':mac_2})                                           #New updated line
		
	#===Update End                
			#--- END 03/09/2025 ==========================================================================================
			###frappe.msgprint(msg=f" ln-1129 = {inc_data}||{exp_data}   ",title='debug ' )
			


						
	###=======================================Asset / Liability =======================================================================

			#---- 
			if mselect_report == 'T Format PnL and Balance Sheet' or mselect_report == 'T Format Balance Sheet' or mselect_report == 'T Format PnL' or mselect_report == 'T Format Trading'    :
				where_root_types = f" and account.root_type  = 'Asset'  "
				sql_summ = f"select account.root_type,account.parent_account,closing_stock_value,\
							(case when '{minclude_ac_with_group}'=1 then t.account else '' end) account, \
								round(sum(t.opening_dr_bal),{mdecimal}) as opening_dr_bal,round(sum(t.opening_cr_bal),{mdecimal}) as opening_cr_bal,\
								round(sum(t.period_dr_tot),{mdecimal}) as period_dr_tot,round(sum(t.period_cr_tot),{mdecimal}) as period_cr_tot,\
								round(sum(t.closing_dr_bal),{mdecimal}) as closing_dr_bal,round(sum(t.closing_cr_bal),{mdecimal}) as closing_cr_bal \
							{mfrom} {mjoin} where {where1}   {where_root_types}  \
							group by account.root_type,parent_account,\
							(case when '{minclude_ac_with_group}'=1 then t.account else '' end) \
							having abs(sum(t.closing_cr_bal))+abs(sum(t.closing_dr_bal))>0 \
							order by account.root_type,parent_account,account "
				asset_data = frappe.db.sql(sql_summ, as_dict=True);
				#---- 
				
				where_root_types = f" and account.root_type  = 'Liability'  "
				sql_summ = f"select account.root_type,account.parent_account,closing_stock_value,\
							(case when '{minclude_ac_with_group}'=1 then t.account else '' end) account,  \
								round(sum(t.opening_dr_bal),{mdecimal}) as opening_dr_bal,round(sum(t.opening_cr_bal),{mdecimal}) as opening_cr_bal,\
								round(sum(t.period_dr_tot),{mdecimal}) as period_dr_tot,round(sum(t.period_cr_tot),{mdecimal}) as period_cr_tot,\
								round(sum(t.closing_dr_bal),{mdecimal}) as closing_dr_bal,round(sum(t.closing_cr_bal),{mdecimal}) as closing_cr_bal \
							{mfrom} {mjoin} where {where1}   {where_root_types}  \
							group by account.root_type,parent_account, \
							(case when '{minclude_ac_with_group}'=1 then t.account else '' end) \
							having abs(sum(t.closing_cr_bal))+abs(sum(t.closing_dr_bal))>0 \
							order by account.root_type,parent_account,account "
				liab_data = frappe.db.sql(sql_summ, as_dict=True);
			else :
				asset_data = []
				liab_data = []  
				### OK :    
			###        frappe.msgprint(msg=f" ln-ln 000 = {liab_data}    ",title='debug ' ) 
			###        frappe.msgprint(msg=f" ln-ln 111 = {asset_data}   ",title='debug ' ) 

			#----- 
			if minclude_ac_with_group == 0 :
				inc_hdr.append({'parent_account':mbold_on+'INCOME '+mbold_off})
			
			for row in inc_data : 
				cparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				
				caccount = '' if row.get('account') == None else row.get('account')
				
				copening_dr_bal = 0 if row.get('opening_dr_bal') == None else row.get('opening_dr_bal')
				copening_cr_bal = 0 if row.get('opening_cr_bal') == None else row.get('opening_cr_bal')
				cclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
				cclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
				copening_bal = copening_dr_bal-copening_cr_bal
				cclosing_bal = cclosing_dr_bal-cclosing_cr_bal
				copn_crdr = 'Cr' if copening_bal <0 else 'Dr'
				ccl_crdr = 'Cr' if cclosing_bal <0 else 'Dr'
				op_income = op_income+copening_bal
				cl_income = cl_income+cclosing_bal

				row.update({'parent_account':hns.hns_mn(cparent_account,'Account'),'opening_bal':abs(copening_bal),'closing_bal':abs(cclosing_bal),'opn_crdr':copn_crdr,'cl_crdr':ccl_crdr,'account':caccount})

			#---- 
			### OK :          frappe.msgprint(msg=f" ln-1194 = {exp_data}||{inc_data}   ",title='debug ' )
			
			
			
			#--- START 03/09/2025 account sorting prefix ==========================================================================================
			if mselect_report == "T Format Trading and PnL":
				for row in exp_data :
					mac_code = row.get('account')
					mac_name = frappe.db.get_value('Account',{'name':mac_code,'is_group':0},'account_name')
					if mac_name :
						row.update({'account':mac_name})

					if row.get('parent_account') and 'Total =>' not in row.get('parent_account'):
						macg = row.get('parent_account')
						mprefix = frappe.db.get_value('Account',{'name':macg,'is_group':1,'company':filters.filt_company},'custom_sort_order')
						
						
	#---New Start 06/05/2026 
						
						mac_ = row.get('account')
						if mac_ :
							mprefix_ac = frappe.db.get_value('Account',{'name':mac_code,'is_group':0,'company':filters.filt_company},'custom_sort_order')
							if mprefix_ac :
								mac_ = mprefix_ac + '~' + mac_
							else :
								mac_ = '89' + '~' + mac_
						row.update({'account':mac_})
						
	#===New End                       
						
						
						if mprefix == None and  'Closing Stock Value' in row.get('parent_account'):
							mprefix = '99'
						if mprefix == None and  'Closing Stock Value' not in row.get('parent_account'):
							mprefix = '89'
						macg = mprefix + '~' + macg
						row.update({'parent_account':macg})
						###frappe.msgprint(msg=f" chk-1211 = {row}   ",title='debug ' )
				exp_data_a =  sorted(exp_data, key=lambda x: (x['root_type'],x['parent_account'],x['account']), reverse=False)
				exp_data = exp_data_a
				
				###     frappe.msgprint(msg=f" exp_data-1236 = {exp_data}   ",title='debug ' )
				
				#---
				for row in inc_data :
					mac_code = row.get('account')
					mac_name = frappe.db.get_value('Account',{'name':mac_code,'is_group':0},'account_name')
					if mac_name :
						row.update({'account':mac_name})
					
					###frappe.msgprint(msg=f" chk-1221 = {row.get('parent_account')}   ",title='debug ' )



	#---12/12/22025 Closing Stock Value in Combined T Format Trading and PnL  
					
					msuffix=''
					if row.get('parent_account') and 'Total =>' not in row.get('parent_account'):
						macg = row.get('parent_account')
						#mprefix = frappe.db.get_value('Account',{'account_name':macg,'is_group':1,'company':filters.filt_company},'custom_sort_order')
						mprefix = frappe.db.get_value('Account',{'name':macg,'is_group':1,'company':filters.filt_company},'custom_sort_order')
						
						
	#---New Start 06/05/2026 
						
						mac_ = row.get('account')
						if mac_ :
							mprefix_ac = frappe.db.get_value('Account',{'name':mac_code,'is_group':0,'company':filters.filt_company},'custom_sort_order')
							if mprefix_ac :
								mac_ = mprefix_ac + '~' + mac_
							else :
								mac_ = '89' + '~' + mac_
						row.update({'account':mac_})
						
	#===New End   
						
						
						if mprefix == None and  'Closing Stock Value' in row.get('parent_account'):
							mprefix = '99'
							##msuffix = row.get('root_type')+ ' - Net Profit' 
							msuffix = row.get('root_type')+ ' - Gross Profit' 							
							row.update({'root_type': msuffix})
       
						if mprefix == None and  'Closing Stock Value' not in row.get('parent_account'):
							mprefix = '89'
						macg = mprefix + '~' + macg
						row.update({'parent_account':macg})

						#---START 27/07/2026
						if '89~CLOSING STOCK' in row.get('parent_account') and '89~CLOSING STOCK Value' in row.get('account') :
							row.update({'parent_account':'99~CLOSING STOCK','account':'99~CLOSING STOCK Value'})
						#===END 27/07/2026      
					
	#===    

						###     frappe.msgprint(msg=f" chk-1276 = {row}   ",title='debug ' )
						
				inc_data_a =  sorted(inc_data, key=lambda x: (x['root_type'],x['parent_account'],x['account']), reverse=False)
				inc_data = inc_data_a
			
			###             frappe.msgprint(msg=f" chk-1251 = {inc_data}   ",title='debug ' )


	#---Update Start 06/05/2026        
			#---
			for row in exp_data :
				if row.get('parent_account') and '~' in row.get('parent_account') :
					mac_1 = row.get('parent_account').split('~')[1]
					row.update({'parent_account':mac_1})                                    # New added line
				if row.get('account') and '~' in row.get('account') :			            # New added line       
					#row.update({'parent_account':mac_1})
					mac_2 = row.get('account').split('~')[1]                            #New added line
					#row.update({'parent_account':mac_1,'account':mac_2})                #New updated line
					row.update({'account':mac_2})                                           #New updated line
			#---       
			for row in inc_data :
				if row.get('parent_account') and '~' in row.get('parent_account') :
					mac_1 = row.get('parent_account').split('~')[1]
					row.update({'parent_account':mac_1})                                    # New added line
				if row.get('account') and '~' in row.get('account') :			            # New added line       
					#row.update({'parent_account':mac_1})
					mac_2 = row.get('account').split('~')[1]                            #New added line
					#row.update({'parent_account':mac_1,'account':mac_2})                #New updated line
					row.update({'account':mac_2})                                           #New updated line
					
	#===Update End    
		
			
		
			#--- END 03/09/2025 ==========================================================================================
			
			
			

			
			
			
			""" # START Closing Stock value in PnL==========================================================================================
			for row in inc_data :
				if row.get('closing_stock_value') :
					mclosing_stock_val = row.get('closing_stock_value')
			if mclosing_stock_val :
				ccl_crdr = 'Dr' if float(mclosing_stock_val) <0 else 'Cr'
				mclosing_stock_val = abs(float(mclosing_stock_val))
				#inc_data.append({'parent_account':'Closing Stock Value ','closing_bal':mclosing_stock_val,'cl_crdr':ccl_crdr,'root_type':'Income','account':'Closing Stock Value '})
				###frappe.msgprint(msg=f" chk915 = {inc_data}   ",title='debug ' )
				
				if mclosing_stock_value_top == 1 :
					inc_data_a =[{'parent_account':'Closing Stock Value ','closing_bal':mclosing_stock_val,'cl_crdr':ccl_crdr,'root_type':'Income','account':'Closing Stock Value '}]                           
					inc_data = inc_data_a + inc_data 
				else :
					inc_data.append({'parent_account':'Closing Stock Value ','closing_bal':mclosing_stock_val,'cl_crdr':ccl_crdr,'root_type':'Income','account':'Closing Stock Value '})            

			#----
				cl_income = cl_income+(-1)*mclosing_stock_val
			""" #  END Closing Stock value in PnL ==========================================================================================
			###     frappe.msgprint(msg=f" chk929 = {inc_data}   ",title='debug ' )         
				
			if minclude_ac_with_group == 0 :
				ccl_crdr = 'Cr' if cl_income <0 else 'Dr'
				cop_crdr = 'Cr' if op_income <0 else 'Dr'
				inc_data.append({'parent_account':mbold_on+'Total Income =>'+mbold_off,'opening_bal':abs(op_income),'closing_bal':abs(cl_income),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			#-------------- 
			
			
			if minclude_ac_with_group == 0 :
				exp_hdr.append({'parent_account':mbold_on+'EXPENSES '+mbold_off})
			
			for row in exp_data : 
				###frappe.msgprint(msg=f" ln-777 = {exp_data}   ",title='debug ' )  
				
				cparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				caccount = '' if row.get('account') == None else row.get('account')
				
				copening_dr_bal = 0 if row.get('opening_dr_bal') == None else row.get('opening_dr_bal')
				copening_cr_bal = 0 if row.get('opening_cr_bal') == None else row.get('opening_cr_bal')
				cclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
				cclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
				copening_bal = copening_dr_bal-copening_cr_bal
				cclosing_bal = cclosing_dr_bal-cclosing_cr_bal
				copn_crdr = 'Cr' if copening_bal <0 else 'Dr'
				ccl_crdr = 'Cr' if cclosing_bal <0 else 'Dr'
				op_exp = op_exp+copening_bal
				cl_exp = cl_exp+cclosing_bal

				row.update({'parent_account':hns.hns_mn(cparent_account,'Account'),'opening_bal':abs(copening_bal),'closing_bal':abs(cclosing_bal),'opn_crdr':copn_crdr,'cl_crdr':ccl_crdr,'account':caccount})
			
			
			
			#----
			ccl_crdr = 'Cr' if cl_exp <0 else 'Dr'
			cop_crdr = 'Cr' if op_exp <0 else 'Dr'
		
			if minclude_ac_with_group == 0 :
				exp_data.append({'parent_account':mbold_on+'Total Expenses =>'+mbold_off,'opening_bal':abs(op_exp),'closing_bal':abs(cl_exp),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			
			#-- 
			cl_profit = cl_income+cl_exp
			op_profit = op_income+op_exp
			pnl_rmk = 'Net Profit' if cl_profit<0 else 'Net Loss' 
			#pnl_rmk = mbold_on+'Net Profit '+mbold_off 
			ccl_crdr = 'Dr' if cl_profit <0 else 'Cr'
			cop_crdr = 'Dr' if op_profit <0 else 'Cr'
			exp_data.append({'parent_account':pnl_rmk,'closing_bal':abs(cl_profit),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			exp_data.append({'parent_account':mbold_on+'Total =>'+mbold_off,'closing_bal':abs(cl_exp+(-1)*cl_profit),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
		
			





			

			for row in asset_data :
				if row.get('closing_stock_value') :
					mclosing_stock_val = row.get('closing_stock_value')

			if mclosing_stock_val :        
				ccl_crdr = 'Dr' if float(mclosing_stock_val) >0 else 'Cr'
				mclosing_stock_val = abs(float(mclosing_stock_val))
				#asset_data.append({'parent_account':'Closing Stock Value ','closing_bal':mclosing_stock_val,'cl_crdr':ccl_crdr})

				if mclosing_stock_value_top == 1 :  
					asset_data_a = [{'parent_account':'Closing Stock Value ','closing_bal':mclosing_stock_val,'cl_crdr':ccl_crdr,'root_type':'Asset','account':'Closing Stock Value '}]
					asset_data = asset_data_a + asset_data
				else : 
					asset_data.append({'parent_account':'Closing Stock Value ','closing_bal':mclosing_stock_val,'cl_crdr':ccl_crdr,'root_type':'Asset','account':'Closing Stock Value '})

								

			#---- 
				cl_asset = cl_asset+mclosing_stock_val      

			
			
	#--------------------------------------------------------------------------------------------------------------------------    
			#--- START Patch 27/06/2026 ------------------------------------------------------------------
			if mtformat_dr_cr == 1  :
				liab_data_x = []
				asset_data_x = []

				for row in liab_data :
					if row.get('closing_cr_bal') and row.get('closing_cr_bal') > 0 :
						liab_data_x.append(row)
					else :
						asset_data_x.append(row)
				for row in asset_data :
					if row.get('closing_cr_bal')and row.get('closing_cr_bal') > 0 :
						liab_data_x.append(row)
					else :
						asset_data_x.append(row)                    
				
				liab_data = liab_data_x
				asset_data = asset_data_x
				
				## frappe.msgprint(msg=f" ln-1111:Liability = {liab_data}   ",title='debug ' ) 
				## frappe.msgprint(msg=f" ln-2222:Asset = {asset_data}   ",title='debug ' )             
			#=== END =====================================================================================

	#------------------------------------------------------------------------------------------------------------------------
			
	#========================================================================================================================






			###  frappe.msgprint(msg=f" ln-1557:Liability = {liab_data}   ",title='debug ' )    
			#--- START 02/09/2025 account sorting prefix ==========================================================================================
			if mselect_report == "T Format Balance Sheet":
				for row in liab_data :
					##frappe.msgprint(msg=f" grid_sql-0000 = {row}   ",title='debug ' )            

					mac_code = row.get('account')
					mac_name = frappe.db.get_value('Account',{'name':mac_code,'is_group':0},'account_name')
					if mac_name :
						row.update({'account':mac_name})
					
					if row.get('parent_account') and 'Total =>' not in row.get('parent_account'):
						macg = row.get('parent_account')
						mprefix = frappe.db.get_value('Account',{'name':macg,'is_group':1,'company':filters.filt_company},'custom_sort_order')
					
						##frappe.msgprint(msg=f" grid_sql-0000 = {macg}||{mprefix}||{row}   ",title='debug ' )    
						
	#---New Start 06/05/2026 Account sort order update --------------------------
						mac_ = row.get('account')
						##frappe.msgprint(msg=f" grid_sql-00 = {mac_}||{mprefix}   ",title='debug ' ) 
						if mac_ :
							mprefix_ac = frappe.db.get_value('Account',{'name':mac_code,'is_group':0,'company':filters.filt_company},'custom_sort_order')
							if mprefix_ac :
								mac_ = mprefix_ac + '~' + mac_
							else :
								mac_ = '89' + '~' + mac_
						row.update({'account':mac_})
						
	#===New End                       

						###                    frappe.msgprint(msg=f" ln-9999 = {macg,row.get('parent_account'),mprefix,base_company}||{row}    ",title='debug ' ) 
						if mprefix == None and  'Closing Stock Value' in row.get('parent_account'):
							mprefix = '99'
						if mprefix == None and  'Closing Stock Value' not in row.get('parent_account'):
							mprefix = '89'
						macg = mprefix + '~' + macg
						row.update({'parent_account':macg})
						
					##  frappe.msgprint(msg=f" ln-11111 = {row}    ",title='debug ' )
				
				if mtformat_dr_cr == 1 :
					liab_data_a =  sorted(liab_data, key=lambda x: (x['parent_account'],x['account']), reverse=False)
				else: 
					liab_data_a =  sorted(liab_data, key=lambda x: (x['root_type'],x['parent_account'],x['account']), reverse=False)
				
				
				liab_data = liab_data_a
				### frappe.msgprint(msg=f" ln-1111:Liability = {liab_data}   ",title='debug ' ) 
				
				#---
				for row in asset_data :
					mac_code = row.get('account')
					mac_name = frappe.db.get_value('Account',{'name':mac_code,'is_group':0},'account_name')
					if mac_name :
						row.update({'account':mac_name})
					
					if row.get('parent_account') and 'Total =>' not in row.get('parent_account'):
						macg = row.get('parent_account')
						#mprefix = frappe.db.get_value('Account',{'account_name':macg,'is_group':1,'company':filters.filt_company},'custom_sort_order')
						mprefix = frappe.db.get_value('Account',{'name':macg,'is_group':1,'company':filters.filt_company},'custom_sort_order')

	#---New Start 06/05/2026 
						mac_ = row.get('account')
						##frappe.msgprint(msg=f" grid_sql-11 = {mac_}||{mprefix}   ",title='debug ' ) 
						
						if mac_ :
							mprefix_ac = frappe.db.get_value('Account',{'name':mac_code,'is_group':0,'company':filters.filt_company},'custom_sort_order')
							if mprefix_ac :
								mac_ = mprefix_ac + '~' + mac_
							else :
								mac_ = '89' + '~' + mac_
						row.update({'account':mac_})
						
	#===New End                       
						
						
						###frappe.msgprint(msg=f" ln-9999 = {macg,row.get('parent_account'),mprefix,base_company}||{row}    ",title='debug ' ) 
						if mprefix == None and  'Closing Stock Value' in row.get('parent_account'):
							mprefix = '99'
						if mprefix == None and  'Closing Stock Value' not in row.get('parent_account'):
							mprefix = '89'
						macg = mprefix + '~' + macg
						row.update({'parent_account':macg})
						
						###frappe.msgprint(msg=f" grid_sql-1159 = {row}   ",title='debug ' )
				if mtformat_dr_cr == 1 :        
					asset_data_a =  sorted(asset_data, key=lambda x: (x['parent_account'],x['account']), reverse=False)
				else :
					asset_data_a =  sorted(asset_data, key=lambda x: (x['root_type'],x['parent_account'],x['account']), reverse=False)
				
				
				asset_data = asset_data_a
			
			#frappe.msgprint(msg=f" grid_sql-1642 = {liab_data}   ",title='debug ' )
			#frappe.msgprint(msg=f" grid_sql-1641 = {asset_data}   ",title='debug ' )




			
			
	#---Update Start 06/05/2026 : Removal of numbering -------------------------------------------------
			#---       
			for row in liab_data :
				if row.get('parent_account') and '~' in row.get('parent_account') :
					mac_1 = row.get('parent_account').split('~')[1]
					row.update({'parent_account':mac_1})                                    # New added line
					
				if row.get('account') and '~' in row.get('account') :			            # New added line                
					#row.update({'parent_account':mac_1})
					mac_2 = row.get('account').split('~')[1]                                #New added line
					#row.update({'parent_account':mac_1,'account':mac_2})                   #New updated line
					row.update({'account':mac_2})                                           #New updated line
					
			#---       
			for row in asset_data :
				if row.get('parent_account') and '~' in row.get('parent_account') :
					mac_1 = row.get('parent_account').split('~')[1]
					row.update({'parent_account':mac_1})                                    # New added line
				if row.get('account') and '~' in row.get('account') :			            # New added line       
					#row.update({'parent_account':mac_1})
					mac_2 = row.get('account').split('~')[1]                                #New added line
					#row.update({'parent_account':mac_1,'account':mac_2})                   #New updated line
					row.update({'account':mac_2})                                           #New updated line
					
	#===Update End               
			#--- END 02/09/2025 ==========================================================================================

			
			
			
			ccl_crdr = 'Cr' if cl_asset <0 else 'Dr'
			cop_crdr = 'Cr' if op_asset <0 else 'Dr'
			asset_data.append({'parent_account':mbold_on+'Total =>'+mbold_off,'opening_bal':abs(op_asset),'closing_bal':abs(cl_asset),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			
				
			#----- 
			if minclude_ac_with_group == 0 :
				liab_hdr.append({'parent_account':mbold_on+'LIABILITIES '+mbold_off})
			for row in liab_data : 
				cparent_account = '' if row.get('parent_account') == None else row.get('parent_account')

				caccount = '' if row.get('account') == None else row.get('account')
				copening_dr_bal = 0 if row.get('opening_dr_bal') == None else row.get('opening_dr_bal')
				copening_cr_bal = 0 if row.get('opening_cr_bal') == None else row.get('opening_cr_bal')
				cclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
				cclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
				copening_bal = copening_dr_bal-copening_cr_bal
				cclosing_bal = cclosing_dr_bal-cclosing_cr_bal
				copn_crdr = 'Cr' if copening_bal <0 else 'Dr'
				ccl_crdr = 'Cr' if cclosing_bal <0 else 'Dr'
				op_liab = op_liab+copening_bal
				cl_liab = cl_liab+cclosing_bal
				row.update({'parent_account':hns.hns_mn(cparent_account,'Account'),'opening_bal':abs(copening_bal),'closing_bal':abs(cclosing_bal),'opn_crdr':copn_crdr,'cl_crdr':ccl_crdr,'account':caccount})
			
			#----- 
			if minclude_ac_with_group == 0 :
				asset_hdr.append({'parent_account':mbold_on+'ASSETS '+mbold_off})

			#frappe.msgprint(msg=f" tmp-1884 : {asset_data} ",title='debug ' ) 

			for row in asset_data : 
       
				#frappe.msgprint(msg=f" tmp-000 : {row} ",title='debug ' ) 
       
				cparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				
				caccount = '' if row.get('account') == None else row.get('account')
				
				copening_dr_bal = 0 if row.get('opening_dr_bal') == None else row.get('opening_dr_bal')
				copening_cr_bal = 0 if row.get('opening_cr_bal') == None else row.get('opening_cr_bal')
				cclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
				cclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')

				copening_bal = copening_dr_bal-copening_cr_bal
				cclosing_bal = cclosing_dr_bal-cclosing_cr_bal if row.get('parent_account') != 'Closing Stock Value ' else row.get('closing_bal')
				 
				copn_crdr = 'Cr' if copening_bal <0 else 'Dr'
				ccl_crdr = 'Cr' if cclosing_bal <0 else 'Dr'
				op_asset = op_asset+copening_bal
				cl_asset = cl_asset+cclosing_bal
				
				#frappe.msgprint(msg=f" tmp-111 : {cparent_account,caccount,copening_dr_bal,copening_cr_bal,cclosing_dr_bal,	cclosing_cr_bal,copening_bal,cclosing_bal,copn_crdr,ccl_crdr,op_asset,cl_asset} ",title='debug ' ) 
    
				row.update({'parent_account':hns.hns_mn(cparent_account,'Account'),'opening_bal':abs(copening_bal),'closing_bal':abs(cclosing_bal),'opn_crdr':copn_crdr,'cl_crdr':ccl_crdr,'account':caccount})
				
					
			#frappe.msgprint(msg=f" tmp-1903 : {asset_data} ",title='debug ' ) 
			#--------------------- 
			ccl_crdr = 'Cr' if cl_profit <0 else 'Dr'
			cop_crdr = 'Cr' if op_profit <0 else 'Dr'
			liab_data.append({'parent_account':'Net Profit C/F','opening_bal':abs(op_profit),'closing_bal':abs(cl_profit),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			#---- 
			cl_liab = cl_liab+cl_profit
			ccl_crdr = 'Cr' if cl_liab <0 else 'Dr'
			cop_crdr = 'Cr' if op_liab <0 else 'Dr'
			liab_data.append({'parent_account':mbold_on+'Total =>'+mbold_off,'opening_bal':abs(op_liab),'closing_bal':abs(cl_liab),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			#------
			fdat_fmt = hns.hns_date_2_fmtdate(mfilt_fdat,mode='ddmmmyy') 
			tdat_fmt = hns.hns_date_2_fmtdate(mfilt_tdat,mode='ddmmmyy') 
			#------
			pnl_hdr = [] #[{'parent_account':h4_on+f'Profit & Loss Statement '+h4_off}]
			pnl_hdr = [] #pnl_hdr+[{'parent_account':mbold_on+f'For the period  : {fdat_fmt} to {tdat_fmt}'+mbold_off}]
			bs_hdr = [] #[{'parent_account':h4_on+f'Balance Sheet '+h4_off}]
			bs_hdr = [] #bs_hdr+[{'parent_account':mbold_on+f'As on  : {tdat_fmt}'+mbold_off}]
			#------
			
			#frappe.msgprint(msg=f" ln-1167 = {tr_exp_data}   ",title='debug ' )
			
			if minclude_ac_with_group == 0 :
				blank_line = [{}]
				if mselect_report != 'T Format Trading' :
					report_data = pnl_hdr+blank_line+inc_hdr+inc_data+blank_line+exp_hdr+exp_data+\
						blank_line+bs_hdr+blank_line+asset_hdr+asset_data +blank_line+liab_hdr+liab_data
				else :
					report_data = pnl_hdr+blank_line+inc_hdr+tr_inc_data+blank_line+exp_hdr+tr_exp_data         
					
			else :
				if mselect_report == "T Format Balance Sheet" :
					report_data = bs_hdr+asset_hdr+asset_data +liab_hdr+liab_data               
				if mselect_report == "T Format PnL" or mselect_report == 'T Format Trading and PnL' :
					report_data = pnl_hdr+inc_hdr+inc_data+exp_hdr+exp_data
					
				###            frappe.msgprint(msg=f" ln-1524 = {exp_data}   ",title='debug ' )    
			
				if mselect_report == "T Format Trading" :
					report_data = pnl_hdr+inc_hdr+tr_inc_data+exp_hdr+tr_exp_data

			###     frappe.msgprint(msg=f" ln-1167 = {report_data}   ",title='debug ' )
			### OK :    frappe.msgprint(msg=f" ln-987 = {pnl_hdr}|{inc_hdr} ||{exp_hdr}   ",title='debug ' )
			###             frappe.msgprint(msg=f" ln-0000 = {pnl_hdr}|{inc_hdr}|{exp_hdr}||{report_data}   ",title='debug ' )
			





			### OK  frappe.msgprint(msg=f" ln-1568 = {report_data}    ",title='debug ' )


	#===============================================================================================================================        
	#------------------------------------------Bifurcation for T format------------------------------------------------------------- 
	#===============================================================================================================================
			bal_sheet_left=[]
			bal_sheet_rite=[]
			
			
			### OK    frappe.msgprint(msg=f" ln-1567 = {report_data}    ",title='debug ' )
			
			for row in report_data :
				#frappe.msgprint(msg=f" ln-1555/ 0000: 12122025 = {row}    ",title='debug ' )
				
				mparent_account='' if row.get('parent_account')== None else row.get('parent_account')
				maccount='' if row.get('account')== None else row.get('account')
				mclosing_bal=0 if row.get('closing_bal') == None else row.get('closing_bal')
				mcl_crdr='' if row.get('cl_crdr') == None else row.get('cl_crdr')

				if 'Closing Stock Value' in mparent_account and mcl_crdr == 'Dr':
					mroot_type='Asset'
				else :
					mroot_type='' if row.get('root_type') == None else row.get('root_type')
				
				
	### START Working 02/01/2025 ================================================================================================
				
				
				if mtformat_dr_cr == 1 :
					if (mselect_report == 'T Format PnL' or mselect_report == 'T Format Trading' or mselect_report == 'T Format Trading and PnL') :               
						if (mcl_crdr == 'Dr' or  mcl_crdr == '' ) and 'Total' not in mparent_account and mparent_account != 'Net Profit' and mparent_account != 'Net Loss' and mparent_account != 'Net Profit C/F' and mparent_account != 'Net Loss C/F' and 'ASSETS ' not in mparent_account and 'LIABILITIES ' not in mparent_account and 'Liability' not in mroot_type and 'Asset' not in mroot_type:
							bal_sheet_left.append({'root_type1':mroot_type,'parent_account1':mparent_account,'closing_bal1':abs(mclosing_bal),'cl_crdr1':mcl_crdr,'account1':maccount})
							
							#frappe.msgprint(msg=f" check-000= {mroot_type,mparent_account,mclosing_bal,mcl_crdr,maccount}||{row}  ",title='debug ' )   
							#frappe.msgprint(msg=f" check-111= {bal_sheet_left}  ",title='debug ' ) 
													
					if (mselect_report == 'T Format PnL' or mselect_report == 'T Format Trading' or mselect_report == 'T Format Trading and PnL') :
						if (mcl_crdr == 'Cr' or mcl_crdr == '') and 'Total' not in mparent_account  and mparent_account != 'Net Profit' and mparent_account != 'Net Loss' and mparent_account != 'Net Profit C/F' and mparent_account != 'Net Loss C/F' and 'ASSETS ' not in mparent_account and 'LIABILITIES ' not in mparent_account and 'Liability' not in mroot_type and 'Asset' not in mroot_type  :
							bal_sheet_rite.append({'root_type2':mroot_type,'parent_account2':mparent_account,'closing_bal2':abs(mclosing_bal),'cl_crdr2':mcl_crdr,'account2':maccount})
							
							#                frappe.msgprint(msg=f" check-1790 DR/CR bifurcation = {bal_sheet_left}|{bal_sheet_rite}  ",title='debug ' )   
	###---BS
					if (mselect_report == 'T Format PnL and Balance Sheet' or mselect_report == 'T Format Balance Sheet') :               
						#if (mcl_crdr == 'Dr' or  mcl_crdr == '') and 'Total' not in mparent_account and mparent_account != 'Net Profit' and mparent_account != 'Net Loss' and mparent_account != 'Net Profit C/F' and mparent_account != 'Net Loss C/F' and 'INCOME ' not in mparent_account and 'EXPENSES '  not in mparent_account and 'Income' not in mroot_type and 'Expense' not in mroot_type :
						if (mcl_crdr == 'Cr' or  mcl_crdr == '') and 'Total' not in mparent_account and mparent_account != 'Net Profit' and mparent_account != 'Net Loss' and mparent_account != 'Net Profit C/F' and mparent_account != 'Net Loss C/F' and 'INCOME ' not in mparent_account and 'EXPENSES '  not in mparent_account and 'Income' not in mroot_type and 'Expense' not in mroot_type :
							bal_sheet_left.append({'root_type1':mroot_type,'parent_account1':mparent_account,'closing_bal1':abs(mclosing_bal),'cl_crdr1':mcl_crdr,'account1':maccount})
						
						
						
						
					if (mselect_report == 'T Format PnL and Balance Sheet' or mselect_report == 'T Format Balance Sheet') :
						#if (mcl_crdr == 'Cr' or mcl_crdr == '') and 'Total' not in mparent_account  and mparent_account != 'Net Profit' and mparent_account != 'Net Loss' and mparent_account != 'Net Profit C/F' and mparent_account != 'Net Loss C/F' and 'INCOME ' not in mparent_account and 'EXPENSES '  not in mparent_account and 'Income' not in mroot_type and 'Expense' not in mroot_type   :
						if (mcl_crdr == 'Dr' or mcl_crdr == '') and 'Total' not in mparent_account  and mparent_account != 'Net Profit' and mparent_account != 'Net Loss' and mparent_account != 'Net Profit C/F' and mparent_account != 'Net Loss C/F' and 'INCOME ' not in mparent_account and 'EXPENSES '  not in mparent_account and 'Income' not in mroot_type and 'Expense' not in mroot_type   :                 
							bal_sheet_rite.append({'root_type2':mroot_type,'parent_account2':mparent_account,'closing_bal2':abs(mclosing_bal),'cl_crdr2':mcl_crdr,'account2':maccount})
						
						
					### ok : frappe.msgprint(msg=f" check-1611= {bal_sheet_left}||{bal_sheet_rite}  ",title='debug ' )
				
				else :
	#old area------------------------------------------
					if mselect_report == 'T Format PnL and Balance Sheet' or mselect_report == 'T Format Balance Sheet' or mselect_report == 'T Format PnL' or mselect_report == 'T Format Trading and PnL' :
						if 'Profit & Loss Statement' in mparent_account or 'EXPENSE' in mparent_account  or 'Expense' in mroot_type   or ('Total Expenses' in mparent_account or 'Total Expens' in mroot_type and 'Cr' in mcl_crdr) :
							bal_sheet_left.append({'root_type1':mroot_type,'parent_account1':mparent_account,'closing_bal1':abs(mclosing_bal),'cl_crdr1':mcl_crdr,'account1':maccount})

						#---START 27/07/2026
						###if 'Profit & Loss Statement' in mparent_account or 'INCOME' in mparent_account  or 'Income' in mroot_type  or ('Total Income' in mparent_account or 'Total Income' in mroot_type and 'Dr' in mcl_crdr):
						#if ('Profit & Loss Statement' in mparent_account or 'INCOME' in mparent_account  or 'Income' in mroot_type  or ('Total Income' in mparent_account or 'Total Income' in mroot_type and 'Dr' in mcl_crdr)) and 'Expense - ' not in mroot_type :
						if ('Profit & Loss Statement' in mparent_account or 'INCOME' in mparent_account  or 'Income' in mroot_type  or ('Total Income' in mparent_account or 'Total Income' in mroot_type and 'Dr' in mcl_crdr)) and 'Expense' not in mroot_type :
							bal_sheet_rite.append({'root_type2':mroot_type,'parent_account2':mparent_account,'closing_bal2':abs(mclosing_bal),'cl_crdr2':mcl_crdr,'account2':maccount})

							#  frappe.msgprint(msg=f" ln 0000-01 = {row}    ",title='debug ' )
						#===END 27/07/2026
      
					if mselect_report == 'T Format PnL and Balance Sheet' or mselect_report == 'T Format Balance Sheet' or mselect_report == 'T Format PnL' or mselect_report == 'T Format Trading and PnL' :
						if ('Balance Sheet' in mparent_account or 'LIABILITIES' in mparent_account or 'Liability' in mroot_type) and (mclosing_bal!=0 or len(mcl_crdr)<2 )  and mroot_type != 'Asset' :
							bal_sheet_left.append({'root_type1':mroot_type,'parent_account1':mparent_account,'closing_bal1':abs(mclosing_bal),'cl_crdr1':mcl_crdr,'account1':maccount})

							###frappe.msgprint(msg=f" check-1629-liability = {mparent_account,mroot_type}||{row}   ",title='debug ' )

						if (('Closing Stock Value' in mparent_account and mcl_crdr == 'Dr')or 'Balance Sheet' in mparent_account or 'ASSETS' in mparent_account or 'Asset' in mroot_type ) and (mclosing_bal!=0 or len(mcl_crdr)<2 )   and mroot_type != 'Liability'   :
							bal_sheet_rite.append({'root_type2':mroot_type,'parent_account2':mparent_account,'closing_bal2':abs(mclosing_bal),'cl_crdr2':mcl_crdr,'account2':maccount})
						
							###frappe.msgprint(msg=f" check-1632-asset = {mparent_account,mroot_type}||{row}   ",title='debug ' )
						
				###OK : frappe.msgprint(msg=f" check-000 = {bal_sheet_left}  ",title='debug ' )
				# ok     frappe.msgprint(msg=f" check-111 = {bal_sheet_rite}  ",title='debug ' )
				
	### END Working 02/01/2025 ================================================================================================


				
				
				
				
				#=================================================================================          
				if mselect_report == 'T Format Trading' and minclude_ac_with_group != 0  :
					maccount='' if row.get('account')== None else row.get('account')
					mcl_dr= 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
					mcl_cr= 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')           
					mclosing_bal=mcl_cr if int(mcl_cr) > 0  else mcl_dr
					mcl_crdr='Cr' if int(mcl_cr) >0 else 'Dr'
					
					
					if mtformat_dr_cr == 0 :
						if 'Profit & Loss Statement' in mparent_account or 'EXPENSE' in mparent_account  or 'Expense' in mroot_type   or ('Total Expenses' in mparent_account or 'Total Expens' in mroot_type and 'Cr' in mcl_crdr) :
							bal_sheet_left.append({'root_type1':mroot_type,'parent_account1':mparent_account,'closing_bal1':abs(mclosing_bal),'cl_crdr1':mcl_crdr,'account1':maccount})

						if 'Profit & Loss Statement' in mparent_account or 'INCOME' in mparent_account  or 'Income' in mroot_type  or ('Total Income' in mparent_account or 'Total Income' in mroot_type and 'Dr' in mcl_crdr)  :
							bal_sheet_rite.append({'root_type2':mroot_type,'parent_account2':mparent_account,'closing_bal2':abs(mclosing_bal),'cl_crdr2':mcl_crdr,'account2':maccount})
					else :
						if  row.get('closing_dr_bal') and  row.get('closing_dr_bal') >= 0  :
							bal_sheet_left.append({'root_type1':mroot_type,'parent_account1':mparent_account,'closing_bal1':abs(mclosing_bal),'cl_crdr1':mcl_crdr,'account1':maccount})
							
						if row.get('closing_cr_bal') and row.get('closing_cr_bal') >= 0    :
							bal_sheet_rite.append({'root_type2':mroot_type,'parent_account2':mparent_account,'closing_bal2':abs(mclosing_bal),'cl_crdr2':mcl_crdr,'account2':maccount})
								
				#-------------------------------------------------------------------------------------------------------
	###======================================================================================================================            
				### OK: frappe.msgprint(msg=f" check- 1078 : ABCD = {bal_sheet_left}*|*{bal_sheet_rite}   ",title='debug ' )
				
				if mselect_report == 'T Format Trading' and minclude_ac_with_group == 0  :
					mroot_type='' if row.get('root_type') == None else row.get('root_type')
					maccount='' if row.get('account') == None else row.get('account')
					mparent_account='' if row.get('parent_account')== None else row.get('parent_account')
					mcl_dr= 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
					mcl_cr= 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
					
					mclosing_bal=float(mcl_cr)-float(mcl_dr) if float(mcl_cr) > 0  else float(mcl_dr) - float(mcl_cr)
					#mcl_crdr='Cr' if int(mcl_cr) >0 else 'Dr'
					mcl_crdr='Cr' if mcl_cr-mcl_dr >0 else 'Dr'    

					#frappe.msgprint(msg=f" check-000:12122025  = {mcl_cr-mcl_dr,mcl_crdr}  ",title='debug ' )

					if mtformat_dr_cr == 0 :
						if 'Profit & Loss Statement' in mparent_account or 'EXPENSE' in mparent_account  or 'Expense' in mroot_type   or ('Total Expenses' in mparent_account or 'Total Expens' in mroot_type) :
							bal_sheet_left.append({'root_type1':mroot_type,'parent_account1':mparent_account,'closing_bal1':abs(mclosing_bal),'cl_crdr1':mcl_crdr,'account1':maccount})
						
							#frappe.msgprint(msg=f" check-111:12122025  = {mroot_type,mparent_account,abs(mclosing_bal),mcl_crdr,maccount}  ",title='debug ' )
							
							
						if 'Profit & Loss Statement' in mparent_account or 'INCOME' in mparent_account  or 'Income' in mroot_type  or ('Total Income' in mparent_account or 'Total Income' in mroot_type )  :
							bal_sheet_rite.append({'root_type2':mroot_type,'parent_account2':mparent_account,'closing_bal2':abs(mclosing_bal),'cl_crdr2':mcl_crdr,'account2':maccount})
					
						
					
					else :
						if  row.get('closing_dr_bal') and  row.get('closing_dr_bal') >= 0 :
							bal_sheet_left.append({'root_type1':mroot_type,'parent_account1':mparent_account,'closing_bal1':abs(mclosing_bal),'cl_crdr1':mcl_crdr,'account1':maccount})
						
						if row.get('closing_cr_bal') and row.get('closing_cr_bal') >= 0  :
							bal_sheet_rite.append({'root_type2':mroot_type,'parent_account2':mparent_account,'closing_bal2':abs(mclosing_bal),'cl_crdr2':mcl_crdr,'account2':maccount})
							
				### OK :       frappe.msgprint(msg=f" check- 1717 : ABCD = {bal_sheet_left}||||{bal_sheet_rite}   ",title='debug ' ) 
		
	###======================================================================================================================           
			### START Development 16/12/2024 : Cary forward Data Processing ====================================================
			
			
			if mselect_report == "T Format Trading" or mselect_report == 'T Format Trading and PnL' :
				gross_p_l = hns_trading_gross(mfilt_company,mselect_base_trbal)     #Func.
				if minclude_ac_with_group  :
					if gross_p_l[0]['gross_profit_loss'] == 'Gross Loss' :
						bal_sheet_rite.append({'account2':gross_p_l[0]['gross_profit_loss'],'closing_bal2':gross_p_l[0]['trading_amt'],'cl_crdr2' :'Cr'})           

					if gross_p_l[0]['gross_profit_loss'] == 'Gross Profit' :
						bal_sheet_left.append({'account1':gross_p_l[0]['gross_profit_loss'],'closing_bal1':gross_p_l[0]['trading_amt'],'cl_crdr1' :'Dr'})
				else :
					if gross_p_l[0]['gross_profit_loss'] == 'Gross Loss' :
						bal_sheet_rite.append({'parent_account2':gross_p_l[0]['gross_profit_loss'],'closing_bal2':gross_p_l[0]['trading_amt'],'cl_crdr2' :'Cr'})

					if gross_p_l[0]['gross_profit_loss'] == 'Gross Profit' :
						bal_sheet_left.append({'parent_account1':gross_p_l[0]['gross_profit_loss'],'closing_bal1':gross_p_l[0]['trading_amt'],'cl_crdr1' :'Dr'})

			
			
			
			###--- 
			net_p_l = '0'
			if mselect_report == "T Format PnL" or mselect_report == 'T Format Trading and PnL' :
				gross_p_l = hns_trading_gross(mfilt_company,mselect_base_trbal)         #Func.
				net_p_l = hns_pnl_net(mfilt_company,mselect_base_trbal)                 #Func.
				
				
				if gross_p_l :
					tr_cf_amt = []
					pl_cl_amt = []
					mbs_left = []
					mbs_rite = []
					if minclude_ac_with_group != 0 :         
						if gross_p_l[0]['gross_profit_loss'] == 'Gross Loss' :                  
							#tr_cf_amt.append({'root_type1':'Expense','closing_bal1':gross_p_l[0]['trading_amt'],'cl_crdr1':'Dr','account1':gross_p_l[0]['gross_profit_loss'],'parent_account1': 'EXPENSE'})                 
							tr_cf_amt.append({'root_type1':'Expense - Net Profit','closing_bal1':gross_p_l[0]['trading_amt'],'cl_crdr1':'Dr','account1':gross_p_l[0]['gross_profit_loss'],'parent_account1': 'EXPENSE'})                 
							bal_sheet_left = tr_cf_amt + bal_sheet_left
						
						if gross_p_l[0]['gross_profit_loss'] == 'Gross Profit' :   
							#tr_cf_amt.append({'root_type2':'Income','parent_account2':gross_p_l[0]['gross_profit_loss'],'closing_bal2':gross_p_l[0]['trading_amt'],'cl_crdr2':'Cr','account2':gross_p_l[0]['gross_profit_loss'] })
							tr_cf_amt.append({'root_type2':'Income - Net Profit','parent_account2':gross_p_l[0]['gross_profit_loss'],'closing_bal2':gross_p_l[0]['trading_amt'],'cl_crdr2':'Cr','account2':gross_p_l[0]['gross_profit_loss'] })
							bal_sheet_rite = tr_cf_amt + bal_sheet_rite
							
						if net_p_l[0]['gross_profit_loss'] == 'Net Loss' :                          
							pl_cl_amt.append({'root_type2':net_p_l[0]['type'],'closing_bal2':net_p_l[0]['pnl_amt'],'cl_crdr2':'Cr','account2':net_p_l[0]['gross_profit_loss']})
							bal_sheet_rite =  bal_sheet_rite + pl_cl_amt
						if net_p_l[0]['gross_profit_loss'] == 'Net Profit' :
							pl_cl_amt.append({'root_type1':net_p_l[0]['type'],'parent_account1':net_p_l[0]['gross_profit_loss'],'closing_bal1':net_p_l[0]['pnl_amt'],'cl_crdr1':'Dr','account1':net_p_l[0]['gross_profit_loss']})
							bal_sheet_left =bal_sheet_left + pl_cl_amt
							
					else :  
						
						if gross_p_l[0]['gross_profit_loss'] == 'Gross Loss' :              
							tr_cf_amt.append({'root_type1':'Expense','closing_bal1':gross_p_l[0]['trading_amt'],'cl_crdr1':'Dr','parent_account1':'Gross Loss'})                 
							mbs_left.append({'parent_account1':bal_sheet_left[0]['parent_account1']})
							del bal_sheet_left[0]
							bal_sheet_left = mbs_left + tr_cf_amt +bal_sheet_left   
						if gross_p_l[0]['gross_profit_loss'] == 'Gross Profit' :                    
							tr_cf_amt.append({'root_type2': 'Income','parent_account2':gross_p_l[0]['gross_profit_loss'],'closing_bal2':gross_p_l[0]['trading_amt'],'cl_crdr2':'Cr','account2':gross_p_l[0]['gross_profit_loss'],'parent_account2': 'INCOME '})
							mbs_rite.append({'parent_account2':bal_sheet_rite[0]['parent_account2']})
							del bal_sheet_rite[0]
							bal_sheet_rite = mbs_rite + tr_cf_amt + bal_sheet_rite

						if net_p_l[0]['gross_profit_loss'] == 'Net Loss' :
							pl_cl_amt.append({'root_type2':net_p_l[0]['type'],'closing_bal2':net_p_l[0]['pnl_amt'],'cl_crdr2':'Cr','parent_account2':net_p_l[0]['gross_profit_loss']})
							bal_sheet_rite =  bal_sheet_rite + pl_cl_amt
						if net_p_l[0]['gross_profit_loss'] == 'Net Profit' :                        
							pl_cl_amt.append({'root_type1':net_p_l[0]['type'],'parent_account1':net_p_l[0]['gross_profit_loss'],'closing_bal1':net_p_l[0]['pnl_amt'],'cl_crdr1':'Dr','account1':net_p_l[0]['gross_profit_loss']})
							bal_sheet_left =bal_sheet_left + pl_cl_amt

			###OK         frappe.msgprint(msg=f" ln-0000-1782 = {bal_sheet_left}||{bal_sheet_rite}    ",title='debug ' )  
			
			#---10/12/2025:Filter for Profit and loss in balance sheet T Format in case of any entry in Period Closing Voucher - guide line of Rajesh bhai
			sql_akb = f" select name \
							from  `tabPeriod Closing Voucher` \
							where docstatus=1 and '{mfilt_fdat}' >= period_start_date and '{mfilt_tdat}' <= period_end_date   "
			sqldata_akb = frappe.db.sql(sql_akb,as_dict=1);
			mcheck = len(sqldata_akb)
			###mcheck = 0
			###           frappe.msgprint(msg=f" check-1800: ABCD = {mcheck}||{bal_sheet_left}||{bal_sheet_rite}  ",title='debug ' )
			#===        
			###---  

			
			if mselect_report == "T Format Balance Sheet" :
				if mfilt_profit_share == 0 :
					net_p_l = hns_pnl_net(mfilt_company,mselect_base_trbal)             #Func.
					pl_cl_amt = []
					if minclude_ac_with_group != 0 :
						if net_p_l[0]['gross_profit_loss'] == 'Net Loss' and mcheck < 1 :
							pl_cl_amt.append({'root_type2':net_p_l[0]['type'],'closing_bal2':net_p_l[0]['pnl_amt'],'cl_crdr2':'Dr','account2':net_p_l[0]['gross_profit_loss']})
							bal_sheet_rite =  bal_sheet_rite + pl_cl_amt                                    

						if net_p_l[0]['gross_profit_loss'] == 'Net Profit' and mcheck < 1  :
							pl_cl_amt.append({'root_type1':net_p_l[0]['type'],'parent_account1':net_p_l[0]['gross_profit_loss'],'closing_bal1':net_p_l[0]['pnl_amt'] ,'cl_crdr1':'Cr','account1':net_p_l[0]['gross_profit_loss']})
							bal_sheet_left =bal_sheet_left + pl_cl_amt
					else :
						if net_p_l[0]['gross_profit_loss'] == 'Net Loss' and mcheck < 1  :
							pl_cl_amt.append({'root_type2':net_p_l[0]['type'],'closing_bal2':net_p_l[0]['pnl_amt'],'cl_crdr2':'Dr','parent_account2':net_p_l[0]['gross_profit_loss']})
							bal_sheet_rite =  bal_sheet_rite + pl_cl_amt
						if net_p_l[0]['gross_profit_loss'] == 'Net Profit' and mcheck < 1  :
							pl_cl_amt.append({'root_type1':net_p_l[0]['type'],'parent_account1':net_p_l[0]['gross_profit_loss'],'closing_bal1':net_p_l[0]['pnl_amt'],'cl_crdr1':'Cr','account1':net_p_l[0]['gross_profit_loss']})
							bal_sheet_left =bal_sheet_left + pl_cl_amt 
			
			###        frappe.msgprint(msg=f" check-1714: ABCD = {bal_sheet_left}||{bal_sheet_rite}  ",title='debug ' )

	#---START 11/08/2025
			
			
			if mselect_report == "T Format Balance Sheet" :
				if mfilt_profit_share == 1 :
					net_p_l = hns_pnl_net(mfilt_company,mselect_base_trbal)             #Func.
					pl_cl_amt = []
					if minclude_ac_with_group != 0 :
						for row in net_p_l :
							if 'Net Loss' in row.get('gross_profit_loss') and '-:-' in row.get('gross_profit_loss') :               
								pl_cl_amt.append({'root_type2':row.get('type'),'closing_bal2':row.get('pnl_amt'),'cl_crdr2':'Dr','account2':row.get('gross_profit_loss'),'parent_account2':'Net Share'})                    
								#bal_sheet_rite =  bal_sheet_rite + pl_cl_amt                                   

							if 'Net Profit' in row.get('gross_profit_loss')  and '-:-' in row.get('gross_profit_loss') : 
								pl_cl_amt.append({'root_type1':row.get('type'),'closing_bal1':row.get('pnl_amt') ,'cl_crdr1':'Cr','account1':row.get('gross_profit_loss'),'parent_account1':'Net Share'})                   
						#---
						if  mcheck  < 1     :
							bal_sheet_left =bal_sheet_left + pl_cl_amt
						#===    
					else :
						for row in net_p_l :
							if  'Net Loss' in row.get('gross_profit_loss') and '-:-' not in row.get('gross_profit_loss') :              
								pl_cl_amt.append({'root_type2':row.get('type'),'closing_bal2':row.get('pnl_amt'),'cl_crdr2':'Dr','parent_account2':row.get('gross_profit_loss'),'parent_account2':'Net Share'})
								#bal_sheet_rite =  bal_sheet_rite + pl_cl_amt
							if 'Net Profit' in row.get('gross_profit_loss')  and '-:-' not in row.get('gross_profit_loss')  :
								pl_cl_amt.append({'root_type1':row.get('type'),'parent_account1':row.get('gross_profit_loss'),'closing_bal1':row.get('pnl_amt'),'cl_crdr1':'Cr','account1':row.get('gross_profit_loss'),'parent_account1':'Net Share'})                 
							
						#---
						if  mcheck < 1     :
							bal_sheet_left =bal_sheet_left + pl_cl_amt 
						#===                           
														
	#---END 11/08/2025

			###OK :          frappe.msgprint(msg=f" check-111: ABCD = {bal_sheet_left}||||{bal_sheet_rite}  ",title='debug ' )

			
			### END Development 16/12/2024 =========================================================================================
	#---10/01/2025
			if minclude_ac_with_group == 1 and mtformat_dr_cr == 1 :
				bal_sheet_left_a = []
				bal_sheet_rite_a = []
				
				for row in bal_sheet_left:
					if row.get('closing_bal1') and row.get('closing_bal1') > 0 :
						bal_sheet_left_a.append(row)
				bal_sheet_left = bal_sheet_left_a

				for row in bal_sheet_rite:
					if row.get('closing_bal2') and  row.get('closing_bal2') > 0 :
						bal_sheet_rite_a.append(row)
				bal_sheet_rite = bal_sheet_rite_a   
	#---
			if minclude_ac_with_group == 0 and mtformat_dr_cr == 1 :
				bal_sheet_left_a = []
				bal_sheet_rite_a = []
				
				for row in bal_sheet_left:
					if row.get('closing_bal1') and row.get('closing_bal1') != 0 :
						row.update({'root_type1':''})               
						bal_sheet_left_a.append(row)

				bal_sheet_left = bal_sheet_left_a

				for row in bal_sheet_rite:
					if row.get('closing_bal2') and  row.get('closing_bal2') != 0 :
						row.update({'root_type2':''})                   
						bal_sheet_rite_a.append(row)
				bal_sheet_rite = bal_sheet_rite_a
	#---
			if minclude_ac_with_group == 0 and mtformat_dr_cr == 0 :
				bal_sheet_left_a = []
				bal_sheet_rite_a = []
				
				for row in bal_sheet_left:
					if row.get('closing_bal1') and row.get('closing_bal1') != 0 :
						bal_sheet_left_a.append(row)

				bal_sheet_left = bal_sheet_left_a

				for row in bal_sheet_rite:
					if row.get('closing_bal2') and  row.get('closing_bal2') != 0 :
						bal_sheet_rite_a.append(row)
				bal_sheet_rite = bal_sheet_rite_a           
			
			
	#---------------------------------------------------------------------------            
			if minclude_ac_with_group == 0 and mtformat_dr_cr == 1 and mselect_report == 'T Format Balance Sheet':
				bal_sheet_left_a = []
				bal_sheet_rite_a = []
				
				for row in bal_sheet_left:
					if row.get('closing_bal1') and row.get('closing_bal1') > 0 :
						bal_sheet_left_a.append(row)
				bal_sheet_left = bal_sheet_left_a

				for row in bal_sheet_rite:
					if row.get('closing_bal2') and  row.get('closing_bal2') > 0 :
						bal_sheet_rite_a.append(row)
				bal_sheet_rite = bal_sheet_rite_a           
	#---
			### OK :          frappe.msgprint(msg=f" check-1259: ABCD = {bal_sheet_left}||||{bal_sheet_rite}  ",title='debug ' )  
			#frappe.msgprint(msg=f" check-111 = {row.get('account1'),row.get('closing_bal1'),row.get('cl_crdr1'),,}  ",title='debug ' ) 
				#NEW WORKNG AREA : Group sub Grouping ================================================================================= 



			
	###---START 26/04/2025 ==================================================================================================
			if mselect_report == 'T Format Trading and PnL':
				for row in bal_sheet_left :
					if row.get('account1') and row.get('account1')=='Gross Profit' and row.get('cl_crdr1')=='Dr':
						bal_sheet_left.append({'root_type1': '- Gross Profit','account1':'Trading- '+row.get('account1'),'closing_bal1': row.get('closing_bal1'), 'cl_crdr1': row.get('cl_crdr1')})
				for row in bal_sheet_rite :
					if row.get('account2') and row.get('account2')=='Gross Loss' and row.get('cl_crdr2')=='Cr':
						bal_sheet_rite.append({'root_type2': '- Gross Profit','account2':'Trading- '+row.get('account2'),'closing_bal2': row.get('closing_bal2'), 'cl_crdr2': row.get('cl_crdr2')})
			
	###---START 26/04/2025 ==================================================================================================
			###                 frappe.msgprint(msg=f" check-1377: ABCD = {bal_sheet_left} ",title='debug ' )

			left_bb = []
			left_cc = []        
			if minclude_ac_with_group == 1 :
				for row in bal_sheet_left:
					if row.get('closing_bal1') and row.get('cl_crdr1') == 'Cr' :
						mcl_bal = row.get('closing_bal1')*-1
						row.update({'closing_bal1':mcl_bal})

				if mtformat_dr_cr == 1 :
					parameters = f"merged,parent_account1,,account1,closing_bal1"           #---10/01/2025
				else:
					parameters = f"merged,root_type1,parent_account1,account1,closing_bal1"
					
				###CHECK :          frappe.msgprint(msg=f" check-1522 = {bal_sheet_left}  ",title='debug ' )

				if mselect_report != 'T Format Trading and PnL' :
					bal_sheet_left = hns.hns_report_grp_subgrp(bal_sheet_left,parameters)
					
					###             frappe.msgprint(msg=f" check-1528 = {bal_sheet_left}  ",title='debug ' )
									

				else :
					for row_b in bal_sheet_left :
						#frappe.msgprint(msg=f" check-1901  = {row_b}  ",title='debug ' )  
						
						if row_b.get('root_type1') and '- Gross Profit' in row_b.get('root_type1') :
							row_b.update({'root_type1':'01 - '+row_b.get('root_type1')})
							left_bb.append(row_b)
						else :
							if row_b.get('root_type1') :                    
								row_b.update({'root_type1':'02 - '+row_b.get('root_type1')})
								left_cc.append(row_b)
						
						#frappe.msgprint(msg=f" check-1901  = {left_cc}  ",title='debug ' )  
						
					parameters = f"merged,root_type1,parent_account1,account1,closing_bal1" 
					
					left_bb = hns.hns_report_grp_subgrp(left_bb,parameters)      
					left_cc = hns.hns_report_grp_subgrp(left_cc,parameters) 

					
							
				for row in bal_sheet_left : 
					if row.get('cl_crdr1') == 0 and row.get('closing_bal1') != 0 :
						mcrdr = 'Dr' if int(row.get('closing_bal1')) > 0 else 'Cr'
						row.update({'cl_crdr1': mcrdr})

				###OK :                 frappe.msgprint(msg=f" check-1424  = {bal_sheet_left}  ",title='debug ' )   


				rite_dd = []
				rite_ee = []        
				for row in bal_sheet_rite:
					if row.get('cl_crdr2') == 'Cr' and row.get('closing_bal2') :
						mcl_bal = row.get('closing_bal2')*-1
						row.update({'closing_bal2':mcl_bal})
				if mtformat_dr_cr == 1 :                    
					parameters = f"merged,parent_account2,,account2,closing_bal2"           #---10/01/2025
				else :              
					parameters = f"merged,root_type2,parent_account2,account2,closing_bal2"

				###frappe.msgprint(msg=f" check-1565 = {bal_sheet_rite}  ",title='debug ' )

				if mselect_report != 'T Format Trading and PnL' :
					bal_sheet_rite = hns.hns_report_grp_subgrp(bal_sheet_rite,parameters)
					
					###                frappe.msgprint(msg=f" check-1570 = {bal_sheet_rite}  ",title='debug ' )
					
				else  :
					for row_b in bal_sheet_rite :
						if row_b.get('root_type2') and '- Gross Profit' in row_b.get('root_type2') :
							row_b.update({'root_type2':'01 - '+row_b.get('root_type2')})
							rite_dd.append(row_b)
						else :
							if row_b.get('root_type2')  :
								row_b.update({'root_type2':'02 - '+row_b.get('root_type2')})
								rite_ee.append(row_b)
							
							
					parameters = f"merged,root_type2,parent_account2,account2,closing_bal2"                     
					rite_dd = hns.hns_report_grp_subgrp(rite_dd,parameters)      
					rite_ee = hns.hns_report_grp_subgrp(rite_ee,parameters)      
				

				for row in bal_sheet_rite :
					if row.get('cl_crdr2') == 0 and row.get('closing_bal2') :
						mcrdr = 'Dr' if int(row.get('closing_bal2')) > 0 else 'Cr'
						row.update({'cl_crdr2': mcrdr})

				###OK :                frappe.msgprint(msg=f" check-2036-A /1349-OK = {bal_sheet_left}  ",title='debug ' )
				#frappe.msgprint(msg=f" check-2036-b /1349-OK = {bal_sheet_rite}  ",title='debug ' )            
				
				
					
	#---START 25/04/2025 =====================================================================================================
				#frappe.msgprint(msg=f" check-1323:  = {len(left_bb)}|{len(rite_dd)}||{len(left_cc)}|{len(rite_ee)}  ",title='debug ' ) 
				###frappe.msgprint(msg=f" check-1324:  = {left_bb}||left{left_cc}  ",title='debug ' )

					###frappe.msgprint(msg=f" check-1324:  = {left_bb}|{rite_dd}||{left_cc}|{rite_ee}  ",title='debug ' )   
				if mselect_report == 'T Format Trading and PnL' :
					left_bb_gt = []
					left_cc_gt = []
					rite_dd_gt = []
					rite_ee_gt = []
					for row in left_bb :
						if 'Grand Total' not in row.get('account1'):
							bal_sheet_left.append(row)
					else :
						left_bb_gt=row
					mtrad = level_two_dict(left_bb,rite_dd,'account1','Grand Total','account2','Grand Total')
					mpl = level_two_dict(left_cc,rite_ee,'account1','Grand Total','account2','Grand Total')
					
					bal_sheet_left = mtrad[0]+ mpl[0]
					bal_sheet_rite = mtrad[1] + mpl[1]
					
					for row in bal_sheet_rite :
						if row.get('cl_crdr2') == 0 and row.get('closing_bal2') :
							mcrdr = 'Dr' if int(row.get('closing_bal2')) > 0 else 'Cr'
							row.update({'cl_crdr2': mcrdr})     
			
	#---END 25/04/2025================================================================================================================

			###OK :          frappe.msgprint(msg=f" check-2068 = {len(bal_sheet_left)}|{len(bal_sheet_rite)}||{bal_sheet_left}||{bal_sheet_rite}  ",title='debug ' )   

					
			#==========================================================================================
			### START New Development 11/12/2024 ======================================================
			#------------------------------------------------------------------------------------------
			for row in bal_sheet_left :
				if row.get('parent_account1') :
					mtrading_pnl = frappe.db.get_value("Account",{'account_name':row.get('parent_account1')},"custom_hns_report_sub_type")
					mtrading_pnl = '' if mtrading_pnl == None else mtrading_pnl
					row.update({'trading_pnl1':mtrading_pnl})

			for row in bal_sheet_rite :
				if row.get('parent_account2') :
					mtrading_pnl = frappe.db.get_value("Account",{'account_name':row.get('parent_account2')},"custom_hns_report_sub_type")
					mtrading_pnl = '' if mtrading_pnl == None else mtrading_pnl
					row.update({'trading_pnl2':mtrading_pnl})
					
			### OK :            frappe.msgprint(msg=f" check-2086: ABCD = {bal_sheet_left}||{bal_sheet_rite}  ",title='debug ' )    
			#------------------------------------------------------------------------------------------

			
			if minclude_ac_with_group == 0 :
				if mselect_report == 'T Format Balance Sheet' and mtformat_dr_cr == 0 :
					bs_left = []
					for row in bal_sheet_left :
						if 'Balance Sheet' in row.get('parent_account1')  or 'LIABILITIES ' in row.get('parent_account1')  or 'Liability' in row.get('root_type1') or row.get('parent_account1') == 'Net Profit'  or row.get('parent_account1') == 'Net Loss':
							bs_left.append(row)
					bal_sheet_left = bs_left
					
					###frappe.msgprint(msg=f" check-1994: CHK = {bal_sheet_left}  ",title='debug ' ) 
					
					bs_rite = []
					for row in bal_sheet_rite :
						if 'Balance Sheet' in row.get('parent_account2')  or 'ASSETS ' in row.get('parent_account2')   or 'Asset' in row.get('root_type2')  or row.get('parent_account2') == 'Net Profit'  or row.get('parent_account2') == 'Net Loss' :
							bs_rite.append(row)
						bal_sheet_rite = bs_rite
				
				if mselect_report == 'T Format Balance Sheet' and mtformat_dr_cr == 1 :
					bs_left = []
					for row in bal_sheet_left :
						#if 'Balance Sheet' in row.get('parent_account1')  or 'LIABILITIES ' in row.get('parent_account1')  or 'Liability' in row.get('root_type1') or row.get('parent_account1') == 'Net Profit'  or row.get('parent_account1') == 'Net Loss' or 'Balance Sheet' in row.get('parent_account1')  or 'ASSETS ' in row.get('parent_account1')   or 'Asset' in row.get('root_type1')  or row.get('parent_account1') == 'Net Profit'  or row.get('parent_account1') == 'Net Loss':
						bs_left.append(row)
					bal_sheet_left = bs_left
					
					
					bs_rite = []
					for row in bal_sheet_rite :
						#if 'Balance Sheet' in row.get('parent_account2')  or 'ASSETS ' in row.get('parent_account2')   or 'Asset' in row.get('root_type2')  or row.get('parent_account2') == 'Net Profit'  or row.get('parent_account2') == 'Net Loss' or 'Balance Sheet' in row.get('parent_account2')  or 'LIABILITIES ' in row.get('parent_account2')  or 'Liability' in row.get('root_type2') or row.get('parent_account2') == 'Net Profit'  or row.get('parent_account2') == 'Net Loss':
						bs_rite.append(row)
						bal_sheet_rite = bs_rite

			### OK :     frappe.msgprint(msg=f" check-2120: ABCD = {bal_sheet_left}||{bal_sheet_rite}  ",title='debug ' )    
					
			###=========================================================================================02/01/2024
			if mtformat_dr_cr == 0 :
				if minclude_ac_with_group == 0 :
					if mselect_report == 'T Format PnL' or mselect_report == 'T Format Trading and PnL' :
						
						pnl_left = []
						for row in bal_sheet_left :
							#frappe.msgprint(msg=f" check-1347: ABCD = {row.get('parent_account1')}||{row.get('root_type1')}||{row.get('parent_account1')}   ",title='debug ' )
							
							if row.get('root_type1') and ('Profit & Loss Statement' in row.get('parent_account1')  or 'EXPENSES ' in row.get('parent_account1')   or 'Expense' in row.get('root_type1') or row.get('parent_account1') == 'Gross Loss' or row.get('parent_account1') == 'Net Profit' ) and row.get('trading_pnl1') != 'Gross Profit'  :
								pnl_left.append(row)
						bal_sheet_left = pnl_left
						
						pnl_rite = []
						for row in bal_sheet_rite :
							if row.get('root_type2') and ('Profit & Loss Statement' in row.get('parent_account2')  or 'INCOME ' in row.get('parent_account2')   or 'Income' in row.get('root_type2')  or row.get('parent_account1') == 'Gross Profit' or row.get('parent_account2') == 'Net Loss') and row.get('trading_pnl2') != 'Gross Profit' :
								pnl_rite.append(row)
						bal_sheet_rite = pnl_rite
			else :
				if minclude_ac_with_group == 0 :
					if mselect_report == 'T Format PnL' or mselect_report == 'T Format Trading and PnL' :
						pnl_left = []
						for row in bal_sheet_left :
							#if ('Profit & Loss Statement' in row.get('parent_account1')  or 'EXPENSES ' in row.get('parent_account1')   or 'Expense' in row.get('root_type1') or row.get('parent_account1') == 'Gross Loss' or row.get('parent_account1') == 'Net Profit' ) and row.get('trading_pnl1') != 'Gross Profit'  :
							pnl_left.append(row)
						bal_sheet_left = pnl_left
						pnl_rite = []
						for row in bal_sheet_rite :
							#if ('Profit & Loss Statement' in row.get('parent_account2')  or 'INCOME ' in row.get('parent_account2')   or 'Income' in row.get('root_type2')  or row.get('parent_account1') == 'Gross Profit' or row.get('parent_account2') == 'Net Loss') and row.get('trading_pnl2') != 'Gross Profit' :
							pnl_rite.append(row)
						bal_sheet_rite = pnl_rite
						
						
			### OK :           frappe.msgprint(msg=f" check-2155: ABCD = {bal_sheet_left}||{bal_sheet_rite}  ",title='debug ' )    
			
			###=========================================================================================
			if mtformat_dr_cr == 1 and minclude_ac_with_group == 0:
				#parameters = f"merged,root_type1,,parent_account1,closing_bal1"
				parameters = f"separate,parent_account1,,parent_account1,closing_bal1"
				
				bal_sheet_left = hns.hns_report_grp_subgrp(bal_sheet_left,parameters)
				
				bal_sheet_left_a = []
				for row in bal_sheet_left :
					if row.get('parent_account1') and 'Total' not in row.get('parent_account1') :
						bal_sheet_left_a.append(row)
				bal_sheet_left =  bal_sheet_left_a                  
						
				
				#parameters = f"merged,root_type2,,parent_account2,closing_bal2"
				parameters = f"separate,parent_account2,,parent_account2,closing_bal2"
				
				bal_sheet_rite = hns.hns_report_grp_subgrp(bal_sheet_rite,parameters)
				
				bal_sheet_rite_a = []
				for row in bal_sheet_rite :
					if row.get('parent_account2') and 'Total' not in row.get('parent_account2') :
						bal_sheet_rite_a.append(row)
				bal_sheet_rite =  bal_sheet_rite_a          
			
			### OK: frappe.msgprint(msg=f" check-1516: ABCD = {bal_sheet_left}||{bal_sheet_rite}  ",title='debug ' )            
			
			### END New Development 11/12/2024 ========================================================================================

	#---10/01/2025
			#frappe.msgprint(msg=f" chk-1252 = {bal_sheet_left}   ",title='debug ' )
			bal_sheet_left_a = []   
			bal_sheet_rite_a = [] 
			m_rite = []
			for row in bal_sheet_left:
				if minclude_ac_with_group == 0 and mtformat_dr_cr == 1 :
					if row.get('parent_account1') and row.get('parent_account1') != '<b>EXPENSES </b>' and row.get('parent_account1') != '<b>INCOME </b>' and '===' not in row.get('parent_account1')  :
						bal_sheet_left_a.append (row)
					bal_sheet_left = bal_sheet_left_a

				#---10/01/2025
			for row in bal_sheet_rite:
				if minclude_ac_with_group == 0  and mtformat_dr_cr == 1 :
					if row.get('parent_account2') and row.get('parent_account2') != '<b>INCOME </b>' and row.get('parent_account2') != '<b>EXPENSES </b>' and '===' not in row.get('parent_account2')  :
						bal_sheet_rite_a.append (row)
					bal_sheet_rite = bal_sheet_rite_a

			### OK:           frappe.msgprint(msg=f" check-2204: ABCD = {bal_sheet_left}||{bal_sheet_rite}  ",title='debug ' )    







			
	#---  Merging / combining Left and Right =====================================================================================================      
			#--- START 10/03/2025 ==========================================================================================
			#frappe.msgprint(msg=f" check-2335: ABCD = {bal_sheet_left}  ",title='debug ' )     
			#frappe.msgprint(msg=f" check-2336: ABCD = {bal_sheet_rite}  ",title='debug ' )
			
			bal_sheet_left_level = []
			bal_sheet_rite_level = []
		
			mn = len(bal_sheet_rite) - len(bal_sheet_left)
			if len(bal_sheet_rite) > len(bal_sheet_left) and minclude_ac_with_group == 1 :
				for row in bal_sheet_left :
					if row.get('account1') and 'Grand Total' not in row.get('account1')  :
						bal_sheet_left_level.append(row)
					else :
						row.update({'formatter':'bold'})
						mrow = row
						while mn :
							bal_sheet_left_level.append({'': 0})
							mn = mn - 1
						bal_sheet_left_level.append(mrow)
				bal_sheet_left = bal_sheet_left_level


			bal_sheet_left_level = []

			
			if len(bal_sheet_left) > len(bal_sheet_rite) and minclude_ac_with_group == 1 :
				mn = len(bal_sheet_left) - len(bal_sheet_rite)          
				for row in bal_sheet_rite :
					if row.get('account2') and 'Grand Total' not in row.get('account2')  :              
						bal_sheet_rite_level.append(row)
					else :
						row.update({'formatter':'bold'})                
						mrow = row
						while mn :
							bal_sheet_rite_level.append({'': 0})
							mn = mn - 1
						bal_sheet_rite_level.append(mrow)
				bal_sheet_rite = bal_sheet_rite_level           
			#--- END 10/03/2025  =======================================================================================  


			fld_list1 = 'root_type1,parent_account1,account1,closing_bal1,cl_crdr1'
			fld_list2 = 'root_type2,parent_account2,account2,closing_bal2,cl_crdr2'

			new_report_data = hns.hns_join_dict(bal_sheet_left,bal_sheet_rite,fld_list1,fld_list2)  
			
			
			###          frappe.msgprint(msg=f" check-1594: ABCD = {new_report_data}  ",title='debug ' )          
				
				
	#---10/01/2025
			m_header= [{'parent_account1_1': '<b>EXPENSES </b>','parent_account2_2': '<b>INCOME </b>'}]
			if mtformat_dr_cr == 1 and minclude_ac_with_group == 0 and mselect_report != 'T Format Balance Sheet' : 
				new_report_data = m_header + new_report_data
			
			if mtformat_dr_cr == 1 and minclude_ac_with_group == 1 and mselect_report != 'T Format Balance Sheet' :
				m_header= [{'account1_1': '<b>EXPENSES </b>','account2_2': '<b>INCOME </b>'}]       
				new_report_data = m_header + new_report_data

			if mtformat_dr_cr == 0 and minclude_ac_with_group == 0 and mselect_report != 'T Format Balance Sheet' :
				m_header= [{'parent_account1_1': '<b>EXPENSES </b>','parent_account2_2': '<b>INCOME </b>'}]     
				new_report_data = m_header + new_report_data
				
			if mtformat_dr_cr == 1 and mselect_report == 'T Format Balance Sheet' :
				m_header= [{'account1_1': '<b>LIABILITIES </b>','account2_2': '<b>ASSETS </b>'}]        
				new_report_data = m_header + new_report_data
				
			if minclude_ac_with_group == 0 and mtformat_dr_cr == 1 and mselect_report == 'T Format Balance Sheet':
				m_header= [{'parent_account1_1': '<b>LIABILITIES </b>','parent_account2_2': '<b>ASSETS </b>'}]
				new_report_data = m_header + new_report_data

			if mtformat_dr_cr == 0 and minclude_ac_with_group == 0 and mselect_report == 'T Format Balance Sheet' :
				m_header= [{'parent_account1_1': '<b>LIABILITIES </b>','parent_account2_2':  '<b>ASSETS </b>'}]     
				new_report_data = m_header + new_report_data                
					
			### OK: frappe.msgprint(msg=f" chk-2410 = {new_report_data}   ",title='debug ' ) 
	#---
	#--- Total Area =====================================================
			msum1=0
			msum2=0
			mroot_liability=''
			mparent_l_total=''
			mparent_a_total=0

			for row in new_report_data  :
				mroot_liability='Liability'
				if mselect_report == 'T Format Balance Sheet' :
					mparent_l_total = mbold_on+'Total '+mbold_off
					
				if mselect_report == 'T Format PnL' or mselect_report == 'T Format Trading and PnL':
					mparent_l_total = mbold_on+'Total '+mbold_off
				
				if mselect_report == 'T Format Trading' :           
					mparent_l_total = mbold_on+'Total '+mbold_off
				if mselect_report == 'T Format Balance Sheet' :
					mparent_a_total = mbold_on+'Total '+mbold_off
					
				if mselect_report == 'T Format PnL' or mselect_report == 'T Format Trading and PnL':
					mparent_a_total = mbold_on+'Total '+mbold_off   
					
				if mselect_report == 'T Format Trading' :
					mparent_a_total = mbold_on+'Total '+mbold_off           

				factr1= 1 if row.get('cl_crdr1_1')=='Dr' else -1
				factr2= 1 if row.get('cl_crdr2_2')=='Dr' else -1
				cl_bal1_1=0 if row.get('closing_bal1_1') == None else row.get('closing_bal1_1')
				cl_bal2_2=0 if row.get('closing_bal2_2') == None else row.get('closing_bal2_2')
				
				###frappe.msgprint(msg=f" chk-000 = {msum1}|{cl_bal1_1}|{factr1}||||{row}   ",title='debug ' )  
				###frappe.msgprint(msg=f" chk-111 = {msum2}|{cl_bal2_2}|{factr2}||||{row}   ",title='debug ' )

				if  row.get('root_type1_1')=='Liability' or row.get('root_type1_1')=='Expense' or row.get('parent_account1_1')== 'Gross Profit'  or row.get('parent_account1_1')== 'Gross Loss'  or row.get('parent_account1_1') == 'Net Profit'  or row.get('parent_account1_1')  == 'Net Loss' or row.get('parent_account1_1') :      
					msum1=msum1+cl_bal1_1*factr1            

				if  row.get('root_type2_2')=='Asset' or row.get('root_type2_2')=='Income' or row.get('parent_account2_2')== 'Gross Loss' or row.get('parent_account2_2')== 'Gross Profit'  or row.get('parent_account2_2') == 'Net Loss'  or row.get('parent_account2_2')  == 'Net Profit' or row.get('parent_account2_2') :    
					msum2=msum2+cl_bal2_2*factr2                

			mcrdr_1 = 'Dr' if msum1>0 else 'Cr'
			mcrdr_2='Dr' if msum2>0 else 'Cr'
			msum1=abs(msum1)
			msum2=abs(msum2)

			if minclude_ac_with_group == 0  :
				new_report_data.append({'root_type1_1':mroot_liability,'parent_account1_1':mparent_l_total,'root_type2_2':mparent_a_total,'parent_account2_2':mparent_a_total,\
				'closing_bal1_1':msum1,'closing_bal2_2':msum2,'cl_crdr1_1':mcrdr_1,'cl_crdr2_2':mcrdr_2})

			
	### OK :  frappe.msgprint(msg=f" chk-2462 = {new_report_data}   ",title='debug ' ) 
			
			for rowa in new_report_data  :
	#---24/03/2026
				#if mselect_report != 'T Format Trading' and minclude_ac_with_group == 0 :
				if minclude_ac_with_group == 1 : 
					if rowa.get('closing_bal1_1') and float(rowa.get('closing_bal1_1')) < 0 :
						mcb = abs(rowa.get('closing_bal1_1'))
						mcrdr = 'Cr'
						rowa.update({'closing_bal1_1':mcb,'cl_crdr1_1':mcrdr})
					elif rowa.get('closing_bal1_1') and float(rowa.get('closing_bal1_1')) > 0 :
						mcrdr = 'Dr'
						rowa.update({'cl_crdr1_1':mcrdr})


				###frappe.msgprint(msg=f" chk-0000 = {rowa}   ",title='debug ' )      
				
				if minclude_ac_with_group == 1 : 
					if rowa.get('closing_bal2_2') and float(rowa.get('closing_bal2_2')) < 0 :
						mcb = abs(rowa.get('closing_bal2_2'))
						mcrdr = 'Cr'
						rowa.update({'closing_bal2_2':mcb,'cl_crdr2_2':mcrdr})
					elif rowa.get('closing_bal2_2') and float(rowa.get('closing_bal2_2')) > 0 :
						mcrdr = 'Dr'
						rowa.update({'cl_crdr2_2':mcrdr})
			
				
				###frappe.msgprint(msg=f" chk-1111 = {rowa}   ",title='debug ' )                
	#===

				if rowa.get('closing_bal1_1')==0 :
					rowa.update({'account1_1':''})
				if rowa.get('closing_bal2_2')==0 :
					rowa.update({'account2_2':''})
					
					
	#===07/01/2025
				#           frappe.msgprint(msg=f" ln-111 = {rowa}  ",title='debug ' )

				
				
				if mselect_report == 'T Format Trading and PnL' :
					""" #=====================================================================================================
					if mtformat_dr_cr == 1 and rowa.get('root_type1_1') and 'Income - Gross Profit' in rowa.get('root_type1_1'):            
						rowa.update({'root_type1_1':'<b>==== Income - Gross Profit ==== </b>'})
						
					if rowa.get('parent_account1_1') and mtformat_dr_cr == 1 and rowa.get('parent_account1_1') and  'INCOME ' in rowa.get('parent_account1_1') :            
						rowa.update({'parent_account1_1':'<b>EXPENSES </b>'})
						
					if mtformat_dr_cr == 1 and rowa.get('parent_account2_2') and '==== EXPENSE ====' in rowa.get('parent_account2_2') :                
						rowa.update({'parent_account2_2':'<b>==== INCOME ==== </b>'})
						
					if rowa.get('parent_account2_2') and mtformat_dr_cr == 1 and rowa.get('parent_account2_2') and  'EXPENSES ' in rowa.get('parent_account2_2') :            
						rowa.update({'parent_account2_2':'<b>INCOME </b>'})
						
					if mtformat_dr_cr == 1 and rowa.get('account2_2') and '==== EXPENSE ====' in rowa.get('account2_2') :
						rowa.update({'account2_2':'<b>==== INCOME ==== </b>'})  
					""" #=====================================================================================================
				else :
					if mtformat_dr_cr == 1 and rowa.get('parent_account1_1') and '==== INCOME ==== ' in rowa.get('parent_account1_1'):          
						rowa.update({'parent_account1_1':'<b>==== EXPENSE ==== </b>'})
					if rowa.get('parent_account1_1') and mtformat_dr_cr == 1 and rowa.get('parent_account1_1') and  'INCOME ' in rowa.get('parent_account1_1') :            
						rowa.update({'parent_account1_1':'<b>EXPENSES </b>'})
					if mtformat_dr_cr == 1 and rowa.get('parent_account2_2') and '==== EXPENSE ====' in rowa.get('parent_account2_2') :                
						rowa.update({'parent_account2_2':'<b>==== INCOME ==== </b>'})   
					if rowa.get('parent_account2_2') and mtformat_dr_cr == 1 and rowa.get('parent_account2_2') and  'EXPENSES ' in rowa.get('parent_account2_2') :            
						rowa.update({'parent_account2_2':'<b>INCOME </b>'})
					if mtformat_dr_cr == 1 and rowa.get('account2_2') and '==== EXPENSE ====' in rowa.get('account2_2') :
						rowa.update({'account2_2':'<b>==== INCOME ==== </b>'})

			report_data = new_report_data
			
			### :  frappe.msgprint(msg=f" chk-2534 = {new_report_data}   ",title='debug ' ) 

			

			#---        
			#==========================================================================================================================
			### END New development 16/08/2024 ==========================================================================================
			
				



		
			
		
		elif mselect_report == 'Gross/Net PnL' : 
			mfrom = f"  FROM `tabHns Trial Balance Detail` as t "
			mjoin = f"  join `tabAccount` as account  on  t.account  = account.name    "
			#-------
			where1 = f" account.company = '{mfilt_company}'  "
			where2 = f" and t.parent = '{mselect_base_trbal}' "
			order_by = f" order by account.root_type, account.parent_account "
			#------------
			gross_op_income = 0
			gross_cl_income = gross_op_exp = gross_cl_exp = net_cl_income = net_op_exp = net_cl_exp = net_op_income = gross_op_profit = gross_cl_profit =op_asset =cl_asset = op_liab = cl_liab = gross_op_income 
			#---- 
			gross_inc_hdr = []
			gross_exp_hdr = []
			net_inc_hdr = []
			net_exp_hdr = []
			asset_hdr = []
			liab_hdr = []
			#------------
			where_root_types = f" and account.root_type  = 'Expense' and ifnull(account.custom_hns_report_sub_type,'') = 'Gross Profit' "
			sql_summ = f"select account.root_type,account.parent_account, \
								round(sum(t.opening_dr_bal),{mdecimal}) as opening_dr_bal,round(sum(t.opening_cr_bal),{mdecimal}) as opening_cr_bal,\
								round(sum(t.period_dr_tot),{mdecimal}) as period_dr_tot,round(sum(t.period_cr_tot),{mdecimal}) as period_cr_tot,\
								round(sum(t.closing_dr_bal),{mdecimal}) as closing_dr_bal,round(sum(t.closing_cr_bal),{mdecimal}) as closing_cr_bal \
						{mfrom} {mjoin} where {where1} {where2}  {where_root_types}  group by account.root_type,parent_account order by account.root_type,parent_account "
			gross_exp_data = frappe.db.sql(sql_summ, as_dict=True);
			#---- 
			where_root_types = f" and account.root_type  = 'Income' and ifnull(account.custom_hns_report_sub_type,'') = 'Gross Profit' "
			sql_summ = f"select account.root_type,account.parent_account, \
								round(sum(t.opening_dr_bal),{mdecimal}) as opening_dr_bal,round(sum(t.opening_cr_bal),{mdecimal}) as opening_cr_bal,\
								round(sum(t.period_dr_tot),{mdecimal}) as period_dr_tot,round(sum(t.period_cr_tot),{mdecimal}) as period_cr_tot,\
								round(sum(t.closing_dr_bal),{mdecimal}) as closing_dr_bal,round(sum(t.closing_cr_bal),{mdecimal}) as closing_cr_bal \
						{mfrom} {mjoin} where {where1} {where2}  {where_root_types}  group by account.root_type,parent_account order by account.root_type,parent_account "
			gross_inc_data = frappe.db.sql(sql_summ, as_dict=True);
			#---- 
			where_root_types = f" and account.root_type  = 'Expense' and ifnull(custom_hns_report_sub_type,'') != 'Gross Profit' "
			sql_summ = f"select account.root_type,account.parent_account, \
								round(sum(t.opening_dr_bal),{mdecimal}) as opening_dr_bal,round(sum(t.opening_cr_bal),{mdecimal}) as opening_cr_bal,\
								round(sum(t.period_dr_tot),{mdecimal}) as period_dr_tot,round(sum(t.period_cr_tot),{mdecimal}) as period_cr_tot,\
								round(sum(t.closing_dr_bal),{mdecimal}) as closing_dr_bal,round(sum(t.closing_cr_bal),{mdecimal}) as closing_cr_bal \
						{mfrom} {mjoin} where {where1} {where2}  {where_root_types}  group by account.root_type,parent_account order by account.root_type,parent_account "
			net_exp_data = frappe.db.sql(sql_summ, as_dict=True);
						
			#---- 
			where_root_types = f" and account.root_type  = 'Income' and ifnull(custom_hns_report_sub_type,'') != 'Gross Profit' "
			sql_summ = f"select account.root_type,account.parent_account, \
								round(sum(t.opening_dr_bal),{mdecimal}) as opening_dr_bal,round(sum(t.opening_cr_bal),{mdecimal}) as opening_cr_bal,\
								round(sum(t.period_dr_tot),{mdecimal}) as period_dr_tot,round(sum(t.period_cr_tot),{mdecimal}) as period_cr_tot,\
								round(sum(t.closing_dr_bal),{mdecimal}) as closing_dr_bal,round(sum(t.closing_cr_bal),{mdecimal}) as closing_cr_bal \
						{mfrom} {mjoin} where {where1} {where2}   {where_root_types}  group by account.root_type,parent_account order by account.root_type,parent_account "
			net_inc_data = frappe.db.sql(sql_summ, as_dict=True);
			#---- 
			where_root_types = f" and account.root_type  = 'Asset'  "
			sql_summ = f"select account.root_type,account.parent_account, \
								round(sum(t.opening_dr_bal),{mdecimal}) as opening_dr_bal,round(sum(t.opening_cr_bal),{mdecimal}) as opening_cr_bal,\
								round(sum(t.period_dr_tot),{mdecimal}) as period_dr_tot,round(sum(t.period_cr_tot),{mdecimal}) as period_cr_tot,\
								round(sum(t.closing_dr_bal),{mdecimal}) as closing_dr_bal,round(sum(t.closing_cr_bal),{mdecimal}) as closing_cr_bal \
						{mfrom} {mjoin} where {where1} {where2}  {where_root_types}  group by account.root_type,parent_account order by account.root_type,parent_account "
			asset_data = frappe.db.sql(sql_summ, as_dict=True);
			#---- 
			where_root_types = f" and account.root_type  = 'Liability'  "
			sql_summ = f"select account.root_type,account.parent_account, \
								round(sum(t.opening_dr_bal),{mdecimal}) as opening_dr_bal,round(sum(t.opening_cr_bal),{mdecimal}) as opening_cr_bal,\
								round(sum(t.period_dr_tot),{mdecimal}) as period_dr_tot,round(sum(t.period_cr_tot),{mdecimal}) as period_cr_tot,\
								round(sum(t.closing_dr_bal),{mdecimal}) as closing_dr_bal,round(sum(t.closing_cr_bal),{mdecimal}) as closing_cr_bal \
						{mfrom} {mjoin} where {where1} {where2}  {where_root_types}  group by account.root_type,parent_account order by account.root_type,parent_account "
			liab_data = frappe.db.sql(sql_summ, as_dict=True);
			#======================================
			gross_inc_hdr.append({'parent_account':mbold_on+'GROSS INCOME '+mbold_off})
			for row in gross_inc_data : 
				cparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				copening_dr_bal = 0 if row.get('opening_dr_bal') == None else row.get('opening_dr_bal')
				copening_cr_bal = 0 if row.get('opening_cr_bal') == None else row.get('opening_cr_bal')
				cclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
				cclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
				copening_bal = copening_dr_bal-copening_cr_bal
				cclosing_bal = cclosing_dr_bal-cclosing_cr_bal
				copn_crdr = 'Cr' if copening_bal <0 else 'Dr'
				ccl_crdr = 'Cr' if cclosing_bal <0 else 'Dr'
				gross_op_income = gross_op_income+copening_bal
				gross_cl_income = gross_cl_income+cclosing_bal
				row.update({'parent_account':hns.hns_mn(cparent_account,'Account'),'opening_bal':abs(copening_bal),'closing_bal':abs(cclosing_bal),'opn_crdr':copn_crdr,'cl_crdr':ccl_crdr})
			#---- 
			ccl_crdr = 'Dr' if mclosing_stock_val <0 else 'Cr'
			gross_inc_data.append({'parent_account':'Closing Stock Value ','closing_bal':abs(mclosing_stock_val),'cl_crdr':ccl_crdr})
			#frappe.msgprint(msg=f" chk-1922 = {gross_inc_data}   ",title='debug ' )        
			#----
			gross_cl_income = gross_cl_income+(-1)*mclosing_stock_val
			ccl_crdr = 'Cr' if gross_cl_income <0 else 'Dr'
			cop_crdr = 'Cr' if gross_op_income <0 else 'Dr'
			gross_inc_data.append({'parent_account':mbold_on+'Total Income =>'+mbold_off,'opening_bal':abs(gross_op_income),'closing_bal':abs(gross_cl_income),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			#======================================
			gross_exp_hdr.append({'parent_account':mbold_on+'GROSS PROFIT EXPENSES '+mbold_off})
			for row in gross_exp_data : 
				cparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				copening_dr_bal = 0 if row.get('opening_dr_bal') == None else row.get('opening_dr_bal')
				copening_cr_bal = 0 if row.get('opening_cr_bal') == None else row.get('opening_cr_bal')
				cclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
				cclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
				copening_bal = copening_dr_bal-copening_cr_bal
				cclosing_bal = cclosing_dr_bal-cclosing_cr_bal
				copn_crdr = 'Cr' if copening_bal <0 else 'Dr'
				ccl_crdr = 'Cr' if cclosing_bal <0 else 'Dr'
				gross_op_exp = gross_op_exp+copening_bal
				gross_cl_exp = gross_cl_exp+cclosing_bal
				row.update({'parent_account':hns.hns_mn(cparent_account,'Account'),'opening_bal':abs(copening_bal),'closing_bal':abs(cclosing_bal),'opn_crdr':copn_crdr,'cl_crdr':ccl_crdr})
			#----
			ccl_crdr = 'Cr' if gross_cl_exp <0 else 'Dr'
			cop_crdr = 'Cr' if gross_op_exp <0 else 'Dr'
			gross_exp_data.append({'parent_account':mbold_on+'Total Expenses =>'+mbold_off,'opening_bal':abs(gross_op_exp),'closing_bal':abs(gross_cl_exp),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})

			#-- 
			gross_cl_profit = gross_cl_income+gross_cl_exp
			gross_op_profit = gross_op_income+gross_op_exp
			pnl_rmk = 'Gross Profit' if gross_cl_profit<0 else 'Gross Loss' 
			#pnl_rmk = mbold_on+'Gross Profit '+mbold_off 
			ccl_crdr = 'Dr' if gross_cl_profit <0 else 'Cr'
			cop_crdr = 'Dr' if gross_op_profit <0 else 'Cr'
			gross_exp_data.append({'parent_account':pnl_rmk,'closing_bal':abs(gross_cl_profit),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			gross_exp_data.append({'parent_account':mbold_on+'Total =>'+mbold_off,'closing_bal':abs(gross_cl_exp+(-1)*gross_cl_profit),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
		
		
			#======================================
			net_inc_hdr.append({'parent_account':mbold_on+'NET PROFIT INCOME '+mbold_off})
			net_inc_data.append({'parent_account':'Gross Profit C/f =>','opening_bal':abs(gross_op_profit),\
					'closing_bal':abs(gross_cl_profit),'closing_cr_bal':abs(gross_cl_profit),'closing_dr_bal':0,\
					'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			for row in net_inc_data : 
				cparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				copening_dr_bal = 0 if row.get('opening_dr_bal') == None else row.get('opening_dr_bal')
				copening_cr_bal = 0 if row.get('opening_cr_bal') == None else row.get('opening_cr_bal')
				cclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
				cclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
				copening_bal = copening_dr_bal-copening_cr_bal
				cclosing_bal = cclosing_dr_bal-cclosing_cr_bal
				copn_crdr = 'Cr' if copening_bal <0 else 'Dr'
				ccl_crdr = 'Cr' if cclosing_bal <0 else 'Dr'
				net_op_income = net_op_income+copening_bal
				net_cl_income = net_cl_income+cclosing_bal
				row.update({'parent_account':hns.hns_mn(cparent_account,'Account'),'opening_bal':abs(copening_bal),'closing_bal':abs(cclosing_bal),'opn_crdr':copn_crdr,'cl_crdr':ccl_crdr})
			#---- 
			ccl_crdr = 'Dr' if mclosing_stock_val <0 else 'Cr'
			net_inc_data.append({'parent_account':'Closing Stock Value ','closing_bal':abs(mclosing_stock_val),'cl_crdr':ccl_crdr})
			#frappe.msgprint(msg=f" chk-1980 = {net_inc_data}   ",title='debug ' )          
			#----
			net_cl_income = net_cl_income+(-1)*mclosing_stock_val
			ccl_crdr = 'Cr' if net_cl_income <0 else 'Dr'
			cop_crdr = 'Cr' if net_op_income <0 else 'Dr'
			net_inc_data.append({'parent_account':mbold_on+'Total Income =>'+mbold_off,'opening_bal':abs(net_op_income),'closing_bal':abs(net_cl_income),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			#======================================
			net_exp_hdr.append({'parent_account':mbold_on+'NET PROFIT EXPENSES '+mbold_off})
			for row in net_exp_data : 
				cparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				copening_dr_bal = 0 if row.get('opening_dr_bal') == None else row.get('opening_dr_bal')
				copening_cr_bal = 0 if row.get('opening_cr_bal') == None else row.get('opening_cr_bal')
				cclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
				cclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
				copening_bal = copening_dr_bal-copening_cr_bal
				cclosing_bal = cclosing_dr_bal-cclosing_cr_bal
				copn_crdr = 'Cr' if copening_bal <0 else 'Dr'
				ccl_crdr = 'Cr' if cclosing_bal <0 else 'Dr'
				net_op_exp = net_op_exp+copening_bal
				net_cl_exp = net_cl_exp+cclosing_bal
				row.update({'parent_account':hns.hns_mn(cparent_account,'Account'),'opening_bal':abs(copening_bal),'closing_bal':abs(cclosing_bal),'opn_crdr':copn_crdr,'cl_crdr':ccl_crdr})
			#----
			ccl_crdr = 'Cr' if net_cl_exp <0 else 'Dr'
			cop_crdr = 'Cr' if net_op_exp <0 else 'Dr'
			net_exp_data.append({'parent_account':mbold_on+'Total Expenses =>'+mbold_off,'opening_bal':abs(net_op_exp),'closing_bal':abs(net_cl_exp),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			#-- 
			net_cl_profit = net_cl_income+net_cl_exp
			net_op_profit = net_op_income+net_op_exp
			pnl_rmk = 'Net Profit' if net_cl_profit<0 else 'Net Loss' 
			#pnl_rmk = mbold_on+'Net Profit '+mbold_off 
			ccl_crdr = 'Dr' if net_cl_profit <0 else 'Cr'
			cop_crdr = 'Dr' if net_op_profit <0 else 'Cr'
			net_exp_data.append({'parent_account':pnl_rmk,'closing_bal':abs(net_cl_profit),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			net_exp_data.append({'parent_account':mbold_on+'Total =>'+mbold_off,'closing_bal':abs(net_cl_exp+(-1)*net_cl_profit),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			#======================================
			asset_hdr.append({'parent_account':mbold_on+'ASSETS '+mbold_off})
			for row in asset_data : 
				cparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				copening_dr_bal = 0 if row.get('opening_dr_bal') == None else row.get('opening_dr_bal')
				copening_cr_bal = 0 if row.get('opening_cr_bal') == None else row.get('opening_cr_bal')
				cclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
				cclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
				copening_bal = copening_dr_bal-copening_cr_bal
				cclosing_bal = cclosing_dr_bal-cclosing_cr_bal
				copn_crdr = 'Cr' if copening_bal <0 else 'Dr'
				ccl_crdr = 'Cr' if cclosing_bal <0 else 'Dr'
				op_asset = op_asset+copening_bal
				cl_asset = cl_asset+cclosing_bal
				row.update({'parent_account':hns.hns_mn(cparent_account,'Account'),'opening_bal':abs(copening_bal),'closing_bal':abs(cclosing_bal),'opn_crdr':copn_crdr,'cl_crdr':ccl_crdr})
			#---- 
			ccl_crdr = 'Dr' if mclosing_stock_val >0 else 'Cr'
			asset_data.append({'parent_account':'Closing Stock Value ','closing_bal':abs(mclosing_stock_val),'cl_crdr':ccl_crdr})
			#frappe.msgprint(msg=f" chk-2032 = {asset_data}   ",title='debug ' )    
			#---- 
			cl_asset = cl_asset+mclosing_stock_val
			ccl_crdr = 'Cr' if cl_asset <0 else 'Dr'
			cop_crdr = 'Cr' if op_asset <0 else 'Dr'
			asset_data.append({'parent_account':mbold_on+'Total =>'+mbold_off,'opening_bal':abs(op_asset),'closing_bal':abs(cl_asset),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
		
		
			#======================================
			liab_hdr.append({'parent_account':mbold_on+'LIABILITIES '+mbold_off})
			for row in liab_data : 
				cparent_account = '' if row.get('parent_account') == None else row.get('parent_account')
				copening_dr_bal = 0 if row.get('opening_dr_bal') == None else row.get('opening_dr_bal')
				copening_cr_bal = 0 if row.get('opening_cr_bal') == None else row.get('opening_cr_bal')
				cclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
				cclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
				copening_bal = copening_dr_bal-copening_cr_bal
				cclosing_bal = cclosing_dr_bal-cclosing_cr_bal
				copn_crdr = 'Cr' if copening_bal <0 else 'Dr'
				ccl_crdr = 'Cr' if cclosing_bal <0 else 'Dr'
				op_liab = op_liab+copening_bal
				cl_liab = cl_liab+cclosing_bal
				row.update({'parent_account':hns.hns_mn(cparent_account,'Account'),'opening_bal':abs(copening_bal),'closing_bal':abs(cclosing_bal),'opn_crdr':copn_crdr,'cl_crdr':ccl_crdr})
			#--------------------- 
			ccl_crdr = 'Cr' if net_cl_profit <0 else 'Dr'
			cop_crdr = 'Cr' if net_op_profit <0 else 'Dr'
			liab_data.append({'parent_account':'Net Profit C/F','opening_bal':abs(net_op_profit),'closing_bal':abs(net_cl_profit),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			#---- 
			cl_liab = cl_liab+net_cl_profit
			ccl_crdr = 'Cr' if cl_liab <0 else 'Dr'
			cop_crdr = 'Cr' if op_liab <0 else 'Dr'
			liab_data.append({'parent_account':mbold_on+'Total =>'+mbold_off,'opening_bal':abs(op_liab),'closing_bal':abs(cl_liab),'opn_crdr':cop_crdr,'cl_crdr':ccl_crdr})
			#------
			fdat_fmt = hns.hns_date_2_fmtdate(mfilt_fdat,mode='ddmmmyy') 
			tdat_fmt = hns.hns_date_2_fmtdate(mfilt_tdat,mode='ddmmmyy') 
			#------
			gross_pnl_hdr = [{'parent_account':h4_on+f'Gross Profit & Loss Statement '+h4_off}]
			gross_pnl_hdr = gross_pnl_hdr+[{'parent_account':mbold_on+f'For the period  : {fdat_fmt} to {tdat_fmt}'+mbold_off}]
			#---
			net_pnl_hdr = [{'parent_account':h4_on+f'Net Profit & Loss Statement '+h4_off}]
			net_pnl_hdr = net_pnl_hdr+[{'parent_account':mbold_on+f'For the period  : {fdat_fmt} to {tdat_fmt}'+mbold_off}]
			#---
			bs_hdr = [{'parent_account':h4_on+f'Balance Sheet '+h4_off}]
			bs_hdr = bs_hdr+[{'parent_account':mbold_on+f'As on  : {tdat_fmt}'+mbold_off}]
			#------
			blank_line = [{}]
			report_data = gross_pnl_hdr+blank_line+gross_inc_hdr+gross_inc_data+blank_line+gross_exp_hdr+gross_exp_data+\
						blank_line+net_pnl_hdr+blank_line+net_inc_hdr+net_inc_data+blank_line+net_exp_hdr+net_exp_data+\
						blank_line+bs_hdr+blank_line+asset_hdr+asset_data +blank_line+liab_hdr+liab_data  #------ +asset_data+liab_data
		
		#==========================================================================================================================
		elif mselect_report ==  "T Format Trial Balance" : 
			mfrom = "  FROM `tabHns Trial Balance Detail` as t "
			mjoin = " left join tabAccount as account on t.account=account.name  "
			#-------
			where1 = f"  t.parent = '{mselect_base_trbal}' "
			where2 = ""
			order_by = f" order by account.root_type, account.parent_account "
			sql_det = f"select account.root_type,account.parent_account,account.account_name as account_dr, \
								round(t.closing_dr_bal,{mdecimal}) closing_dr_bal \
						{mfrom} {mjoin} where t.closing_dr_bal >0 and  {where1} {where_root_filter} {order_by} "
			det_data_dr = frappe.db.sql(sql_det, as_dict=True);

			# frappe.msgprint(msg=f" chk-3138 = {sql_det}   ",title='debug ' )   
   
			merged_separate = 'merged'  
			parameters = f"{merged_separate},root_type,parent_account,account_dr,closing_dr_bal"
			det_data_dr = hns.hns_report_grp_subgrp(det_data_dr,parameters)
			#------- 
			sql_det = f"select account.root_type,account.parent_account,account.account_name as account_cr, \
								round(t.closing_cr_bal,{mdecimal}) closing_cr_bal \
						{mfrom} {mjoin} where t.closing_cr_bal >0 and  {where1} {where_root_filter} {order_by} "
			det_data_cr = frappe.db.sql(sql_det, as_dict=True);
			parameters = f"{merged_separate},root_type,parent_account,account_cr,closing_cr_bal"
			det_data_cr = hns.hns_report_grp_subgrp(det_data_cr,parameters)
			
			
			#------ 
			dr_rows = len(det_data_dr)
			cr_rows = len(det_data_cr)
			max_rows = dr_rows if dr_rows>cr_rows else cr_rows
			i = 1
			report_data = []
			if dr_rows>cr_rows : 
				for row in det_data_dr :
					row.update({'srno':i})
					maccount_dr = '' if row.get('account_dr') == None else row.get('account_dr')
					mclosing_dr_bal = 0 if row.get('closing_dr_bal') == None else row.get('closing_dr_bal')
					report_data.append({'srno':i,'account_dr':maccount_dr,'closing_dr_bal':mclosing_dr_bal})
					i = i+1 
				#------- 
				i = 1
				for row in det_data_cr :
					row.update({'srno':i})
					i = i+1 
				#------- 
				maccount=''
				mclosing_bal = 0 
				for row in report_data :
					cur_row = row.get('srno')
					for cr_row in det_data_cr : 
						cr_cur_row = cr_row.get('srno')
						if cr_cur_row == cur_row : 
							maccount = '' if cr_row.get('account_cr') == None else cr_row.get('account_cr')
							mclosing_bal = 0 if cr_row.get('closing_cr_bal') == None else cr_row.get('closing_cr_bal')
							break 
					row.update({'account_cr':maccount,'closing_cr_bal':mclosing_bal})
			else : 
				for row in det_data_cr :
					row.update({'srno':i})
					maccount_cr = '' if row.get('account_cr') == None else row.get('account_cr')
					mclosing_cr_bal = 0 if row.get('closing_cr_bal') == None else row.get('closing_cr_bal')
					report_data.append({'srno':i,'account_cr':maccount_cr,'closing_cr_bal':mclosing_cr_bal})
					i = i+1 
				#------- 
				i = 1
				for row in det_data_dr :
					row.update({'srno':i})
					i = i+1 
				#------- 
				maccount=''
				mclosing_bal = 0 
				for row in report_data :
					cur_row = row.get('srno')
					for dr_row in det_data_dr : 
						dr_cur_row = dr_row.get('srno')
						if dr_cur_row == cur_row : 
							#maccount = '' if dr_row.get('account_dr') == None else cr_row.get('account_dr')
							maccount = '' if dr_row.get('account_dr') == None else dr_row.get('account_dr')
							mclosing_bal = 0 if dr_row.get('closing_dr_bal') == None else dr_row.get('closing_dr_bal')
							break 
					row.update({'account_dr':maccount,'closing_dr_bal':mclosing_bal})
		
		###    frappe.msgprint(msg=f" chk-2873 = {report_data}   ",title='debug ' ) 
		#----- 
		report_header = f'<h4>{mselect_report} : </h4>{mreport_header_prefix} {mfilt_period} {mreport_header_suffix} {order_by}'

		### frappe.msgprint(msg=f" chk-3138 = {report_data}   ",title='debug ' )   
		 

		report_columns=[]
		if mselect_report ==  'Trial Balance'  or mselect_report == 'Trial Balance with Gross/Net Profit': 
			if mshow_separate_grp_subgrp == 1 : 
				report_columns=report_columns+hns.create_cols("root_type","Account Type",'Data','left',150)
				report_columns=report_columns+hns.create_cols("parent_account","Account Group",'Data','left',250)
			report_columns=report_columns+hns.create_cols("account","Account",'Data','left',300)
			if mselect_report == 'Trial Balance with Gross/Net Profit' : 
				report_columns=report_columns+hns.create_cols("custom_hns_report_sub_type","Sub Type",'Data','left',100)
		
			if mshow_compact == 1 :
				report_columns=report_columns+hns.create_cols("opening_bal","Opening Bal",'Float','right',150,mdecimal)
				report_columns=report_columns+hns.create_cols("opn_crdr","Cr/Dr",'Data','right',50)

			else : 
				report_columns=report_columns+hns.create_cols("opening_dr_bal","Opn Dr",'Float','right',150,mdecimal)
				report_columns=report_columns+hns.create_cols("opening_cr_bal","Opn Cr",'Float','right',150,mdecimal)
			report_columns=report_columns+hns.create_cols("period_dr_tot","Period Dr",'Float','right',150,mdecimal)
			report_columns=report_columns+hns.create_cols("period_cr_tot","Period Cr",'Float','right',150,mdecimal)
			if mshow_compact == 1 :
				report_columns=report_columns+hns.create_cols("closing_bal","Closing Bal",'Float','right',150,mdecimal)
				report_columns=report_columns+hns.create_cols("cl_crdr","Cr/Dr",'Data','right',50)          
			else : 
				report_columns=report_columns+hns.create_cols("closing_dr_bal","Closing Dr",'Float','right',150,mdecimal)
				report_columns=report_columns+hns.create_cols("closing_cr_bal","Closing Cr",'Float','right',150,mdecimal)
		elif mselect_report ==  'Compare Trial Balance' : 
			report_columns=report_columns+hns.create_cols("account_1","Account",'Data','left',400)
			if mselect_compare_mode == 'Closing Balance' : 
				report_columns=report_columns+hns.create_cols("closing_bal_1","Closing Bal",'Float','right',150,mdecimal)
			elif mselect_compare_mode == 'Period Net Amount' : 
				report_columns=report_columns+hns.create_cols("period_tot_1","Period Amt",'Float','right',150,mdecimal)
			#------- 
			report_columns=report_columns+hns.create_cols("account_2","Account",'Data','left',400)
			if mselect_compare_mode == 'Closing Balance' : 
				report_columns=report_columns+hns.create_cols("closing_bal_2","Closing Bal",'Float','right',150,mdecimal)
			elif mselect_compare_mode == 'Period Net Amount' : 
				report_columns=report_columns+hns.create_cols("period_tot_2","Period Amt",'Float','right',150,mdecimal)
			
			
		elif mselect_report == 'Pnl & Balance Sheet' or mselect_report == 'Gross/Net PnL' :  
			report_columns=report_columns+hns.create_cols("parent_account","Account Group",'Data','left',350)
			report_columns=report_columns+hns.create_cols("opening_bal","Opening Bal",'Float','right',150,mdecimal)
			report_columns=report_columns+hns.create_cols("opn_crdr","Cr/Dr",'Data','left',25)
			report_columns=report_columns+hns.create_cols("closing_bal","Closing Bal",'Float','right',150,mdecimal)
			report_columns=report_columns+hns.create_cols("cl_crdr","Cr/Dr",'Data','left',25)
			
		elif mselect_report == 'T Format PnL and Balance Sheet' or mselect_report == 'T Format Balance Sheet' or mselect_report == 'T Format PnL' or mselect_report == 'T Format Trading' or mselect_report == 'T Format Trading and PnL':
			if minclude_ac_with_group == 0  :
				""" #15/02/25
				if mselect_report != 'T Format Balance Sheet'  :        
					report_columns=report_columns+hns.create_cols("parent_account1_1","Account Group",'data','left',200)
					report_columns=report_columns+hns.create_cols("closing_bal1_1","Closing Bal",'Float','right',150,mdecimal)
					report_columns=report_columns+hns.create_cols("cl_crdr1_1","Cr/Dr",'Data','left',50)
					report_columns=report_columns+hns.create_cols("parent_account2_2","Account Group",'data','left',200)
					report_columns=report_columns+hns.create_cols("closing_bal2_2","Closing Bal",'Float','right',150,mdecimal)
					report_columns=report_columns+hns.create_cols("cl_crdr2_2","Cr/Dr",'Data','left',50)
				else  :
					report_columns=report_columns+hns.create_cols("parent_account2_2","Account Group",'data','left',200)
					report_columns=report_columns+hns.create_cols("closing_bal2_2","Closing Bal",'Float','right',150,mdecimal)
					report_columns=report_columns+hns.create_cols("cl_crdr2_2","Cr/Dr",'Data','left',50)
					report_columns=report_columns+hns.create_cols("parent_account1_1","Account Group",'data','left',200)
					report_columns=report_columns+hns.create_cols("closing_bal1_1","Closing Bal",'Float','right',150,mdecimal)
					report_columns=report_columns+hns.create_cols("cl_crdr1_1","Cr/Dr",'Data','left',50)        
					""" ##15/02/25
				report_columns=report_columns+hns.create_cols("parent_account1_1","Account Group",'data','left',200)
				report_columns=report_columns+hns.create_cols("closing_bal1_1","Closing Bal",'Float','right',150,mdecimal)
				report_columns=report_columns+hns.create_cols("cl_crdr1_1","Cr/Dr",'Data','left',50)        
				report_columns=report_columns+hns.create_cols("parent_account2_2","Account Group",'data','left',200)
				report_columns=report_columns+hns.create_cols("closing_bal2_2","Closing Bal",'Float','right',150,mdecimal)
				report_columns=report_columns+hns.create_cols("cl_crdr2_2","Cr/Dr",'Data','left',50)
				
				
				
				
							
					
			elif minclude_ac_with_group == 1  :
					#report_columns=report_columns+hns.create_cols("account1_1","  Account  ",'data','left',200)
					report_columns=report_columns+hns.create_cols("account1_1","  Account  ",'data','left',filters.col_size_left)
     
					if mtformat_hide_drcr == 0 :
						report_columns=report_columns+hns.create_cols("closing_bal1_1","  Closing Bal  ",'Float','right',150,mdecimal)
					else :
						report_columns=report_columns+hns.create_cols("closing_bal1_1","  Credit Side  ",'Data','right',150)

					if mtformat_hide_drcr == 0 :                
						report_columns=report_columns+hns.create_cols("cl_crdr1_1"," Cr/Dr ",'Data','left',50)
					# report_columns=report_columns+hns.create_cols("account2_2","  Account  ",'data','left',200)
					report_columns=report_columns+hns.create_cols("account2_2","  Account  ",'data','left',filters.col_size_rite)    
     
					if mtformat_hide_drcr == 0 :
						report_columns=report_columns+hns.create_cols("closing_bal2_2","  Closing Bal  ",'Float','right',150,mdecimal)
					else :
						report_columns=report_columns+hns.create_cols("closing_bal2_2","  Debit Side  ",'Data','right',150)
					if mtformat_hide_drcr == 0 : 
						report_columns=report_columns+hns.create_cols("cl_crdr2_2","  Cr/Dr  ",'Data','left',50)

		elif mselect_report ==  "T Format Trial Balance" : 
			report_columns=report_columns+hns.create_cols("srno_2","Sr No",'Data','right',50)
			report_columns=report_columns+hns.create_cols("account_cr_1","Account",'Data','left',400)
			report_columns=report_columns+hns.create_cols("closing_cr_bal_1","Cr Closing Bal",'Float','right',150,mdecimal)
			report_columns=report_columns+hns.create_cols("account_dr_2","Account",'Data','left',400)
			report_columns=report_columns+hns.create_cols("closing_dr_bal_2","Dr Closing Bal",'Float','right',150,mdecimal)
		
		#report_columns=report_columns+hns.create_cols("ref_link","Link",'Data','left',75)
		
		if mselect_report ==  "T Format Trial Balance" :
			fld_list_dr ='srno,account_dr,closing_dr_bal'
			fld_list_cr ='account_cr,closing_cr_bal'
			report_data = hns.hns_join_dict(det_data_cr,det_data_dr,fld_list_cr,fld_list_dr)

		#frappe.msgprint(msg=f" ln-000 = {report_data}   ",title='debug ' )
			

		if  mtformat_dr_cr == 1 and minclude_ac_with_group == 0 :
			new_report_data1 = []
			for row in report_data :
				#frappe.msgprint(msg=f" ln-111 = {row.get('account1_1')}|{row.get('account2_2')}||{row}   ",title='debug ' )
				if  row.get('parent_account1_1') or row.get('parent_account2_2') :
					new_report_data1.append(row)
					#frappe.msgprint(msg=f" ln-222 = {row}   ",title='debug ' )
					
			report_data = new_report_data1

		
		
		#---Start Test 11/03/2025

		for row in report_data :
			if row.get('account1_1') and row.get('account1_1') == '<i> <== Grand Total ==></i>  ' :
				row.update({'formatter':'maroon~bold'})

		#---End Test
		
		
		
		###    frappe.msgprint(msg=f" ln-2064= {report_columns}   ",title='debug ' )

		

	#---16/05/2025
		for row in report_data :    
			if mshow_compact == 1 and ( 'Sub Total' in row.get('account') or 'Group Total' in row.get('account') or 'Grand Total' in row.get('account') ) and (row.get('opening_dr_bal') or row.get('opening_cr_bal')): 
				if row.get('opening_dr_bal') :
					row.update({'opn_crdr':'Dr'})
				elif row.get('opening_cr_bal') :
					row.update({'opn_crdr':'Cr'})
					
			if mshow_compact == 1 and ( 'Sub Total' in row.get('account') or 'Group Total' in row.get('account') or 'Grand Total' in row.get('account') ) and (row.get('closing_dr_bal') or row.get('closing_cr_bal')): 
				if row.get('closing_dr_bal') :
					row.update({'cl_crdr':'Dr'})
				elif row.get('closing_cr_bal') :
					row.update({'cl_crdr':'Cr'})

		###    frappe.msgprint(msg=f" ln-2884 = {report_data}   ",title='debug ' )
	#---28/05/2025
		if ( mselect_report == "T Format Balance Sheet" or mselect_report == "T Format Trading" or mselect_report == "T Format PnL" or mselect_report == "T Format Trading and PnL" )and minclude_ac_with_group == 1:
			for row in report_data :

				#frappe.msgprint(msg=f" ln-0000 = {row}   ",title='debug ' )
				
				if row.get('account1_1') and ( '====' in row.get('account1_1') or 'Grand Total' in row.get('account1_1')):
					mac1_1 = '<b>  '+row.get('account1_1')+'  </b>'
					row.update({'account1_1':mac1_1})
				#elif row.get('account1_1') and ( ('====' not in row.get('account1_1') and '===' in row.get('account1_1')) or '<== Group Total ==>' in row.get('account1_1') ) :
				elif row.get('account1_1') and ( ('====' not in row.get('account1_1') and '===' in row.get('account1_1')) or 'Group Total' in row.get('account1_1') ) :
					if mfor_data_export == 0 :
						mac1_1 = '&nbsp;&nbsp;&nbsp;'+'<b>'+row.get('account1_1')+'</b>'
					else :
						mac1_1 = row.get('account1_1')          
					
					row.update({'account1_1':mac1_1}) 
				elif row.get('account1_1') and ( ('===' not in row.get('account1_1') and '==' in row.get('account1_1')) or '<= Sub Total =>' in row.get('account1_1') ) :
					if mfor_data_export == 0 :              
						mac1_1 = '&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;'+'<b>'+row.get('account1_1')+'</b>'
					else :
						mac1_1 = row.get('account1_1')                      
					
					row.update({'account1_1':mac1_1})  
				elif row.get('account1_1') :          
					if mfor_data_export == 0 :          
						mac1_1 = '&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;'+row.get('account1_1')
					else :
						mac1_1 = row.get('account1_1')
						
					row.update({'account1_1':mac1_1})  

				if row.get('account2_2') and ('====' in row.get('account2_2') or 'Grand Total' in row.get('account2_2') ) :
					mac2_2 = '<b>  '+row.get('account2_2')+'  </b>'
					row.update({'account2_2':mac2_2})
				#elif row.get('account2_2') and ( ('====' not in row.get('account2_2') and '===' in row.get('account2_2')) or '<== Group Total ==>' in row.get('account2_2') ) :
				elif row.get('account2_2') and ( ('====' not in row.get('account2_2') and '===' in row.get('account2_2')) or 'Group Total' in row.get('account2_2') ) :
					if mfor_data_export == 0 :              
						mac2_2 = '&nbsp;&nbsp;&nbsp;'+'<b>'+row.get('account2_2')+'</b>'
					else :
						mac2_2 = row.get('account2_2')
						
					row.update({'account2_2':mac2_2}) 
				elif row.get('account2_2') and ( ('===' not in row.get('account2_2') and '==' in row.get('account2_2')) or '<= Sub Total =>' in row.get('account2_2') ) :
					if mfor_data_export == 0 :                  
						mac2_2 = '&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;'+'<b>'+row.get('account2_2')+'</b>'
					else :
						mac2_2 = row.get('account2_2')
						
					row.update({'account2_2':mac2_2})  
				elif row.get('account2_2') :   
					if mfor_data_export == 0 :              
						mac2_2 = '&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;'+row.get('account2_2')
					else :      
						mac2_2 = row.get('account2_2')
						
					row.update({'account2_2':mac2_2}) 

				#    frappe.msgprint(msg=f" ln-2966 = {row}   ",title='debug ' )
				
	#-29/05/2025 
		for row in report_data :    
			#frappe.msgprint(msg=f" ln-0000 = {row}   ",title='debug ' )    
			if row.get('account1_1') and ( '=' in row.get('account1_1') or '<' in row.get('account1_1') or '>' in row.get('account1_1') ) :
				mact = row.get('account1_1')
				mact_a = mact.replace('<=','')
				mact_b = mact_a.replace('=>','')            
				mact_c = mact_b.replace('=','')
				mact = mact_c
				row.update({'account1_1':mact})        
		
			if row.get('account2_2') and ( '=' in row.get('account2_2') or '<' in row.get('account2_2') or '>' in row.get('account2_2') ) :
				mact = row.get('account2_2')
				mact_a = mact.replace('<=','')
				mact_b = mact_a.replace('=>','')            
				mact_c = mact_b.replace('=','')
				mact = mact_c
				row.update({'account2_2':mact})        
				

	#---

		#--- dt: 21/08/2025
		if mfor_data_export == 1 :
			for row in report_data :
				if row.get('account1_1') and '<b>' in row.get('account1_1') :
					ma1_1 = row.get('account1_1').replace('<b>','')
					ma1_1 = ma1_1.replace('</b>','')            
					row.update({'account1_1':ma1_1})  
					
				if row.get('account2_2') and '<b>' in row.get('account2_2') :
					ma2_2 = row.get('account2_2').replace('<b>','')
					ma2_2 = ma2_2.replace('</b>','')
					row.update({'account2_2':ma2_2})
				
				if row.get('root_type1_1') and '<b>' in row.get('root_type1_1') :
					mrt1_1 = row.get('root_type1_1').replace('<b>','')
					mrt1_1 = mrt1_1.replace('</b>','')
					row.update({'root_type1_1':mrt1_1})

				if row.get('root_type2_2') and '<b>' in row.get('root_type2_2') :
					mrt2_2 = row.get('root_type2_2').replace('<b>','')
					mrt2_2 = mrt2_2.replace('</b>','')
					row.update({'root_type2_2':mrt2_2})  

				if row.get('parent_account1_1') and '<b>' in row.get('parent_account1_1') :
					mpa1_1 = row.get('parent_account1_1').replace('<b>','')
					mpa1_1 = mpa1_1.replace('</b>','')
					row.update({'parent_account1_1':mpa1_1})
					
				if row.get('parent_account2_2') and '<b>' in row.get('parent_account2_2') :
					mpa2_2 = row.get('parent_account2_2').replace('<b>','')
					mpa2_2 = mpa2_2.replace('</b>','')
					row.update({'parent_account2_2':mpa2_2})
					

		#---  
		
		
		
		
		
		#--- START 26/02/2026------------------------------------------------------------------------------
		###    frappe.msgprint(msg=f" ln-0000 =  {report_data}   ",title='debug ' )
		if mtformat_hide_drcr == 1 :
			for row in report_data :
				if row.get('account1_1') and 'LIABILITY' in row.get('account1_1') :
					mac1_1 = '<b>'+row.get('account1_1')+'</b>'
					row.update({'account1_1':mac1_1})
				
				if row.get('account1_1') and (row.get('closing_bal1_1') == None or row.get('closing_bal1_1') == '') :
					mac1_1 = '<b>'+row.get('account1_1')+'</b>'
					row.update({'account1_1':mac1_1})
				
				if row.get('account1_1') and 'Sub Total' in row.get('account1_1') :
					mac1_1 = '<b>'+row.get('account1_1')+'</b>'
					#if row.get('cl_crdr1_1') == 'Cr' :
					if row.get('cl_crdr1_1') == 'Dr' :
						mclb1_1 = '<b> (-'+str(int(row.get('closing_bal1_1')))+') </b>'
					else :
						mclb1_1 = '<b>'+str(int(row.get('closing_bal1_1')))+'</b>'
					row.update({'account1_1':mac1_1,'closing_bal1_1':mclb1_1})
				else :
					if row.get('closing_bal1_1'):               
						#if row.get('cl_crdr1_1') == 'Cr' :
						if row.get('cl_crdr1_1') == 'Dr' :
							mclb1_1 = '(-'+ str(int(float(row.get('closing_bal1_1')))) +')'
						else: 
							mclb1_1 = str(int(float(row.get('closing_bal1_1'))))
						row.update({'closing_bal1_1':mclb1_1})  
	#-
							
					if row.get('closing_bal2_2'): 
						#if row.get('cl_crdr2_2') == 'Cr' :
						if row.get('cl_crdr2_2') == 'Dr' :
							mclb2_2 = str(int(float(row.get('closing_bal2_2')))) 
						else :
							mclb2_2 = str(int(float(row.get('closing_bal2_2'))))
						row.update({'closing_bal2_2':mclb2_2})   

				if row.get('account1_1') and 'Group Total' in row.get('account1_1') :
					mac1_1 = '<b>'+row.get('account1_1')+'</b>'
					#if row.get('cl_crdr1_1') == 'Cr' :
					if row.get('cl_crdr1_1') == 'Dr' :
						mclb1_1 = '<b> '+row.get('closing_bal1_1')+' </b>'
					else :    
						mclb1_1 = '<b>'+row.get('closing_bal1_1')+'</b>'
					row.update({'account1_1':mac1_1,'closing_bal1_1':mclb1_1})     
				
				if row.get('account1_1') and 'Grand Total' in row.get('account1_1') :
					#if row.get('cl_crdr1_1') == 'Cr' :
					if row.get('cl_crdr1_1') == 'Dr' :
						mclb1_1 = '<b>  '+row.get('closing_bal1_1')+'  </b>'
					else :
						mclb1_1 = '<b>'+row.get('closing_bal1_1')+'</b>'
					row.update({'closing_bal1_1':mclb1_1})          
			#---
				if row.get('account2_2') and 'ASSET' in row.get('account2_2') :
					mac2_2 = '<b>'+row.get('account2_2')+'</b>'
					row.update({'account2_2':mac2_2})
		
				if row.get('account2_2') and (row.get('closing_bal2_2') == None or row.get('closing_bal2_2') == '') :
					mac2_2 = '<b>'+row.get('account2_2')+'</b>'
					row.update({'account2_2':mac2_2})
		
				if row.get('account2_2') and 'Sub Total' in row.get('account2_2') :
					mac2_2 = '<b>'+row.get('account2_2')+'</b>'
					#if row.get('cl_crdr2_2') == 'Dr' :
					if row.get('cl_crdr2_2') == 'Cr' :
						mclb2_2 = '<b> (-'+str(int(row.get('closing_bal2_2')))+') </b>'
					else :
						mclb2_2 = '<b>'+str(int(row.get('closing_bal2_2')))+'</b>'
					row.update({'account2_2':mac2_2,'closing_bal2_2':mclb2_2})
				else :
					if row.get('closing_bal2_2'):
						#if row.get('cl_crdr2_2') == 'Dr' :
						if row.get('cl_crdr2_2') == 'Cr' :
							mclb2_2 = str(row.get('closing_bal2_2'))
						else :
							mclb2_2 = str(row.get('closing_bal2_2'))
						row.update({'closing_bal2_2':mclb2_2})  
					
					if row.get('closing_bal2_2'):               
						#if row.get('cl_crdr2_2') == 'Dr' :
						if row.get('cl_crdr2_2') == 'Cr' :
							mclb2_2 = ' (-'+str(row.get('closing_bal2_2'))+') '
						else :
							mclb2_2 = str(row.get('closing_bal2_2'))
						row.update({'closing_bal2_2':mclb2_2})   
				
				if row.get('account2_2') and 'Group Total' in row.get('account2_2') :
					mac2_2 = '<b>'+row.get('account2_2')+'</b>'
					#if row.get('cl_crdr2_2') == 'Dr' :
					if row.get('cl_crdr2_2') == 'Cr' :
						mclb2_2 = '<b> '+row.get('closing_bal2_2') + ' </b>'
					else :
						mclb2_2 = '<b>'+row.get('closing_bal2_2')+'</b>'
					row.update({'account2_2':mac2_2,'closing_bal2_2':mclb2_2})   
					
				if row.get('account2_2') and 'Grand Total' in row.get('account2_2') :
					#if row.get('cl_crdr2_2') == 'Dr' :
					if row.get('cl_crdr2_2') == 'Cr' :
						mclb2_2 = '<b>  '+row.get('closing_bal2_2')+'  </b>'
					else :
						mclb2_2 = '<b> '+row.get('closing_bal2_2')+' </b>'
					row.update({'closing_bal2_2':mclb2_2})          
				
	#-2 end            
				
			
			for row in report_data :
				###frappe.msgprint(msg=f" ln-0000-A =  {row}   ",title='debug ' )
				if row.get('account1_1') and 'Grand Total' in row.get('account1_1') :
					row.update({'account1_1':'&nbsp;&nbsp;'+row.get('account1_1')})
					###frappe.msgprint(msg=f" ln-0000-B =  {row}   ",title='debug ' )
				
				if row.get('account2_2') and 'Grand Total' in row.get('account2_2') :
					row.update({'account2_2':'&nbsp;&nbsp;'+row.get('account2_2')})
					###frappe.msgprint(msg=f" ln-0000-C =  {row}   ",title='debug ' )
					
				if mtformat_page_orientation:
					mfmtr = frappe.db.get_value('Hns Parameters Item',{'parent':'Report-Financial Reporting iDashboard - HnsReport','parameter_name':mtformat_page_orientation},'parameter_value') 
					if mfmtr :
						row.update({'formatter':mfmtr})
				if row.get('closing_bal1_1')  :
					mbal1_1 = '<p style="text-align: right;">'+row.get('closing_bal1_1')+'</p>'
					row.update({'closing_bal1_1':mbal1_1})
				if row.get('closing_bal2_2')  :
					mbal2_2 = '<p style="text-align: right;">'+row.get('closing_bal2_2')+'</p>'
					row.update({'closing_bal2_2':mbal2_2})

		#===END 26/02/2026 ==================================================================================================    
		
		
	
		
		
		
		###   
		#report_data = akb
		#        frappe.msgprint(msg=f" ln-0000 =  {report_data}   ",title='debug ' )

		#--- start 27/12/2025 -- Rinkita -- Bhomik Sir=============================================================================
		def make_account_link(row, account_field, Date, company):
			account_raw = row.get(account_field)
			
			if not account_raw:
				return
		
			account_clean = (account_raw.replace("<b>", "").replace("</b>", "").replace("&nbsp;", "").strip())
		
			account_data = frappe.db.get_value("Account",
				{"account_name": account_clean, "company": company},["name", "account_type"],as_dict=True
			)
			
			Date_link = frappe.db.get_value("Hns Trial Balance",
				{"name": Date, "company": company},["from_date", "upto_date"],as_dict=True)
		
			if not account_data:
				return
				
			f_date = ""
			t_date = ""
			
			if Date_link.from_date:
				d = Date_link.from_date
				f_date = f"&from_date={d.year}-{d.month:02d}-{d.day:02d}"
			
			if Date_link.upto_date:
				d = Date_link.upto_date
				t_date = f"&to_date={d.year}-{d.month:02d}-{d.day:02d}"
		
			party_type_param = ""
			if account_data.account_type == "Receivable":
				party_type_param = "&party_type=Customer"
			elif account_data.account_type == "Payable":
				party_type_param = "&party_type=Supplier"
				
			base_url = frappe.utils.get_url()
		
			report_url = (
				f"{base_url}/app/query-report/"
				"Trial%20Balance%20for%20Party"
				f"?&account={account_data.name}{party_type_param}{f_date}{t_date}"
			)
		
			row[account_field] = (
				f'<a href="{report_url}" target="_blank" '
				f'style="text-decoration:none; color:inherit;">'
				f'{account_raw}</a>'
			)
		
		

	#---22/04/2026 Akb required by Dainik: Task:T26041841------------------------------------------------------------------------------------
		def make_account_link_gl(row, account_field, Date, company):
			account_raw = row.get(account_field)
			
			if not account_raw:
				return
		
			account_clean = (account_raw.replace("<b>", "").replace("</b>", "").replace("&nbsp;", "").strip())
		
			account_data = frappe.db.get_value("Account",
				{"account_name": account_clean, "company": company},["name", "account_type"],as_dict=True
			)
			
			Date_link = frappe.db.get_value("General Ledger - HnsReport",
				{"name": Date, "company": company},["from_date", "upto_date"],as_dict=True)
		
			if not account_data:
				return
				
			f_date = ""
			t_date = ""
			
			if Date_link.from_date:
				d = Date_link.from_date
				f_date = f"&from_date={d.year}-{d.month:02d}-{d.day:02d}"
			
			if Date_link.upto_date:
				d = Date_link.upto_date
				t_date = f"&to_date={d.year}-{d.month:02d}-{d.day:02d}"
		
			party_type_param = ""
			if account_data.account_type == "Receivable":
				party_type_param = "&party_type=Customer"
			elif account_data.account_type == "Payable":
				party_type_param = "&party_type=Supplier"
				
			base_url = frappe.utils.get_url()
			
			"""
			report_url = (
				f"{base_url}/app/query-report/"
				"General%20Ledger%20-%20HnsReport"
				f"?&account={account_data.name}{party_type_param}{f_date}{t_date}"
			)
			"""
			
			x= frappe.db.get_value("Hns Trial Balance",mselect_base_trbal,['from_date','upto_date'])
			#frappe.msgprint(msg=f" ln-3228 = {x}  ",title='debug ' )
			from_dt = x[0]
			to_dt = x[1]
			
			report_url = (
				f"{base_url}/app/query-report/"
				"General%20Ledger%20-%20HnsReport"
				f"?&filt_value={account_data.name}&filt_fdat={from_dt}&filt_tdat={to_dt}&filt_repo_type=Standard"
			)
			
			
			row[account_field] = (
				f'<a href="{report_url}" target="_blank" '
				f'style="text-decoration:none; color:inherit;">'
				f'{account_raw}</a>'
			)
		#http://103.98.6.130:1008/app/query-report/Trial%20Balance%20for%20Party?company=K-Three+Plus&fiscal_year=2627&from_date=2023-04-01&to_date=2025-09-15&party_type=Supplier&account=%5B%22CREDITOR+FOR+FINANCE+-+KP%22%5D&exclude_zero_balance_parties=1        
		#http://103.98.6.130:1008/app/query-report/General%20Ledger%20-%20HnsReport?filt_company=K-Three+Plus&filt_doctype=Account&filt_value=CREDITOR+FOR+GOODS+-+KP&filt_fdat=2026-04-01&filt_tdat=2026-04-22&filt_repo_type=Standard   

			###     frappe.msgprint(msg=f" ln-3288 = {report_url}  ",title='debug ' )


	#===
		mlink_to_ledger = 0 if filters.link_to_ledger == None else filters.link_to_ledger
		if mlink_to_ledger == 0 :
			if mselect_report in ("T Format Balance Sheet", "T Format Trading", "T Format PnL", "T Format Trading and PnL"):
				for row in report_data:
					make_account_link(row, "account1_1", mselect_base_trbal , mfilt_company)
					make_account_link(row, "account2_2", mselect_base_trbal, mfilt_company)
					
		elif mlink_to_ledger == 1 :
			if mselect_report in ("T Format Balance Sheet", "T Format Trading", "T Format PnL", "T Format Trading and PnL"):
				for row in report_data:

					# frappe.msgprint(msg=f" ln-3280 = {row}  ",title='debug ' )
					#frappe.msgprint(msg=f" ln-3281 = {account1_1}  ",title='debug ' )
					#frappe.msgprint(msg=f" ln-3282 = {mselect_base_trbal}  ",title='debug ' )
					#frappe.msgprint(msg=f" ln-3280 = {mfilt_company}  ",title='debug ' )

					make_account_link_gl(row, "account1_1", mselect_base_trbal , mfilt_company)
					make_account_link_gl(row, "account2_2", mselect_base_trbal, mfilt_company)    
		#--- END 31/12/2025 -- Rinkita -- Bhomik Sir =============================================================================  
		
	#---26/03/2026
		###    frappe.msgprint(msg=f" ln-3234 = {report_data}  ",title='debug ' )
		for row in report_data :
			if row.get('account2_2') == 'Gross Profit':
				row.update({'parent_account2_2': 'Gross Profit '})
		
			if row.get('account1_1') == 'Gross Loss' :
				row.update({'parent_account1_1': 'Gross Loss '})  
			
   
			#---START 27/07/2026 			
			if row.get('account1_1') and 'Sub Total' in row.get('account1_1') :
				mac = row.get('account1_1')
				row.update({'account1_1': '<b>'+mac+'</b>'})        
			if row.get('account2_2') and 'Sub Total' in row.get('account2_2') :
				mac = row.get('account2_2')
				row.update({'account2_2': '<b>'+mac+'</b>'})    			
			#===END 27/07/2026   
   
			if mselect_report == 'T Format Trading and PnL' :
				if (row.get('account1_1') and '01 - '  in row.get('account1_1'))   :
					row.update({'account1_1':row.get('account1_1').replace('01 - ','')})
				if (row.get('account2_2') and '01 - '  in row.get('account2_2'))   :    
					row.update({'account2_2':row.get('account2_2').replace('01 - ','')})
					
				if (row.get('account1_1') and '02 - '  in row.get('account1_1'))  :
					row.update({'account1_1':row.get('account1_1').replace('02 - ','')})
				if (row.get('account2_2') and '02 - '  in row.get('account2_2'))  :                
					row.update({'account2_2':row.get('account2_2').replace('02 - ','')})  

				#---START 27/07/2026
				if (row.get('account2_2') and 'INCOME - NET PROFIT'  in row.get('account2_2'))  :                
					row.update({'account2_2':row.get('account2_2').replace('INCOME - NET PROFIT','<b>INCOME - Net</b>')}) 
				if (row.get('account1_1') and 'EXPENSE - NET PROFIT'  in row.get('account1_1'))  :                
					row.update({'account1_1':row.get('account1_1').replace('EXPENSE - NET PROFIT','<b>EXPENSE - Net</b>')})         
					
				if (row.get('account2_2') and 'INCOME - GROSS PROFIT'  in row.get('account2_2'))  :                
					row.update({'account2_2':row.get('account2_2').replace('INCOME - GROSS PROFIT','<b>INCOME - Gross</b>')}) 
				if (row.get('account1_1') and 'EXPENSE - GROSS PROFIT'  in row.get('account1_1'))  :                
					row.update({'account1_1':row.get('account1_1').replace('EXPENSE - GROSS PROFIT','<b>EXPENSE - Gross</b>')})   
				#===END 27/07/2026
				
				#""" #--- If need to replace first charecter as - , it is for left site we can copy it for rite side too-------------------------
				
				m_account1_1 = ''
				if row.get('account1_1') :
					i = len(row.get('account1_1')) - len(row.get('account1_1').lstrip())
					
					###frappe.msgprint(msg=f" ln-3228 ={len(row.get('account1_1'))}||{len(row.get('account1_1').lstrip()}||{row.get('account1_1')}  ",title='debug ' ) 
					
					if i < len(row.get('account1_1')) and row.get('account1_1')[i] == '-' :
						m_account1_1 = row.get('account1_1')[:i] + row.get('account1_1')[i+1:]   
						row.update({'account1_1':m_account1_1})
				
				#"""  #====================================================================  
	#===
		# frappe.msgprint(msg=f" ln-3753 = {report_data}  ",title='debug ' )


		data = report_columns,report_data,report_header,chart,report_card_summary
		

		return data                      # Open in STANDARD report
	



