# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 09 Jun 26
# View base implemented
# 09 Dec 25
# external doctype join function added
# ver 30 jun 25
# Pivot function updated
# ver 06 dec 24
# fields updated for null values bug
# ver 11 nov 24 akb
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

	mreport_name ='Account - DynaRep'
	report_name = mreport_name
	xy=report_header = "Script Account - DynaRep"
 
	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None

	mcompany = filters.company
	mfilt_status = "Active" if filters.filt_status == None else filters.filt_status
	mfilt_mode = filters.filt_mode
	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat

	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice


	mfilt_mode = 'Balance Sheet' if filters.filt_mode == None else filters.filt_mode
	if mfilt_mode == 'Balance Sheet' :
		where_account = f" and x.report_type = 'Balance Sheet' "  if mfilt_mode else ""
	elif mfilt_mode == 'Trading' :
		where_account = f" and x.report_type = 'Profit and Loss' and ifnull(custom_hns_report_sub_type,'') = 'Gross Profit' "  if mfilt_mode else ""
	elif mfilt_mode == 'Profit and Loss' :
		where_account = f" and x.report_type = 'Profit and Loss' and ifnull(custom_hns_report_sub_type,'') != 'Gross Profit' "  if mfilt_mode else ""
	else :
		where_account =""
	###mfilt_mode = ", ".join([f"'{code}'" for code in mfilt_mode])

	mfilt_root_type = '' if filters.filt_root_type == None else filters.filt_root_type
	mfilt_root_type = ", ".join([f"'{code}'" for code in mfilt_root_type])
	where_root_type = f" and x.root_type in ({mfilt_root_type}) "  if mfilt_root_type else ""

	mfilt_parent_account = '' if filters.filt_parent_account == None else filters.filt_parent_account
	where_parent_account = f" and x.parent_account = '{mfilt_parent_account}' "  if mfilt_parent_account else ""

	where_date =  f" and company= '{mcompany}' and  creation >= '{mfilt_fdat}' and creation <='{mfilt_tdat}' " if mfilt_fdat else ""
	where_other = where_account + where_root_type + where_parent_account

	###frappe.msgprint(msg=f"data-00 = {where_other}|{mfilt_custom_hns_dim_sales_order} |{where_hns_dim_sales_order}  ",title='debug' )


	# ... (previous code remains unchanged) date_format(x.transaction_date,'%d-%b-%y')


	sql_report_data = None

	sql_report_data =f" select * "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
     						f" from HnsView_payment_entry_Account_DynaRep as x " \
						+hns.add_join_table(filters.filt_repo_choice)+ f" \
					where 1=1 "+ where_date+ where_other + hns.set_preset_filters(filters.filt_repo_choice) + hns.add_custom_filters(report_name,filters)
							
	sql_report_data=sql_report_data
		
	#frappe.msgprint(msg=f"data-11 = {sql_report_data}",title='debug' )

	if mfilt_status ==  "Active" :        
		sql_data = sql_report_data+ " and x.disabled=0 and freeze_account != 'Yes' "+" order by x.account_name "
	elif mfilt_status ==  "Frozen" :         
		sql_data = sql_report_data+ " and freeze_account = 'Yes' order by x.account_name "
	elif mfilt_status ==  "Disabled" :        
		sql_data = sql_report_data+ " and x.disabled=1 order by x.account_name "
	else :
		sql_data = sql_report_data+ " order by x.account_name "
		
	###frappe.msgprint(msg=f"data-11 = {sql_data}",title='debug' )

	det_report_data = frappe.db.sql(sql_data, as_dict=True);

	hns.show_report_query(report_name,sql_data) 

	for row in det_report_data :
		if row.get('disabled') == 1 :
			row.update({'disabled':'Yes'})
		else :
			row.update({'disabled':'No'})
		if row.get('is_group') == 1 :
			row.update({'is_group':'Yes'})
		else :
			row.update({'is_group':'No'})
			
	report_data = det_report_data
	col_string = []
	if mfilt_repo_choice == 'Account List' :
		col_string = hns.set_df_column("company","Company","Data",'left',100,0,"",0)
		col_string = col_string+hns.set_df_column("root_type","Group Type","Data",'left',100)
		col_string = col_string+hns.set_df_column("parent_account","Group Name","Data",'left',200)
		col_string = col_string+hns.set_df_column("name","A/C Code","Link",'left',200,0,"Account")
		col_string = col_string+hns.set_df_column("account_name","A/C Name","Data",'left',200)
		col_string = col_string+hns.set_df_column("disabled","Enable/Disable","Data",'left',200,0,"",0)
		col_string = col_string+hns.set_df_column("freeze_account","Freeze","Data",'left',200,0,"",0)
		col_string = col_string+hns.set_df_column("is_group","Group ","Data",'left',200,0,"",0)
		col_string = col_string+hns.set_df_column("custom_hns_report_sub_type","PnL(Gross/Net)","Data",'left',200,0,"",0)
		col_string = col_string+hns.set_df_column("short_name","Short Name ","Data",'left',200,0,"",0)
		col_string = col_string+hns.set_df_column("balance_must_be","Balance Must be (Dr/Cr)","Data",'left',200,0,"",0)
	else :
		col_string = []

	col_string = col_string+hns.set_df_column("cnt","Count","Float",'right',110,2,"",0)

	result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
	return result


