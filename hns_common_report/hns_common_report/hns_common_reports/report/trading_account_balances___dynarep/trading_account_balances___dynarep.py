# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
#======================================
# ver 11 Jub 26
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

	#PART-2 : Report Basic Structure Variable declaration
	#----------------------------------------------------
	mreport_name = 'Trading Account Balances - DynaRep'
	report_name = mreport_name
	report_columns = None
	report_data  = None
	report_header = 'Trading Account Balances - DynaRep'
	chart = None
	report_card_summary = None






	#PART-3 : Parameter Variables Creation
	#-------------------------------------
	mfilt_doc_type = '' if filters.mfilt_doc_type == None else filters.mfilt_doc_type
	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat

	mfilt_company = '' if  filters.company== None else filters.company
	where_company = f" and x.company = '{mfilt_company}' " if mfilt_company else ""

	mfilt_account_group = '' if filters.filt_account_group == None else filters.filt_account_group
	mfilt_account_group = ", ".join([f"'{code}'" for code in mfilt_account_group])
	where_ac_group =  f" and  x.group_name IN ({mfilt_account_group})" if mfilt_account_group else ""

	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice



	###rappe.msgprint(msg=f"data-16 = {where_other}",title='debug' )
					
	where_date =  f" and  posting_date >= '{mfilt_fdat}' and posting_date <='{mfilt_tdat}' " if mfilt_fdat else ""


		
	#PART-5 : Heart of report Data Generation using SQL
	#--------------------------------------------------
	sql_report_data = None
		
	sql_report_data = f"select * " \
						+ hns.set_additional_fields(filters.filt_repo_choice,report_name) + \
					f" from HnsView_gl_entry_Trading_Account_Balances_DynaRep as x " \
						+ hns.add_join_table(filters.filt_repo_choice,report_name) + \
					f" where 1 = 1 " + where_date + where_ac_group + \
						hns.set_preset_filters(filters.filt_repo_choice,report_name) + \
						hns.add_custom_filters(report_name,filters)
		
	if mfilt_repo_choice ==  "Trading Balances" :        
		sql_data = sql_report_data+' group by x.parent_account,x.account order by x.parent_account,x.account '

			
	det_report_data = frappe.db.sql(sql_data, as_dict=True);
		
	report_data = det_report_data   
	
	

		##frappe.msgprint(msg=f"data-100 = {sql_data}",title='debug' )   
	
	
		
	#PART-6 : Column of report creation
	#----------------------------------  
	col_string = []
	col_string = col_string+hns.set_df_column("group_name","Account Group","Data",'left',200,0,"",1,"1")

	col_string = col_string+hns.set_df_column("ac_name","Account Name","Data",'left',200,0,"",1)
		
	col_string = col_string+hns.set_df_column("debit","Debit Amt","Float",'right',100,2,'',0)
	col_string = col_string+hns.set_df_column("credit","Credit Amount","Float",'right',100,2,'',0)
		
	col_string = col_string+hns.set_df_column("prd_balance","Pariod Balance","Float",'right',100,2,'',1)
	
		
	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1

	hns.show_report_query(report_name,sql_data) 
    
	result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
	return result
 

