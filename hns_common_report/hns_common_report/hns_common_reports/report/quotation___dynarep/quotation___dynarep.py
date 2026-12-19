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

	mreport_name = 'Quotation - DynaRep'
	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = 'Quotation - DynaRep'
	chart = None
	report_card_summary = None


	mfilt_filt_order_type = 'Sales' if filters.filt_order_type == None else filters.filt_order_type
	mfilt_filt_order_type=', '.join([f"'{code}'" for code in filters.filt_order_type])
	where_Ot = f" and  x.order_type  in  ({mfilt_filt_order_type}) " if filters.filt_order_type else ""

	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice


	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat

	mfilt_customer = '' if filters.filt_customer == None else filters.filt_customer
	mfilt_customer = ", ".join([f"'{code}'" for code in mfilt_customer])
	where_customer =  f" and  party_name IN ({mfilt_customer})" if mfilt_customer else ""

	mfilt_name = '' if filters.name == None else filters.name
	mfilt_name = ", ".join([f"'{code}'" for code in mfilt_name])
	where_name =  f" and  x.name IN ({mfilt_name})" if mfilt_name else ""

	mcompany = '' if filters.company == None else filters.company
	where_company= f" and company = '{mcompany}' " if mcompany else ""

	mfilt_doc_status = 'Submitted + Draft' if filters.filt_doc_status == None else filters.filt_doc_status
	if mfilt_doc_status == 'Submitted + Draft' :
		where_status = f" and docstatus in (0,1) " if mfilt_doc_status else ""
	if mfilt_doc_status == 'Submitted' :
		where_status = f" and docstatus in (1) " if mfilt_doc_status else ""
	if mfilt_doc_status == 'Cancelled' :
		where_status = f" and docstatus in (2) " if mfilt_doc_status else ""
		
	where_sentry = ''  
	mfilt_status = '' if filters.filt_status == None else filters.filt_status
	if mfilt_status == 'Open' :
		where_sentry = f" and x.status in ('Open') " if mfilt_status else ""
	if mfilt_status == 'Expired' :
		where_sentry = f" and x.status in ('Expired') " if mfilt_status else ""
	if mfilt_status == 'Replied' :
		where_sentry = f" and x.status in ('Replied') " if mfilt_status else ""
	if mfilt_status == 'Partially Ordered' :
		where_sentry = f" and x.status in ('Partially Ordered') " if mfilt_status else ""    
	if mfilt_status == 'Ordered' :
		where_sentry = f" and x.status in ('Ordered') " if mfilt_status else ""  
	if mfilt_status == 'Lost' :
		where_sentry = f" and x.status in ('Lost') " if mfilt_status else ""      

	where_date =  f" and  transaction_date >= '{mfilt_fdat}' and transaction_date <='{mfilt_tdat}' " if mfilt_fdat else ""   

	# ... (previous code remains unchanged)



	sql_report_data = None

	sql_report_data=f" select * "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
     						f" from HnsView_quotation_Quotation_DynaRep as x" \
						+hns.add_join_table(filters.filt_repo_choice)+ f" \
					where 1=1 "+ where_company + where_sentry +where_customer +where_status+ where_name +where_date+ where_Ot  \
					+hns.set_preset_filters(filters.filt_repo_choice) + hns.add_custom_filters(report_name,filters)+ \
					"order by transaction_date"
		
	# frappe.msgprint(msg=f"data-104 = {sql_report_data}",title='debug' )                
	det_report_data = frappe.db.sql(sql_report_data, as_dict=True);
	###frappe.msgprint(msg=f"data-104 = {sql_report_data}",title='debug' ) 

	report_data = det_report_data
	col_string = []
	col_string = hns.set_df_column("transaction_date","Date","Data",'left',150)
	col_string = col_string+hns.set_df_column("order_type","Order Type","Data",'left',150,0,'',0)
	col_string = col_string+hns.set_df_column("customer_name","Customer Name","Data",'left',150)
	col_string = col_string+hns.set_df_column("contact_person","Contact Person","Data",'left',150)
	col_string = col_string+hns.set_df_column("contact_mobile","Person Mobile No","Data",'left',150)
	col_string = col_string+hns.set_df_column("status","Status","Data",'left',150,0,'',0)
	col_string = col_string+hns.set_df_column("payment_terms_template","Payment Term","Data",'left',150,0,'',0)
	col_string = col_string+hns.set_df_column("tc_name","Terms & Condition","Data",'left',150,0,'',0)
	col_string = col_string+hns.set_df_column("total_qty","Qty Total","Float",'right',100,2)
	col_string = col_string+hns.set_df_column("total","Amt.Total","Float",'right',150,2)
	col_string = col_string+hns.set_df_column("grand_total","Grand Total","Float",'right',150,2,'',0)
	col_string = col_string+hns.set_df_column("name","Voucher No.","Link",'Left',100,0,"Quotation")

	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')

	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1
	
	
	hns.show_report_query(report_name,sql_report_data) 

	result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
	return result
