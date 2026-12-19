# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 09 Jun 26
# View base implemented
# 4 Apr 26
# Company filter updated
# 09 Dec 25
# external doctype join function added
# ver 07 dec 24
# fields updated for null value bug
# ver 25 oct 24 akb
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

	mreport_name= 'Sales Invoice Details - DynaRep'
	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None

	mfilt_doc_type ='' if filters.filt_doc_type == None else filters.filt_doc_type
	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat

	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice

	mcompany = '' if filters.company == None else filters.company
	where_company = f" and x.company = '{mcompany}' "
	mfilt_customer = '' if filters.filt_customer == None else filters.filt_customer
	mfilt_customer = ", ".join([f"'{code}'" for code in mfilt_customer])
	where_customer =  f" and  x.customer IN ({mfilt_customer})" if mfilt_customer else ""

	mfilt_income_account = '' if filters.filt_income_account == None else filters.filt_income_account
	mfilt_income_account = ", ".join([f"'{code}'" for code in mfilt_income_account])
	where_income_account =  f" and  x.income_account IN ({mfilt_income_account})" if mfilt_income_account else ""

	mfilt_custom_hns_dim_account = '' if filters.filt_custom_hns_dim_account == None else filters.filt_custom_hns_dim_account
	mfilt_custom_hns_dim_account = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_account])
	where_hns_dim_account =  f" and  x.custom_hns_dim_account IN ({mfilt_custom_hns_dim_account})" if mfilt_custom_hns_dim_account else ""

	mfilt_custom_hns_dim_employee = '' if filters.filt_custom_hns_dim_employee == None else filters.filt_custom_hns_dim_employee
	mfilt_custom_hns_dim_employee = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_employee])
	where_hns_dim_employee =  f" and  x.custom_hns_dim_employee IN ({mfilt_custom_hns_dim_employee})" if mfilt_custom_hns_dim_employee else ""

	mfilt_custom_hns_dim_premise = '' if filters.filt_custom_hns_dim_premise == None else filters.filt_custom_hns_dim_premise
	mfilt_custom_hns_dim_premise = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_premise])
	where_hns_dim_premise =  f" and  x.custom_hns_dim_premise IN ({mfilt_custom_hns_dim_premise}) " if mfilt_custom_hns_dim_premise else ""

	mfilt_custom_hns_dim_vehicle = '' if filters.filt_custom_hns_dim_vehicle == None else filters.filt_custom_hns_dim_vehicle
	mfilt_custom_hns_dim_vehicle = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_vehicle])
	where_hns_dim_vehicle =  f" and  x.custom_hns_dim_vehicle IN ({mfilt_custom_hns_dim_vehicle})" if mfilt_custom_hns_dim_vehicle else ""

	mfilt_custom_hns_dim_department = '' if filters.filt_custom_hns_dim_department == None else filters.filt_custom_hns_dim_department
	mfilt_custom_hns_dim_department = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_department])
	where_hns_dim_department =  f" and  x.custom_hns_dim_department IN ({mfilt_custom_hns_dim_department})" if mfilt_custom_hns_dim_department else ""

	mfilt_item = '' if filters.filt_item == None else filters.filt_item
	mfilt_item = ", ".join([f"'{code}'" for code in mfilt_item])
	where_item =  f" and x.item_code IN ({mfilt_item}) " if mfilt_item else ""

	mfilt_custom_hns_dim_sales_order = '' if filters.filt_custom_hns_dim_sales_order == None else filters.filt_custom_hns_dim_sales_order
	mfilt_custom_hns_dim_sales_order = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_sales_order])
	where_hns_dim_sales_order =  f" and  x.custom_hns_dim_sales_order IN ({mfilt_custom_hns_dim_sales_order})" if mfilt_custom_hns_dim_sales_order else ""




	mfilt_doc_status = 'Submitted + Draft' if filters.filt_doc_status == None else filters.filt_doc_status
	if mfilt_doc_status == 'Submitted + Draft' :
		where_status = f" and x.docstatus in (0,1) " if mfilt_doc_status else ""
	elif mfilt_doc_status == 'Only Submitted' :
		where_status = f" and x.docstatus in (1) " if mfilt_doc_status else ""
	elif mfilt_doc_status == 'Cancelled' :
		where_status = f" and x.docstatus in (2) " if mfilt_doc_status else ""
	else :
		where_status = ""
		
	mfilt_custom_tds_base = '' if filters.filt_custom_tds_base == None else filters.filt_custom_tds_base
	where_tds_base = f" and x.is_opening = '{mfilt_custom_tds_base}' " if mfilt_custom_tds_base else ""


	where_other = where_customer+  where_hns_dim_account+ where_hns_dim_employee+ where_hns_dim_premise+ \
				where_hns_dim_vehicle+ where_hns_dim_department+ where_income_account+ where_item+ where_company +    \
				where_hns_dim_sales_order+ where_status
				
	###frappe.msgprint(msg=f"data-83 = {where_other}",title='debug' )
					
	where_date =  f" and  STR_TO_DATE(posting_date, '%d-%b-%y') >= '{mfilt_fdat}' and STR_TO_DATE(posting_date, '%d-%b-%y') <='{mfilt_tdat}' " if mfilt_fdat else ""

	###mfilt_employee = ", ".join([f"'{code}'" for code in mfilt_employee])
	###where_employee =  f" and  x.employee IN ({mfilt_employee})" if mfilt_employee else ""


	# ... (previous code remains unchanged)

	sql_report_data = None

	sql_report_data =f" select * "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
     						f" from HnsView_sales_invoice_Sales_Invoice_Details_DynaRep x" \
						+hns.add_join_table(filters.filt_repo_choice)+ f" \
					where 1=1 "+ where_date+ where_other + hns.set_preset_filters(filters.filt_repo_choice) + hns.add_custom_filters(report_name,filters)

	sql_report_data=sql_report_data

	if mfilt_doc_type ==  "Sales Invoice" :        
		sql_data = sql_report_data+ " and x.is_opening='No' and x.is_debit_note=0 and x.is_return=0 " +' order by x.posting_date,x.name,x.idx'
	elif mfilt_doc_type ==  "Sales Debit Note(Rate Adjustment)" :        
		sql_data = sql_report_data+ " and x.is_opening='No' and x.is_debit_note=1 and x.is_return=0  " +' order by x.posting_date,x.name,x.idx' 
	elif mfilt_doc_type ==  "Sales Credit Note (Sales Retrn)" :        
		sql_data = sql_report_data+ " and x.is_opening='No' and x.is_debit_note=0 and x.is_return=1  " +' order by x.posting_date,x.name,x.idx' 
	elif mfilt_doc_type ==  "Opening Sales Invoice Entry" :        
		sql_data = sql_report_data+ " and x.is_opening='Yes' " +' order by x.posting_date,x.name,x.idx'
	else :
		sql_data = sql_report_data+ "  " +' order by x.posting_date,x.name,x.idx'
		
	#frappe.msgprint(msg=f"data-104 = {sql_report_data}",title='debug' )
	det_report_data = frappe.db.sql(sql_data, as_dict=True)

	hns.show_report_query(report_name,sql_data) 


	report_data = det_report_data
	col_string = []
	col_string = hns.set_df_column("posting_date","Posting Date","Data",'left',100)
	col_string = col_string+hns.set_df_column("customer","Customer","Link",'left',150,0,"Customer",0)
	col_string = col_string+hns.set_df_column("customer_name","Customer Name","Data",'left',250)
	col_string = col_string+hns.set_df_column("item_code","Item","Link",'left',150,0,"Item",0)
	col_string = col_string+hns.set_df_column("item_name","Item Name","Data",'left',250)
	col_string = col_string+hns.set_df_column("qty","Qty","Float",'right',50)
	col_string = col_string+hns.set_df_column("uom","Uom","Data",'left',75)
	col_string = col_string+hns.set_df_column("rate","Rate","Float",'right',75)
	col_string = col_string+hns.set_df_column("amount","Amount","Float",'left',150,2)
	col_string = col_string+hns.set_df_column("idx","Item Sl No.","Int",'left',50)
	col_string = col_string+hns.set_df_column("name","Doc.No.","Link",'left',150,0,"Sales Invoice")
	col_string = col_string+hns.set_df_column("item_tax_template","Item Tax","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("is_free_item","Free Item","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("igst_rate","IGST Rate","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("igst_amount","IGST Amt","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("cgst_rate","CGST Rate","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("cgst_amount","CGST Amt","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("sgst_rate","SGST Rate","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("sgst_amount","SGST Amt","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("expense_account","Expense AC","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("due_date","Due Date","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("naming_series","Series of Document","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("status","Status","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("taxes_and_charges","Taxes/Charges","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("shipping_rule","Shipping Rule","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("incoterm","Incoterm","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("total_taxes_and_charges","Taxes/Charges Total","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("contact_person","Contact Person","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("place_of_supply","Place of Supply","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("company_gstin","Company GSTIN","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("payment_terms_template","Payment Terms","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("po_no","PO No.","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("po_date","PO Dt.","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("transporter","Transporter","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("mode_of_transport","Mode of Transport","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("gst_transporter_id","Transporter ID","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("driver","Driver Code","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("driver_name","Driver Name","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("lr_no","LR No.","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("vehicle_no","Vehicle No.","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("lr_date","LR Date","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("distance","Distance","Data",'left',100,0,"",0)

	result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
 
	###frappe.msgprint(msg=f"data-160 = {result[1]}",title='debug' )
 
	return result


			
			

