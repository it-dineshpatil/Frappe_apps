# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 09 Dec 25
# external doctype join function added
# ver 11 jun 25
#==========================================
# import frappe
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

	mreport_name= 'Summary Account Analysis for Suppliers - DynaRep'
	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None

	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat
	mfilt_comp = '' if filters.company == None else filters.company
	where_comp =  f" and company = '{mfilt_comp}' " if mfilt_comp else ""
 
	mfilt_level = '' if filters.filt_level == None else filters.filt_level
	#---
	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice
	#---

	mfilt_supplier ='' if filters.filt_supplier == None else filters.filt_supplier
	mfilt_supplier = ", ".join([f"'{code}'" for code in mfilt_supplier])
	where_supplier =  f" and  party IN ({mfilt_supplier})" if mfilt_supplier else ""

	mfilt_supplier_group ='' if filters.filt_supplier_group == None else filters.filt_supplier_group
	mfilt_supplier_group = ", ".join([f"'{code}'" for code in mfilt_supplier_group])
	where_supplier_group =  f" and  supplier_group IN ({mfilt_supplier_group})" if mfilt_supplier_group else ""

	mfilt_account ='' if filters.filt_account == None else filters.filt_account
	mfilt_account = ", ".join([f"'{code}'" for code in mfilt_account])
	where_supplier_account =  f" and  account IN ({mfilt_account})" if mfilt_account else ""

	#---

	###rappe.msgprint(msg=f"data-16 = {where_other}",title='debug' )


	where_date =  f" and posting_date >= '{mfilt_fdat}' and posting_date <='{mfilt_tdat}' " if mfilt_fdat else ""
	where_other = where_supplier + where_supplier_group + where_supplier_account +where_date



	# ... (previous code remains unchanged)


	sql_report_data = None

	# sql_report_data =f" select a.company,account,d.account_name,party_type,party,b.supplier_name,sum(credit) amount \
	# 				"+hns.set_additional_fields(filters.filt_repo_choice)+"    \
	# 				from `tabGL Entry` a \
	# 				left join `tabSupplier` b on a.party=b.name \
	# 				left join `tabAddress` c on b.supplier_primary_address = c.name \
	# 				left join `tabAccount` d on a.account=d.name " \
    #                 +hns.add_join_table(filters.filt_repo_choice)+ f" \
	# 				where party_type = 'Supplier' "+ where_other \
	# 				+ hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
	# 					hns.add_custom_filters(report_name,filters)		\
	# 				+f" group by account,d.account_name,party_type,party,b.supplier_name \
	# 				having sum(credit) > {mfilt_level} {where_comp} "

	sql_report_data = f" select company,account, account_name,supplier_group, party_type, party, supplier_name,sum(credit) amount "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
					f" from HnsView_gl_entry_Summary_Account_Analysis_for_Suppliers_DynaRep x where 1=1 "\
						+ where_other +where_comp \
          				+ hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
							hns.add_custom_filters(report_name,filters)  \
						+f" group by company,account, account_name, party_type, supplier_group,party, supplier_name \
          					having sum(credit) > {mfilt_level} "
      
	sql_data=sql_report_data


	###frappe.msgprint(msg=f"data-104 = {sql_data}",title='debug' )
	"""
	if mfilt_doc_type ==  "Purchase Receipt" :        
		sql_data = sql_report_data+ "  and is_return=0 " +' order by posting_date,name,idx'
	if mfilt_doc_type ==  "Purchase Debit Note" :        
		sql_data = sql_report_data+ "  and is_return=1  " +' order by posting_date,name,idx' 
	"""

	#rappe.msgprint(msg=f"data-152 = {sql_data}",title='debug' )
	det_report_data = frappe.db.sql(sql_data, as_dict=True);
	#rappe.msgprint(msg=f"data-152 = {sql_data}",title='debug' )
 
	hns.show_report_query(report_name,sql_data)


	report_data = det_report_data
	col_string = []
	col_string = hns.set_df_column("account_name","Account","Data",'left',200)
	col_string = col_string+hns.set_df_column("supplier_name","Supplier Name","Data",'left',200)
	col_string = col_string+hns.set_df_column("amount","Amount","Float",'right',120,0)
	#col_string = col_string+hns.set_df_column("city","City","Float",'right',120,0,'',0,'1','0')
	#col_string = col_string+hns.set_df_column("state","State","Float",'right',120,0,'',0,'1','0')

	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1

	hns.gen_default_report_choice(col_string,mreport_name,"Supplier Wise")

	#para = hns.get_report_col_list(report_data,mreport_name,filters.filt_repo_choice)
	para = hns.get_report_col_list(report_data,mreport_name,mfilt_repo_choice)

	###frappe.msgprint(msg=f" {para[0]}||{para[1]}||{para[2]} ",title='debug ' ) 

            
	#**************************
	#Report Choice Flow control
	#**************************
	if mfilt_repo_choice :
		report_data = hns.hns_report_grp_subgrp(para[0],para[1],"","",True)
		data = para[2],report_data  
	else :
		frappe.msgprint(msg=f" <b>****</b> = Default Report Choice Generation...<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...",title='Alert...!!! ' ) 
			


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
