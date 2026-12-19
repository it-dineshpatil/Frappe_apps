# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# ver 23 Apr 26
# Top N lebel and sorting implemented on first figure column (rajesh bhai)
# Ver : 10 sep 25
# Converted to STANDARD
# Version : 01 feb 25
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

	#-------------    
	global headers,sql_report_data_cmp,mfilt_fdat_cmp,mfilt_tdat_cmp,mfilt_repo_type,mcolor1,mfilt_graph_type,\
			mgrand_tot,cgrand_tot,mfilt_summary_amt,chart_sql,mhns_dim_account,custom_hns_dim_account,sort_field
	#------------

	report_name = "Data Operator Productivity gDashboard - HnsReport"
	report_columns = None
	report_data = None
	report_header = 'Data Operator Productivity gDashboard - HnsReport'
	report_graph = None
	report_card_summary= None
	#-------------  
	
		
		
		

	sql_report_data_cmp=''
	mcolor1 =  '<h4><b><span style="color: red; background-color :white;">' 
	mtop_n_chart = 5 if filters.top_n_chart == None else filters.top_n_chart
	mtop_n_data = 10 if filters.top_n_data == None else filters.top_n_data
	mtop_n_summary = str(5) if filters.top_n_summary== None else str(filters.top_n_summary)
	#-------
	mfilt_company = '' if filters.filt_company == None else filters.filt_company

	mchart_group_by = filters.filt_repo_choice.lower()
	mchart_group_by_a=filters.filt_repo_choice
	mshow_all_data_columns = 0 if filters.show_all_data_columns == None else filters.show_all_data_columns
	
	mfilt_city = '' if filters.filt_city == None else filters.filt_city
	mfilt_city = ", ".join([f"'{i}'" for i in mfilt_city])
	where_city = f" and city in  ({mfilt_city}) " if mfilt_city  else ""
	#----
	mfilt_period = '' if filters.filt_period == None else filters.filt_period
	mfilt_fdat = '2000-01-01' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat = '2099-01-01' if filters.filt_tdat == None else filters.filt_tdat
	#----
	mfilt_graph_type = filters.filt_graph_type

	#------- convert selection into string enclosed in ""
	mfilt_user = '' if filters.filt_user == None else filters.filt_user
	mfilt_user = ", ".join([f"'{i}'" for i in mfilt_user])
	where_user = f" and user_id in  ({mfilt_user}) " if mfilt_user  else ""
	#---
	mfilt_doctype = '' if filters.filt_doctype == None else filters.filt_doctype
	mfilt_doctype = ", ".join([f"'{i}'" for i in mfilt_doctype])
	where_doctype = f" and document_type in  ({mfilt_doctype}) " if mfilt_doctype  else ""

	#------- convert selection into string 
	#mselect_columns = ",".join([f"{i}" for i in filters.select_columns])
	mselect_columns=''
	i=0
	mlegend_string = ''
	while i < len(filters.select_columns) : 
		mcol_name = filters.select_columns[i] 
		mlegend_string = mlegend_string+mcol_name+','
		if mcol_name == 'Total Count' : 
			mselect_columns = mselect_columns+'total,'
		elif mcol_name == 'Average Time'  :
			mselect_columns = mselect_columns+'per_entry_time,'
		elif mcol_name == 'Total Child Count'  :
			mselect_columns = mselect_columns+'total_child_cnt,'
		i=i+1
	#-----     
	mselect_columns= mselect_columns.lower()[0:len(mselect_columns)-1]



	###=== <<< START New Development 30/05/2024 >>> ==================================================================
	msummary_columns = 'total' if filters.select_columns == [] else filters.select_columns[0]
	msummary_columns = msummary_columns.lower()
	mshow_drcr_note = 0 if filters.show_drcr_note == None else filters.show_drcr_note
	###=== <<< END New Development 30/05/2024 >>> ==================================================================


	where_others= ''
	where_others = where_others + where_user + where_doctype
	



	

	#--------------------
	mshow_count_in=100 if filters.show_count_in== None else filters.show_count_in
	mshow_time_in=1 if filters.show_time_in== None else filters.show_time_in
	
	#------ 
	mcount_in_words = hns.factor_in_words(mshow_count_in)

	if mshow_time_in == 1 :
		mtime_in_words = 'Seconds'
	if mshow_time_in == 60 :
		mtime_in_words = 'Minutes' 
	if mshow_time_in == 3600 :
		mtime_in_words = 'Hrs.'
		
	#------------ TOP





	#=============================================================
	repo_choices = 'Date Wise Entry,Week Wise Entry,Month Wise Entry,DocType Wise Entry,Operator Wise'
					
	#-------          
	mreport_choice_details = hns.hns_update_report_choice(report_name,repo_choices)    

	###=== <<< START Update on 07/05/2024 >>> =====================================================
	mfilt_repo_id  = filters.filt_repo_choice
	report_choice_details = frappe.get_doc('Hns Report Choice Details', {'report_choice':mfilt_repo_id})

	mchart_group_by = report_choice_details.report_choice.lower()
	#
	mreport_columns = '' if report_choice_details.report_columns == None else report_choice_details.report_columns


		

	
 	#========================== START PERFORMANCE LOG 
	# log_report_header = report_name
	# mfilt_user = '' if filters.filt_user == None else filters.filt_user
	# msession_id = frappe.utils.nowtime()[0:5]
	# muser_name = frappe.session.user
	# #where_cond = user_cond+except_cond
	# mstart_time = frappe.utils.now()
	# log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": mchart_group_by,\
	# 										"session_milestone":"00-Start","remark":"period dates thru api","filter_condition":"",\
	# 										"session_id":msession_id,"user_name":muser_name})
	# log_data.insert()
	# frappe.db.commit() 
	#========================== END  PERFORMANCE LOG 


	where_company = " and ifnull(company,'') like '%" + mfilt_company +"%' "
	#--------
	if len(mfilt_period) >0 :
		period_data = frappe.get_doc('Hns Period Master',mfilt_period)
		mfilt_fdat = period_data.from_date
		mfilt_tdat = period_data.upto_date
		mperiod_keyword = period_data.keyword
		if len(mperiod_keyword)>0 : 
			mdates = hns.spl_period(mperiod_keyword)
			mfilt_fdat = mdates[0]
			mfilt_tdat = mdates[1]
	#--------


	cfilt_fdat = hns.hns_date_2_fmtdate(mfilt_fdat,'ddmmmyy')
	cfilt_tdat = hns.hns_date_2_fmtdate(mfilt_tdat,'ddmmmyy')
	#--------
	mreport_header_prefix = '<h2><span style="color:green;">' 
	mreport_header_suffix =   f'</h2>   <h4>Period : {cfilt_fdat} to {cfilt_tdat} </span> </h4>'
	report_header=mchart_group_by_a   #+'<b style="font-size:8px;color:blue;">'+' ['+mfilt_customer+'/'+mfilt_master+'/'+mfilt_style+'] </b>'
	report_header = mreport_header_prefix + report_header+mreport_header_suffix
	#--------compare period 
	mcompare = 1
	mfilt_fdat_cmp = None
	mfilt_tdat_cmp = None
	mcompare = 0
	#--------end of compare period processing 
	where_fdat =  f" and  creation_date  >= '{mfilt_fdat}'"
	where_tdat =  f" and  creation_date  <= '{mfilt_tdat}'"

	where_cond =  where_fdat + where_tdat + where_others

	#============================================= end of table data processing /start chart processing 




	chart_sql =''
	sql_last_part = where_cond + ' group by group_name '+' order by group_name ' 

	#--------------------------------
	if mchart_group_by == 'week wise entry' : 
		report_sql=  f" select creation_date as group_name, \
						round(count(document_number)/{mshow_count_in},2) as total ,\
						round(sum(time_diff_seconds)/(count(document_number)*{mshow_time_in}),2) as per_entry_time ,\
						round(sum(max_idx)/{mshow_count_in},2) total_child_cnt from \
						(select date_format(a.creation_date,'Week Number : %u') as creation_date,a.time_diff_seconds, \
						a.document_sub_type,a.document_type,a.user_id,b.full_name,a.document_number \
							,ifnull(c.max_idx,0)+ifnull(d.max_idx,0)+ifnull(e.max_idx,0)+ifnull(f.max_idx,0) max_idx \
						from `tabHns Data Entry Timing Log` a \
						left join `tabUser` b on a.user_id = b.name \
						left join (select parent,max(idx) max_idx from `tabDelivery Note Item` group by parent) c on a.document_number=c.parent \
						left join (select parent,max(idx) max_idx from `tabSales Invoice Item` group by parent) d on a.document_number=d.parent \
						left join (select parent,max(idx) max_idx from `tabPurchase Receipt Item` group by parent) e on a.document_number=e.parent \
						left join (select parent,max(idx) max_idx from `tabPurchase Invoice Item` group by parent) f on a.document_number=f.parent \
						where time_diff_seconds >= 0 and time_diff_seconds < 300 "+ where_cond +" ) xyz \
						group by creation_date order by total desc "

	if mchart_group_by == 'month wise entry' : 
		report_sql=  f" select creation_date as group_name, \
						round(count(document_number)/{mshow_count_in},2) as total ,\
						round(sum(time_diff_seconds)/(count(document_number)*{mshow_time_in}),2) as per_entry_time ,\
						round(sum(max_idx)/{mshow_count_in},2) total_child_cnt from \
						(select date_format(a.creation_date,'(%Y-%m)-%b') creation_date,a.time_diff_seconds, \
						a.document_sub_type,a.document_type,a.user_id,b.full_name,a.document_number \
							,ifnull(c.max_idx,0)+ifnull(d.max_idx,0)+ifnull(e.max_idx,0)+ifnull(f.max_idx,0) max_idx \
						from `tabHns Data Entry Timing Log` a \
						left join `tabUser` b on a.user_id = b.name \
						left join (select parent,max(idx) max_idx from `tabDelivery Note Item` group by parent) c on a.document_number=c.parent \
						left join (select parent,max(idx) max_idx from `tabSales Invoice Item` group by parent) d on a.document_number=d.parent \
						left join (select parent,max(idx) max_idx from `tabPurchase Receipt Item` group by parent) e on a.document_number=e.parent \
						left join (select parent,max(idx) max_idx from `tabPurchase Invoice Item` group by parent) f on a.document_number=f.parent \
						where time_diff_seconds >= 0 and time_diff_seconds < 300 "+ where_cond +" ) xyz \
						group by creation_date order by  total desc   "
						
	if mchart_group_by == 'date wise entry' : 
		report_sql=  f" select date_format(creation_date,'%d-%m-%Y') as group_name, \
						round(count(document_number)/{mshow_count_in},2) as total ,\
						round(sum(time_diff_seconds)/(count(document_number)*{mshow_time_in}),2) as per_entry_time ,\
						round(sum(max_idx)/{mshow_count_in},2) total_child_cnt from \
						(select a.creation_date,a.time_diff_seconds, \
						a.document_sub_type,a.document_type,a.user_id,b.full_name,a.document_number \
							,ifnull(c.max_idx,0)+ifnull(d.max_idx,0)+ifnull(e.max_idx,0)+ifnull(f.max_idx,0) max_idx \
						from `tabHns Data Entry Timing Log` a \
						left join `tabUser` b on a.user_id = b.name \
						left join (select parent,max(idx) max_idx from `tabDelivery Note Item` group by parent) c on a.document_number=c.parent \
						left join (select parent,max(idx) max_idx from `tabSales Invoice Item` group by parent) d on a.document_number=d.parent \
						left join (select parent,max(idx) max_idx from `tabPurchase Receipt Item` group by parent) e on a.document_number=e.parent \
						left join (select parent,max(idx) max_idx from `tabPurchase Invoice Item` group by parent) f on a.document_number=f.parent \
						where time_diff_seconds >= 0 and time_diff_seconds < 300 "+ where_cond +" ) xyz \
						group by date_format(creation_date,'%d-%m-%Y') order by  total desc   "                    
						
						
	if mchart_group_by == 'doctype wise entry' : 
		report_sql=  f" select ifnull(concat(document_type,' - ',document_sub_type),'') as group_name, \
						round(count(document_number)/{mshow_count_in},2) as total ,\
						round(sum(time_diff_seconds)/(count(document_number)*{mshow_time_in}),2) as per_entry_time ,\
						round(sum(max_idx)/{mshow_count_in},2) total_child_cnt from \
						(select a.creation_date,a.time_diff_seconds, \
						a.document_sub_type,a.document_type,a.user_id,b.full_name,a.document_number \
							,ifnull(c.max_idx,0)+ifnull(d.max_idx,0)+ifnull(e.max_idx,0)+ifnull(f.max_idx,0) max_idx \
						from `tabHns Data Entry Timing Log` a \
						left join `tabUser` b on a.user_id = b.name \
						left join (select parent,max(idx) max_idx from `tabDelivery Note Item` group by parent) c on a.document_number=c.parent \
						left join (select parent,max(idx) max_idx from `tabSales Invoice Item` group by parent) d on a.document_number=d.parent \
						left join (select parent,max(idx) max_idx from `tabPurchase Receipt Item` group by parent) e on a.document_number=e.parent \
						left join (select parent,max(idx) max_idx from `tabPurchase Invoice Item` group by parent) f on a.document_number=f.parent \
						where time_diff_seconds >= 0 and time_diff_seconds < 300 "+ where_cond +" ) xyz \
						group by concat(document_type,' - ',document_sub_type) order by  total desc   "
						

	if mchart_group_by == 'operator wise' : 
		report_sql=  f" select trim(ifnull(full_name,'')) as group_name, \
						round(count(document_number)/{mshow_count_in},2) as total ,\
						round(sum(time_diff_seconds)/(count(document_number)*{mshow_time_in}),2) as per_entry_time ,\
						round(sum(max_idx)/{mshow_count_in},2) total_child_cnt from \
						(select a.creation_date,a.time_diff_seconds, \
						a.document_sub_type,a.document_type,a.user_id,b.full_name,a.document_number \
							,ifnull(c.max_idx,0)+ifnull(d.max_idx,0)+ifnull(e.max_idx,0)+ifnull(f.max_idx,0) max_idx \
						from `tabHns Data Entry Timing Log` a \
						left join `tabUser` b on a.user_id = b.name \
						left join (select parent,max(idx) max_idx from `tabDelivery Note Item` group by parent) c on a.document_number=c.parent \
						left join (select parent,max(idx) max_idx from `tabSales Invoice Item` group by parent) d on a.document_number=d.parent \
						left join (select parent,max(idx) max_idx from `tabPurchase Receipt Item` group by parent) e on a.document_number=e.parent \
						left join (select parent,max(idx) max_idx from `tabPurchase Invoice Item` group by parent) f on a.document_number=f.parent \
						where time_diff_seconds >= 0 and time_diff_seconds < 300 "+ where_cond +" ) xyz \
						group by trim(ifnull(full_name,'')) order by  total desc   "
						





	#=============================================
	# frappe.msgprint(msg=f" report_sql-111 = {report_sql}   ",title='debug ' )
	report_data  = frappe.db.sql(report_sql,as_dict=True)
	###frappe.msgprint(msg=f" report_sql-111 = {report_data}   ",title='debug ' )


	for row in report_data :
		if mchart_group_by == 'customer wise' : 
			mname = row.get('group_name')
			mcustomer = frappe.db.get_value("Customer",{"name":mname},"name")
			mcust_bal = hns.hns_custbal(mcustomer,company=mfilt_company,tdat=mfilt_tdat)
			if mcust_bal :
				mcust_bal = float(mcust_bal)/float(f" {mshow_count_in} ")
				row.update({'outstanding_amount' : mcust_bal })
			
	#-------------------- 
	chart_sql = report_sql + f' limit {mtop_n_chart} '
	mselect_columns = 'total,per_entry_time,total_child_cnt' if mselect_columns=='' else mselect_columns
	mselect_columns= 'group_name,'+mselect_columns


	#chart_data = get_chart_data_dyn(chart_sql,f"{mselect_columns}",mchart_group_by)

	#---------- 
	tot_cnt = 0 
	tot_time=0 
	tot_child_cnt=0

	#-----  to get grand total 
	for row in report_data : 
		tmp = 0 if row.get('total') == None else row.get('total')
		tot_cnt = tot_cnt+ tmp

		#------
		tmp = 0  if row.get('per_entry_time') == None else row.get('per_entry_time')
		tot_time = tot_time+tmp
		#------
		tmp = 0 if row.get('total_child_cnt') == None else row.get('total_child_cnt')
		tot_child_cnt = tot_child_cnt+ tmp
		
		
		#------



	#-----  to update percentages
	for row in report_data : 
		cur_tot_cnt = 0 if row.get('total')==None else row.get('total')
		cur_tot_time = 0  if row.get('total_qty') == None else row.get('total_qty')
		#cur_grey_mts = 0  if row.get('total_grey_mts') == None else row.get('total_grey_mts')
		#mshortage =  0 if cur_grey_mts==0 else round(100*(cur_grey_mts -cur_tot_qty) /cur_grey_mts,2)
		mper1 = 0 if tot_cnt==0 else  (cur_tot_cnt/tot_cnt)*100
		#mper2 = 0 if tot_time==0 else (cur_tot_time/tot_time)*100
		#row.update({'fld1_per' : mper1,'fld2_per' : mper2,'shortage':mshortage })
		row.update({'fld1_per' : mper1})
		
	#----- 

	mcounter = 1
	chart_data = []
	grid_data= []
	mtop_cnt =  0 
	mtot_time =  0 
	mtot_child_cnt=0

	#mtop_pcs =  0 
	#mtop_outstanding=0
	#mtop_grey_mts=0


	for row in report_data : 
		grid_data = grid_data+[{'group_name':row.get('group_name'),\
								'total':row.get('total'),'per_entry_time':row.get('per_entry_time'),\
								'total_child_cnt':row.get('total_child_cnt'),'fld1_per':row.get('fld1_per')}]
		#------ 
		tmp = 0 if row.get('total') == None else row.get('total')
		mtop_cnt = mtop_cnt+ tmp
		#--- 
		tmp = 0 if row.get('per_entry_time')  == None else  row.get('per_entry_time')
		mtot_time = mtot_time+tmp 
		#---
		tmp = 0 if row.get('total_child_cnt') == None else   row.get('total_child_cnt')
		mtot_child_cnt = mtot_child_cnt+tmp
	
		
		if mcounter == mtop_n_chart : 
			chart_data = grid_data
		if mcounter == mtop_n_data : 
			break 
		mcounter= mcounter+1
	#-------------------------

	oth_cnt = round(tot_cnt-mtop_cnt,2)    
	oth_time = round(tot_time-mtot_time,2)    
	oth_child_count = round(tot_child_cnt - mtot_child_cnt,2)
	#---- 
	oth_cnt_per = 0 if tot_cnt == 0 else round(oth_cnt/tot_cnt*100,2)
	oth_time_per = 0 if tot_time == 0 else round(oth_time/tot_time*100,2)

	#---- 

	grid_data = grid_data+[{'group_name':'Others =>','total':oth_cnt,'tot_child_cnt':oth_child_count,'total_time':oth_time,'fld1_per':oth_cnt_per,'fld2_per':oth_time_per}]

	mlegend_string = 'Total Count,Average Time,Total Child Count' if mlegend_string == '' else mlegend_string
	final_legend_string = mchart_group_by+','+mlegend_string

	mchart_type = 'bar' if filters.filt_graph_type == None else filters.filt_graph_type 
	final_chart_data = hns.get_chart_data_dyn(chart_data,f"{mselect_columns}",final_legend_string,mchart_type)


	###frappe.msgprint(msg=f" report_sql-111 = {final_legend_string}   ",title='debug ' )
		
	#============================================= SUMMARY

	if mchart_group_by == 'week wise entry' : 
		summary_sql=  f" select creation_date as group_name, \
						round(count(document_number)/{mshow_count_in},2) as fld1 ,\
						round(sum(time_diff_seconds)/(count(document_number)*{mshow_time_in}),2) as per_entry_time ,\
						round(sum(max_idx)/{mshow_count_in},2) total_child_cnt from \
						(select date_format(a.creation_date,'Week Number : %u') as creation_date,a.time_diff_seconds, \
						a.document_sub_type,a.document_type,a.user_id,b.full_name,a.document_number \
							,ifnull(c.max_idx,0)+ifnull(d.max_idx,0)+ifnull(e.max_idx,0)+ifnull(f.max_idx,0) max_idx \
						from `tabHns Data Entry Timing Log` a \
						left join `tabUser` b on a.user_id = b.name \
						left join (select parent,max(idx) max_idx from `tabDelivery Note Item` group by parent) c on a.document_number=c.parent \
						left join (select parent,max(idx) max_idx from `tabSales Invoice Item` group by parent) d on a.document_number=d.parent \
						left join (select parent,max(idx) max_idx from `tabPurchase Receipt Item` group by parent) e on a.document_number=e.parent \
						left join (select parent,max(idx) max_idx from `tabPurchase Invoice Item` group by parent) f on a.document_number=f.parent \
						where time_diff_seconds >= 0 and time_diff_seconds < 300 "+ where_cond +" ) xyz \
						group by creation_date \
						order by fld1 desc \
						limit "+mtop_n_summary  
						
	if mchart_group_by == 'month wise entry' : 
		summary_sql=    f" select date_format(creation_date,'(%Y-%m)%b') as group_name, \
					round(count(document_number)/{mshow_count_in},2) as fld1 \
					from (select a.creation_date creation_date,a.time_diff_seconds, \
					a.document_sub_type,a.document_type,a.user_id,b.full_name,a.document_number \
						,ifnull(c.max_idx,0)+ifnull(d.max_idx,0)+ifnull(e.max_idx,0)+ifnull(f.max_idx,0) max_idx \
					from `tabHns Data Entry Timing Log` a \
					left join `tabUser` b on a.user_id = b.name \
					left join (select parent,max(idx) max_idx from `tabDelivery Note Item` group by parent) c on a.document_number=c.parent \
					left join (select parent,max(idx) max_idx from `tabSales Invoice Item` group by parent) d on a.document_number=d.parent \
					left join (select parent,max(idx) max_idx from `tabPurchase Receipt Item` group by parent) e on a.document_number=e.parent \
					left join (select parent,max(idx) max_idx from `tabPurchase Invoice Item` group by parent) f on a.document_number=f.parent \
					where time_diff_seconds >= 0 and time_diff_seconds < 300 "+ where_cond +" ) xyz \
					group by date_format(creation_date,'(%Y-%m)%b') \
					order by fld1 desc \
					limit "+mtop_n_summary  

	if mchart_group_by == 'date wise entry' : 
		summary_sql=    f" select date_format(creation_date,'%d-%m-%Y') as group_name, \
					round(count(document_number)/{mshow_count_in},2) as fld1 \
					from (select a.creation_date creation_date,a.time_diff_seconds, \
					a.document_sub_type,a.document_type,a.user_id,b.full_name,a.document_number \
						,ifnull(c.max_idx,0)+ifnull(d.max_idx,0)+ifnull(e.max_idx,0)+ifnull(f.max_idx,0) max_idx \
					from `tabHns Data Entry Timing Log` a \
					left join `tabUser` b on a.user_id = b.name \
					left join (select parent,max(idx) max_idx from `tabDelivery Note Item` group by parent) c on a.document_number=c.parent \
					left join (select parent,max(idx) max_idx from `tabSales Invoice Item` group by parent) d on a.document_number=d.parent \
					left join (select parent,max(idx) max_idx from `tabPurchase Receipt Item` group by parent) e on a.document_number=e.parent \
					left join (select parent,max(idx) max_idx from `tabPurchase Invoice Item` group by parent) f on a.document_number=f.parent \
					where time_diff_seconds >= 0 and time_diff_seconds < 300 "+ where_cond +" ) xyz \
					group by date_format(creation_date,'%d-%m-%Y') \
					order by fld1 desc \
					limit "+mtop_n_summary 
						
						
	if mchart_group_by == 'doctype wise entry' : 
		summary_sql=    f" select ifnull(concat(document_type,' - ',document_sub_type),'') as group_name, \
					round(count(document_number)/{mshow_count_in},2) as fld1 \
					from (select a.creation_date creation_date,a.time_diff_seconds, \
					a.document_sub_type,a.document_type,a.user_id,b.full_name,a.document_number \
						,ifnull(c.max_idx,0)+ifnull(d.max_idx,0)+ifnull(e.max_idx,0)+ifnull(f.max_idx,0) max_idx \
					from `tabHns Data Entry Timing Log` a \
					left join `tabUser` b on a.user_id = b.name \
					left join (select parent,max(idx) max_idx from `tabDelivery Note Item` group by parent) c on a.document_number=c.parent \
					left join (select parent,max(idx) max_idx from `tabSales Invoice Item` group by parent) d on a.document_number=d.parent \
					left join (select parent,max(idx) max_idx from `tabPurchase Receipt Item` group by parent) e on a.document_number=e.parent \
					left join (select parent,max(idx) max_idx from `tabPurchase Invoice Item` group by parent) f on a.document_number=f.parent \
					where time_diff_seconds >= 0 and time_diff_seconds < 300 "+ where_cond +" ) xyz \
					group by concat(document_type,'-',document_sub_type) \
					order by fld1 desc \
					limit "+mtop_n_summary 


	if mchart_group_by == 'operator wise' : 
		summary_sql=    f" select ifnull(full_name,'') as group_name, \
					round(count(document_number)/{mshow_count_in},2) as fld1 \
					from (select a.creation_date creation_date,a.time_diff_seconds, \
					a.document_sub_type,a.document_type,a.user_id,b.full_name,a.document_number \
						,ifnull(c.max_idx,0)+ifnull(d.max_idx,0)+ifnull(e.max_idx,0)+ifnull(f.max_idx,0) max_idx \
					from `tabHns Data Entry Timing Log` a \
					left join `tabUser` b on a.user_id = b.name \
					left join (select parent,max(idx) max_idx from `tabDelivery Note Item` group by parent) c on a.document_number=c.parent \
					left join (select parent,max(idx) max_idx from `tabSales Invoice Item` group by parent) d on a.document_number=d.parent \
					left join (select parent,max(idx) max_idx from `tabPurchase Receipt Item` group by parent) e on a.document_number=e.parent \
					left join (select parent,max(idx) max_idx from `tabPurchase Invoice Item` group by parent) f on a.document_number=f.parent \
					where time_diff_seconds >= 0 and time_diff_seconds < 300 "+ where_cond +" ) xyz \
					group by ifnull(full_name,'') \
					order by fld1 desc \
					limit "+mtop_n_summary   

	#---------------------------- 
	###frappe.msgprint(msg=f" report_sql-111 = {mchart_group_by} ||{summary_sql}  ",title='debug ' )


	summary_data = frappe.db.sql(summary_sql,as_dict=True)




	#=============================================


	report_card_summary = []
	for row in summary_data :
		cgroup =  row.get('group_name')
		if cgroup == None :
			cgroup = '(Null)'    
		cgroup =  mcolor1+cgroup 
		cfld1 = row.get('fld1')
		#---- 
		cfld1 = 0 if cfld1 == None else cfld1 
		
		cfld1 = '<h4>'+hns.hns_str(cfld1,2,'comma')  

		report2 = [{"label": cgroup , "value":cfld1 }]  
		report_card_summary = report_card_summary+report2 
	#=============================================
	for row in chart_data : 
		tfld1=0 if row.get('fld1') == None else row.get('fld1')
		row.update({'fld1' : hns.hns_str(tfld1,2,'comma')})

		tfld2=0 if row.get('fld2') == None else row.get('fld2')
		row.update({'fld2' : hns.hns_str(tfld2,2,'comma')})









	###=== <<< Start of Create Columns >>> =================================================
	#Lot Wise Data #
	def hns_gen_col_str(mcol_dict,mmode='label')  : 
		retval = '' 
		for row in mcol_dict :         
			retval = retval+row.get(mmode)+','
		return retval 
		
	if len(mreport_columns) >0  : 
		column_array = mreport_columns.split(',')
		tot_columns = len(column_array)
		i = 0 
		col_string=[]
		while i< tot_columns : 
			if column_array[i] == 'Group' : 
				col_string = col_string + hns.create_cols("group_name","Group","Data",'left',150)
			if column_array[i] == '"Total Count"+mcount_in_words' : 
				col_string = col_string+hns.create_cols("total","Total"+mcount_in_words,"Float",'left',150,2)
			if column_array[i] == '% Cnt' : 
				col_string = col_string+hns.create_cols("fld1_per","Cnt % ","Float",'left',150,2)       
			if column_array[i] == "Total child Count"+mcount_in_words : 
				col_string = col_string+hns.create_cols("tot_child_cnt","child Count "+mtime_in_words+mcount_in_words,"Float",'left',150,2)

			#======================== 
			i=i+1
		default_col_string = hns_gen_col_str(col_string,'label')

	else : 
		col_string=[]
		col_string = col_string + hns.create_cols("group_name","Group","Data",'left',150)
		col_string = col_string+hns.create_cols("total","Total"+mcount_in_words,"Float",'left',150,2)
		col_string = col_string+hns.create_cols("fld1_per","Cnt % ","Float",'left',150,2)       
		col_string = col_string+hns.create_cols("total_child_cnt","Child Count"+mcount_in_words,"Float",'left',150,2)
		col_string = col_string+hns.create_cols("per_entry_time","Avg Time \n Per Entry "+mtime_in_words,"Float",'left',225,2)
		
		###col_string = col_string+hns.create_cols("total_mw","Total MW","Float",'left',150,2)
		###col_string = col_string+hns.create_cols("per_watt_price","Per Watt Price ","Float",'left',150,2) 
	chart_columns= col_string
	###=== <<< END of Create Columns >>> ===================================================


	parameter = "separate~no_sub_totals,,,group_name,total,total_child_cnt,fld1_per,fld1,fld2"
	grid_data = hns.hns_report_grp_subgrp(grid_data,parameter)
	###frappe.msgprint(msg=f" report_sql-111 = {grid_data}  ",title='debug ' )

	#---------
	data = chart_columns,grid_data,report_header,final_chart_data,report_card_summary
 
	#------START PERFORMANCE LOG ------ Bottom 03/01/2024
	# mfilt_period = mfilt_fdat + ' to ' + mfilt_tdat
	# mend_time = frappe.utils.now()
	# mtime_in_seconds = frappe.utils.time_diff_in_seconds(mend_time,mstart_time)
	# log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": mchart_group_by,\
	# 														"session_milestone":"99-End","remark":"period dates thru api","filter_condition":mfilt_period,\
	# 														"session_id":msession_id,"user_name":muser_name,"time_secs":mtime_in_seconds})
	# log_data.insert()
	# frappe.db.commit() 
	#------------ 
    
    
    	
	return  data
