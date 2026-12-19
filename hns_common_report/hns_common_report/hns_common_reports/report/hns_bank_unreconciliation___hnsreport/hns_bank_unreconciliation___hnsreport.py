# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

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

	global hns_str,mbold_on,mbold_off,mdefa_grand_total_format,mdefa_group_total_format,mdefa_subgroup_total_format,vitemcode,vsupname,paymnetfilt,vitem_group_flt,vfr_date
	col_string=[]
	#-------------
	mbold_on='<b>' if filters.for_data_export == None else ''       
	mbold_off='</b>' if filters.for_data_export == None else ''   
	mreport_header_prefix_red = '<span style="color:maroon;">' 
	mreport_header_prefix_black = '<h4><span style="color:black;">' 
	mreport_header_suffix =   '</h2> </span>'
	report_name = "Hns Bank UnReconciliation - HnsReport"

	#------------------- Developped by Yogi
	report_columns = None
	report_data  = None
	report_header = 'Hns Bank UnReconciliation Report'
	chart = None
	report_card_summary = None
	repo_choices = 'Hns Bank UnReconciliation Report'


	#mfilt_repo_type=frappe.db.get_value("Hns Report Choice Details",{'report_name':"Hns Bank UnReconciliation Report",'variant':filters.filt_repo_type},'report_choice')
	mfilt_repo_type=frappe.db.get_value("Hns Report Choice Details",{'report_name':report_name,'variant':filters.filt_repo_type},'report_choice')
	mreport_choice_details = hns.hns_update_report_choice(report_name,repo_choices)    

	mfilt_repo_id  = filters.filt_repo_type
	incom_flt=0
	if mfilt_repo_type == None : 
		incom_flt=incom_flt+1
		frappe.msgprint(msg=f"  Error!!! : Please provide Company  ",title='<b style="color:red;"> WARNING </b>' )
	else :  
		incom_flt=incom_flt+1
		##report_choice_details = frappe.get_doc('Hns Report Choice Details', {'report_name':report_name,'variant':filters.filt_repo_type})
		##mreport_columns = '' if report_choice_details.report_columns == None else report_choice_details.report_columns

	if filters.filt_repo_type :
		
		report_choice_details = frappe.get_doc('Hns Report Choice Details', {'variant':filters.filt_repo_type})
		mreport_columns = '' if report_choice_details.report_columns == None else report_choice_details.report_columns 
		
		
		###=== <<< Start of Create Columns >>> =================================================
		def hns_gen_col_str(mcol_dict,mmode='label')  : 
			retval = '' 
			#frappe.msgprint(msg=f"mcol_dict :  {mcol_dict}      ",title='Debug !!! ' ) 
			for row in mcol_dict :         
				retval = retval+row.get(mmode)+','
			return retval 
			report_columns = col_string
			
		if mfilt_repo_type ==  "Hns Bank UnReconciliation Report"     : 
			if len(mreport_columns) >0  : 
				column_array = mreport_columns.split(',')
				tot_columns = len(column_array)
				i = 0 
				col_string=[]
				while i< tot_columns :
					if column_array[i] == 'Payment Document Type' : 
						col_string = col_string+hns.create_cols("payment_document","Payment Document Type","Data",'left',150)
					if column_array[i] == 'Posting Date' : 
						col_string = col_string+hns.create_cols("posting_date","Posting Date","Date",'left',150)
					if column_array[i] == 'Payment Document' : 
						col_string = col_string+hns.create_cols("payment_entry","Payment Document","Data",'left',150,0,'payment_document')
					if column_array[i] == 'Debit' : 
						col_string = col_string+hns.create_cols("debit","Debit","Currency",'left',150)  
					if column_array[i] == 'Credit' : 
						col_string = col_string+hns.create_cols("credit","Credit","Currency",'left',150) 
					if column_array[i] == 'Against Account' : 
						col_string = col_string+hns.create_cols("against_account","Against Account","Link",'left',150,0,'Account')   
					if column_array[i] == 'Reference' : 
						col_string = col_string+hns.create_cols("reference_no","Reference","Data",'left',150)
					if column_array[i] == 'Ref Date' : 
						col_string = col_string+hns.create_cols("ref_date","Ref Date","Date",'left',150)
					if column_array[i] == 'Clearance Date' : 
						col_string = col_string+hns.create_cols("clearance_date","Clearance Date","Date",'left',150)
					if column_array[i] == 'Currency' : 
						col_string = col_string+hns.create_cols("account_currency","Currency","Link",'left',150,0,'Currency')
					if column_array[i] == 'Payment Type' : 
						col_string = col_string+hns.create_cols("payment_type","Payment Type","Link",'left',150,0,'Currency')
					i=i+1
				default_col_string = hns_gen_col_str(col_string,'label')
			else : 
				col_string=[]
				col_string = col_string+hns.create_cols("payment_document","Payment Document Type","Data",'left',150)
				col_string = col_string+hns.create_cols("against_account","Against Account","Link",'left',150,0,'Account')   
				col_string = col_string+hns.create_cols("payment_entry","Payment Document","Data",'left',150,0,'payment_document')
				col_string = col_string+hns.create_cols("debit","Debit","Currency",'left',150)  
				col_string = col_string+hns.create_cols("credit","Credit","Currency",'left',150)  
				col_string = col_string+hns.create_cols("reference_no","Reference","Data",'left',150)
				col_string = col_string+hns.create_cols("ref_date","Ref Date","Date",'left',150)
				col_string = col_string+hns.create_cols("clearance_date","Clearance Date","Date",'left',150)
				##col_string = col_string+hns.create_cols("posting_date","Posting Date","Date",'left',150)
				
				##col_string = col_string+hns.create_cols("account_currency","Currency","Link",'left',150,0,'Currency')
				##col_string = col_string+hns.create_cols("payment_type","Payment Type","Data",'left',150)
		report_columns = col_string
		
		report = frappe.get_doc('Report', "Bank Reconciliation Statement") 
		custom_filter = {
							'company': filters.company,
							'account': filters.account,
							'report_date': filters.report_date,
							'include_pos_transactions':filters.include_pos_transactions
							
		}
		report_data = report.get_data(limit=500,user='Administrator',filters=custom_filter,as_dict=True,ignore_prepared_report=True,are_default_filters=True)
		columns =report_data[0]
		
		data=report_data[1]
		data1 = [row for row in data if row.get('posting_date')]
		
		vfr_date = frappe.utils.getdate(filters.frm_date)
		data1 = [
			row for row in data1 
			if row['posting_date'] and frappe.utils.getdate(row['posting_date']) >= vfr_date
			
		]
		
		for i in data1:
			paymenttype = frappe.db.get_value("Payment Entry",{"name":i.get("payment_entry")},"payment_type")
			
			i.update({
						'payment_type' : paymenttype
					})
		
		paymnetfilt=filters.payment_type
		if paymnetfilt:
			filtered_data = [row for row in data1 if row['payment_type']==paymnetfilt]
		else :
			filtered_data = data1
		
		if mfilt_repo_type == "Hns Bank UnReconciliation Report":
			filtered_data1 = sorted(filtered_data, key=lambda item: (item['payment_type'] if item['payment_type'] is not None else ""))
			parameters = f"merged,payment_type,,payment_document,credit,debit"
			report_data = hns.hns_report_grp_subgrp(filtered_data1, parameters)
		
		data1 = [row for row in data if row.get('posting_date') is None]
		data = report_columns,report_data+data1, report_header, None, None,1
	else :
		frappe.msgprint(msg=f" Please Select Report Choice....       ",title='Debug !!! ' )     





	
	return  data
