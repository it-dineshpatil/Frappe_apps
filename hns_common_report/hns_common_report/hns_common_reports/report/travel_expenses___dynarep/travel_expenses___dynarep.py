# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
#======================================
# ver 26 Jun 26
# Converted to STANDARD 
#======================================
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
	report_columns = None
	report_data  = None
	report_header = 'Travel Expenses - DynaRep'
	mreport_name ='Travel Expenses - DynaRep'
	report_name = mreport_name
	chart = None
	report_card_summary = None

	mfilt_company = filters.company
	mfilt_account = filters.account
	mfilt_fdat = filters.from_date
	mfilt_tdat = filters.to_date
	mfilt_employee = filters.employee
	mfilt_city = filters.city

	if mfilt_fdat and mfilt_tdat and mfilt_tdat >= mfilt_fdat :

		where7 =  f" and  x.posting_date >= '{mfilt_fdat}'" if mfilt_fdat else ""
		where8 =  f" and  x.posting_date  <= '{mfilt_tdat}'" if mfilt_tdat else ""
		
		where_account = f""
		if mfilt_account:
			account = ", ".join([f"'{code}'" for code in mfilt_account])
			where_account = f" and x.account IN ({account})" if mfilt_account else ""
			
		where_employee = f""
		if mfilt_employee:
			employee = ", ".join([f"'{code}'" for code in mfilt_employee])
			where_employee = f" and x.custom_hns_dim_employee IN ({employee})" if mfilt_employee else ""
			
		cty = ", ".join([f"'{code}'" for code in mfilt_city])
		where_city = f" and x.custom_hns_dim_premise IN ({cty})" if mfilt_city else ""
		
		whereCompany =  f" and  x.company like '%{mfilt_company}%'" if mfilt_company else ""

		sql = None 
		
		sql = "Select x.* "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
     						f" from HnsView_journal_entry_Travel_Expenses_DynaRep x where 1=1 " \
      		+ where7 + where8 + where_account + where_employee + where_city + whereCompany \
            + hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
				hns.add_custom_filters(report_name,filters)
					
		###frappe.msgprint(msg=f" sql:  {sql}      ",title='Debug !!! ' )
		det_report_data = frappe.db.sql(sql, as_dict=True);
			
		report_data = det_report_data
		col_string = []
		col_string = hns.set_df_column("docno","Document No","Link",'left',200,0,'Journal Entry')
		col_string = col_string+hns.set_df_column("employee","Employee","Link",'left',200,0,'Employee')
		col_string = col_string+hns.set_df_column("city","City","Link",'left',200,0,'City Master')
		col_string = col_string+hns.set_df_column("accountname","Account Name","Data",'left',200)
		col_string = col_string+hns.set_df_column("agaccount","Against Account Name","Data",'left',200)
		col_string = col_string+hns.set_df_column("posting_date","Date","Date",'left',120)
		col_string = col_string+hns.set_df_column("amount","Amount","Float",'left',200)
		col_string = col_string+hns.set_df_column("debit","Debit","Float",'left',200)
		col_string = col_string+hns.set_df_column("credit","Credit","Float",'left',200)
		col_string = col_string+hns.set_df_column("balamt","BalAmt","Float",'left',200)
		col_string = col_string+hns.set_df_column("running_bal","Runing Bal","Float",'left',200)


	hns.show_report_query(report_name,sql) 

	result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
	return result








		# hns.gen_default_report_choice(col_string,"Travel Expenses - DynaRep Dom Tex Trade","Register Report")
		
		# para = hns.get_report_col_list(report_data,"Travel Expenses - DynaRep Dom Tex Trade",filters.filt_repo_choice)
		# ##frappe.msgprint(msg=f" para:  {para[2]}      ",title='Debug !!! ' )
		# report_data = hns.hns_report_grp_subgrp(para[0],para[1],"","",True)
		# if not det_report_data :
		#     report_data = []
		
		# data = para[2],report_data    
    

