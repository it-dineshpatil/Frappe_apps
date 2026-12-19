# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 09 Jun 26
# View base implemented
# 04 Apr 26
# company filter implemented
# 09 Dec 25
# external doctype join function added
# ver 06 dec 24
# fields updated for null value bug
# ver 11 nov 24 akb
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

	mreport_name = 'Payment Entry Details - DynaRep'
	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None

	mfilt_doc_status = "Submitted+Draft" if filters.filt_doc_status == None else filters.filt_doc_status
	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat

	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice
		

	mfilt_mode = 'GL Account' if filters.filt_mode == None else filters.filt_mode
	mfilt_account = '' if  filters.filt_account == None else filters.filt_account
	###mfilt_account = ", ".join([f"'{code}'" for code in mfilt_account])
	where_account = f" and paid_from = '{mfilt_account}' "  if mfilt_account else ""

	mfilt_company = '' if  filters.company== None else filters.company
	where_company = f" and x.company = '{mfilt_company}' " if mfilt_company else ""

	mfilt_cust = '' if filters.filt_cust == None else filters.filt_cust
	where_customer = f" and party_type = 'Customer'  "  if mfilt_mode == 'Customer' else ""
	where_customer_code = f" and party = '{mfilt_cust}'  "  if mfilt_cust  else ""

	mfilt_supp = '' if filters.filt_supp == None else filters.filt_supp
	where_supplier = f" and party_type = 'Supplier'  "  if mfilt_mode == 'Supplier' else ""
	where_supplier_code = f" and party = '{mfilt_supp}'  "  if mfilt_supp  else ""

	mfilt_emp = '' if filters.filt_emp == None else filters.filt_emp
	where_emp = f" and party_type = 'Employee'  "  if mfilt_mode == 'Employee' else ""
	where_emp_code = f" and party = '{mfilt_emp}'  "  if mfilt_emp  else ""

	mfilt_custom_hns_dim_sales_order = '' if filters.filt_custom_hns_dim_sales_order == None else filters.filt_custom_hns_dim_sales_order
	mfilt_custom_hns_dim_sales_order = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_sales_order])
	where_hns_dim_sales_order = f" and custom_hns_dim_sales_order in({mfilt_custom_hns_dim_sales_order}) "  if mfilt_custom_hns_dim_sales_order else ""

	mfilt_custom_hns_dim_account = '' if filters.filt_custom_hns_dim_account == None else filters.filt_custom_hns_dim_account
	mfilt_custom_hns_dim_account = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_account])
	where_hns_dim_account = f" and custom_account_dimensions in({mfilt_custom_hns_dim_account}) "  if mfilt_custom_hns_dim_account else ""


	mfilt_custom_hns_dim_employee = '' if filters.filt_custom_hns_dim_employee == None else filters.filt_custom_hns_dim_employee
	mfilt_custom_hns_dim_employee = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_employee])
	where_hns_dim_employee = f" and custom_employee_dimensions in({mfilt_custom_hns_dim_employee}) "  if mfilt_custom_hns_dim_employee else ""

	mfilt_custom_hns_dim_department = '' if filters.filt_custom_hns_dim_department == None else filters.filt_custom_hns_dim_department
	mfilt_custom_hns_dim_department = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_department])
	where_hns_dim_department = f" and custom_department_dimensions in({mfilt_custom_hns_dim_department}) "  if mfilt_custom_hns_dim_department else ""

	mfilt_custom_hns_dim_vehicle = '' if filters.filt_custom_hns_dim_vehicle == None else filters.filt_custom_hns_dim_vehicle
	mfilt_custom_hns_dim_vehicle = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_vehicle])
	where_hns_dim_vehicle = f" and custom_vehical_dimensions in({mfilt_custom_hns_dim_vehicle}) "  if mfilt_custom_hns_dim_vehicle else ""

	mfilt_custom_hns_dim_premise = '' if filters.filt_custom_hns_dim_premise == None else filters.filt_custom_hns_dim_premise
	mfilt_custom_hns_dim_premise = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_premise])
	where_hns_dim_premise = f" and custom_premise_dimensions in ({mfilt_custom_hns_dim_premise}) "  if mfilt_custom_hns_dim_premise else ""



	where_date =  f" and  STR_TO_DATE(posting_date, '%d-%b-%y') >= '{mfilt_fdat}' and STR_TO_DATE(posting_date, '%d-%b-%y') <='{mfilt_tdat}' " if mfilt_fdat else ""
	where_other = where_account +where_customer + where_supplier+ where_emp+ where_customer_code+ where_supplier_code+ \
		where_emp_code+ where_hns_dim_sales_order+ where_hns_dim_account+ where_hns_dim_account+ where_hns_dim_employee+ \
		where_hns_dim_department+ where_hns_dim_premise+ where_hns_dim_vehicle + where_company

	###frappe.msgprint(msg=f"data-00 = {where_other}|{mfilt_custom_hns_dim_sales_order} |{where_hns_dim_sales_order}  ",title='debug' )
	


	# ... (previous code remains unchanged) date_format(x.transaction_date,'%d-%b-%y')



	sql_report_data = None

	sql_report_data =f" select x.* "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
     						f" from HnsView_payment_entry_Payment_Entry_Details_DynaRep x " \
						+hns.add_join_table(filters.filt_repo_choice)+ f" \
					where 1=1 and payment_type='Pay' "+ where_date+ where_other \
						+ hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
							hns.add_custom_filters(report_name,filters)		
							
	sql_report_data=sql_report_data
		
		

	##frappe.msgprint(msg=f"data-11 = {sql_report_data}",title='debug' )



	if mfilt_doc_status ==  "Submitted+Draft" :        
		sql_data = sql_report_data+ ' and docstatus<=1 '+' order by posting_date,name'
	elif mfilt_doc_status ==  "Submitted" :         
		sql_data = sql_report_data+ ' and docstatus=1 order by posting_date,name'
	elif mfilt_doc_status ==  "Cancelled" :        
		sql_data = sql_report_data+ ' and docstatus=2 order by posting_date,name'

	det_report_data = frappe.db.sql(sql_data, as_dict=True);

	hns.show_report_query(report_name,sql_data) 

	report_data = det_report_data
	col_string = []
	col_string = hns.set_df_column("posting_date","Date","Data",'left',100)
	col_string = col_string+hns.set_df_column("group_a","Group","Data",'left',200,0,"",0)


	col_string = col_string+hns.set_df_column("party","Party Code","Link",'left',250,0,"Supplier",0)
	col_string = col_string+hns.set_df_column("party_name","Party","Data",'left',250,)
	col_string = col_string+hns.set_df_column("paid_from","A/c Paid From","Link",'left',200,0,"Account",1)
	col_string = col_string+hns.set_df_column("paid_to","A/c Paid To","Link",'left',200,0,"Account",0)    

	col_string = col_string+hns.set_df_column("paid_amt_inr","Paid Amt.(INR)","Float",'right',110,2)
	col_string = col_string+hns.set_df_column("total_allocated_amt_inr","Reconcilled Amt (INR)","Float",'right',130,2)
	col_string = col_string+hns.set_df_column("remarks","remarks","Data",'left',200,0,"",0) 
	col_string = col_string+hns.set_df_column("mode_of_payment","Mode of Payment","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("reference_no","Reference No","Data",'left',150,0,"",1)
	col_string = col_string+hns.set_df_column("reference_date","Reference Date","Data",'ledt',120,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_notes","Hns Notes","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_doc_remarks","hns Doc Remarks","Data",'left',130,2,"",0)

	col_string = col_string+hns.set_df_column("adjusted_doctype","Adjusted Docs.","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("adjusted_docno","Adjusted Doc.Nos.","Data",'left',250,)

	col_string = col_string+hns.set_df_column("name","Voucher No.","Link",'left',100,0,"Payment Entry")

	col_string = col_string+hns.set_df_column("paid_amount","Paid Amt.","Float",'right',110,2,"",0)
	col_string = col_string+hns.set_df_column("paid_to_account_currency","Currency(PaidTo)","Data",'left',100,0,"",0)  
	col_string = col_string+hns.set_df_column("paid_from_account_currency","Currency(PaidFrom)","Data",'left',100,0,"",0) 
	col_string = col_string+hns.set_df_column("payment_type","payment_type","Data",'left',100,0,"",0) 
	col_string = col_string+hns.set_df_column("payment_type","payment_type","Data",'left',100,0,"",0) 
	col_string = col_string+hns.set_df_column("is_opening","Opening","Data",'left',100,0,"",0) 
	col_string = col_string+hns.set_df_column("company","Company","Data",'left',200,0,"",0) 
	col_string = col_string+hns.set_df_column("paid_from_name","A/C Name(Paid From)","Data",'left',200,0,"",0)
	col_string = col_string+hns.set_df_column("paid_to_name","A/C Name(Paid To)","Data",'left',200,0,"",0)
	col_string = col_string+hns.set_df_column("party_bank_account","Party Bank A/c","Data",'left',200,0,"",0)
	col_string = col_string+hns.set_df_column("customer_name","Customer Name","Data",'left',200,0,"",0)
	col_string = col_string+hns.set_df_column("supplier_name","Customer Name","Data",'left',200,0,"",0)
	col_string = col_string+hns.set_df_column("cost_center","Cost Center","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("bank_account","Bank Account","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("total_allocated_amount","Reconsiled Amount","Float",'right',130,2,"",0)
	col_string = col_string+hns.set_df_column("unallocated_amount","Un-Reconsiled Amount","Float",'right',130,2,"",0)
	col_string = col_string+hns.set_df_column("total_taxes_and_charges","Taxes and Charges","Float",'right',130,2,"",0)
	col_string = col_string+hns.set_df_column("reference_date","Reference Date","Data",'left',130,0,"",0)
	col_string = col_string+hns.set_df_column("custom_vehical_dimensions","Hns Vehical Dimensions","Data",'left',130,0,"",0)
	col_string = col_string+hns.set_df_column("custom_tds_account","Hns TDS Account","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_cheque_no","Hns Cheque No","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_account_dimensions","Hns Account","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_employee_dimensions","Hns Employee","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_department_dimensions","Hns Department","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_dim_sales_order","Hns Sales Order","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_premise_dimensions","Hns Premise","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("territory","territory","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_state","Hns State","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_city","Hns City","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_locality","Hns Locality","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_priority_rating","Hns Priority Rating","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_account_size","Hns Account Size","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_party_size","Hns Party Size","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_party_since","Hns Party Since","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("market_segment","Market Segment","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_dim_account","Account Dimension","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_dim_employee","Employee Dimension","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_dim_department","Department Dimension","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_dim_vehicle","Vehicle Dimension","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_dim_premise","Premise Dimension","Data",'left',130,2,"",0)
	col_string = col_string+hns.set_df_column("custom_total_tds_amount","TDS Amount","Float",'right',110,2,"",0)

	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1
	
 
	result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
	return result
	







	
