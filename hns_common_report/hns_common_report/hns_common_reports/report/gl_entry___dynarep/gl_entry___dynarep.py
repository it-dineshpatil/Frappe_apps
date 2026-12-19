# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 31 Oct 26
# Filters and Columns added in report
## For GL : Parent A/c and for Party : Account and Againast account
# 09 Dec 25
# external doctype join function added
# ver 06 dec 24
# fields updated for null value bug
# ver 12 nov 24 akb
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

	mreport_name ='GL Entry - DynaRep'
	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None

	mfilt_doc_status = '' if filters.filt_doc_status == None else filters.filt_doc_status
	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat

	mfilt_company = '' if  filters.company== None else filters.company
	where_company = f" and a.company = '{mfilt_company}' " if mfilt_company else ""

	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice


	mfilt_mode = 'GL Account' if filters.filt_mode == None else filters.filt_mode
	mfilt_account = '' if  filters.filt_account == None else filters.filt_account
	###mfilt_account = ", ".join([f"'{code}'" for code in mfilt_account])
	where_account = f" and a.account = '{mfilt_account}' "  if mfilt_account else ""

	mfilt_cust = '' if filters.filt_cust == None else filters.filt_cust
	where_customer = f" and a.party_type = 'Customer'  "  if mfilt_mode == 'Customer' else ""
	where_customer_code = f" and a.party = '{mfilt_cust}'  "  if mfilt_cust  else ""

	mfilt_supp = '' if filters.filt_supp == None else filters.filt_supp
	where_supplier = f" and a.party_type = 'Supplier'  "  if mfilt_mode == 'Supplier' else ""
	where_supplier_code = f" and a.party = '{mfilt_supp}'  "  if mfilt_supp  else ""

	mfilt_emp = '' if filters.filt_emp == None else filters.filt_emp
	where_emp = f" and a.party_type = 'Employee'  "  if mfilt_mode == 'Employee' else ""
	where_emp_code = f" and a.party = '{mfilt_emp}'  "  if mfilt_emp  else ""

	#---
	mfilt_acparent = '' if  filters.filt_acparent == None else filters.filt_acparent
	mfilt_acparent = ", ".join([f"'{code}'" for code in mfilt_acparent])
	where_parent_account = f" and b.parent_account in ({mfilt_acparent}) "  if mfilt_acparent else ""

	mfilt_party_account = '' if  filters.filt_party_account == None else filters.filt_party_account
	mfilt_party_account = ", ".join([f"'{code}'" for code in mfilt_party_account])
	where_party_account = f" and a.account in ({mfilt_party_account}) "  if mfilt_party_account else ""

	mfilt_party_against_account = '' if  filters.filt_party_against_account == None else filters.filt_party_against_account
	mfilt_party_against_account = ", ".join([f"'{code}'" for code in mfilt_party_against_account])
	where_party_against_account = f" and a.against in ({mfilt_party_against_account}) "  if mfilt_party_against_account else ""


	m_pac = f" ,(case when length({mfilt_acparent})>1 then b.parent_account else '' end) parent_ac "
	if len(mfilt_acparent)>1 :
		m_pac = f" ,b.parent_account "
	else :
		m_pac = ""

	#===
 
	mfilt_custom_hns_dim_sales_order = '' if filters.filt_custom_hns_dim_sales_order == None else filters.filt_custom_hns_dim_sales_order
	mfilt_custom_hns_dim_sales_order = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_sales_order])
	where_hns_dim_sales_order = f" and a.custom_hns_dim_sales_order in({mfilt_custom_hns_dim_sales_order}) "  if mfilt_custom_hns_dim_sales_order else ""

	mfilt_custom_hns_dim_account = '' if filters.filt_custom_hns_dim_account == None else filters.filt_custom_hns_dim_account
	mfilt_custom_hns_dim_account = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_account])
	where_hns_dim_account = f" and ext.custom_hns_dim_account in({mfilt_custom_hns_dim_account}) "  if mfilt_custom_hns_dim_account else ""


	mfilt_custom_hns_dim_employee = '' if filters.filt_custom_hns_dim_employee == None else filters.filt_custom_hns_dim_employee
	mfilt_custom_hns_dim_employee = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_employee])
	where_hns_dim_employee = f" and ext.custom_hns_dim_employee in({mfilt_custom_hns_dim_employee}) "  if mfilt_custom_hns_dim_employee else ""

	mfilt_custom_hns_dim_department = '' if filters.filt_custom_hns_dim_department == None else filters.filt_custom_hns_dim_department
	mfilt_custom_hns_dim_department = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_department])
	where_hns_dim_department = f" and ext.custom_hns_dim_department in({mfilt_custom_hns_dim_department}) "  if mfilt_custom_hns_dim_department else ""

	mfilt_custom_hns_dim_vehicle = '' if filters.filt_custom_hns_dim_vehicle == None else filters.filt_custom_hns_dim_vehicle
	mfilt_custom_hns_dim_vehicle = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_vehicle])
	where_hns_dim_vehicle = f" and ext.custom_hns_dim_vehicle in({mfilt_custom_hns_dim_vehicle}) "  if mfilt_custom_hns_dim_vehicle else ""

	mfilt_custom_hns_dim_premise = '' if filters.filt_custom_hns_dim_premise == None else filters.filt_custom_hns_dim_premise
	mfilt_custom_hns_dim_premise = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_premise])
	where_hns_dim_premise = f" and ext.custom_hns_dim_vehicle in ({mfilt_custom_hns_dim_premise}) "  if mfilt_custom_hns_dim_premise else ""

	mfilt_vch_type = '' if filters.filt_vch_type == None else filters.filt_vch_type
	mfilt_vch_type = ", ".join([f"'{code}'" for code in mfilt_vch_type])
	where_vch_type = f" and ifnull(a.voucher_subtype,'') in ({mfilt_vch_type})  "  if mfilt_vch_type  else ""

	where_date =  f" and  posting_date >= '{mfilt_fdat}' and posting_date <='{mfilt_tdat}' " if mfilt_fdat else ""
	where_other =  where_account +where_customer+ where_supplier+ where_customer_code+ where_supplier_code+ \
	where_emp_code+ where_emp+ where_hns_dim_sales_order+ where_hns_dim_account+ where_hns_dim_account+ where_hns_dim_employee+ \
	where_hns_dim_department+ where_hns_dim_vehicle+ where_hns_dim_premise + where_vch_type +where_company
  

	###frappe.msgprint(msg=f"data-00 = {where_other}|{mfilt_custom_hns_dim_sales_order} |{where_hns_dim_sales_order}  ",title='debug' )


	# ... (previous code remains unchanged) date_format(a.transaction_date,'%d-%b-%y')



	sql_report_data = None

	sql_report_data =f" select date_format(a.posting_date,'%d-%b-%y') posting_date,a.account,a.party_type,ifnull(party,'') party,ifnull(a.cost_center,'') cost_center,a.debit,a.credit,ifnull(a.account_currency,'') account_currency,\
                    ifnull(a.debit_in_account_currency,''),ifnull(a.credit_in_account_currency,'') credit_in_account_currency,ifnull(a.against,'') against,ifnull(a.voucher_type,'') voucher_type,ifnull(a.voucher_subtype,'') voucher_subtype,\
                    ifnull(a.voucher_no,'') voucher_no,ifnull(a.against_voucher_type,'') against_voucher_type,ifnull(a.against_voucher,'') against_voucher,ifnull(a.voucher_detail_no,'') voucher_detail_no,ifnull(a.remarks,'') remarks,\
                    (case when a.is_opening=0 then 'No' else 'Yes' end) is_opening ,\
                    (case when a.is_advance=0 then 'No' else 'Yes' end) is_advance,a.fiscal_year,a.company,a.finance_book,\
                    ifnull(a.due_date,'') due_date,a.is_cancelled,ifnull(a.transaction_currency,'') transaction_currency,ifnull(a.debit_in_transaction_currency,'') debit_in_transaction_currency,ifnull(a.credit_in_transaction_currency,'') credit_in_transaction_currency,\
                    ifnull(a.transaction_exchange_rate,''),ifnull(a.custom_hns_qty,'') custom_hns_qty,ifnull(a.custom_hns_sub_transaction_mode,''),ifnull(ext.custom_hns_dim_account,'') custom_hns_dim_account,\
                    ifnull(ext.custom_hns_dim_employee,'') custom_hns_dim_employee,ifnull(ext.custom_hns_dim_department,'') custom_hns_dim_department,ifnull(a.custom_hns_doc_remarks,'') custom_hns_doc_remarks,\
                    ifnull(a.custom_hns_domain,'') custom_hns_domain,ifnull(ext.custom_hns_dim_premise,'') custom_hns_dim_premise,ifnull(a.custom_hns_notes,'') custom_hns_notes,ifnull(b.account_name,'') account_name,ifnull(c.customer_name,'') customer_name,ifnull(d.supplier_name,'') supplier_name,\
                    ifnull(e.employee_name,'') employee_name,a.name,(case when '{mfilt_mode}' = 'GL Account' then b.parent_account else '' end) parent_ac \
                "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+"    \
                from `tabGL Entry` a \
                    left join `tabHns Sales Invoice Ext` ext on a.voucher_no=ext.ref_voucher 	\
                left join `tabAccount` b on b.name=a.account \
                left join `tabCustomer` c on c.name=a.party \
                left join `tabSupplier` d on d.name=a.party \
                left join `tabEmployee` e on e.name=a.party "\
                +hns.add_join_table(filters.filt_repo_choice)+ f" \
                where 1=1 "+ where_date+ where_other + where_parent_account+where_party_against_account + where_party_account+ \
                    hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
    					hns.add_custom_filters(report_name,filters)    
							
	sql_report_data=sql_report_data
		
		



	if mfilt_doc_status ==  "" :        
		sql_data = sql_report_data+ ' order by a.account,a.party,a.posting_date,against'
	elif mfilt_doc_status ==  "Submitted" :         
		sql_data = sql_report_data+ ' and a.is_cancelled=0 order by a.account,a.party,a.posting_date,against'
	elif mfilt_doc_status ==  "Cancelled" :        
		sql_data = sql_report_data+ ' and a.is_cancelled=1 order by a.account,a.party,a.posting_date,against'


	#frappe.msgprint(msg=f"data-11 = {sql_data}",title='debug' )
	det_report_data = frappe.db.sql(sql_data, as_dict=True);

	report_data = det_report_data
	col_string = []
	col_string = hns.set_df_column("posting_date","Date","Data",'left',100)

	if mfilt_mode == 'GL Account' :
		col_string = col_string+hns.set_df_column("account","Account Code","Link",'left',250,0,"Account",0)
		col_string = col_string+hns.set_df_column("account_name","Account","Data",'left',250)
		col_string = col_string+hns.set_df_column("parent_ac","Parent A/c","Data",'left',250)
  
	elif mfilt_mode == 'Supplier' :
		col_string = col_string+hns.set_df_column("party","Supplier Code","Link",'left',250,0,"Supplier",0)
		col_string = col_string+hns.set_df_column("supplier_name","Supplier","Data",'left',250,)
		
		col_string = col_string+hns.set_df_column("customer_name","Customer","Data",'left',250,0,"",0)
		col_string = col_string+hns.set_df_column("employee_name","Employee","Data",'left',250,0,"",0)
	elif mfilt_mode == 'Customer' :   
		col_string = col_string+hns.set_df_column("party","Customer Code","Link",'left',250,0,"Customer",0)
		col_string = col_string+hns.set_df_column("customer_name","Customer","Data",'left',250,)
		
		col_string = col_string+hns.set_df_column("supplier_name","Supplier","Data",'left',250,0,"",0)
		col_string = col_string+hns.set_df_column("employee_name","Employee","Data",'left',250,0,"",0)
	elif mfilt_mode == 'Employee' : 
		col_string = col_string+hns.set_df_column("party","Employee Code","Link",'left',250,0,"Employee",0)
		col_string = col_string+hns.set_df_column("employee_name","Employee","Data",'left',250,)

		
	col_string = col_string+hns.set_df_column("against","Against","Data",'left',250)
	col_string = col_string+hns.set_df_column("debit","Debit Amt.","Float",'right',130,2)
	col_string = col_string+hns.set_df_column("credit","Credit Amt.","Float",'right',130,2)
	col_string = col_string+hns.set_df_column("name","Voucher No.","Link",'left',100,0,"GL Entry")
	col_string = col_string+hns.set_df_column("voucher_type","Voucher Type","Float",'right',105,2)

	col_string = col_string+hns.set_df_column("cost_center","Cost Center","Data",'left',250,0,"",0)
	# col_string = col_string+hns.set_df_column("voucher_type","Voucher Type","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("voucher_subtype","Voucher Sub-Type","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("against_voucher_type","Against Voucher Type","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("against_voucher","Against Voucher","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("voucher_detail_no","Voucher Detail No.","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("remarks","Remarks","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("is_opening","Is Opening","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("is_advance","Is Advance","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("fiscal_year","fiscal_year","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("company","Company","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("finance_book","Finance Book","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("due_date","Due Date","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("is_cancelled","Is Cancelled","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_qty","Hns Qty","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_sub_transaction_mode","Hns Sub Tran Mode","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_dim_account","Hns Account Dimension","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_dim_employee","Hns Employee Dimension","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_dim_department","Hns Department Dimension","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_dim_sales_order","Hns Sales Order","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_doc_remarks","Hns Remarks","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_domain","Hns Domain","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_dim_premise","Hns Premise Dimension","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_notes","Hns Notes","Data",'left',250,0,"",0)
		
	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1
	
	hns.show_report_query(report_name,sql_data) 
 
	if mfilt_repo_choice :
		result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
		return result
	else :
		frappe.msgprint(msg=f" <b>****</b> = Default Report Choice Generation...<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...",title='Alert...!!! ' ) 
			



	# hns.gen_default_report_choice(col_string,mreport_name,"Date Wise GL Entry")

	# #para = hns.get_report_col_list(report_data,mreport_name,filters.filt_repo_choice)
	# para = hns.get_report_col_list(report_data,mreport_name,mfilt_repo_choice)

              
	# #**************************
	# #Report Choice Flow control
	# #**************************
	# if mfilt_repo_choice :
	# #---
	# 	if frappe.db.exists("Hns Report Choice Details",{"report_name": mreport_name,"variant": filters.filt_repo_choice,"report_mode":"Pivot"}):
	# 		report_data = hns.gen_pivot_report(report_data,pivot_args = para[3],display_col_list=para[2])			
	# 		data = report_data[0],report_data[1]
	# 	else:

	# 		report_data = hns.hns_report_grp_subgrp(para[0],para[1],"","",True)
	# 		data = para[2],report_data  
	# #---

	# 	return data 









	
