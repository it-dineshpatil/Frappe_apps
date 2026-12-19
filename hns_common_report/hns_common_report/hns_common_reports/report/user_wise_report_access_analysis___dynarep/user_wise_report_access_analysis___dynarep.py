# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
#------------------------------------------
# Url added
# One default report added in JS
# Implemented on 14 Mar 26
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
	#report_data = hns.execute_query(filters.filt_repo_choice,filters)
	report_name= 'User wise Report Access Analysis - DynaRep'

	#---23/05/2026
	murl= frappe.utils.get_url()
	report_header = '<b>'+report_name+'</b> <br>' + murl
	#===


	where_company = ''
	whr_user_name = ''
	whr_report_name = ''

	mfilt_fdat = filters.filt_fdat
	mfilt_tdat = filters.filt_tdat
	#print(filters)
	#print(filters.xcustomer)
	mfilt_ftotal_row = 0 if filters.filt_ftotal_row == None else filters.filt_ftotal_row
	mfilt_ttotal_row = 0 if filters.filt_ttotal_row == None else filters.filt_ttotal_row

	mtime_taken_greater = 0 if filters.time_taken_greater == None else filters.time_taken_greater
	mtime_taken_less = 99 if filters.time_taken_less == None else filters.time_taken_less

	mfilt_company = filters.company
	whr_from_date =  f" and  creation  >= '{mfilt_fdat}'" if mfilt_fdat else ""
	whr_to_date =  f" and  creation  <= '{mfilt_tdat}'" if mfilt_tdat else ""

	mrounding = 2 if filters.rounding == None else filters.rounding
	muser_name = '' if filters.user_name == None else filters.user_name
	mreport_name = '' if filters.report_name == None else filters.report_name


	if muser_name:
		muser_name = ", ".join([f"'{code}'" for code in muser_name])
		whr_user_name =  f" and  owner IN ({muser_name})" if muser_name else ""

	if mreport_name:
		mreport_name = ", ".join([f"'{code}'" for code in mreport_name])
		whr_report_name =  f" and  report_name IN ({mreport_name})" if mreport_name else ""

	mfilt_session_milestone = '' if filters.filt_session_milestone == None else filters.filt_session_milestone
	mfilt_session_milestone = ", ".join([f"'{code}'" for code in mfilt_session_milestone])
	where_session_milestone = f" and session_milestone in ({mfilt_session_milestone}) " if mfilt_session_milestone else ""

	where_company = f" and  filter_condition like '%'+'{mfilt_company}'+'%' " if mfilt_company else ""
	where_frows = f" and total_row >= {mfilt_ftotal_row}   " if filters.filt_ftotal_row else ""
	where_trows = f" and total_row <= {mfilt_ttotal_row}   " if filters.filt_ttotal_row else ""

	#where_all = whr_from_date if whr_from_date else "" + whr_to_date if whr_to_date else ""+ whr_user_name if whr_user_name else ""+ whr_report_name if whr_report_name else "" + where_company if where_company else ""+ where_frows if where_frows else ""+ where_trows if where_trows else ""

	###frappe.msgprint(msg=f"Line-35 = {where_all}",title='debug' )

	# sql_query =f" select date_format(a.creation,'%d-%b-%y') dat,DATE_FORMAT(a.creation, '%H:%i:%s') tim,a.filter_condition, a.report_name, a.owner, a.user_name, \
	# 				a.total_row, a.to_date, CAST(a.time_in_secs AS DECIMAL(10,{mrounding})) time_in_secs, a.session_milestone,a.report_selected,b.first_name user_master_name \
	# 				"+hns.set_additional_fields(filters.filt_repo_choice,report_name)+f" \
	# 						from `tabHns System Performance Log` a left join `tabUser` b on a.owner = b.name " \
	# 						+hns.add_join_table(filters.filt_repo_choice,report_name)+\
	# 						f" where 1=1 and time_in_secs >= '{mtime_taken_greater}' and  time_in_secs <= '{mtime_taken_less}' "+whr_from_date +whr_to_date + whr_user_name + whr_report_name+ where_company+ \
	# 						where_frows + where_trows + where_session_milestone + \
	# 						hns.set_preset_filters(filters.filt_repo_choice,report_name)+\
	# 						hns.add_custom_filters(report_name,filters)

	sql_query = f" select x.* "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
					f" from HnsView_grey_inward_User_wise_Report_Access_Analysis_DynaRep x where 1=1 \
						and time_in_secs >= '{mtime_taken_greater}' and  time_in_secs <= '{mtime_taken_less}' "\
      						+whr_from_date +whr_to_date + whr_user_name + whr_report_name+ where_company+ \
							where_frows + where_trows + where_session_milestone + \
						  hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
							hns.add_custom_filters(report_name,filters)  

	hns.show_report_query(report_name,sql_query)
 
	# frappe.msgprint(msg=f"Line-00 = {sql_query}",title='debug' )
	report_data = frappe.db.sql(sql_query, as_dict=True);
	###frappe.msgprint(msg=f"Line-11 = {report_data}",title='debug' )
 
	hns.show_report_query(report_name,sql_query)

	col_string = []
	col_string = hns.set_df_column("dat","Gen.Date","Data",'left',100)
	col_string = col_string+hns.set_df_column("tim","Gen.Time","Data",'left',100)
	col_string = col_string+hns.set_df_column("user_name","Gen.By","Data",'left',150,0,'',1,"1")
	col_string = col_string+hns.set_df_column("user_master_name","User Name","Data",'left',150,0,'',0)
	col_string = col_string+hns.set_df_column("report_name","Report Name.","Data",'left',150,0,'',1,"2")
	col_string = col_string+hns.set_df_column("report_selected","Report Choice","Data",'left',150,0,'',1,"3")
	col_string = col_string+hns.set_df_column("total_row","Total Rows","Float",'left',100)
	col_string =col_string+hns.set_df_column("time_in_secs","Tot Sconds","Float",'right',100,mrounding)
	col_string =col_string+hns.set_df_column("from_date","From Dt.","Data",'left',100)
	col_string =col_string+hns.set_df_column("to_date","To Dt.","Data",'left',100)
	col_string =col_string+hns.set_df_column("session_milestone","Milestone","Data",'left',100)
	col_string =col_string+hns.set_df_column("filter_condition","Filters","Data",'left',200)

	##fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1
	##Example : col_string =col_string+hns.set_df_column(fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1)
	###frappe.msgprint(msg=f"Line-52 = {col_string}",title='debug' )

	result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)

	for row in result[0] :
		if row.get('fieldtype') == 'Float' :
			row.update({'precision': mrounding})
	#frappe.msgprint(msg=f"Line-52 = {result[0]}",title='debug' )

	#data = result
	#---23/05/2026
	data = result[0],result[1],report_header 
	#===

	
	return data
