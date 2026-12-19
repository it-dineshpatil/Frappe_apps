# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# ver 23 Apr 26
# Top N lebel and sorting implemented on first figure column (rajesh bhai)
# Hns dimention fields, Ext doctype also included.
# Version : 10 sep 25
# Converted to STANDARD
# Ver. : 02 dec 24
#------------------------------ 
# Version : 14 may 24
# Created on 12 may 24 
# with multi select in filters 
# Created from Purchase Invoice Details
#--------------------------------------
# Version : 19 may 24
# Report Choice linked
# Hidden Filters Display now showing what to give there and what is default value
# introduced dynamic columns for graphs
# introduced multi select in filters 
# introduced period filtering along with  from & to date 
# introduced top N filtering with other amount also 
# introduced %amt & %qty
# introduced department wise sales report based on department in lot inwards
#===================================================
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
	mreport_name ='Purchase Order gDashboard - HnsReport'
	report_name = mreport_name

	global api_token, headers,dev_api_urlm_filt 
	# report_name = "Purchase Order gDashboard - HnsReport"
	report_columns = None
	report_data = None
	report_header = 'Purchase Order gDashboard - HnsReport'
	report_graph = None
	report_card_summary= None
	#---------


		
		
	#-------------    
	global sql_report_data_cmp,mfilt_fdat_cmp,mfilt_tdat_cmp,mfilt_repo_type,mcolor1,mfilt_graph_type,\
			mgrand_tot,cgrand_tot,mfilt_summary_amt,chart_sql,mhns_dim_account,custom_hns_dim_account,sort_field
	#------------
	sql_report_data_cmp=''
	mcolor1 =  '<h4><b><span style="color: red; background-color :white;">' 
	mtop_n = 5 if filters.top_n == None else filters.top_n

	mtop_n_data = 10 if filters.top_n_data == None else filters.top_n_data 
	mtop_n_summary = 5 if filters.top_n_summary == None else filters.top_n_summary
	#-------






	#----=========================================================================================================

	#-------
	mfilt_company = '' if filters.filt_company == None else filters.filt_company

	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name,"variant":'Date Wise Purchase'},"variant")
	if mrep_choi :
		mchart_group_by = mrep_choi if filters.filt_chart_group_by == None else filters.filt_chart_group_by
	else :
		mchart_group_by = '' if filters.filt_chart_group_by == None else filters.filt_chart_group_by
	mchart_group_by_a = mchart_group_by




	#----
	mfilt_period = '' if filters.filt_period == None else filters.filt_period
	mfilt_fdat = '2000-01-01' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat = '2099-01-01' if filters.filt_tdat == None else filters.filt_tdat
	#----
	mfilt_graph_type = filters.filt_graph_type

	#------- convert selection into string enclosed in ""
	mfilt_supplier = ", ".join([f"'{i}'" for i in filters.filt_supplier])
	###mfilt_master = ", ".join([f"'{i}'" for i in filters.filt_master])
	###mfilt_item = ", ".join([f"'{i}'" for i in filters.filt_item])
	mfilt_supplier_group = ", ".join([f"'{i}'" for i in filters.filt_supplier_group])

	mfilt_account =  ", ".join([f"'{i}'" for i in filters.filt_account])

	mfilt_dept = ", ".join([f"'{i}'" for i in filters.filt_dept])
	mfilt_div =  ", ".join([f"'{i}'" for i in filters.filt_div])

	mfilt_status = '' if filters.filt_status == None else filters.filt_status

	#---START 19/08/2024
	mfilt_custom_hns_dim_account = ", ".join([f"'{i}'" for i in filters.filt_custom_hns_dim_account])
	mfilt_custom_hns_dim_employee = ", ".join([f"'{i}'" for i in filters.filt_custom_hns_dim_employee])
	mfilt_custom_hns_dim_department = ", ".join([f"'{i}'" for i in filters.filt_custom_hns_dim_department])
	mfilt_custom_hns_dim_sales_order = ", ".join([f"'{i}'" for i in filters.filt_custom_hns_dim_sales_order])
	mfilt_custom_hns_dim_vehicle = ", ".join([f"'{i}'" for i in filters.filt_custom_hns_dim_vehicle])
	mfilt_custom_hns_dim_premise = ", ".join([f"'{i}'" for i in filters.filt_custom_hns_dim_premise])

	mfilt_custom_hns_party_group = ", ".join([f"'{i}'" for i in filters.filt_custom_hns_party_group])
	mfilt_custom_hns_activity_level = ", ".join([f"'{i}'" for i in filters.filt_custom_hns_activity_level])
	mfilt_custom_hns_priority_rating = ", ".join([f"'{i}'" for i in filters.filt_custom_hns_priority_rating])
	mfilt_custom_hns_party_size = ", ".join([f"'{i}'" for i in filters.filt_custom_hns_party_size])
	mfilt_custom_hns_state = ", ".join([f"'{i}'" for i in filters.filt_custom_hns_state])
	mfilt_custom_hns_city = ", ".join([f"'{i}'" for i in filters.filt_custom_hns_city])
	mfilt_custom_hns_locality = ", ".join([f"'{i}'" for i in filters.filt_custom_hns_locality])
	mfilt_custom_hns_account_size = ", ".join([f"'{i}'" for i in filters.filt_custom_hns_account_size])
	mfilt_custom_market_segment = ", ".join([f"'{i}'" for i in filters.filt_custom_market_segment])
	mfilt_custom_industry = ", ".join([f"'{i}'" for i in filters.filt_custom_industry])
	#---END 19/08/2024

	#------- convert selection into string 
	mselect_columns = ",".join([f"{i}" for i in filters.select_columns])
	mselect_columns= mselect_columns.lower()
	#frappe.msgprint(msg=f" mselect_columns = {mselect_columns}   ",title='debug ' )


	#============================================================================================================


	#--------------------
	mshow_amount_in=100000 if filters.show_amount_in== None else filters.show_amount_in
	mshow_qty_in=10000 if filters.show_qty_in== None else filters.show_qty_in
	mshow_rate_in=1 if filters.show_rate_in== None else filters.show_rate_in
	#------ 
	mamount_in_words = hns.factor_in_words(mshow_amount_in)
	mqty_in_words = hns.factor_in_words(mshow_qty_in)
	mrate_in_words = hns.factor_in_words(mshow_rate_in)
	#------------ TOP
	mfilt_user = '' if filters.filt_user == None else filters.filt_user




	#=============================================================
	repo_choices = 'Date Wise Purchase,Week Wise Purchase,Month Wise Purchase,Supplier Wise,Supplier Group Wise,Department Wise,Status Wise,\
					Order Type wise,Account Hns Dim Wise,Employee Hns Dim Wise,Department Hns Dim Wise,Sales Order Hns Dim Wise,Vehicle Hns Dim Wise, \
					Premise Hns Dim Wise,Party Group Hns Dim Wise,Activity Level Hns Dim Wise,Priority Rating Hns Dim Wise, \
					Party Size Hns Dim Wise,State Hns Dim Wise,City Hns Dim Wise,Locality Hns Dim Wise,Account Size Hns Dim Wise, \
					Market Segment Hns Dim Wise,Industry Hns Dim Wise'



	#-------
	# Note: If you add any new option here then must delete all repcoreds of this report in   ###
	### "Hns Report Choice Details" doctype, then only all with new one will be re-generated. ###
	#-------  

	if mrep_choi :
		mreport_choice_details = ''
	else :
		mreport_choice_details = hns.hns_update_report_choice(report_name,repo_choices) 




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
	where_company = " and ifnull(b.company,'') like '%" + mfilt_company +"%' "
	#--------
	if len(mfilt_period) >0 :
		period_data = frappe.get_doc('Hns Period Master',mfilt_period)
		mfilt_fdat = period_data.from_date
		mfilt_tdat = period_data.upto_date
		mperiod_keyword = '' if period_data.keyword == None else period_data.keyword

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
	report_header=mchart_group_by_a    
	report_header = mreport_header_prefix + report_header+mreport_header_suffix
	#--------compare period 
	mcompare = 1
	mfilt_fdat_cmp = None
	mfilt_tdat_cmp = None
	mcompare = 0
	#--------end of compare period processing 
	where_fdat =  f" and  posting_date  >= '{mfilt_fdat}'"
	where_tdat =  f" and  posting_date  <= '{mfilt_tdat}'"

	if mchart_group_by == 'status wise purchase' : 
		mdoc_status = 'b.docstatus<=1'   
	elif mfilt_status== 'Cancelled'  : 
		mdoc_status = 'b.docstatus=2'   
	elif mfilt_status== 'Return'  : 
		mdoc_status = 'b.docstatus<=1 and is_return=1'   
	elif mfilt_status== 'Draft'  : 
		mdoc_status = 'b.docstatus=0 and is_return=0'   
	elif mfilt_status== 'All'  : 
		mdoc_status = 'b.docstatus<=2'   
		mfilt_status = ''
	else :  
		mdoc_status = 'b.docstatus=1 and is_return=0'
	#-------------- 


	where_others= ''
	where_expense_account = '' if mfilt_account=='' else f" and ifnull(a.expense_account,'') in ({mfilt_account}) "
	where_supplier =   f" and ifnull(b.supplier,'') in  ({mfilt_supplier}) " if mfilt_supplier else ''
	where_supplier_group = '' if mfilt_supplier_group=='' else f" and ifnull(g.supplier_group,'') in ({mfilt_supplier_group}) "
	where_status = '' if mfilt_status =='' else f" and ifnull(b.status,'') =  '{mfilt_status}'  "

	where_hns_dim_account = '' if mfilt_custom_hns_dim_account=='' else f" and ifnull(bb.custom_hns_dim_account,'') in ({mfilt_custom_hns_dim_account}) "
	where_hns_dim_employee = '' if mfilt_custom_hns_dim_employee=='' else f" and ifnull(b.custom_hns_dim_employee,'') in ({mfilt_custom_hns_dim_employee}) "
	where_hns_dim_department = '' if mfilt_custom_hns_dim_department=='' else f" and ifnull(b.custom_hns_dim_department,'') in ({mfilt_custom_hns_dim_department}) "
	where_hns_dim_sales_order = '' if mfilt_custom_hns_dim_sales_order=='' else f" and ifnull(b.custom_hns_dim_sales_order,'') in ({mfilt_custom_hns_dim_sales_order}) "
	where_hns_dim_vehicle = '' if mfilt_custom_hns_dim_vehicle=='' else f" and ifnull(b.custom_hns_dim_vehicle,'') in ({mfilt_custom_hns_dim_vehicle}) "
	where_hns_dim_premise = '' if mfilt_custom_hns_dim_premise=='' else f" and ifnull(b.custom_hns_dim_premise,'') in ({mfilt_custom_hns_dim_premise}) "
	#--- START 28/08/2024
	where_hns_party_group = '' if mfilt_custom_hns_party_group=='' else f" and ifnull(g.custom_hns_party_group,'') in ({mfilt_custom_hns_party_group}) "
	where_hns_activity_level = '' if mfilt_custom_hns_activity_level=='' else f" and ifnull(g.custom_hns_activity_level,'') in ({mfilt_custom_hns_activity_level}) "
	where_hns_priority_rating = '' if mfilt_custom_hns_priority_rating=='' else f" and ifnull(g.custom_hns_priority_rating,'') in ({mfilt_custom_hns_priority_rating}) "
	where_hns_party_size = '' if mfilt_custom_hns_party_size=='' else f" and ifnull(g.custom_hns_party_size,'') in ({mfilt_custom_hns_party_size}) "
	where_hns_state = '' if mfilt_custom_hns_state=='' else f" and ifnull(g.custom_hns_state,'') in ({mfilt_custom_hns_state}) "
	where_hns_city = '' if mfilt_custom_hns_city=='' else f" and ifnull(g.custom_hns_city,'') in ({mfilt_custom_hns_city}) "
	where_hns_locality = '' if mfilt_custom_hns_locality=='' else f" and ifnull(g.custom_hns_locality,'') in ({mfilt_custom_hns_locality}) "
	where_hns_account_size = '' if mfilt_custom_hns_account_size=='' else f" and ifnull(g.custom_hns_account_size,'') in ({mfilt_custom_hns_account_size}) "
	where_hns_industry = '' if mfilt_custom_industry=='' else f" and ifnull(g.custom__industry,'') in ({mfilt_custom_industry}) "
	where_hns_market_segment = '' if mfilt_custom_market_segment=='' else f" and ifnull(g.custom_market_segment,'') in ({mfilt_custom_market_segment}) "
	#-- End 28/08/2024



	where_others = where_expense_account + where_supplier + where_supplier_group + where_status + where_hns_dim_account + \
				where_hns_dim_employee + where_hns_dim_department + where_hns_dim_sales_order + where_hns_dim_vehicle + \
				where_hns_dim_premise + where_hns_party_group + where_hns_activity_level + where_hns_priority_rating + \
				where_hns_party_size + where_hns_state + where_hns_city + where_hns_locality + where_hns_account_size + \
				where_hns_industry + where_hns_market_segment
	where_cond =   where_company +  where_fdat + where_tdat + where_others

	###frappe.msgprint(msg=f" where_others-194 = {where_others}   ",title='debug ' )

	#============================================= end of table data processing /start chart processing 





	### <<< START of New Chart Function and Columns >>> ================================================================ 
	def get_chart_data_dyn(query,columns_string,mgraph_name=''):
		#================================================ USAGE :  chart_data = get_chart_data_dyn(chart_sql,"group_name,rate,amt,qty",mchart_group_by)
		column_array = columns_string.split(',')
		data = frappe.db.sql(query, as_dict=1)
		datasets = []
		datasets2 = []
		datasets3 = []
		datasets4 = []
		datasets5 = []
		datasets6 = []
		labels = []
		#
		tot_flds = len(column_array)-1  #---- 1 label tot_flds => data fields
		if tot_flds<=0  :
			retval ={}
		else : 
			label =column_array[0]
			fld1 = column_array[1]
			if tot_flds>=2 : 
				fld2 = column_array[2]
			if tot_flds>=3 : 
				fld3 = column_array[3]
			if tot_flds>=4 : 
				fld4 = column_array[4]
			if tot_flds>=5 : 
				fld5 = column_array[5]
			if tot_flds>=6 : 
				fld6 = column_array[6]
			#-- 
			for row in data:
				labels.append(row.get(label))
				datasets.append(row.get(fld1))
				if tot_flds>=2 : 
					datasets2.append(row.get(fld2))
				if tot_flds>=3 : 
					datasets3.append(row.get(fld3))
				if tot_flds>=4 : 
					datasets4.append(row.get(fld4))
				if tot_flds>=5 : 
					datasets5.append(row.get(fld5))
				if tot_flds>=6 : 
					datasets6.append(row.get(fld6))
			#------------------------
			if tot_flds==1 : 
				chart = {"data": {"labels": labels, "datasets": [{'name':fld1, 'values':datasets} ] } } 
			if tot_flds==2 : 
				chart = {"data": {"labels": labels, "datasets": [{'name':fld1,'values':datasets},{'name':fld2,'values':datasets2} ] }}
			if tot_flds==3 : 
				chart = {"data": {"labels": labels, "datasets": [{'name':fld1.upper(),'values':datasets},{'name':fld2.upper(),'values':datasets2},{'name':fld3.upper(),'values':datasets3} ] }}
			if tot_flds==4 : 
				chart = {"data": {"labels": labels, "datasets": [{'name':fld1.upper(),'values':datasets},{'name':fld2.upper(),'values':datasets2},{'name':fld3.upper(),'values':datasets3},{'name':fld4.upper(),'values':datasets4}  ] }}
			if tot_flds==5 : 
				chart = {"data": {"labels": labels, "datasets": [{'name':fld1.upper(),'values':datasets},{'name':fld2.upper(),'values':datasets2},{'name':fld3.upper(),'values':datasets3},{'name':fld4.upper(),'values':datasets4},{'name':fld5.upper(),'values':datasets5}  ] }}
			if tot_flds==6 : 
				chart = {"data": {"labels": labels, "datasets": [{'name':fld1.upper(),'values':datasets},{'name':fld2.upper(),'values':datasets2},{'name':fld3.upper(),'values':datasets3},{'name':fld4.upper(),'values':datasets4},{'name':fld5.upper(),'values':datasets5},{'name':fld6.upper(),'values':datasets6}  ] }}
			#------- 
			chart["type"] = mfilt_graph_type.lower()
			chart["colors"] = ['red','blue','green','yellow','purple','black']
			chart["title"] = mgraph_name.upper()
			#chart["height"] = 480
			chart["truncateLegends"] = True 
			chart["valuesOverPoints"] = 1 
			#chart["isNavigable"] = 1
			#chart["stacked"] = 1 
			chart["axisOptions"] = {"IsSeries" :False , "heatline" : 1,"spline" : 1} 
			retval = chart
		#===========================  end of if 
		return retval 




	#=============================================================
	###=== <<< START Update on 07/05/2024 >>> =====================================================
	mfilt_repo_id  = mchart_group_by

	report_choice_details = frappe.get_doc('Hns Report Choice Details', {'report_choice':mfilt_repo_id})
	###mfilt_repo_type = report_choice_details.report_choice
	mchart_group_by = report_choice_details.report_choice.lower()
	#
	mreport_columns = '' if report_choice_details.report_columns == None else report_choice_details.report_columns
	#mformatting_parameters = '' if report_choice_details.custom_formatting_parameters == None else report_choice_details.custom_formatting_parameters
	#mreport_parameters = '' if report_choice_details.custom_report_parameters == None else report_choice_details.custom_report_parameters
	###=== <<< END Update on 07/05/2024 >>> =====================================================

	chart_sql =''
	sql_last_part = where_cond + ' group by group_name '+' order by group_name ' 

	### <<< End of New Chart Function >>> ================================================================    

	#--------------------------------
	if mchart_group_by == 'date wise purchase' : 
		report_sql=  f" select posting_date as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate \
						from \
							(select b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by posting_date \
						order by amt desc "
	if mchart_group_by == 'week wise purchase' : 
		report_sql=  f" select posting_date as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(outstanding)/{mshow_amount_in},2) as  rate \
						from \
							(select b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'Week Number : %u') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by posting_date \
						order by amt desc "
	if mchart_group_by == 'month wise purchase' : 
		report_sql=  f" select posting_date as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(outstanding)/{mshow_amount_in},2) as  rate \
						from \
							(select b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m)-%b') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by posting_date \
						order by amt desc "
	if mchart_group_by == 'supplier wise' : 
		report_sql =  f" select supplier_name group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate \
						from \
							(select b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by supplier_name \
						order by amt desc "
	if mchart_group_by == 'supplier group wise' : 
		report_sql =  f" select supplier_group group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate \
						from \
							(select b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by supplier_group \
						order by amt desc "
	if mchart_group_by == 'department wise' : 
		report_sql=  f" select department as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									b.custom_hns_dim_department as department, '' as division, \
									b.supplier_name,g.supplier_group \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by department \
						order by amt desc"
	if mchart_group_by == 'status wise' : 
		report_sql=  f" select status as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by status \
						order by amt desc"
	if mchart_group_by == 'order type wise' : 
		report_sql=  f" select custom_order_type as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select b.custom_order_type,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by custom_order_type \
						order by amt desc"




	if mchart_group_by == 'account hns dim wise' : 
		report_sql=  f" select custom_hns_dim_account as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select b.custom_hns_dim_account,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by custom_hns_dim_account \
						order by amt desc"
	if mchart_group_by == 'employee hns dim wise' : 
		report_sql=  f" select custom_hns_dim_employee as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select b.custom_hns_dim_employee,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by custom_hns_dim_employee \
						order by amt desc"
	if mchart_group_by == 'department hns dim wise' : 
		report_sql=  f" select custom_hns_dim_department as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select b.custom_hns_dim_department,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by custom_hns_dim_department \
						order by amt desc"                    
	if mchart_group_by == 'sales order hns dim wise' : 
		report_sql=  f" select custom_hns_dim_sales_order as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select b.custom_hns_dim_sales_order,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by custom_hns_dim_sales_order \
						order by amt desc"  
	if mchart_group_by == 'vehicle hns dim wise' : 
		report_sql=  f" select custom_hns_dim_vehicle as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select b.custom_hns_dim_vehicle,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by custom_hns_dim_vehicle \
						order by amt desc"  
	if mchart_group_by == 'premise hns dim wise' : 
		report_sql=  f" select custom_hns_dim_premise as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select b.custom_hns_dim_premise,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by custom_hns_dim_premise \
						order by amt desc"


	###START Purchase Invoice Hns Analytical fields==========================================================================                    
	if mchart_group_by == 'party group hns dim wise' : 
		report_sql=  f" select custom_hns_party_group as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select g.custom_hns_party_group,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by custom_hns_party_group \
						order by amt desc"                    
	if mchart_group_by == 'activity level hns dim wise' : 
		report_sql=  f" select custom_hns_activity_level as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select g.custom_hns_activity_level,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by custom_hns_activity_level \
						order by amt desc"                     
	if mchart_group_by == 'priority rating hns dim wise' : 
		report_sql=  f" select custom_hns_priority_rating as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select g.custom_hns_priority_rating,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by custom_hns_priority_rating \
						order by amt desc" 
	if mchart_group_by == 'party size hns dim wise' : 
		report_sql=  f" select custom_hns_party_size as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select g.custom_hns_party_size,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by custom_hns_party_size \
						order by amt desc" 
	if mchart_group_by == 'state hns dim wise' : 
		report_sql=  f" select custom_hns_state as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select g.custom_hns_state,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by custom_hns_state \
						order by amt desc"
	if mchart_group_by == 'city hns dim wise' : 
		report_sql=  f" select custom_hns_city as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select g.custom_hns_city,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by custom_hns_city \
						order by amt desc"
	if mchart_group_by == 'locality hns dim wise' : 
		report_sql=  f" select custom_hns_locality as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select g.custom_hns_locality,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on bb.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on b.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by custom_hns_locality \
						order by amt desc"
	if mchart_group_by == 'account size hns dim wise' : 
		report_sql=  f" select custom_hns_account_size as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select g.custom_hns_account_size,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by custom_hns_account_size \
						order by amt desc"
	if mchart_group_by == 'market segment hns dim wise' : 
		report_sql=  f" select custom_market_segment as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select g.custom_market_segment,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by custom_market_segment \
						order by amt desc"
	if mchart_group_by == 'industry hns dim wise' : 
		report_sql=  f" select custom_industry as group_name,round(sum(amount)/{mshow_amount_in},2) amt ,round(sum(qty)/{mshow_qty_in},2) qty,round(sum(amount)/sum(qty)/{mshow_amount_in},2) as  rate  \
						from \
							(select g.custom__industry custom_industry,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ " ) zzz \
						group by custom_industry \
						order by amt desc"
	###END Purchase Invoice Hns Analytical fields==========================================================================                    
						
	#=============================================
	###	frappe.msgprint(msg=f" chart_sql-419 = {report_sql}   ",title='debug ' )

	report_data  = frappe.db.sql(report_sql,as_dict=True)
	#-------------------- 
	chart_sql = report_sql + f' limit {mtop_n} '
	###chart_data = get_chart_data(chart_sql)
	#mselect_columns = 'amt,qty,rate' if mselect_columns=='' else mselect_columns
	#mselect_columns= 'group_name,'+mselect_columns
	#chart_data = get_chart_data_dyn(chart_sql,f"{mselect_columns}",mchart_group_by)

	#---09/05/2025
	mlegend_string=''
	mselect_columns = 'amt,qty,rate' if mselect_columns=='' else mselect_columns
	mselect_columns= 'group_name,'+mselect_columns
	chart_data = frappe.db.sql(chart_sql,as_dict=1)

	mchart_type = 'bar' if filters.filt_graph_type == None else filters.filt_graph_type
	mlegend_string = 'Amt,Qty,Rate' if mlegend_string == '' else mlegend_string
	final_legend_string = mchart_group_by+','+mlegend_string

	chart_data = hns.get_chart_data_dyn(chart_data,f"{mselect_columns}",final_legend_string,mchart_type)
	#---







	#---------- 
	tot_amt = 0 
	tot_qty=0 
	tot_outstanding = 0 
	avg_rate = 0 
	#-----  to get grand total 
	for row in report_data : 
		tot_amt = tot_amt+row.get('amt')
		tot_qty = tot_qty+row.get('qty')
		tot_outstanding = tot_outstanding+row.get('rate')
	#-----  to update percentages
	for row in report_data : 
		mper1 = 0 if tot_amt==0 else  (row.get('amt')/tot_amt)*100
		mper2 = 0 if tot_qty==0 else (row.get('qty')/tot_qty)*100
		row.update({'fld1_per' : mper1,'fld2_per' : mper2 })
	#----- 
	mcounter = 1
	chart_query_data = []
	mtop_amt =  0 
	mtop_qty =  0 
	mtop_outstanding = 0 



	###for row in report_data : 
	###    chart_query_data = chart_query_data+[{'group_name':row.get('group_name'),'fld1':row.get('fld1'),'fld2':row.get('fld2'),'fld3':row.get('fld3'),\
	###            'fld1_per':row.get('fld1_per'),'fld2_per':row.get('fld2_per')}]

	for row in report_data : 
		chart_query_data = chart_query_data+[{'group_name':row.get('group_name'),'amt':row.get('amt'),'qty':row.get('qty'),'rate':row.get('rate'),\
				'fld1_per':row.get('fld1_per'),'fld2_per':row.get('fld2_per')}]
		#------ 




		mtop_amt = mtop_amt+row.get('amt')
		mtop_qty = mtop_qty+row.get('qty')
		mtop_outstanding = mtop_outstanding+row.get('rate')
		if mcounter == mtop_n_data : 
			break 
		mcounter= mcounter+1
	oth_amt = tot_amt-mtop_amt    
	oth_qty = tot_qty-mtop_qty    
	oth_outstanding =tot_outstanding - mtop_outstanding
	#---- 
	oth_amt_per = 0 if tot_amt == 0 else oth_amt/tot_amt*100
	oth_qty_per = 0 if tot_qty == 0 else oth_qty/tot_qty*100
	#---- 
	###chart_query_data = chart_query_data+[{'group_name':'Others =>','fld1':oth_amt,'fld2':oth_qty,'fld1_per':oth_amt_per,'fld2_per':oth_qty_per,"fld3":oth_outstanding  }]
	chart_query_data = chart_query_data+[{'group_name':'Others =>','amt':oth_amt,'qty':oth_qty,'fld1_per':oth_amt_per,'fld2_per':oth_qty_per,"rate":oth_outstanding  }]

	#============================================= SUMMARY
	if mchart_group_by == 'date wise purchase' : 
		summary_sql=  f" select posting_date as group_name,sum(amount)/{mshow_amount_in} as fld1  \
							from \
							(select b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by posting_date \
						order by posting_date desc \
						limit {mtop_n_summary}"  

	if mchart_group_by == 'week wise purchase' : 
		summary_sql=  f" select posting_date as group_name,sum(amount)/{mshow_amount_in} as fld1  \
							from \
							(select b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'Week Number : %u') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by posting_date \
						order by posting_date desc \
						limit {mtop_n_summary}"  


	if mchart_group_by == 'month wise purchase' : 
		summary_sql=  f" select posting_date as group_name,sum(amount)/{mshow_amount_in} as fld1  \
							from \
							(select b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m)-%b') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by posting_date \
						order by posting_date desc \
						limit {mtop_n_summary}"  



	if  mchart_group_by == 'supplier wise' : 
		summary_sql=  f" select supplier_name as group_name,sum(amount)/{mshow_amount_in} as fld1  \
							from \
							(select b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by supplier_name \
						order by fld1 desc \
						limit {mtop_n_summary}"   

	if  mchart_group_by == 'supplier group wise' : 
		summary_sql=  f" select supplier_group as group_name,sum(amount)/{mshow_amount_in} as fld1  \
							from \
							(select b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by supplier_group \
						order by fld1 desc \
						limit {mtop_n_summary}"  

	if mchart_group_by == 'department wise' : 
		summary_sql=  f" select department as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									b.custom_hns_dim_department as department, '' as division, \
									b.supplier_name,g.supplier_group \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by department \
						order by fld1 desc \
						limit {mtop_n_summary}"  
	if mchart_group_by == 'status wise' : 
		summary_sql=  f" select status as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by status \
						order by fld1 desc \
						limit {mtop_n_summary}"  

	if mchart_group_by == 'order type wise' : 
		summary_sql=  f" select custom_order_type as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select b.custom_order_type,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by custom_order_type \
						order by fld1 desc \
						limit {mtop_n_summary}"  
						
	
	
	###START Purchase Invoice Hns Analytical fields========================================================================== 
	if mchart_group_by == 'account hns dim wise' : 
		summary_sql=  f" select custom_hns_dim_account as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select b.custom_hns_dim_account,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by custom_hns_dim_account \
						order by fld1 desc \
						limit {mtop_n_summary}"                    
	if mchart_group_by == 'employee hns dim wise' : 
		summary_sql=  f" select custom_hns_dim_employee as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select b.custom_hns_dim_employee,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by custom_hns_dim_employee \
						order by fld1 desc \
						limit {mtop_n_summary}"    
	if mchart_group_by == 'department hns dim wise' : 
		summary_sql=  f" select custom_hns_dim_department as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select b.custom_hns_dim_department,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by custom_hns_dim_department \
						order by fld1 desc \
						limit {mtop_n_summary}"   
	if mchart_group_by == 'sales order hns dim wise' : 
		summary_sql=  f" select custom_hns_dim_sales_order as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select b.custom_hns_dim_sales_order,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by custom_hns_dim_sales_order \
						order by fld1 desc \
						limit {mtop_n_summary}"  
	if mchart_group_by == 'vehicle hns dim wise' : 
		summary_sql=  f" select custom_hns_dim_vehicle as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select b.custom_hns_dim_vehicle,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by custom_hns_dim_vehicle \
						order by fld1 desc \
						limit {mtop_n_summary}"  
	if mchart_group_by == 'premise hns dim wise' : 
		summary_sql=  f" select custom_hns_dim_premise as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select b.custom_hns_dim_premise,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by custom_hns_dim_premise \
						order by fld1 desc \
						limit {mtop_n_summary}"   
	###END Purchase Invoice Hns Analytical fields==========================================================================


	###START Supplier Hns Analytical fields==========================================================================
	if mchart_group_by == 'party group hns dim wise' : 
		summary_sql=  f" select custom_hns_party_group as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select g.custom_hns_party_group,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by custom_hns_party_group \
						order by fld1 desc \
						limit {mtop_n_summary}"    
	if mchart_group_by == 'activity level hns dim wise' : 
		summary_sql=  f" select custom_hns_activity_level as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select g.custom_hns_activity_level,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by custom_hns_activity_level \
						order by fld1 desc \
						limit {mtop_n_summary}"  
	if mchart_group_by == 'priority rating hns dim wise' : 
		summary_sql=  f" select custom_hns_priority_rating as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select g.custom_hns_priority_rating,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by custom_hns_priority_rating \
						order by fld1 desc \
						limit {mtop_n_summary}"   
	if mchart_group_by == 'party size hns dim wise' : 
		summary_sql=  f" select custom_hns_party_size as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select g.custom_hns_party_size,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by custom_hns_party_size \
						order by fld1 desc \
						limit {mtop_n_summary}"  
	if mchart_group_by == 'state hns dim wise' : 
		summary_sql=  f" select custom_hns_state as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select g.custom_hns_state,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by custom_hns_state \
						order by fld1 desc \
						limit {mtop_n_summary}"  
	if mchart_group_by == 'city hns dim wise' : 
		summary_sql=  f" select custom_hns_city as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select g.custom_hns_city,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by custom_hns_city \
						order by fld1 desc \
						limit {mtop_n_summary}"  
	if mchart_group_by == 'locality hns dim wise' : 
		summary_sql=  f" select custom_hns_locality as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select g.custom_hns_locality,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by custom_hns_locality \
						order by fld1 desc \
						limit {mtop_n_summary}"  
	if mchart_group_by == 'account size hns dim wise' : 
		summary_sql=  f" select custom_hns_account_size as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select g.custom_hns_account_size,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by custom_hns_account_size \
						order by fld1 desc \
						limit {mtop_n_summary}"                     
	if mchart_group_by == 'market segment hns dim wise' : 
		summary_sql=  f" select custom_market_segment as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select g.custom_market_segment,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by custom_market_segment \
						order by fld1 desc \
						limit {mtop_n_summary}"   
	if mchart_group_by == 'industry hns dim wise' : 
		summary_sql=  f" select custom_industry as group_name,sum(amount)/{mshow_amount_in} as fld1  \
						from \
							(select g.custom__industry custom_industry,b.total_qty as qty,b.grand_total as amount,b.outstanding_amount as outstanding,b.total_advance as advance, \
									date_format(b.posting_date,'(%Y-%m-%d)-%a') as posting_date,\
									'' as department, '' as division, \
									b.supplier_name,g.supplier_group,b.status \
							from \
								`tabPurchase Invoice` b \
								left join `tabHns Purchase Invoice Ext` bb on b.name=bb.ref_voucher \
								left join `tabSupplier` g on b.supplier = g.name \
								left join `tabSupplier Group` h on g.supplier_group = h.name \
								left join `tabHns Dim Account Master` i on bb.custom_hns_dim_account = i.name \
							where {mdoc_status}  "+where_cond+ f" ) zzz \
						group by custom_industry \
						order by fld1 desc \
						limit {mtop_n_summary}"  
	###END Supplier Hns Analytical fields==========================================================================
	#---------------------------- 

	#	frappe.msgprint(msg=f" summary_sql = {summary_sql}   ",title='debug ' )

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
	for row in chart_query_data : 
		tfld1=0 if row.get('fld1') == None else row.get('fld1')
		row.update({'fld1' : hns.hns_str(tfld1,2,'comma')})

		tfld2=0 if row.get('fld2') == None else row.get('fld2')
		row.update({'fld2' : hns.hns_str(tfld2,2,'comma')})





	###=== <<< Start of Create Columns >>> =================================================
	#Lot Wise Data #
	def hns_gen_col_str(mcol_dict,mmode='label')  : 
		retval = '' 
		# frappe.msgprint(msg=f"mcol_dict :  {mcol_dict}      ",title='Debug !!! ' ) 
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
			if column_array[i] == 'Name.' : 
				col_string = col_string+hns.create_cols("amt","Amount "+mamount_in_words,"Float",'left',150,2)
			if column_array[i] == '% Amt ' : 
				col_string = col_string+hns.create_cols("fld1_per","% Amt ","Float",'left',150,2)
			if column_array[i] == 'qty' : 
				col_string = col_string+hns.create_cols("qty","Mts "+mqty_in_words,"Float",'left',150,2)
			if column_array[i] == '% Mts' : 
				col_string = col_string+hns.create_cols("fld2_per","% Mts","Float",'left',150,2)
			if column_array[i] == 'Avg Rate' : 
				col_string = col_string+hns.create_cols("rate","Avg Rate","Float",'left',150,2)
			#======================== 
			i=i+1
		default_col_string = hns_gen_col_str(col_string,'label')
		# frappe.msgprint(msg=f"default_col_string :  {default_col_string}      ",title='Debug !!! ' ) 
	else : 
		col_string=[]
		col_string = col_string + hns.create_cols("group_name","Group","Data",'left',150)
		col_string = col_string+hns.create_cols("amt","Amount "+mamount_in_words,"Float",'left',150,2)
		col_string = col_string+hns.create_cols("fld1_per","% Amt ","Float",'left',150,2)
		col_string = col_string+hns.create_cols("qty","Mts "+mqty_in_words,"Float",'left',150,2)
		col_string = col_string+hns.create_cols("fld2_per","% Mts","Float",'left',150,2)
		col_string = col_string+hns.create_cols("rate","Avg Rate","Float",'left',150,2)    
	chart_columns= col_string
	###=== <<< END of Create Columns >>> ===================================================


	parameter = "separate~no_sub_totals,,,group_name,amt,qty,fld1_per,fld2_per"
	chart_query_data = hns.hns_report_grp_subgrp(chart_query_data,parameter)

	#---------
	#**************************
	#Report Choice Flow control
	#**************************
	if mchart_group_by :
		data = chart_columns,chart_query_data,report_header,chart_data,report_card_summary
	else :
		frappe.msgprint(msg=f" <b>****</b> = Default Report Choice Generation...<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...",title='Alert...!!! ' ) 
			

	###data = chart_columns,chart_query_data,report_header,chart_data,report_card_summary

	#------------START PERFORMANCE LOG  : at Bottom 03/01/2024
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
