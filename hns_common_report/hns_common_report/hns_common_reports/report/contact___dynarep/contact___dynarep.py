# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 10 Jun 26
# View base implemented
# 09 Dec 25
# external doctype join function added
# ver 07 dec 24
# fields updated for null value bug
# ver 15 nov 24 akb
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

	mreport_name = 'Contact - DynaRep'
	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = 'Contact - DynaRep'
	chart = None
	report_card_summary = None

	mfilt_repo_type ='' if filters.filt_repo_type == None else filters.filt_repo_type
	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat

	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice


	mfilt_status = '' if filters.filt_status == None else filters.filt_status
	where_status = f" and x.status = '{mfilt_status}' " if mfilt_status else ''

	where_date =  f" and  creation >= '{mfilt_fdat}' and creation <='{mfilt_tdat}' " if mfilt_fdat else ""

	###mfilt_employee = ", ".join([f"'{code}'" for code in mfilt_employee])
	###where_employee =  f" and  x.employee IN ({mfilt_employee})" if mfilt_employee else ""


	# ... (previous code remains unchanged)



	sql_report_data = None

	sql_report_data = f" select * "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
     						f" from HnsView_contact_Contact_DynaRep as x" \
						+hns.add_join_table(filters.filt_repo_choice,report_name)+ f" \
					where 1=1 "+ where_date+ where_status + hns.set_preset_filters(filters.filt_repo_choice,report_name) \
         						+ hns.add_custom_filters(report_name,filters)
						
	sql_report_data=sql_report_data


	if mfilt_repo_type ==  "Date Wise" :        
		sql_data = sql_report_data +' order by creation'

	# frappe.msgprint(msg=f" chk:0000 : {sql_data} ",title='debug ' ) 
	det_report_data = frappe.db.sql(sql_data, as_dict=True);

	hns.show_report_query(report_name,sql_data) 


	report_data = det_report_data
	col_string = []
	col_string = hns.set_df_column("salutation","Salutation","Data",'left',150)
	col_string = col_string+hns.set_df_column("first_name","First Name","Data",'left',150)
	col_string = col_string+hns.set_df_column("status","Status","Data",'left',150)
	col_string = col_string+hns.set_df_column("middle_name","Middle Name","Data",'left',150)
	col_string = col_string+hns.set_df_column("last_name","Last Name","Data",'left',150)
	col_string = col_string+hns.set_df_column("designation","Designation","Data",'left',100)
	col_string = col_string+hns.set_df_column("custom_short_name","Custom Name","Data",'left',100)
	col_string = col_string+hns.set_df_column("gender","Gender","Data",'left',100)
	col_string = col_string+hns.set_df_column("email_id","email","Data",'left',150)
	col_string = col_string+hns.set_df_column("mobile_no","Mobile No","Data",'left',150)
	col_string = col_string+hns.set_df_column("user","User","Data",'left',150)
	col_string = col_string+hns.set_df_column("address","Address","Data",'right',100)
	col_string = col_string+hns.set_df_column("sync_with_google_contacts","Sync Google Contacts","Data",'left',150)

	###col_string = col_string+hns.set_df_column("notes_html","Remark","Data",'left',150)

	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')

    
	result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
	return result		
			

