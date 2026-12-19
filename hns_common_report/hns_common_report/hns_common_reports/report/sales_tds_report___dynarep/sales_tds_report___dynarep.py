# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
#======================================
# ver 22 Jun 26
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
	report_name = 'Sales Tds Report - DynaRep DomTexPh'
	report_columns = None
	report_data  = None
	report_header = report_name
	chart = None
	report_card_summary = None

	mfilt_repo_type = filters.filt_repo_type
	mfilt_period = filters.filt_period
	mfilt_fdat = filters.from_date
	mfilt_tdat = filters.to_date
	mfilt_party = filters.party
	mfilt_company= filters.company


	where7 =  f" and  x.Date  >= '{mfilt_fdat}'" if mfilt_fdat else ""
	where8 =  f" and  x.Date  <= '{mfilt_tdat}'" if mfilt_tdat else ""

	party = ", ".join([f"'{code}'" for code in mfilt_party])
	partyfilter =  f" and x.Party IN ({party})" if mfilt_party else ""

	companyfilt =  f" and  x.company = '{mfilt_company}'" if mfilt_company else ""

	sql = None 
	sql = " select x.* "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
     						f" from HnsView_payment_entry_Sales_Tds_Report_DynaRep x where 1=1 " \
				+ where7 + where8 + partyfilter + companyfilt \
					+ hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
						hns.add_custom_filters(report_name,filters)		
        
	det_report_data = frappe.db.sql(sql, as_dict=True);
	report_data = det_report_data
	col_string = []

	col_string = hns.set_df_column("name","Document No","Data",'left',200)
	col_string = col_string+hns.set_df_column("Date","Date","Date",'left',150)
	col_string = col_string+hns.set_df_column("Party","Party Name","Data",'left',150)
	col_string = col_string+hns.set_df_column("Invoice","Bill No","Data",'left',150)
	col_string = col_string+hns.set_df_column("Bill_amount","Bill Amount","Float",'right',150)
	col_string = col_string+hns.set_df_column("Rec_amount","Rec_amount","Float",'left',150)
	col_string = col_string+hns.set_df_column("custom_tds_rate","Tds Rate","Float",'right',150)
	col_string = col_string+hns.set_df_column("custom_tds_amount","Tds Amount","Float",'right',150)










	# hns.gen_default_report_choice(col_string,"Sales Tds Report - DynaRep DomTexPh","Register Report")
	# para = hns.get_report_col_list(report_data,"Sales Tds Report - DynaRep DomTexPh",filters.filt_repo_choice)
	# report_data = hns.hns_report_grp_subgrp(para[0],para[1],"","",True)
	# data = para[2],report_data    


