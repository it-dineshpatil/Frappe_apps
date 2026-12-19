# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
#---------------------------------
# Report finished on dt. 24 Feb 26
# Dev start Dt.23 Feb 26
# Related DocTypes:
## Hns Report Choice Details: Item  Wise Timeline / Date Wise Timeline / Document Wise Timeline / Customer Timeline / Item  Wise Date Wise Timeline
## Hns Timeline Master : Stock Entry Detail / Sales Invoice Item / Delivery Note Item / Sales Order Item
#=================================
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
	### frappe.msgprint(msg=f"data-0000000000 = {filters.filt_company}",title='debug' )
	yn = 'no'

	###frappe.db.set_value("Report",report_name,"prepared_report",0)  

	mreport_name = 'Customer Timeline Report - DynaRep'

	report_name = mreport_name
	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None

	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat

	mfilt_company = '' if filters.company == None else filters.company
	mfilt_company = ", ".join([f"'{code}'" for code in mfilt_company])

	mfilt_cust = '' if filters.filt_cust == None else filters.filt_cust
	###mfilt_cust = ", ".join([f"'{code}'" for code in mfilt_cust])

	mfilt_hns_party_grp = '' if filters.filt_hns_party_grp == None else filters.filt_hns_party_grp
	#===


	if (mfilt_cust or  mfilt_hns_party_grp) and filters.filt_repo_choice  :
		yn = 'yes'   
	if yn != 'yes' :
		frappe.throw(msg=f"Please select correct combination of Customer, Party Group and Report Choice ... !!!",title='Alert' )
	else :
		akb=1
	


	#---Dynamic Filter Collection
	###for Sales Order Item
	sales_order_where = frappe.db.get_value('Hns Timeline Master',{'doc_type':'Sales Order Item'},'where_condition')
	if '{mfilt_company}' in sales_order_where :
		sales_order_where = sales_order_where.replace("{mfilt_company}", mfilt_company)
	if '{mfilt_cust}' in sales_order_where :
		sales_order_where = sales_order_where.replace("{mfilt_cust}", mfilt_cust)
	if '{mfilt_fdat}' in sales_order_where :
		sales_order_where = sales_order_where.replace("{mfilt_fdat}", mfilt_fdat)    
	if '{mfilt_tdat}' in sales_order_where :
		sales_order_where = sales_order_where.replace("{mfilt_tdat}", mfilt_tdat)    
	if '{mfilt_hns_party_grp}' in sales_order_where :
		sales_order_where = sales_order_where.replace("{mfilt_hns_party_grp}", mfilt_hns_party_grp) 


	sales_order_field_add = frappe.db.get_value("Hns Timeline Master",{'doc_type':'Sales Order Item'},'select_fields')



	###for Delivery Note Item
	delivery_note_where = frappe.db.get_value('Hns Timeline Master',{'doc_type':'Delivery Note Item'},'where_condition')
	if '{mfilt_company}' in delivery_note_where :
		delivery_note_where = delivery_note_where.replace("{mfilt_company}", mfilt_company)
	if '{mfilt_cust}' in delivery_note_where :
		delivery_note_where = delivery_note_where.replace("{mfilt_cust}", mfilt_cust)
	if '{mfilt_fdat}' in delivery_note_where :
		delivery_note_where = delivery_note_where.replace("{mfilt_fdat}", mfilt_fdat)    
	if '{mfilt_tdat}' in delivery_note_where :
		delivery_note_where = delivery_note_where.replace("{mfilt_tdat}", mfilt_tdat)   
	if '{mfilt_hns_party_grp}' in delivery_note_where :
		delivery_note_where = delivery_note_where.replace("{mfilt_hns_party_grp}", mfilt_hns_party_grp)    

	delivery_note_field_add = frappe.db.get_value("Hns Timeline Master",{'doc_type':'Delivery Note Item'},'select_fields')



	###for Sales Invoice Item
	sales_invoice_where = frappe.db.get_value('Hns Timeline Master',{'doc_type':'Sales Invoice Item'},'where_condition')
	if '{mfilt_company}' in sales_invoice_where :
		sales_invoice_where = sales_invoice_where.replace("{mfilt_company}", mfilt_company)
	if '{mfilt_cust}' in sales_invoice_where :
		sales_invoice_where = sales_invoice_where.replace("{mfilt_cust}", mfilt_cust)
	if '{mfilt_fdat}' in sales_invoice_where :
		sales_invoice_where = sales_invoice_where.replace("{mfilt_fdat}", mfilt_fdat)    
	if '{mfilt_tdat}' in sales_invoice_where :
		sales_invoice_where = sales_invoice_where.replace("{mfilt_tdat}", mfilt_tdat)       
	if '{mfilt_hns_party_grp}' in sales_invoice_where :
		sales_invoice_where = sales_invoice_where.replace("{mfilt_hns_party_grp}", mfilt_hns_party_grp)
		
	sales_invoice_field_add = frappe.db.get_value("Hns Timeline Master",{'doc_type':'Sales Invoice Item'},'select_fields')



	###for Stock Entry Detail
	if frappe.db.get_value('Hns Timeline Master',{'doc_type':'Stock Entry Detail'},'where_condition') :
		stock_entry_where = frappe.db.get_value('Hns Timeline Master',{'doc_type':'Stock Entry Detail'},'where_condition')
		if '{mfilt_company}' in stock_entry_where :
			stock_entry_where = stock_entry_where.replace("{mfilt_company}", mfilt_company)
		if '{mfilt_cust}' in stock_entry_where :
			stock_entry_where = stock_entry_where.replace("{mfilt_cust}", mfilt_cust)
		if '{mfilt_fdat}' in stock_entry_where :
			stock_entry_where = stock_entry_where.replace("{mfilt_fdat}", mfilt_fdat)    
		if '{mfilt_tdat}' in stock_entry_where :
			stock_entry_where = stock_entry_where.replace("{mfilt_tdat}", mfilt_tdat)   
		if '{mfilt_hns_party_grp}' in stock_entry_where :
			stock_entry_where = stock_entry_where.replace("{mfilt_hns_party_grp}", mfilt_hns_party_grp)    
		#===
		stock_entry_field_add = frappe.db.get_value("Hns Timeline Master",{'doc_type':'Stock Entry Detail'},'select_fields')

	#---
	###for Payment Entry
	payment_entry_where = frappe.db.get_value('Hns Timeline Master',{'doc_type':'Payment Entry'},'where_condition')
	if '{mfilt_company}' in payment_entry_where :
		payment_entry_where = payment_entry_where.replace("{mfilt_company}", mfilt_company)
	if '{mfilt_cust}' in payment_entry_where :
		payment_entry_where = payment_entry_where.replace("{mfilt_cust}", mfilt_cust)
	if '{mfilt_fdat}' in payment_entry_where :
		payment_entry_where = payment_entry_where.replace("{mfilt_fdat}", mfilt_fdat)    
	if '{mfilt_tdat}' in payment_entry_where :
		payment_entry_where = payment_entry_where.replace("{mfilt_tdat}", mfilt_tdat)   
	if '{mfilt_hns_party_grp}' in payment_entry_where :
		payment_entry_where = payment_entry_where.replace("{mfilt_hns_party_grp}", mfilt_hns_party_grp)    
	#===
	payment_entry_field_add = frappe.db.get_value("Hns Timeline Master",{'doc_type':'Payment Entry'},'select_fields')
	#===

	#frappe.throw(msg=f"data-0000 = {stock_entry_field_add}",title='debug' )


	sql_report_data = None

	sql_report_data =f" with customer_timeline as \
							( \
							select {sales_order_field_add},a.price_list_rate as price_list_rate\
							from `tabSales Order Item` a \
							left join `tabSales Order` b on a.parent=b.name \
							left join `tabItem` c on a.item_code = c.name \
							left join `tabCustomer` d on b.customer=d.name \
							where 1=1 {sales_order_where} \
							union all \
							select {delivery_note_field_add},a.price_list_rate as price_list_rate\
							from `tabDelivery Note Item` a \
							left join `tabDelivery Note` b on a.parent=b.name \
							left join `tabItem` c on a.item_code = c.name \
							left join `tabCustomer` d on b.customer=d.name \
							where 1=1 {delivery_note_where} \
							union all \
							select {sales_invoice_field_add},a.price_list_rate as price_list_rate \
							from `tabSales Invoice Item` a \
							left join `tabSales Invoice` b on a.parent=b.name \
							left join `tabItem` c on a.item_code = c.name \
							left join `tabCustomer` d on b.customer=d.name \
							where 1=1 {sales_invoice_where}\
							union all \
							select  {stock_entry_field_add},'' as price_list_rate \
							from `tabStock Entry Detail` a \
							left join `tabStock Entry` b on a.parent=b.name \
							left join `tabItem` c on a.item_code = c.name \
							left join `tabCustomer` d on b.custom_party=d.name \
							where 1=1 {stock_entry_where} \
							union all \
							select {payment_entry_field_add},'' as price_list_rate\
							from `tabPayment Entry` b \
							left join `tabCustomer` d on b.party = d.name \
							where 1 = 1 {payment_entry_where} \
							) \
							\
							select *,amount/qty rate from customer_timeline order by typ,Transaction,tr_date "
							
	sql_data = sql_report_data 

	# frappe.msgprint(msg=f"data-135 = {sql_data}",title='debug' )
	det_report_data = frappe.db.sql(sql_data, as_dict=True);
	### frappe.msgprint(msg=f"data-171 = {det_report_data}",title='debug' )





	report_data = det_report_data
	col_string = []

	#col_string = hns.set_df_column("posting_date","Date","Data",'left',100)


	col_string = hns.set_df_column("fmt_date","Date","Data",'left',100)
	col_string = col_string+hns.set_df_column("typ","Sort Type","Data",'left',110,0,"",0,"1")
	col_string = col_string+hns.set_df_column("act_doc","Type","Data",'left',110,0)
	col_string = col_string+hns.set_df_column("Transaction","Transaction","Data",'left',110,0,"",1)
	col_string = col_string+hns.set_df_column("document_id","DocNo","Dynamic Link",'left',200,0,"act_doc")
	col_string = col_string+hns.set_df_column("item_name","Variant/Item","Data",'left',150,0)
	col_string = col_string+hns.set_df_column("qty","Quantity","Float",'right',80,2)
	col_string = col_string+hns.set_df_column("amount","Amount","Float",'right',100,2)
	col_string = col_string+hns.set_df_column("rate","Avg.Rate","Float",'right',60,2)
	col_string = col_string+hns.set_df_column("price_list_rate","Price List Rate","Float",'right',60,2)
	col_string = col_string+hns.set_df_column("so_no","Sales Order No.","Data",'left',110,0,"",1)

	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',250,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1

	if filters.filt_view_qry :
		report_header = '<b>Query </b>:'+ sql_data
	#---


	result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)

	#data = result
	data = result[0],result[1],report_header
		
	    
	#=========================================================================================================




	###frappe.db.set_value("Report",report_name,"prepared_report",0)  

	return  data
