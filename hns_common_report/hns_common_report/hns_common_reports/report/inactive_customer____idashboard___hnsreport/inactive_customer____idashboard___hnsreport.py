# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# ver 18 aug 26
# bug in data rectified
# ver 03 apr 25
# fields updated for null value bug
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

	mreport_name= 'Inactive Customer  - iDashBoard - HnsReport'
	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None

	mfilt_company = '' if  filters.company== None else filters.company
	where_company = f" and company = '{mfilt_company}' " if mfilt_company else ""

	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat
	mfilt_inactive_days = 30 if filters.filt_inactive_days == None else filters.filt_inactive_days

	mfilt_city = '' if filters.filt_city == None else filters.filt_city
	mfilt_city = ", ".join([f"'{code}'" for code in mfilt_city])
	where_city =  f" and  t2.city IN ({mfilt_city})" if mfilt_city else ""

	mfilt_state = '' if filters.filt_state == None else filters.filt_state
	mfilt_state = ", ".join([f"'{code}'" for code in mfilt_state])
	where_state =  f" and  t2.state IN ({mfilt_state})" if mfilt_state else ""

	""" #---------------------------------------------------------------------------------------------
	mfilt_customer = '' if filters.filt_customer == None else filters.filt_customer
	mfilt_customer = ", ".join([f"'{code}'" for code in mfilt_customer])
	where_customer =  f" and  b.customer IN ({mfilt_customer})" if mfilt_customer else ""
	""" #---------------------------------------------------------------------------------------------

	where_date =  f" and  posting_date >= '{mfilt_fdat}' and posting_date <='{mfilt_tdat}' " if mfilt_fdat else ""

	#--
	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		#=============================================================
		repo_choices = 'Inactive by Sales Order,Inactive by Sales Invoice,Inactive by Sales Receipt'            
		#-------          
		mreport_choice_details = hns.hns_update_report_choice(report_name,repo_choices)    
	#--
	report_header =  '<b>'+report_header+'</b> <br>'+ mfilt_repo_choice
	mfilt_repo_choice = mfilt_repo_choice.lower()


	###frappe.msgprint(msg=f"data-16 = {mrep_choi}|{report_header}|{mfilt_repo_choice}",title='debug' )

	sql_report_data = None
	""" #---------------------------------------------------------------------------------------------
	sql_report_data =f" select date_format(b.posting_date,'%d-%b-%y') posting_date\
					"+hns.set_additional_fields(filters.filt_repo_choice)+"    \
					from `tabSales Invoice Item` a left join `tabSales Invoice` b on b.name=a.parent \
					where 1=1 "+ where_date+ where_other + hns.set_preset_filters(filters.filt_repo_choice) 
	""" #---------------------------------------------------------------------------------------------

	if mfilt_repo_choice == 'inactive by sales order'  :
		sql_report_data =f" with inactive as \
							(select cust.name cust_code,cust.customer_name,cust.territory,cust.customer_group,\
								count(distinct(so.name)) as 'num_of_order',	sum(base_net_total) as 'total_order_value', \
								max(so.transaction_date) as 'last_order_date', \
								DATEDIFF(CURRENT_DATE, max(so.transaction_date)) as 'days_since_last_order' \
							from `tabCustomer` cust, `tabSales Order` so \
							where cust.name = so.customer and so.docstatus = 1 {where_company} \
							group by cust.name \
							) \
							select t1.*,t2.city,t2.state,t2.phone from inactive t1 \
							left join `tabAddress` t2 on t2.address_title=t1.cust_code and address_type='billing' \
							where days_since_last_order >= {mfilt_inactive_days} "+where_city+ where_state+ f" \
							order by 'days_since_last_order' desc	 "

	if mfilt_repo_choice == 'inactive by sales invoice' :
		sql_report_data =f" with inactive as \
							( select 	cust.name cust_code,cust.customer_name,	cust.territory,	cust.customer_group, \
								count(distinct(so.name)) as 'num_of_invoice',	sum(base_net_total) as 'total_invoice_value', \
								max(so.posting_date) as 'last_order_date', \
								DATEDIFF(CURRENT_DATE, max(so.posting_date)) as 'days_since_last_invoice' \
							from `tabCustomer` cust, `tabSales Invoice` so \
							where cust.name = so.customer and so.docstatus = 1  {where_company} \
							group by cust.name ) \
							select t1.*,t2.city,t2.state,t2.phone from inactive t1 \
							left join `tabAddress` t2 on t2.address_title=t1.cust_code and address_type='billing' \
							where days_since_last_invoice >={mfilt_inactive_days} "+where_city+ where_state+ f" \
							order by 'days_since_last_invoice' desc	 "

	if mfilt_repo_choice == 'inactive by sales receipt' :
		sql_report_data =f" with inactive as \
							(select cust.name,cust.customer_name,cust.territory,cust.customer_group, \
							count(distinct(so.name)) as 'num_of_receipt', \
							sum(received_amount) as 'total_receipt_value', \
							max(so.posting_date) as 'last_receipt_date', \
							DATEDIFF(CURRENT_DATE, max(so.posting_date)) as 'days_since_last_receipt' \
							from `tabCustomer` cust, `tabPayment Entry` so \
							where cust.name = so.party and so.docstatus = 1 {where_company}\
							group by cust.name) \
							\
							,ledbal as \
							(select party,sum(debit-credit) bal from `tabGL Entry` \
							group by party \
							) \
							select t1.*,t3.bal,t2.city,t2.state,t2.phone \
							from inactive t1 \
							left join `tabAddress` t2 on t2.address_title=t1.name and address_type='billing' \
							left join ledbal t3 on t3.party=t1.name \
							where days_since_last_receipt>={mfilt_inactive_days} and t3.bal > 0 "+where_city+ where_state+ f" \
							order by 'days_since_last_receipt' desc	 "

	# frappe.msgprint(msg=f"data-104 = {sql_report_data}",title='debug' )
	det_report_data = frappe.db.sql(sql_report_data, as_dict=True);


	report_data = det_report_data
	col_string = []
	col_string = col_string+hns.create_cols("cust_code","Customer Code","Data",'left',200)
	col_string = col_string+hns.create_cols("customer_name","Customer Name","Data",'left',250)
	col_string = col_string+hns.create_cols("territory","Territory","Link",'left',150,0,"Item")
	col_string = col_string+hns.create_cols("customer_group","Group","Data",'left',150)

	if mfilt_repo_choice == 'inactive by sales invoice' :
		col_string = col_string+hns.create_cols("num_of_order","Number of Document","Data",'left',150)
		col_string = col_string+hns.create_cols("total_order_value","Invoice Value","Int",'right',100) 
		col_string = col_string+hns.create_cols("days_since_last_order","Days Since Last Order","Int",'left',150)
		col_string = col_string+hns.create_cols("last_order_date","Last Sales Dt.","Data",'left',125)
	if mfilt_repo_choice == 'inactive by sales order':
		col_string = col_string+hns.create_cols("num_of_invoice","Number of Document","Data",'left',150)
		col_string = col_string+hns.create_cols("total_invoice_value","Order Value","Int",'right',100)
		col_string = col_string+hns.create_cols("days_since_last_invoice","Days Since Last Invoice","Int",'left',150)
		col_string = col_string+hns.create_cols("last_order_date","Last Order Dt.","Data",'left',125)
	if mfilt_repo_choice == 'inactive by sales receipt':
		col_string = col_string+hns.create_cols("num_of_receipt","Number of Document","Data",'left',150)
		col_string = col_string+hns.create_cols("total_receipt_value","Receipt Value","Int",'right',100)
		col_string = col_string+hns.create_cols("days_since_last_receipt","Days Since Last Invoice","Int",'left',150)
		col_string = col_string+hns.create_cols("last_receipt_date","Last Receipt Dt.","Data",'left',125)
		
	col_string = col_string+hns.create_cols("city","City","Data",'left',150)
	col_string = col_string+hns.create_cols("state","State","Data",'left',150)
	col_string = col_string+hns.create_cols("phone","Phone","Data",'left',100)


	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1
	#para = hns.get_report_col_list(report_data,mreport_name,filters.filt_repo_choice)
	#para = hns.get_report_col_list(report_data,mreport_name,mfilt_repo_choice)

             
	#**************************
	#Report Choice Flow control
	#**************************
	if mfilt_repo_choice :
		if mfilt_repo_choice == 'inactive by sales invoice' :
			mvalue = 'total_order_value'
		if mfilt_repo_choice == 'inactive by sales order'  :
			mvalue = 'total_invoice_value'
		if mfilt_repo_choice == 'inactive by sales receipt' :
			mvalue = 'total_receipt_value'
			
		report_data = report_data_grid = hns.hns_report_grp_subgrp(report_data,f'separate~no_sub_totals,,,,{mvalue}') 
		data = col_string,report_data ,report_header 
	else :
		frappe.msgprint(msg=f" <b>****</b> = Default Report Choice Generation...<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...",title='Alert...!!! ' ) 
			
			
			
	 	 

 
 
 
 
 
	return data
