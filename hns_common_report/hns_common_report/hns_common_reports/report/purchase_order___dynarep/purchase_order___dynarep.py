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

	mreport_name = 'Purchase Order - DynaRep'
	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = 'Purchase Order - DynaRep'
	chart = None
	report_card_summary = None

	mfilt_doc_type ='' if filters.filt_doc_type == None else filters.filt_doc_type
	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat
 
	mfilt_company = '' if  filters.company== None else filters.company
	where_company = f" and x.company = '{mfilt_company}' " if mfilt_company else ""  

	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice


	mfilt_supplier = '' if filters.filt_supplier == None else filters.filt_supplier
	mfilt_supplier = ", ".join([f"'{code}'" for code in mfilt_supplier])
	where_supplier =  f" and  x.supplier IN ({mfilt_supplier})" if mfilt_supplier else ""

	mfilt_credit_to = '' if filters.filt_credit_to == None else filters.filt_credit_to
	mfilt_credit_to = ", ".join([f"'{code}'" for code in mfilt_credit_to])
	where_credit_to =  f" and  x.credit_to IN ({mfilt_credit_to})" if mfilt_credit_to else ""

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

	mfilt_custom_hns_dim_sales_order = '' if filters.filt_custom_hns_dim_sales_order == None else filters.filt_custom_hns_dim_sales_order
	mfilt_custom_hns_dim_sales_order = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_sales_order])
	where_hns_dim_sales_order =  f" and  x.custom_hns_dim_sales_order IN ({mfilt_custom_hns_dim_sales_order})" if mfilt_custom_hns_dim_sales_order else ""


	mfilt_taxes_and_charges = '' if filters.filt_taxes_and_charges == None else filters.filt_taxes_and_charges
	mfilt_taxes_and_charges = ", ".join([f"'{code}'" for code in mfilt_taxes_and_charges])
	where_taxes_and_charges =  f" and  x.taxes_and_charges IN ({mfilt_taxes_and_charges})" if mfilt_taxes_and_charges else ""

	mfilt_transporter = '' if filters.filt_transporter == None else filters.filt_transporter
	mfilt_transporter = ", ".join([f"'{code}'" for code in mfilt_transporter])
	where_transporter =  f" and  x.transporter IN ({mfilt_transporter})" if mfilt_transporter else ""


	#mfilt_is_return = 0 if filters.filt_is_return == None else filters.filt_is_return
	#where_is_return = f" and x.status = {mfilt_is_return} " if mfilt_is_return else ""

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

	mfilt_e_waybill_status = '' if filters.filt_e_waybill_status == None else filters.filt_e_waybill_status
	where_e_waybill_status = f" and x.e_waybill_status = '{mfilt_e_waybill_status}' " if mfilt_e_waybill_status else ""

	mfilt_custom_tds_base = '' if filters.filt_custom_tds_base == None else filters.filt_custom_tds_base
	where_tds_base = f" and x.tds_base = '{mfilt_custom_tds_base}' " if mfilt_custom_tds_base else ""

	where_other = where_supplier+ where_credit_to+ where_hns_dim_account+ where_hns_dim_employee+ where_hns_dim_premise+ \
				where_hns_dim_vehicle+ where_hns_dim_department+ where_hns_dim_sales_order+ where_taxes_and_charges+ where_transporter+ \
				where_reverse_charge+ where_is_export_with_gst+ where_status+ \
				where_e_waybill_status+ where_tds_base + where_company

	###rappe.msgprint(msg=f"data-16 = {where_other}",title='debug' )
					
	where_date =  f" and  STR_TO_DATE(x.transaction_date, '%d-%b-%y') >= '{mfilt_fdat}' and STR_TO_DATE(x.transaction_date, '%d-%b-%y') <='{mfilt_tdat}' " if mfilt_fdat else ""

	###mfilt_employee = ", ".join([f"'{code}'" for code in mfilt_employee])
	###where_employee =  f" and  a.employee IN ({mfilt_employee})" if mfilt_employee else ""


	sql_report_data = None

	sql_report_data =f" select * "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
     						f" from HnsView_purchase_order_Purchase_Order_DynaRep x" \
						+hns.add_join_table(filters.filt_repo_choice)+ f" \
					where 1=1 "+ where_date+ where_other + hns.set_preset_filters(filters.filt_repo_choice) + hns.add_custom_filters(report_name,filters)
						
	sql_report_data=sql_report_data



	if mfilt_doc_type ==  "Purchase Order" :        
		sql_data = sql_report_data+ ' order by x.transaction_date,x.name'

	#frappe.msgprint(msg=f"data-104 = {sql_report_data}",title='debug' )

		
	det_report_data = frappe.db.sql(sql_data, as_dict=True);
	
	hns.show_report_query(report_name,sql_data) 


	report_data = det_report_data
	col_string = []
	col_string = hns.set_df_column("transaction_date","Date","Data",'left',100)
	col_string = col_string+hns.set_df_column("supplier","Supplier","Link",'left',100,0,"Supplier",0)
	col_string = col_string+hns.set_df_column("supplier_name","Supplier Name","Data",'left',150)
	col_string = col_string+hns.set_df_column("total_qty","Qty Total","Float",'right',80,2)
	col_string = col_string+hns.set_df_column("total","Amt.Total","Float",'right',120,2)
	col_string = col_string+hns.set_df_column("grand_total","Grand Total","Float",'right',130,2)
	col_string = col_string+hns.set_df_column("name","Doc.No.","Link",'left',100,0,"Purchase Order")


	col_string = col_string+hns.set_df_column("schedule_date","Schedule Date","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("apply_tds","TDS Apply","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("is_subcontracted","Is SubContracted","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("currency","Currency","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("tax_category","Tax Category","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("taxes_and_charges","Taxes/Charges","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("shipping_rule","Shipping Rule","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("incoterm","Incoterm","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("additional_discount_percentage","Disc.%(Additional)","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("discount_amount","Discount Amt.","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("place_of_supply","Place of Suppliysupply","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("payment_terms_template","Payment Terms","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("tc_name","TC","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("terms","Terms","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("is_internal_supplier","Internal Supplier","Data",'left',100,0,"",0)


	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1

	result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
	return result
	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1

	# hns.gen_default_report_choice(col_string,mreport_name,"Date Wise Purchase Order")

	#para = hns.get_report_col_list(report_data,mreport_name,filters.filt_repo_choice)
	# para = hns.get_report_col_list(report_data,mreport_name,mfilt_repo_choice)

             
	#**************************
	#Report Choice Flow control
	#**************************
	# if mfilt_repo_choice :
	# #---
	# 	if frappe.db.exists("Hns Report Choice Details",{"report_name": mreport_name,"variant": filters.filt_repo_choice,"report_mode":"Pivot"}):
	# 		report_data = hns.gen_pivot_report(report_data,pivot_args = para[3],display_col_list=para[2])			
	# 		data = report_data[0],report_data[1]
	# 	else:

	# 		report_data = hns.hns_report_grp_subgrp(para[0],para[1],"","",True)
	# 		data = para[2],report_data  
	#---	

		#------------ START PERFORMANCE LOG : at Bottom
		# mfilt_period = mfilt_fdat + ' to ' + mfilt_tdat
		# mend_time = frappe.utils.now()
		# mtime_in_seconds = frappe.utils.time_diff_in_seconds(mend_time,mstart_time)
		# log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": mfilt_repo_choice,\
		# 														"session_milestone":"99-End","remark":"period dates thru api","filter_condition":mfilt_period,\
		# 														"session_id":msession_id,"user_name":muser_name,"time_secs":mtime_in_seconds})
		# log_data.insert()
		# frappe.db.commit() 
		#------------     	
		
	# 	return data

	# else :
	# 	frappe.msgprint(msg=f" <b>****</b> = Default Report Choice Generation...<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...",title='Alert...!!! ' ) 
			

			
