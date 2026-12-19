# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 04 Aep 26
# View added
# 04 Apr 26
# Company filter implemented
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
#from frappe.boot import get_bootinfo

def execute(filters=None):

	mreport_name = 'Sales Invoice - DynaRep'
	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = 'Sales Invoice - DynaRep'
	chart = None
	report_card_summary = None

	mfilt_doc_type ='' if filters.filt_doc_type == None else filters.filt_doc_type
	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat
	mfilt_company = '' if filters.company == None else filters.company
 
	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice

	mfilt_customer = '' if filters.filt_customer == None else filters.filt_customer
	mfilt_customer = ", ".join([f"'{code}'" for code in mfilt_customer])
	where_customer =  f" and  customer IN ({mfilt_customer})" if mfilt_customer else ""

	mfilt_debit_to = '' if filters.filt_debit_to == None else filters.filt_debit_to
	mfilt_debit_to = ", ".join([f"'{code}'" for code in mfilt_debit_to])
	where_debit_to =  f" and  debit_to IN ({mfilt_debit_to})" if mfilt_debit_to else ""

	mfilt_custom_hns_dim_account = '' if filters.filt_custom_hns_dim_account == None else filters.filt_custom_hns_dim_account
	mfilt_custom_hns_dim_account = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_account])
	where_hns_dim_account =  f" and  ext.custom_hns_dim_account IN ({mfilt_custom_hns_dim_account})" if mfilt_custom_hns_dim_account else ""

	mfilt_custom_hns_dim_employee = '' if filters.filt_custom_hns_dim_employee == None else filters.filt_custom_hns_dim_employee
	mfilt_custom_hns_dim_employee = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_employee])
	where_hns_dim_employee =  f" and  ext.custom_hns_dim_employee IN ({mfilt_custom_hns_dim_employee})" if mfilt_custom_hns_dim_employee else ""

	mfilt_custom_hns_dim_premise = '' if filters.filt_custom_hns_dim_premise == None else filters.filt_custom_hns_dim_premise
	mfilt_custom_hns_dim_premise = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_premise])
	where_hns_dim_premise =  f" and  ext.custom_hns_dim_premise IN ({mfilt_custom_hns_dim_premise}) " if mfilt_custom_hns_dim_premise else ""

	mfilt_custom_hns_dim_vehicle = '' if filters.filt_custom_hns_dim_vehicle == None else filters.filt_custom_hns_dim_vehicle
	mfilt_custom_hns_dim_vehicle = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_vehicle])
	where_hns_dim_vehicle =  f" and  ext.custom_hns_dim_vehicle IN ({mfilt_custom_hns_dim_vehicle})" if mfilt_custom_hns_dim_vehicle else ""

	mfilt_custom_hns_dim_department = '' if filters.filt_custom_hns_dim_department == None else filters.filt_custom_hns_dim_department
	mfilt_custom_hns_dim_department = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_department])
	where_hns_dim_department =  f" and  ext.custom_hns_dim_department IN ({mfilt_custom_hns_dim_department})" if mfilt_custom_hns_dim_department else ""

	mfilt_custom_hns_dim_sales_order = '' if filters.filt_custom_hns_dim_sales_order == None else filters.filt_custom_hns_dim_sales_order
	mfilt_custom_hns_dim_sales_order = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_sales_order])
	where_hns_dim_sales_order =  f" and  custom_hns_dim_sales_order IN ({mfilt_custom_hns_dim_sales_order})" if mfilt_custom_hns_dim_sales_order else ""


	mfilt_taxes_and_charges = '' if filters.filt_taxes_and_charges == None else filters.filt_taxes_and_charges
	mfilt_taxes_and_charges = ", ".join([f"'{code}'" for code in mfilt_taxes_and_charges])
	where_taxes_and_charges =  f" and  taxes_and_charges IN ({mfilt_taxes_and_charges})" if mfilt_taxes_and_charges else ""

	mfilt_transporter = '' if filters.filt_transporter == None else filters.filt_transporter
	mfilt_transporter = ", ".join([f"'{code}'" for code in mfilt_transporter])
	where_transporter =  f" and  transporter IN ({mfilt_transporter})" if mfilt_transporter else ""


	mfilt_is_return = 0 if filters.filt_is_return == None else filters.filt_is_return
	where_is_return = f" and is_return = {mfilt_is_return} " if mfilt_is_return else ""

	mfilt_filt_is_debit_note = 0 if filters.filt_is_debit_note == None else filters.filt_is_debit_note
	where_is_debit_note = f" and is_debit_note = {mfilt_filt_is_debit_note} " if mfilt_filt_is_debit_note else ""

	mfilt_is_reverse_charge = 0 if filters.filt_is_reverse_charge == None else filters.filt_is_reverse_charge
	where_reverse_charge = f" and is_reverse_charge = {mfilt_is_reverse_charge} " if mfilt_is_reverse_charge else ""

	mfilt_is_export_with_gst = 0 if filters.filt_is_export_with_gst == None else filters.filt_is_export_with_gst
	where_is_export_with_gst = f" and is_export_with_gst = {mfilt_is_export_with_gst} " if mfilt_is_export_with_gst else ""

	mfilt_status = '' if filters.filt_status == None else filters.filt_status
	where_status = f" and status = '{mfilt_status}' " if mfilt_status else ""

	mfilt_e_waybill_status = '' if filters.filt_e_waybill_status == None else filters.filt_e_waybill_status
	where_e_waybill_status = f" and e_waybill_status = '{mfilt_e_waybill_status}' " if mfilt_e_waybill_status else ""

	mfilt_is_opening = '' if filters.filt_is_opening == None else filters.filt_is_opening
	where_is_opening = f" and is_opening = '{mfilt_is_opening}' " if mfilt_is_opening else ""

	mfilt_doc_status = 'Submitted + Draft' if filters.filt_doc_status == None else filters.filt_doc_status
	if mfilt_doc_status == 'Submitted + Draft' :
		where_status = f" and docstatus in (0,1) " if mfilt_doc_status else ""
	if mfilt_doc_status == 'Only Submitted' :
		where_status = f" and docstatus in (1) " if mfilt_doc_status else ""
	if mfilt_doc_status == 'Cancelled' :
		where_status = f" and docstatus in (2) " if mfilt_doc_status else ""

	mfilt_custom_tds_base = '' if filters.filt_custom_tds_base == None else filters.filt_custom_tds_base
	where_tds_base = f" and is_opening = '{mfilt_custom_tds_base}' " if mfilt_custom_tds_base else ""

	mcompany = '' if filters.company == None else filters.company
	where_company = f" and company = '{mcompany}'  " if mcompany else ""

	where_other = where_customer+ where_debit_to+ where_hns_dim_account+ where_hns_dim_employee+ where_hns_dim_premise+ \
				where_hns_dim_vehicle+ where_hns_dim_department+ where_hns_dim_sales_order+ where_taxes_and_charges+ where_transporter+ \
				where_is_return+ where_is_debit_note+ where_reverse_charge+ where_is_export_with_gst+ where_status+ \
				where_e_waybill_status+ where_is_opening+ where_tds_base + where_company

	###rappe.msgprint(msg=f"data-16 = {where_other}",title='debug' )
					
	where_date =  f" and  posting_date >= '{mfilt_fdat}' and posting_date <='{mfilt_tdat}' and company = '{mfilt_company}' " if mfilt_fdat else ""

	###mfilt_employee = ", ".join([f"'{code}'" for code in mfilt_employee])
	###where_employee =  f" and  a.employee IN ({mfilt_employee})" if mfilt_employee else ""


	# ... (previous code remains unchanged)

	 

	sql_report_data = None

	# sql_report_data =f" select date_format(a.posting_date,'%d-%b-%y') posting_date,a.customer,customer_name,total_qty,total,grand_total,outstanding_amount,a.name, \
    #             ifnull(naming_series,'') naming_series,date_format(ifnull(a.due_date,''),'%d-%b-%y') due_date,ifnull(status,'') status,ifnull(tax_category,'') tax_category,\
    #             ifnull(taxes_and_charges,'') taxes_and_charges,ifnull(shipping_rule,'') shipping_rule,ifnull(incoterm,'') incoterm,total_taxes_and_charges,\
    #             ifnull(contact_person,'') contact_person,ifnull(place_of_supply,'') place_of_supply,ifnull(company_gstin,'') company_gstin,ifnull(payment_terms_template,'') payment_terms_template,ifnull(po_no,'') po_no,ifnull(po_date,'') po_date,ifnull(transporter,'') transporter,\
    #             ifnull(mode_of_transport,'') mode_of_transport,ifnull(gst_transporter_id,'') gst_transporter_id,ifnull(driver_name,'') driver_name,ifnull(driver,'') driver,ifnull(lr_no,'') lr_no,ifnull(vehicle_no,'') vehicle_no,ifnull(lr_date,'') lr_date,ifnull(distance,'') distance \
    #             "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+"    \
    #             from `tabSales Invoice` a \
    #                 left join `tabHns Sales Invoice Ext` ext on a.name = ext.ref_voucher " \
    #                 +hns.add_join_table(filters.filt_repo_choice,report_name)+ f" \
    #             where 1=1 "+ where_date+ where_other + hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
	# 			hns.add_custom_filters(report_name,filters)
                    
	sql_report_data = f" select x.* "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
						f" from HnsView_sales_invoice_Sales_Invoice_DynaRep x where 1=1 "\
							+ where_date+ where_other + hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
								hns.add_custom_filters(report_name,filters) 



	###frappe.msgprint(msg=f"data-104 = {sql_report_data}",title='debug' )

	if mfilt_doc_type ==  "Sales Invoice" :        
		sql_data = sql_report_data+ " and is_opening='No' and is_debit_note=0 and is_return=0 " +' order by posting_date,name,idx'
	if mfilt_doc_type ==  "Sales Debit Note(Rate Adjustment)" :        
		sql_data = sql_report_data+ " and is_opening='No' and is_debit_note=1 and is_return=0  " +' order by posting_date,name,idx' 
	if mfilt_doc_type ==  "Sales Credit Note (Sales Retrn)" :        
		sql_data = sql_report_data+ " and is_opening='No' and is_debit_note=0 and is_return=1  " +' order by posting_date,name,idx' 
	if mfilt_doc_type ==  "Opening Sales Invoice Entry" :        
		sql_data = sql_report_data+ " and is_opening='Yes' " +' order by posting_date,name,idx'

	###	frappe.msgprint(msg=f"data-104 = {sql_data}",title='debug' )		
	det_report_data = frappe.db.sql(sql_data, as_dict=True)

	hns.show_report_query(report_name,sql_data)
	report_data = det_report_data
	col_string = []
	col_string = hns.set_df_column("posting_date","Date","Data",'left',100)
	col_string = col_string+hns.set_df_column("customer","Customer","Link",'left',150,0,"Customer",0)
	col_string = col_string+hns.set_df_column("customer_name","Customer Name","Data",'left',150)
	col_string = col_string+hns.set_df_column("total_qty","Qty Total","Float",'right',80,2)
	col_string = col_string+hns.set_df_column("total","Amt.Total","Float",'right',100,2)
	col_string = col_string+hns.set_df_column("grand_total","Grand Total","Float",'right',130,2)
	col_string = col_string+hns.set_df_column("outstanding_amount","Outstanding Amount","Float",'right',130,2)
	col_string = col_string+hns.set_df_column("name","Doc.No.","Link",'left',100,0,"Sales Invoice")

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
	return result

	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1

	# hns.gen_default_report_choice(col_string,mreport_name,"Date Wise Sales Invoice")

	#para = hns.get_report_col_list(report_data,mreport_name,filters.filt_repo_choice)
	# para = hns.get_report_col_list(report_data,mreport_name,mfilt_repo_choice)

           
	
	# bootinfo = get_bootinfo()
	# frappe.msgprint(msg=f"data-226 = {bootinfo}",title='debug' )
 
 	#**************************
	#Report Choice Flow control
	#**************************
	# if mfilt_repo_choice :
	#---
		# if frappe.db.exists("Hns Report Choice Details",{"report_name": mreport_name,"variant": filters.filt_repo_choice,"report_mode":"Pivot"}):
		# 	report_data = hns.gen_pivot_report(report_data,pivot_args = para[3],display_col_list=para[2])			
		# 	data = report_data[0],report_data[1]
		# else:

		# 	report_data = hns.hns_report_grp_subgrp(para[0],para[1],"","",True)
		# 	data = para[2],report_data  
	#---

   	

	# 	return data
	# else :
	# 	frappe.msgprint(msg=f" <b>****</b> = Default Report Choice Generation...<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...",title='Alert...!!! ' ) 
			







