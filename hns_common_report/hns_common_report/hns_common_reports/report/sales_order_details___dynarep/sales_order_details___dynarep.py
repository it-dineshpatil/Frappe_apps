# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt

# import frappe
#=========================
# 09 Jun 26
# View base implemented
# 04 Apr 26
# Company filter added
# 09 Dec 25
# external doctype join function added
# ver 07 dec 24
# fields updated for null value bug
# ver 25 oct 24 akb
#=========================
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

	mreport_name= 'Sales Order Details - DynaRep'

	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None

	mfilt_doc_type ='Sales Order' if filters.filt_doc_type == None else filters.filt_doc_type
	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat

	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice

	mfilt_customer = '' if filters.filt_customer == None else filters.filt_customer
	mfilt_customer = ", ".join([f"'{code}'" for code in mfilt_customer])
	where_customer =  f" and  x.customer IN ({mfilt_customer})" if mfilt_customer else ""

	mfilt_expense_account = '' if filters.filt_expense_account == None else filters.filt_expense_account
	mfilt_expense_account = ", ".join([f"'{code}'" for code in mfilt_expense_account])
	where_expense_account =  f" and  x.expense_account IN ({mfilt_expense_account})" if mfilt_expense_account else ""

	mfilt_custom_hns_dim_account = '' if filters.filt_custom_hns_dim_account == None else filters.filt_custom_hns_dim_account
	mfilt_custom_hns_dim_account = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_account])
	where_hns_dim_account =  f" and  a.custom_hns_dim_account IN ({mfilt_custom_hns_dim_account})" if mfilt_custom_hns_dim_account else ""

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


	#mfilt_transporter = '' if filters.filt_transporter == None else filters.filt_transporter
	#mfilt_transporter = ", ".join([f"'{code}'" for code in mfilt_transporter])
	#where_transporter =  f" and  x.transporter IN ({mfilt_transporter})" if mfilt_transporter else ""


	mfilt_is_return = 0 if filters.filt_is_return == None else filters.filt_is_return
	where_is_return = f" and x.is_return = {mfilt_is_return} " if mfilt_is_return else ""

	mfilt_filt_is_debit_note = 0 if filters.filt_is_debit_note == None else filters.filt_is_debit_note
	where_is_debit_note = f" and x.is_debit_note = {mfilt_filt_is_debit_note} " if mfilt_filt_is_debit_note else ""

	mfilt_is_reverse_charge = 0 if filters.filt_is_reverse_charge == None else filters.filt_is_reverse_charge
	where_reverse_charge = f" and x.is_reverse_charge = {mfilt_is_reverse_charge} " if mfilt_is_reverse_charge else ""

	mfilt_is_export_with_gst = 0 if filters.filt_is_export_with_gst == None else filters.filt_is_export_with_gst
	where_is_export_with_gst = f" and x.is_export_with_gst = {mfilt_is_export_with_gst} " if mfilt_is_export_with_gst else ""

	mfilt_doc_status = '' if filters.filt_doc_status == None else filters.filt_doc_status
	if mfilt_doc_status == 'Submitted + Draft' :
		where_status = f" and x.docstatus in (0,1) " if mfilt_doc_status else ""
	elif mfilt_doc_status == 'Only Submitted' :
		where_status = f" and x.docstatus in (1) " if mfilt_doc_status else ""
	else :
		where_status = f" and x.status='{mfilt_doc_status}' " if mfilt_doc_status else ""


	mfilt_custom_tds_base = '' if filters.filt_custom_tds_base == None else filters.filt_custom_tds_base
	where_tds_base = f" and x.tds_base = '{mfilt_custom_tds_base}' " if mfilt_custom_tds_base else ""

	mcompany = '' if filters.company == None else filters.company
	where_company = f" and x.company = '{mcompany}'  " if mcompany else ""

	where_other = where_customer+  where_hns_dim_account+ where_hns_dim_employee+ where_hns_dim_premise+ \
				where_hns_dim_vehicle+ where_hns_dim_department+ where_expense_account+ where_item+     \
				where_is_return+ where_is_debit_note+ where_reverse_charge+ where_status + where_company

	###rappe.msgprint(msg=f"data-16 = {where_other}",title='debug' )
					
	where_date =  f" and Transaction_Date>= '{mfilt_fdat}' and Transaction_Date <='{mfilt_tdat}' " if mfilt_fdat else ""

	###mfilt_employee = ", ".join([f"'{code}'" for code in mfilt_employee])
	###where_employee =  f" and  x.employee IN ({mfilt_employee})" if mfilt_employee else ""




	sql_report_data = None


	sql_report_data =f"select * "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
     						f" from HnsView_sales_order_item_Sales_Order_Details_DynaRep as x " \
						+hns.add_join_table(filters.filt_repo_choice)+ f" \
					where 1=1 "+ where_date+ where_other \
         + hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
			hns.add_custom_filters(report_name,filters)		

	sql_report_data=sql_report_data

	if mfilt_doc_type ==  "Sales Order" :        
		sql_data = sql_report_data+ ' order by x.transaction_date,x.name'

	#frappe.msgprint(msg=f"data-104 = {sql_data}",title='debug' )
	det_report_data = frappe.db.sql(sql_data, as_dict=True);

	hns.show_report_query(report_name,sql_data) 
 
	report_data = det_report_data
	col_string = []
	col_string = hns.set_df_column("Transaction_Date","Posting Date","Data",'left',100)
	col_string = col_string+hns.set_df_column("customer","Customer Code","Link",'left',150,0,"Customer",0)
	col_string = col_string+hns.set_df_column("customer_name","Customer Name","Data",'left',250)
	col_string = col_string+hns.set_df_column("item_code","Item","Link",'left',150,0,"Item",0)
	col_string = col_string+hns.set_df_column("item_name","Item Name","Data",'left',250)
	col_string = col_string+hns.set_df_column("qty","Qty","Float",'right',50)
	col_string = col_string+hns.set_df_column("uom","Uom","Data",'left',75)
	col_string = col_string+hns.set_df_column("rate","Rate","Float",'right',75)
	col_string = col_string+hns.set_df_column("amount","Amount","Float",'left',120,2)
	col_string = col_string+hns.set_df_column("idx","Sl No.Item","Int",'left',50)
	col_string = col_string+hns.set_df_column("name","Doc.No.","Link",'left',130,0,"Sales Order")


	col_string = col_string+hns.set_df_column("description","Description","Data",'left',200,0,"",0)
	col_string = col_string+hns.set_df_column("is_free_item","Free Item(Y/N)","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("igst_rate","IGST Rate","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("igst_amount","IGST Amt.","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("cgst_rate","CGST Rate","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("cgst_amount","CGST Amt.","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("sgst_rate","SGST Rate","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("sgst_amount","SGST Amt.","Data",'left',75,0,"",0)

	col_string = col_string+hns.set_df_column("order_type","Ordet Type","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("delivery_date","Delivery Dt.","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("po_no","PO No.","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("tax_category","Tax Cat","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("shipping_rule","Shipping Rule","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("incoterm","Incoterm","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("taxes_and_charges","Taxes/Charges","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("total_taxes_and_charges","Total Taxes/Charges","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("additional_discount_percentage","Add. Discount%","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("discount_amount","Discount Amt.","Float",'right',75,0,"",0)
	col_string = col_string+hns.set_df_column("payment_terms_template","Payment Terms","Data",'left',200,0,"",0)
	col_string = col_string+hns.set_df_column("is_internal_customer","Internal Customer Indicator","Data",'left',75,0,"",0)


	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')



	result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
	return result
	
			







