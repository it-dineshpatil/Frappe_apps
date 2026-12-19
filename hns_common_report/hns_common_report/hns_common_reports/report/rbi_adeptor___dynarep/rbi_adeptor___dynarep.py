# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
#======================================
# ver 22 Jun 26
# Converted to STANDARD 
#======================================
import frappe
import frappe.utils
from frappe.core.doctype.report import report 
report_columns = None
report_data  = None
report_header = 'Ledger '
chart = None
report_card_summary = None
from hns_common_report.utils.report import hns_common_report as hns
#---

def execute(filters=None):
	report_columns = None
	report_data  = None
	report_header = 'RBI Adeptor - DynaRep'
	chart = None
	report_card_summary = None

	report_name = "RBI Adeptor - DynaRep"

	mfilt_repo_type = filters.filt_repo_type
	mfilt_period = filters.filt_period
	mfilt_fdat = filters.from_date
	mfilt_tdat = filters.to_date
	mfilt_log = filters.checkbut

	mfilt_broker = filters.broker
	mfilt_document_no = filters.document_no
	mfilt_billno = filters.bill_no
	mfilt_supplier = filters.supplier
	mfilt_bank = filters.paid_bank
	mfilt_tobank = filters.to_bank
	mfilt_unaloamt = filters.unallocated_amount
	mfilt_company = filters.company


	where7 =  f" and  x.date >= '{mfilt_fdat}'" if mfilt_fdat else ""
	where8 =  f" and  x.date  <= '{mfilt_tdat}'" if mfilt_tdat else ""


	frmdate =  f" and  x.date >= '{mfilt_fdat}'" if mfilt_fdat else ""
	todate =  f" and  x.date  <= '{mfilt_tdat}'" if mfilt_tdat else ""

	broker = ", ".join([f"'{code}'" for code in mfilt_broker])
	where9 =  f" and  b.custom_broker IN ({broker})" if mfilt_broker else ""

	where10 =  f" and  x.name like '%{mfilt_document_no}%'" if mfilt_document_no else ""

	vtype =  f" and  x.name like '%{mfilt_document_no}%'" if mfilt_document_no else ""

	where12 =  f" and  c.reference_name like '%{mfilt_billno}%'" if mfilt_billno else ""

	bankfilter =  f" and  x.paid_from like '%{mfilt_bank}%'" if mfilt_bank else ""

	companyfil =  f" and  x.company like '%{mfilt_company}%'" if mfilt_company else ""

	# companyfilt =  f" and  x.company like '%{mfilt_company}%'" if mfilt_company else ""

	unaloamtfilt = f""

	if mfilt_unaloamt == 1:
		unaloamtfilt =  f" and  a.unallocated_amount > 0 "
		
	supplier = ", ".join([f"'{code}'" for code in mfilt_supplier])
	wheretype =  f" and a.party IN ({supplier})" if mfilt_supplier else ""


	sql = None 
	sql = " select x.* "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
     						f" from HnsView_payment_entry_RBI_Adeptor_DynaRep x where 1=1  " \
       + where7 + where8 + where10 + bankfilter + companyfil \
           + hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
				hns.add_custom_filters(report_name,filters)		

	det_report_data = frappe.db.sql(sql, as_dict=True);
	###frappe.msgprint(msg=f" sql:  {sql}      ",title='Debug !!! ' )

	report_data = det_report_data
	col_string = []
	col_string = hns.set_df_column("paymenttype","Transaction Type NEFT/RTGS","Data",'left',180)
	col_string = col_string+hns.set_df_column("name1","Benificary Code","Data",'left',180)
	col_string = col_string+hns.set_df_column("accountno","Beneficiary Account Number","Data",'left',200)
	col_string = col_string+hns.set_df_column("amount","Instrument Amount","Float",'left',200)
	col_string = col_string+hns.set_df_column("apty","Beneficiary Name Do Not Use Special Characters","Data",'left',200)
	col_string = col_string+hns.set_df_column("Blank","Blank","Data",'left',200)
	col_string = col_string+hns.set_df_column("Blank","Blank","Data",'left',200)
	col_string = col_string+hns.set_df_column("address1","Bene Address 1","Data",'left',200)
	col_string = col_string+hns.set_df_column("address2","Bene Address 2","Data",'left',200)
	col_string = col_string+hns.set_df_column("Bene","Bene Address3","Data",'left',200)
	col_string = col_string+hns.set_df_column("address","Bene Address4","Data",'left',200)
	col_string = col_string+hns.set_df_column("pincode","Bene Address 5","Int",'left',200)
	col_string = col_string+hns.set_df_column("number","Instruction Reference Number","Data",'left',200)
	col_string = col_string+hns.set_df_column("Customer","Customer Reference Number","Data",'left',200)
	col_string = col_string+hns.set_df_column("Payment","Payment details 1","Data",'left',200)
	col_string = col_string+hns.set_df_column("Payment","Payment details 2","Data",'left',200)
	col_string = col_string+hns.set_df_column("Payment","Payment details 3","Data",'left',200)
	col_string = col_string+hns.set_df_column("Payment","Payment details 4","Data",'left',200)
	col_string = col_string+hns.set_df_column("Payment","Payment details 5","Data",'left',200)
	col_string = col_string+hns.set_df_column("Payment","Payment details 6","Data",'left',200)
	col_string = col_string+hns.set_df_column("Payment","Payment details 7","Data",'left',200)
	col_string = col_string+hns.set_df_column("Payment","Blank","Data",'left',200)
	col_string = col_string+hns.set_df_column("trasdate","Transaction Date","Data",'left',200)
	col_string = col_string+hns.set_df_column("Blank","Blank","Data",'left',200)
	col_string = col_string+hns.set_df_column("ifsccode","IFSC Code","Data",'left',200)
	col_string = col_string+hns.set_df_column("bankname","Beneficiary Bank Name","Data",'left',200)
	col_string = col_string+hns.set_df_column("Bene","Bene Bank Branch Name","Data",'left',200)
	col_string = col_string+hns.set_df_column("Beneficiary","Beneficiary email id","Data",'left',200)

	hns.show_report_query(report_name,sql) 

	result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
	return result

	# hns.gen_default_report_choice(col_string,"RBI Adeptor - DynaRep","Register Report")

	# para = hns.get_report_col_list(report_data,"RBI Adeptor - DynaRep",filters.filt_repo_choice)
	# ###frappe.msgprint(msg=f" para:  {para}      ",title='Debug !!! ' )
	# report_data = hns.hns_report_grp_subgrp(para[0],para[1],"","",True)
	# data = para[2],report_data    
