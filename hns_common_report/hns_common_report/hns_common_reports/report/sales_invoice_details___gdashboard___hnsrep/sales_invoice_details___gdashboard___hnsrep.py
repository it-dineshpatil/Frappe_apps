# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 28 Jan 26
# filt_repo_choice => filt_repo_choice for report log
# Version : 10 sep 25
# Converted to STANDARD
# Version : 01 mar 25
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
	global headers,sql_report_data_cmp,mfilt_fdat_cmp,mfilt_tdat_cmp,mfilt_repo_type,mcolor1,mfilt_graph_type,\
			mgrand_tot,cgrand_tot,mfilt_summary_amt,chart_sql,mhns_dim_account,custom_hns_dim_account,sort_field

	report_name = "Sales Invoice Details - gDashboard - HnsRep"
	report_columns = None
	report_data = None
	report_header = 'Sales Invoice Details - gDashboard - HnsRep'
	report_graph = None
	report_card_summary= None
	#-------------  
	
		
		
		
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
	
	#---
	mfilt_period = '' if filters.filt_period == None else filters.filt_period
	mfilt_fdat = '2000-01-01' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat = '2099-01-01' if filters.filt_tdat == None else filters.filt_tdat
	#----
	mfilt_graph_type = filters.filt_graph_type

	#------- convert selection into string enclosed in ""
	mfilt_customer = '' if filters.filt_customer == None else filters.filt_customer
	mfilt_customer = ", ".join([f"'{i}'" for i in mfilt_customer])
	where_customer = f" and ifnull(customer,'') in  ({mfilt_customer}) " if mfilt_customer  else ""
	#---
	mfilt_item = '' if filters.filt_item == None else filters.filt_item
	mfilt_item = ", ".join([f"'{i}'" for i in mfilt_item])
	where_item = f" and ifnull(b.item_code,'') in  ({mfilt_item}) " if mfilt_item  else ""
	#---
	mfilt_item_group = '' if filters.filt_item_group == None else filters.filt_item_group
	mfilt_item_group = ", ".join([f"'{i}'" for i in mfilt_item_group])
	where_item_group = f" and ifnull(item_group,'') in  ({mfilt_item_group}) " if mfilt_item_group  else ""
	#---
	mfilt_cndn_included_chart = '' if filters.filt_cndn_included_chart == None else filters.filt_cndn_included_chart



	#------- convert selection into string 
	#mselect_columns = ",".join([f"{i}" for i in filters.select_columns])
	mselect_columns=''
	i=0
	mlegend_string = ''
	while i < len(filters.select_columns) : 
		mcol_name = filters.select_columns[i] 
		mlegend_string = mlegend_string+mcol_name+','
		if mcol_name == 'Total Amount' : 
			mselect_columns = mselect_columns+'fld1,'
		elif mcol_name == 'Quantity'  :
			mselect_columns = mselect_columns+'fld2,'
		elif mcol_name == 'Avg Rate'  :
			mselect_columns = mselect_columns+'fld3,'
		i=i+1
	#-----     
	mselect_columns= mselect_columns.lower()[0:len(mselect_columns)-1]



	###=== <<< START New Development 30/05/2024 >>> ==================================================================
	msummary_columns = 'fld1' if filters.select_columns == [] else filters.select_columns[0]
	msummary_columns = msummary_columns.lower()
	mshow_drcr_note = 0 if filters.show_drcr_note == None else filters.show_drcr_note
	###=== <<< END New Development 30/05/2024 >>> ==================================================================


	where_others= ''
	where_others = where_others + where_customer + where_item + where_item_group
	



	

	#--------------------
	mshow_amount_in=10000000 if filters.show_amount_in== None else filters.show_amount_in
	mshow_qty_in=1000 if filters.show_qty_in== None else filters.show_qty_in
	mshow_avg_in=1000 if filters.show_avg_in== None else filters.show_avg_in 
	#------ 
	mamount_in_words = hns.factor_in_words(mshow_amount_in)

	if mshow_qty_in >= 10000000  :
		mqty_in_words = '(Crores)'
	if mshow_qty_in == 1000000 :
		mqty_in_words = '(10 Lacs)' 
	if mshow_qty_in == 100000 :
		mqty_in_words = '(Lacs)'
	if mshow_qty_in == 10000 :
		mqty_in_words = '(10K)'
	if mshow_qty_in == 1000 :
		mqty_in_words = '(K)' 
	if mshow_qty_in == 100 :
		mqty_in_words = "(100's)" 
	if mshow_qty_in == 10 :
		mqty_in_words = "(10's)" 
	if mshow_qty_in == 1 :
		mqty_in_words = '' 
	#---

	if mshow_avg_in >= 10000000  :
		mavg_in_words = '(Crores)'
	if mshow_avg_in == 1000000 :
		mavg_in_words = '(10 Lacs)' 
	if mshow_avg_in == 100000 :
		mavg_in_words = '(Lacs)'
	if mshow_avg_in == 10000 :
		mavg_in_words = '(10K)'
	if mshow_avg_in == 1000 :
		mavg_in_words = '(K)' 
	if mshow_avg_in == 100 :
		mavg_in_words = "(100's)" 
	if mshow_avg_in == 10 :
		mavg_in_words = "(10's)" 
	if mshow_avg_in == 1 :
		mavg_in_words = '' 
		
		
		
		
		
		
		
	#------------ TOP





	#=============================================================
	repo_choices = 'Date Wise Sales,Week Wise Sales,Month Wise Sales,Customer Wise,\
					Hns Dim Sales Order Wise,Item Wise,Item Group Wise'
	#-------          
	mreport_choice_details = hns.hns_update_report_choice(report_name,repo_choices)    

	###=== <<< START Update on 07/05/2024 >>> =====================================================

	mfilt_repo_id  = filters.filt_repo_choice
	report_choice_details = frappe.get_doc('Hns Report Choice Details', {'report_choice':mfilt_repo_id})

	mchart_group_by = report_choice_details.report_choice.lower()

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

	where_company = " and ifnull(a.company,'') like '%" + mfilt_company +"%' "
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
	###frappe.msgprint(msg=f" report_sql-111 = {mfilt_fdat,mfilt_tdat}   ",title='debug ' )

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
	where_fdat =  f" and date(posting_date)  >= '{mfilt_fdat}'"
	where_tdat =  f" and  date(posting_date)  <= '{mfilt_tdat}'"

	where_cond =  where_fdat + where_tdat + where_others +where_company

	#============================================= end of table data processing /start chart processing 




	chart_sql =''
	sql_last_part = where_cond + ' group by group_name '+' order by group_name ' 

	#--------------------------------
	if mchart_group_by == 'week wise sales' : 
		report_sql=  f" select fmt_date as group_name,\
								round(sum(total)/{mshow_amount_in},2) as fld1 ,\
								round(sum(grand_total)/{mshow_amount_in},2) as grand_total ,\
								round(sum(total_qty)/{mshow_qty_in},2) fld2,\
								round(sum(total)/(sum(total_qty)*{mshow_avg_in}) ,2) fld3, \
								round(sum(outstanding_amount)/{mshow_amount_in},2) as outstanding_amount \
								,round(sum(ret_cn_qty)/{mshow_amount_in},2) ret_cn_qty,round(sum(dn_qty)/{mshow_amount_in},2) dn_qty \
								,round(sum(ret_cn_total)/{mshow_amount_in},2) ret_cn_total,round(sum(dn_total)/{mshow_amount_in},2) dn_total \
								,round(sum(ret_cn_grand_total)/{mshow_amount_in},2) ret_cn_grand_total,round(sum(dn_grand_total)/{mshow_amount_in},2) dn_grand_total \
						from \
							(select a.company,b.item_code,b.item_name,b.item_group, \
								(case when a.is_return = 0 then b.qty else 0 end) total_qty , \
								(case when a.is_return = 1 then b.qty else 0 end) ret_cn_qty , \
								(case when a.is_debit_note = 1 then b.qty else 0 end) dn_qty ,\
								(case when a.is_return = 0 then b.amount else 0 end) total , \
								(case when a.is_return = 1 then b.amount else 0 end) ret_cn_total , \
								(case when a.is_debit_note = 1 then b.amount else 0 end) dn_total , \
								(case when a.is_return = 0 and b.idx = 1 then a.grand_total else 0 end) grand_total , \
								(case when a.is_return = 1 and b.idx = 1 then a.grand_total else 0 end) ret_cn_grand_total , \
								(case when a.is_debit_note = 1 and b.idx = 1 then a.grand_total else 0 end) dn_grand_total, \
								(case when b.idx = 1 then a.outstanding_amount else 0 end) outstanding_amount,\
								0 as total_grey_mts,0 as total_pcs,a.status, a.posting_date, date_format(a.posting_date,'Week Number : %u') as fmt_date, \
								a.customer_name \
							from `tabSales Invoice` a \
							left join `tabSales Invoice Item` b on a.name=b.parent \
							where a.docstatus<=1 " + where_cond + " ) zzz \
						group by fmt_date \
						order by fld1 desc  "


	if mchart_group_by == 'month wise sales' : 
		report_sql=  f" select fmt_date as group_name,\
								round(sum(total)/{mshow_amount_in},2) as fld1 ,\
								round(sum(grand_total)/{mshow_amount_in},2) as grand_total ,\
								round(sum(total_qty)/{mshow_qty_in},2) fld2,\
								round(sum(total)/(sum(total_qty)*{mshow_avg_in}) ,2) fld3, \
								round(sum(outstanding_amount)/{mshow_amount_in},2) as outstanding_amount \
								,round(sum(ret_cn_qty)/{mshow_amount_in},2) ret_cn_qty,round(sum(dn_qty)/{mshow_amount_in},2) dn_qty \
								,round(sum(ret_cn_total)/{mshow_amount_in},2) ret_cn_total,round(sum(dn_total)/{mshow_amount_in},2) dn_total \
								,round(sum(ret_cn_grand_total)/{mshow_amount_in},2) ret_cn_grand_total,round(sum(dn_grand_total)/{mshow_amount_in},2) dn_grand_total \
						from \
							(select a.company,b.item_code,b.item_name,b.item_group, \
								(case when a.is_return = 0 then b.qty else 0 end) total_qty , \
								(case when a.is_return = 1 then b.qty else 0 end) ret_cn_qty , \
								(case when a.is_debit_note = 1 then b.qty else 0 end) dn_qty ,\
								(case when a.is_return = 0 then b.amount else 0 end) total , \
								(case when a.is_return = 1 then b.amount else 0 end) ret_cn_total , \
								(case when a.is_debit_note = 1 then b.amount else 0 end) dn_total , \
								(case when a.is_return = 0 and b.idx = 1 then a.grand_total else 0 end) grand_total , \
								(case when a.is_return = 1 and b.idx = 1 then a.grand_total else 0 end) ret_cn_grand_total , \
								(case when a.is_debit_note = 1 and b.idx = 1 then a.grand_total else 0 end) dn_grand_total, \
								(case when b.idx = 1 then a.outstanding_amount else 0 end) outstanding_amount,\
								0 as total_grey_mts,0 as total_pcs,a.status, a.posting_date,date_format(a.posting_date,'(%Y-%m)-%b') as fmt_date, \
								a.customer_name \
							from `tabSales Invoice` a \
							left join `tabSales Invoice Item` b on a.name=b.parent \
							where a.docstatus<=1  "+ where_cond + " ) zzz \
						group by fmt_date \
						order by  fld1 desc   "
						
	if mchart_group_by == 'customer wise' : 
		report_sql =  f" select customer_name group_name,\
								round(sum(total)/{mshow_amount_in},2) as fld1 ,\
								round(sum(grand_total)/{mshow_amount_in},2) as grand_total ,\
								round(sum(total_qty)/{mshow_qty_in},2) fld2,\
								round(sum(total)/(sum(total_qty)*{mshow_avg_in}) ,2) fld3, \
								round(sum(outstanding_amount)/{mshow_amount_in},2) as outstanding_amount \
								,round(sum(ret_cn_qty)/{mshow_amount_in},2) ret_cn_qty,round(sum(dn_qty)/{mshow_amount_in},2) dn_qty \
								,round(sum(ret_cn_total)/{mshow_amount_in},2) ret_cn_total,round(sum(dn_total)/{mshow_amount_in},2) dn_total \
								,round(sum(ret_cn_grand_total)/{mshow_amount_in},2) ret_cn_grand_total,round(sum(dn_grand_total)/{mshow_amount_in},2) dn_grand_total,customer \
						from \
							(select a.company,b.item_code,b.item_name,b.item_group, \
								(case when a.is_return = 0 then b.qty else 0 end) total_qty , \
								(case when a.is_return = 1 then b.qty else 0 end) ret_cn_qty , \
								(case when a.is_debit_note = 1 then b.qty else 0 end) dn_qty ,\
								(case when a.is_return = 0 then b.amount else 0 end) total , \
								(case when a.is_return = 1 then b.amount else 0 end) ret_cn_total , \
								(case when a.is_debit_note = 1 then b.amount else 0 end) dn_total , \
								(case when a.is_return = 0 and b.idx = 1 then a.grand_total else 0 end) grand_total , \
								(case when a.is_return = 1 and b.idx = 1 then a.grand_total else 0 end) ret_cn_grand_total , \
								(case when a.is_debit_note = 1 and b.idx = 1 then a.grand_total else 0 end) dn_grand_total, \
								(case when b.idx = 1 then a.outstanding_amount else 0 end) outstanding_amount,\
								0 as total_grey_mts,0 as total_pcs,a.status, date_format(a.posting_date,'(%Y-%m-%d)-%a') as posting_date, \
								a.customer_name, a.customer \
							from `tabSales Invoice` a \
							left join `tabSales Invoice Item` b on a.name=b.parent \
							where a.docstatus<=1  "+ where_cond + " ) zzz \
						group by customer_name \
						order by  fld1 desc  "
						
	if mchart_group_by == 'date wise sales' : 
		report_sql=  f" select fmt_date as group_name,\
								round(sum(total)/{mshow_amount_in},2) as fld1 ,\
								round(sum(grand_total)/{mshow_amount_in},2) as grand_total ,\
								round(sum(total_qty)/{mshow_qty_in},2) fld2,\
								round(sum(total)/(sum(total_qty)*{mshow_avg_in}) ,2) fld3, \
								round(sum(outstanding_amount)/{mshow_amount_in},2) as outstanding_amount \
								,round(sum(ret_cn_qty)/{mshow_amount_in},2) ret_cn_qty,round(sum(dn_qty)/{mshow_amount_in},2) dn_qty \
								,round(sum(ret_cn_total)/{mshow_amount_in},2) ret_cn_total,round(sum(dn_total)/{mshow_amount_in},2) dn_total \
								,round(sum(ret_cn_grand_total)/{mshow_amount_in},2) ret_cn_grand_total,round(sum(dn_grand_total)/{mshow_amount_in},2) dn_grand_total \
						from \
							(select a.company,b.item_code,b.item_name,b.item_group, \
								(case when a.is_return = 0 then b.qty else 0 end) total_qty , \
								(case when a.is_return = 1 then b.qty else 0 end) ret_cn_qty , \
								(case when a.is_debit_note = 1 then b.qty else 0 end) dn_qty ,\
								(case when a.is_return = 0 then b.amount else 0 end) total , \
								(case when a.is_return = 1 then b.amount else 0 end) ret_cn_total , \
								(case when a.is_debit_note = 1 then b.amount else 0 end) dn_total , \
								(case when a.is_return = 0 and b.idx = 1 then a.grand_total else 0 end) grand_total , \
								(case when a.is_return = 1 and b.idx = 1 then a.grand_total else 0 end) ret_cn_grand_total , \
								(case when a.is_debit_note = 1 and b.idx = 1 then a.grand_total else 0 end) dn_grand_total, \
								(case when b.idx = 1 then a.outstanding_amount else 0 end) outstanding_amount,\
								0 as total_grey_mts,0 as total_pcs,a.status,a.posting_date, date_format(a.posting_date,'(%Y-%m-%d)-%a') as fmt_date, \
								a.customer_name \
							from `tabSales Invoice` a \
							left join `tabSales Invoice Item` b on a.name=b.parent \
							where a.docstatus<=1  "+ where_cond + " ) zzz \
						group by fmt_date \
						order by  fld1 desc  "

	if mchart_group_by == 'hns dim sales order wise' : 
		report_sql=  f" select ifnull(custom_hns_dim_sales_order,'') as group_name,\
								round(sum(total)/{mshow_amount_in},2) as fld1 ,\
								round(sum(grand_total)/{mshow_amount_in},2) as grand_total ,\
								round(sum(total_qty)/{mshow_qty_in},2) fld2,\
								round(sum(total)/(sum(total_qty)*{mshow_avg_in}) ,2) fld3, \
								round(sum(outstanding_amount)/{mshow_amount_in},2) as outstanding_amount \
								,round(sum(ret_cn_qty)/{mshow_amount_in},2) ret_cn_qty,round(sum(dn_qty)/{mshow_amount_in},2) dn_qty \
								,round(sum(ret_cn_total)/{mshow_amount_in},2) ret_cn_total,round(sum(dn_total)/{mshow_amount_in},2) dn_total \
								,round(sum(ret_cn_grand_total)/{mshow_amount_in},2) ret_cn_grand_total,round(sum(dn_grand_total)/{mshow_amount_in},2) dn_grand_total \
						from \
							(select a.company,a.custom_hns_dim_sales_order,b.item_code,b.item_name,b.item_group, \
								(case when a.is_return = 0 then b.qty else 0 end) total_qty , \
								(case when a.is_return = 1 then b.qty else 0 end) ret_cn_qty , \
								(case when a.is_debit_note = 1 then b.qty else 0 end) dn_qty ,\
								(case when a.is_return = 0 then b.amount else 0 end) total , \
								(case when a.is_return = 1 then b.amount else 0 end) ret_cn_total , \
								(case when a.is_debit_note = 1 then b.amount else 0 end) dn_total , \
								(case when a.is_return = 0 and b.idx = 1 then a.grand_total else 0 end) grand_total , \
								(case when a.is_return = 1 and b.idx = 1 then a.grand_total else 0 end) ret_cn_grand_total , \
								(case when a.is_debit_note = 1 and b.idx = 1 then a.grand_total else 0 end) dn_grand_total, \
								(case when b.idx = 1 then a.outstanding_amount else 0 end) outstanding_amount,\
								0 as total_grey_mts,0 as total_pcs,a.status, date_format(a.posting_date,'(%Y-%m-%d)-%a') as posting_date, \
								a.customer_name \
							from `tabSales Invoice` a \
							left join `tabSales Invoice Item` b on a.name=b.parent \
								left join `tabHns Purchase Invoice Ext` ext on b.name=ext.ref_voucher \
							where a.docstatus<=1  "+ where_cond + " ) zzz \
						group by ifnull(custom_hns_dim_sales_order,'') \
						order by  fld1 desc  "
						
	if mchart_group_by == 'item wise' : 
		report_sql=  f" select ifnull(item_name,'') as group_name,\
								round(sum(total)/{mshow_amount_in},2) as fld1 ,\
								round(sum(grand_total)/{mshow_amount_in},2) as grand_total ,\
								round(sum(total_qty)/{mshow_qty_in},2) fld2,\
								round(sum(total)/(sum(total_qty)*{mshow_avg_in}) ,2) fld3, \
								round(sum(outstanding_amount)/{mshow_amount_in},2) as outstanding_amount \
								,round(sum(ret_cn_qty)/{mshow_amount_in},2) ret_cn_qty,round(sum(dn_qty)/{mshow_amount_in},2) dn_qty \
								,round(sum(ret_cn_total)/{mshow_amount_in},2) ret_cn_total,round(sum(dn_total)/{mshow_amount_in},2) dn_total \
								,round(sum(ret_cn_grand_total)/{mshow_amount_in},2) ret_cn_grand_total,round(sum(dn_grand_total)/{mshow_amount_in},2) dn_grand_total \
						from \
							(select a.company,b.item_code,b.item_name,b.item_group, \
								(case when a.is_return = 0 then b.qty else 0 end) total_qty , \
								(case when a.is_return = 1 then b.qty else 0 end) ret_cn_qty , \
								(case when a.is_debit_note = 1 then b.qty else 0 end) dn_qty ,\
								(case when a.is_return = 0 then b.amount else 0 end) total , \
								(case when a.is_return = 1 then b.amount else 0 end) ret_cn_total , \
								(case when a.is_debit_note = 1 then b.amount else 0 end) dn_total , \
								(case when a.is_return = 0 and b.idx = 1 then a.grand_total else 0 end) grand_total , \
								(case when a.is_return = 1 and b.idx = 1 then a.grand_total else 0 end) ret_cn_grand_total , \
								(case when a.is_debit_note = 1 and b.idx = 1 then a.grand_total else 0 end) dn_grand_total, \
								(case when b.idx = 1 then a.outstanding_amount else 0 end) outstanding_amount,\
								0 as total_grey_mts,0 as total_pcs,a.status, date_format(a.posting_date,'(%Y-%m-%d)-%a') as posting_date, \
								a.customer_name \
							from `tabSales Invoice` a \
							left join `tabSales Invoice Item` b on a.name=b.parent \
							where a.docstatus<=1  "+ where_cond + " ) zzz \
						group by ifnull(item_name,'') \
						order by  fld1 desc  "                 
						
	if mchart_group_by == 'item group wise' : 
		report_sql=  f" select ifnull(item_group,'') as group_name,\
								round(sum(total)/{mshow_amount_in},2) as fld1 ,\
								round(sum(grand_total)/{mshow_amount_in},2) as grand_total ,\
								round(sum(total_qty)/{mshow_qty_in},2) fld2,\
								round(sum(total)/(sum(total_qty)*{mshow_avg_in}) ,2) fld3, \
								round(sum(outstanding_amount)/{mshow_amount_in},2) as outstanding_amount \
								,round(sum(ret_cn_qty)/{mshow_amount_in},2) ret_cn_qty,round(sum(dn_qty)/{mshow_amount_in},2) dn_qty \
								,round(sum(ret_cn_total)/{mshow_amount_in},2) ret_cn_total,round(sum(dn_total)/{mshow_amount_in},2) dn_total \
								,round(sum(ret_cn_grand_total)/{mshow_amount_in},2) ret_cn_grand_total,round(sum(dn_grand_total)/{mshow_amount_in},2) dn_grand_total \
						from \
							(select a.company,b.item_code,b.item_name,b.item_group, \
								(case when a.is_return = 0 then b.qty else 0 end) total_qty , \
								(case when a.is_return = 1 then b.qty else 0 end) ret_cn_qty , \
								(case when a.is_debit_note = 1 then b.qty else 0 end) dn_qty ,\
								(case when a.is_return = 0 then b.amount else 0 end) total , \
								(case when a.is_return = 1 then b.amount else 0 end) ret_cn_total , \
								(case when a.is_debit_note = 1 then b.amount else 0 end) dn_total , \
								(case when a.is_return = 0 and b.idx = 1 then a.grand_total else 0 end) grand_total , \
								(case when a.is_return = 1 and b.idx = 1 then a.grand_total else 0 end) ret_cn_grand_total , \
								(case when a.is_debit_note = 1 and b.idx = 1 then a.grand_total else 0 end) dn_grand_total, \
								(case when b.idx = 1 then a.outstanding_amount else 0 end) outstanding_amount,\
								0 as total_grey_mts,0 as total_pcs,a.status, date_format(a.posting_date,'(%Y-%m-%d)-%a') as posting_date, \
								a.customer_name \
							from `tabSales Invoice` a \
							left join `tabSales Invoice Item` b on a.name=b.parent \
							where a.docstatus<=1  "+ where_cond + " ) zzz \
						group by ifnull(item_group,'') \
						order by  fld1 desc  "                      
						
						

	###=== <<< New Development 01/06/2024 >>> ======================================================

	#=============================================
	###frappe.msgprint(msg=f" report_sql-111 = {report_sql}   ",title='debug ' )

	report_data  = frappe.db.sql(report_sql,as_dict=True)

	###frappe.msgprint(msg=f" report_sql-333 = {report_data}   ",title='debug ' )



	for row in report_data :
		if mchart_group_by == 'customer wise' : 
			mname = row.get('customer')
			#mcustomer = frappe.db.get_value("Customer",{"name":mname},"name")
			mcust_bal = hns.hns_custbal(mname,company=mfilt_company,tdat=mfilt_tdat)
			if mcust_bal :
				mcust_bal = float(mcust_bal)/float(f" {mshow_amount_in} ")
				row.update({'outstanding_amount' : mcust_bal })
		
		###frappe.msgprint(msg=f" report_sql-333 = {row.get('customer')} | {mcust_bal} ||{report_data}  ",title='debug ' )
		
	#-------------------- 
	chart_sql = report_sql + f' limit {mtop_n_chart} '
	mselect_columns = 'fld1,fld2,fld3' if mselect_columns=='' else mselect_columns
	mselect_columns= 'group_name,'+mselect_columns


	#chart_data = get_chart_data_dyn(chart_sql,f"{mselect_columns}",mchart_group_by)

	#---------- 
	tot_fld1 = 0 
	tot_fld2=0 
	###tot_sub_report_cnt=0

	#-----  to get grand total 
	for row in report_data : 

		tmp = 0 if row.get('fld1') == None else row.get('fld1')
		tot_fld1 = tot_fld1+ tmp
		#------
		tmp = 0  if row.get('fld2') == None else row.get('fld2')
		tot_fld2 = tot_fld2+tmp

		#------
		#tmp = 0 if row.get('fld3') == None else row.get('fld3')
		#tot_fld3 = tot_fld3+ tmp
		
		#------
	###frappe.msgprint(msg=f" summary_sql-000 = {len(row)}||{row}  ",title='debug ' )


	#-----  to update percentages
	for row in report_data : 
		cur_tot_fld1 = 0 if row.get('fld1')==None else row.get('fld1')
		cur_tot_fld2 = 0  if row.get('fld2') == None else row.get('fld2')
		#cur_grey_mts = 0  if row.get('total_grey_mts') == None else row.get('total_grey_mts')
		#mshortage =  0 if cur_grey_mts==0 else round(100*(cur_grey_mts -cur_tot_qty) /cur_grey_mts,2)

		mper1 = 0 if tot_fld1==0 else  (cur_tot_fld1/tot_fld1)*100
		#mper2 = 0 if tot_fld2==0 else (cur_tot_fld2/tot_fld2)*100
		#row.update({'fld1_per' : mper1,'fld2_per' : mper2,'shortage':mshortage })
		row.update({'fld1_per' : mper1})
		
	#----- 

	mcounter = 1
	chart_data = []
	grid_data= []
	mtop_fld1 =  0 
	mtot_fld2 =  0 
	#mtot_sub_report_cnt=0

	#mtop_pcs =  0 
	#mtop_outstanding=0
	#mtop_grey_mts=0


	for row in report_data : 

		grid_data = grid_data+[{'group_name':row.get('group_name'),\
								'fld1':row.get('fld1'),'fld2':row.get('fld2'),\
								'fld3':row.get('fld3'),'fld1_per':row.get('fld1_per'),\
								'grand_total':row.get('grand_total'),'outstanding_amount':row.get('outstanding_amount'),\
								'ret_cn_qty':row.get('ret_cn_qty'),'dn_qty':row.get('dn_qty'),'ret_cn_total':row.get('ret_cn_total')\
								,'dn_total':row.get('dn_total'),'ret_cn_grand_total':row.get('ret_cn_grand_total'),'dn_grand_total':row.get('dn_grand_total')}]

		#------ 
		tmp = 0 if row.get('fld1') == None else row.get('fld1')
		mtop_fld1 = mtop_fld1+ tmp
			#--- 
		tmp = 0 if row.get('fld2')  == None else  row.get('fld2')
		mtot_fld2 = mtot_fld2+tmp 

		###frappe.msgprint(msg=f" ln-000 / 000: {tmp} || {mtot_fld2}    ",title='Debug !!! ' )

		#---
		#tmp = 0 if row.get('tot_sub_report_cnt') == None else   row.get('tot_sub_report_cnt')
		#mtot_avg_rate = mtot_avg_rate+tmp
	
		
		if mcounter == mtop_n_chart : 
			chart_data = grid_data
		if mcounter == mtop_n_data : 
			break 
		mcounter= mcounter+1
	#---
	for row in chart_data :    
		if mfilt_cndn_included_chart == 1 :
			mfld1 = float(f"{row.get('fld1')+row.get('ret_cn_total')+row.get('dn_total'):.2f}")
			mfld2 = float(f"{row.get('fld2')+row.get('ret_cn_qty')+row.get('dn_qty'):.2f}")
			mfld3 = float(f"{(row.get('fld1')+row.get('ret_cn_total')+row.get('dn_total')) / (row.get('fld2')+row.get('ret_cn_qty')+row.get('dn_qty')):.2f}")
			row.update({'fld1':mfld1,'fld2':mfld2,'fld3':mfld3})
			
	#---
	#-------------------------

	oth_fld1 = round(tot_fld1-mtop_fld1,2)    
	oth_fld2 = round(tot_fld2-mtot_fld2,2)    
	#oth_avg_rate = round(tot_sub_report_cnt - mtot_sub_report_cnt,2)
	#---- 
	oth_fld1_per = 0 if tot_fld1 == 0 else round(oth_fld1/tot_fld1*100,2)
	oth_fld2_per = 0 if tot_fld2 == 0 else round(oth_fld2/tot_fld2*100,2)

	#---- 

	if oth_fld1 and oth_fld2 :    
		grid_data = grid_data+[{'group_name':'Others =>','fld1':oth_fld1,'fld2':oth_fld2,'total_fld1':oth_fld1,'fld1_per':oth_fld1_per,'fld2_per':oth_fld2_per,'fld3':(oth_fld1*mshow_amount_in)/(oth_fld2*mshow_qty_in*mshow_avg_in)}]

	mlegend_string = 'Total Amount,Quantity,Avg Rate' if mlegend_string == '' else mlegend_string
	final_legend_string = mchart_group_by+','+mlegend_string






	mchart_type = 'bar' if filters.filt_graph_type == None else filters.filt_graph_type

	###frappe.msgprint(msg=f" report_sql-561 = {mselect_columns}|{final_legend_string}|{mchart_type}||{chart_data}   ",title='debug ' )

	final_chart_data = hns.get_chart_data_dyn(chart_data,f"{mselect_columns}",final_legend_string,mchart_type)


	#============================================= SUMMARY



	if mchart_group_by == 'hns dim sales order wise' : 
		summary_sql=  f" select custom_hns_dim_sales_order as group_name,\
								round(sum(total)/{mshow_amount_in},2) as fld1 \
						from \
							(select a.company,ext.custom_hns_dim_sales_order,b.item_code,b.item_name,b.item_group, \
								(case when a.is_return = 0 then b.qty else 0 end) total_qty , \
								(case when a.is_return = 1 then b.qty else 0 end) ret_cn_qty , \
								(case when a.is_debit_note = 1 then b.qty else 0 end) dn_qty ,\
								(case when a.is_return = 0 then b.amount else 0 end) total , \
								(case when a.is_return = 1 then b.amount else 0 end) ret_cn_total , \
								(case when a.is_debit_note = 1 then b.amount else 0 end) dn_total , \
								(case when a.is_return = 0 and b.idx = 1 then a.grand_total else 0 end) grand_total , \
								(case when a.is_return = 1 and b.idx = 1 then a.grand_total else 0 end) ret_cn_grand_total , \
								(case when a.is_debit_note = 1 and b.idx = 1 then a.grand_total else 0 end) dn_grand_total, \
								(case when b.idx = 1 then a.outstanding_amount else 0 end) outstanding_amount,\
								0 as total_grey_mts,0 as total_pcs,a.status, date_format(a.posting_date,'(%Y-%m-%d)-%a') as posting_date, \
								a.customer_name \
							from `tabSales Invoice` a \
							left join `tabSales Invoice Item` b on a.name=b.parent \
								left join `tabHns Purchase Invoice Ext` ext on b.name=ext.ref_voucher \
							where a.docstatus<=1 and is_return=0  "+ where_cond + f" ) zzz \
						group by custom_hns_dim_sales_order \
						order by fld1 desc limit  {mtop_n_summary} "

	if mchart_group_by == 'week wise sales' : 
		summary_sql=  f" select fmt_date as group_name,\
								round(sum(total)/{mshow_amount_in},2) as fld1 \
						from \
							(select a.company,b.item_code,b.item_name,b.item_group, \
								(case when a.is_return = 0 then b.qty else 0 end) total_qty , \
								(case when a.is_return = 1 then b.qty else 0 end) ret_cn_qty , \
								(case when a.is_debit_note = 1 then b.qty else 0 end) dn_qty ,\
								(case when a.is_return = 0 then b.amount else 0 end) total , \
								(case when a.is_return = 1 then b.amount else 0 end) ret_cn_total , \
								(case when a.is_debit_note = 1 then b.amount else 0 end) dn_total , \
								(case when a.is_return = 0 and b.idx = 1 then a.grand_total else 0 end) grand_total , \
								(case when a.is_return = 1 and b.idx = 1 then a.grand_total else 0 end) ret_cn_grand_total , \
								(case when a.is_debit_note = 1 and b.idx = 1 then a.grand_total else 0 end) dn_grand_total, \
								(case when b.idx = 1 then a.outstanding_amount else 0 end) outstanding_amount,\
								0 as total_grey_mts,0 as total_pcs,a.status, a.posting_date,date_format(a.posting_date,'Week Number : %u')as fmt_date, \
								a.customer_name \
							from `tabSales Invoice` a \
							left join `tabSales Invoice Item` b on a.name=b.parent \
							where a.docstatus<=1 and is_return=0  "+ where_cond + f" ) zzz \
						group by fmt_date \
						order by fld1 desc limit  {mtop_n_summary} "              
		
	if mchart_group_by == 'month wise sales' : 
		summary_sql=  f" select fmt_date as group_name,\
								round(sum(total)/{mshow_amount_in},2) as fld1 \
						from \
							(select a.company,b.item_code,b.item_name,b.item_group, \
								(case when a.is_return = 0 then b.qty else 0 end) total_qty , \
								(case when a.is_return = 1 then b.qty else 0 end) ret_cn_qty , \
								(case when a.is_debit_note = 1 then b.qty else 0 end) dn_qty ,\
								(case when a.is_return = 0 then b.amount else 0 end) total , \
								(case when a.is_return = 1 then b.amount else 0 end) ret_cn_total , \
								(case when a.is_debit_note = 1 then b.amount else 0 end) dn_total , \
								(case when a.is_return = 0 and b.idx = 1 then a.grand_total else 0 end) grand_total , \
								(case when a.is_return = 1 and b.idx = 1 then a.grand_total else 0 end) ret_cn_grand_total , \
								(case when a.is_debit_note = 1 and b.idx = 1 then a.grand_total else 0 end) dn_grand_total, \
								(case when b.idx = 1 then a.outstanding_amount else 0 end) outstanding_amount,\
								0 as total_grey_mts,0 as total_pcs,a.status, a.posting_date,date_format(a.posting_date,'(%Y-%m)-%b') as fmt_date, \
								a.customer_name \
							from `tabSales Invoice` a \
							left join `tabSales Invoice Item` b on a.name=b.parent \
							where a.docstatus<=1 and is_return=0  "+ where_cond + f" ) zzz \
						group by fmt_date \
						order by fld1 desc limit  {mtop_n_summary} " 

	if mchart_group_by == 'date wise sales' :  
		summary_sql=  f" select fmt_date as group_name,\
								round(sum(total)/{mshow_amount_in},2) as fld1 \
						from \
							(select a.company,b.item_code,b.item_name,b.item_group, \
								(case when a.is_return = 0 then b.qty else 0 end) total_qty , \
								(case when a.is_return = 1 then b.qty else 0 end) ret_cn_qty , \
								(case when a.is_debit_note = 1 then b.qty else 0 end) dn_qty ,\
								(case when a.is_return = 0 then b.amount else 0 end) total , \
								(case when a.is_return = 1 then b.amount else 0 end) ret_cn_total , \
								(case when a.is_debit_note = 1 then b.amount else 0 end) dn_total , \
								(case when a.is_return = 0 and b.idx = 1 then a.grand_total else 0 end) grand_total , \
								(case when a.is_return = 1 and b.idx = 1 then a.grand_total else 0 end) ret_cn_grand_total , \
								(case when a.is_debit_note = 1 and b.idx = 1 then a.grand_total else 0 end) dn_grand_total, \
								(case when b.idx = 1 then a.outstanding_amount else 0 end) outstanding_amount,\
								0 as total_grey_mts,0 as total_pcs,a.status, a.posting_date,date_format(a.posting_date,'(%Y-%m-%d)-%a') as fmt_date, \
								a.customer_name \
							from `tabSales Invoice` a \
							left join `tabSales Invoice Item` b on a.name=b.parent \
							where a.docstatus<=1 and is_return=0  "+ where_cond + f" ) zzz \
						group by fmt_date \
						order by fld1 desc limit  {mtop_n_summary} "

	if mchart_group_by == 'customer wise' :  
		summary_sql=  f" select customer_name group_name,\
								round(sum(total)/{mshow_amount_in},2) as fld1 \
						from \
							(select a.company,b.item_code,b.item_name,b.item_group, \
								(case when a.is_return = 0 then b.qty else 0 end) total_qty , \
								(case when a.is_return = 1 then b.qty else 0 end) ret_cn_qty , \
								(case when a.is_debit_note = 1 then b.qty else 0 end) dn_qty ,\
								(case when a.is_return = 0 then b.amount else 0 end) total , \
								(case when a.is_return = 1 then b.amount else 0 end) ret_cn_total , \
								(case when a.is_debit_note = 1 then b.amount else 0 end) dn_total , \
								(case when a.is_return = 0 and b.idx = 1 then a.grand_total else 0 end) grand_total , \
								(case when a.is_return = 1 and b.idx = 1 then a.grand_total else 0 end) ret_cn_grand_total , \
								(case when a.is_debit_note = 1 and b.idx = 1 then a.grand_total else 0 end) dn_grand_total, \
								(case when b.idx = 1 then a.outstanding_amount else 0 end) outstanding_amount,\
								0 as total_grey_mts,0 as total_pcs,a.status, date_format(a.posting_date,'(%Y-%m-%d)-%a') as posting_date, \
								a.customer_name,a.customer \
							from `tabSales Invoice` a \
							left join `tabSales Invoice Item` b on a.name=b.parent \
							where a.docstatus<=1 and is_return=0  "+ where_cond + f" ) zzz \
						group by customer_name \
						order by fld1 desc limit {mtop_n_summary} "

	if mchart_group_by == 'item wise' :  
		summary_sql=  f" select item_name group_name,\
								round(sum(total)/{mshow_amount_in},2) as fld1 \
						from \
							(select a.company,b.item_code,b.item_name,b.item_group, \
								(case when a.is_return = 0 then b.qty else 0 end) total_qty , \
								(case when a.is_return = 1 then b.qty else 0 end) ret_cn_qty , \
								(case when a.is_debit_note = 1 then b.qty else 0 end) dn_qty ,\
								(case when a.is_return = 0 then b.amount else 0 end) total , \
								(case when a.is_return = 1 then b.amount else 0 end) ret_cn_total , \
								(case when a.is_debit_note = 1 then b.amount else 0 end) dn_total , \
								(case when a.is_return = 0 and b.idx = 1 then a.grand_total else 0 end) grand_total , \
								(case when a.is_return = 1 and b.idx = 1 then a.grand_total else 0 end) ret_cn_grand_total , \
								(case when a.is_debit_note = 1 and b.idx = 1 then a.grand_total else 0 end) dn_grand_total, \
								(case when b.idx = 1 then a.outstanding_amount else 0 end) outstanding_amount,\
								0 as total_grey_mts,0 as total_pcs,a.status, date_format(a.posting_date,'(%Y-%m-%d)-%a') as posting_date, \
								a.customer_name \
							from `tabSales Invoice` a \
							left join `tabSales Invoice Item` b on a.name=b.parent \
							where a.docstatus<=1 and is_return=0  "+ where_cond + f" ) zzz \
						group by item_name \
						order by fld1 desc limit {mtop_n_summary} "

	if mchart_group_by == 'item group wise' :  
		summary_sql=  f" select item_group group_name,\
								round(sum(total)/{mshow_amount_in},2) as fld1 \
						from \
							(select a.company,b.item_code,b.item_name,b.item_group, \
								(case when a.is_return = 0 then b.qty else 0 end) total_qty , \
								(case when a.is_return = 1 then b.qty else 0 end) ret_cn_qty , \
								(case when a.is_debit_note = 1 then b.qty else 0 end) dn_qty ,\
								(case when a.is_return = 0 then b.amount else 0 end) total , \
								(case when a.is_return = 1 then b.amount else 0 end) ret_cn_total , \
								(case when a.is_debit_note = 1 then b.amount else 0 end) dn_total , \
								(case when a.is_return = 0 and b.idx = 1 then a.grand_total else 0 end) grand_total , \
								(case when a.is_return = 1 and b.idx = 1 then a.grand_total else 0 end) ret_cn_grand_total , \
								(case when a.is_debit_note = 1 and b.idx = 1 then a.grand_total else 0 end) dn_grand_total, \
								(case when b.idx = 1 then a.outstanding_amount else 0 end) outstanding_amount,\
								0 as total_grey_mts,0 as total_pcs,a.status, date_format(a.posting_date,'(%Y-%m)-%b') as posting_date, \
								a.customer_name \
							from `tabSales Invoice` a \
							left join `tabSales Invoice Item` b on a.name=b.parent \
							where a.docstatus<=1 and is_return=0  "+ where_cond + f" ) zzz \
						group by item_group \
						order by fld1 desc limit {mtop_n_summary} "
	#---------------------------- 
	###frappe.msgprint(msg=f" summary_sql-111 = {summary_sql}  ",title='debug ' )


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
			if column_array[i] == '"Total Amount"+mamount_in_words' : 
				col_string = col_string+hns.create_cols("fld1","Total"+mamount_in_words,"Float",'left',150,2)
			if column_array[i] == '% Cnt' : 
				col_string = col_string+hns.create_cols("fld1_per","Cnt % ","Float",'left',150,2)       
			if column_array[i] == "Quantity"+mamount_in_words : 
				col_string = col_string+hns.create_cols("fld2","Quantity "+mqty_in_words,"Float",'left',150,2)
			if column_array[i] == "Avg.Rate"+mamount_in_words : 
				col_string = col_string+hns.create_cols("fld3","Avg Rate "+mavg_in_words,"Float",'left',150,2)
			#======================== 
			i=i+1
		default_col_string = hns_gen_col_str(col_string,'label')

	else : 
		col_string=[]
		col_string = col_string + hns.create_cols("group_name","Group","Data",'left',150)
		col_string = col_string+hns.create_cols("fld1","Total"+mamount_in_words,"Float",'float',120,2)
		col_string = col_string+hns.create_cols("fld1_per"," % ","Float",'left',80,2) 
		col_string = col_string+hns.create_cols("grand_total","G.Tot."+mamount_in_words,"Float",'left',120,2)
		col_string = col_string+hns.create_cols("fld2","Qty."+mqty_in_words,"Float",'left',120,2)
		col_string = col_string+hns.create_cols("fld3","Avg Rate "+mavg_in_words,"Float",'left',120,2)
		col_string = col_string+hns.create_cols("outstanding_amount","Outstanding Amt."+mamount_in_words,"Float",'left',120,2)
		
		col_string = col_string+hns.create_cols("ret_cn_qty","Ret./CN Qty "+mqty_in_words,"Float",'left',120,2)
		col_string = col_string+hns.create_cols("ret_cn_total","Ret./CN Tot."+mamount_in_words,"Float",'left',120,2)
		col_string = col_string+hns.create_cols("ret_cn_grand_total","Ret./CN GTot."+mamount_in_words,"Float",'left',120,2)
		col_string = col_string+hns.create_cols("dn_qty","DN Qty "+mqty_in_words,"Float",'left',120,2)
		col_string = col_string+hns.create_cols("dn_total","DN Tot."+mamount_in_words,"Float",'left',120,2)   
		col_string = col_string+hns.create_cols("dn_grand_total","DN GTot."+mamount_in_words,"Float",'left',120,2) 
	chart_columns= col_string
	###=== <<< END of Create Columns >>> ===================================================

	parameter = "separate~no_sub_totals,,,group_name,fld1,fld2,fld3,fld1_per,grand_total,outstanding_amount,ret_cn_qty,dn_qty,ret_cn_total,dn_total,ret_cn_grand_total,dn_grand_total"
	grid_data = hns.hns_report_grp_subgrp(grid_data,parameter)

	###frappe.msgprint(msg=f" report_sql-827  = {grid_data}   ",title='debug ' )  
	
	#---------
	data = chart_columns,grid_data,report_header,final_chart_data,report_card_summary

	#------------START PERFORMANCE LOG : at Bottom 03/01/2024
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
