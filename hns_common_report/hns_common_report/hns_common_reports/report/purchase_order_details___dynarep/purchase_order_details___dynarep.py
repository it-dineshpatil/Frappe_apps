# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 04 Aep 26
# View added
# 04 Apr 26
# company filter implemented
# 09 Dec 25
# external doctype join function added
# ver 06 dec 24
# fields updated for null value bug
# ver 24 oct 24 akb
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

	mreport_name= 'Purchase Order Details - DynaRep'
	report_name= mreport_name

	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None

	mfilt_doc_type ='Purchase Order' if filters.filt_doc_type == None else filters.filt_doc_type
	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat

	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice


	mfilt_supplier = '' if filters.filt_supplier == None else filters.filt_supplier
	mfilt_supplier = ", ".join([f"'{code}'" for code in mfilt_supplier])
	where_supplier =  f" and  supplier IN ({mfilt_supplier})" if mfilt_supplier else ""

	mfilt_expense_account = '' if filters.filt_expense_account == None else filters.filt_expense_account
	mfilt_expense_account = ", ".join([f"'{code}'" for code in mfilt_expense_account])
	where_expense_account =  f" and  expense_account IN ({mfilt_expense_account})" if mfilt_expense_account else ""

	mfilt_custom_hns_dim_account = '' if filters.filt_custom_hns_dim_account == None else filters.filt_custom_hns_dim_account
	mfilt_custom_hns_dim_account = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_account])
	where_hns_dim_account =  f" and  custom_hns_dim_account IN ({mfilt_custom_hns_dim_account})" if mfilt_custom_hns_dim_account else ""

	mfilt_custom_hns_dim_employee = '' if filters.filt_custom_hns_dim_employee == None else filters.filt_custom_hns_dim_employee
	mfilt_custom_hns_dim_employee = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_employee])
	where_hns_dim_employee =  f" and  custom_hns_dim_employee IN ({mfilt_custom_hns_dim_employee})" if mfilt_custom_hns_dim_employee else ""

	mfilt_custom_hns_dim_premise = '' if filters.filt_custom_hns_dim_premise == None else filters.filt_custom_hns_dim_premise
	mfilt_custom_hns_dim_premise = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_premise])
	where_hns_dim_premise =  f" and  custom_hns_dim_premise IN ({mfilt_custom_hns_dim_premise}) " if mfilt_custom_hns_dim_premise else ""

	mfilt_custom_hns_dim_vehicle = '' if filters.filt_custom_hns_dim_vehicle == None else filters.filt_custom_hns_dim_vehicle
	mfilt_custom_hns_dim_vehicle = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_vehicle])
	where_hns_dim_vehicle =  f" and  custom_hns_dim_vehicle IN ({mfilt_custom_hns_dim_vehicle})" if mfilt_custom_hns_dim_vehicle else ""

	mfilt_custom_hns_dim_department = '' if filters.filt_custom_hns_dim_department == None else filters.filt_custom_hns_dim_department
	mfilt_custom_hns_dim_department = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_department])
	where_hns_dim_department =  f" and  custom_hns_dim_department IN ({mfilt_custom_hns_dim_department})" if mfilt_custom_hns_dim_department else ""

	mfilt_item = '' if filters.filt_item == None else filters.filt_item
	mfilt_item = ", ".join([f"'{code}'" for code in mfilt_item])
	where_item =  f" and item_code IN ({mfilt_item}) " if mfilt_item else ""

	mfilt_custom_hns_dim_sales_order = '' if filters.filt_custom_hns_dim_sales_order == None else filters.filt_custom_hns_dim_sales_order
	mfilt_custom_hns_dim_sales_order = ", ".join([f"'{code}'" for code in mfilt_custom_hns_dim_sales_order])
	where_hns_dim_sales_order =  f" and  custom_hns_dim_sales_order IN ({mfilt_custom_hns_dim_sales_order})" if mfilt_custom_hns_dim_sales_order else ""

	#mfilt_transporter = '' if filters.filt_transporter == None else filters.filt_transporter
	#mfilt_transporter = ", ".join([f"'{code}'" for code in mfilt_transporter])
	#where_transporter =  f" and  a.transporter IN ({mfilt_transporter})" if mfilt_transporter else ""


	mfilt_is_return = 0 if filters.filt_is_return == None else filters.filt_is_return
	where_is_return = f" and is_return = {mfilt_is_return} " if mfilt_is_return else ""

	mfilt_filt_is_debit_note = 0 if filters.filt_is_debit_note == None else filters.filt_is_debit_note
	where_is_debit_note = f" and is_debit_note = {mfilt_filt_is_debit_note} " if mfilt_filt_is_debit_note else ""

	mfilt_is_reverse_charge = 0 if filters.filt_is_reverse_charge == None else filters.filt_is_reverse_charge
	where_reverse_charge = f" and is_reverse_charge = {mfilt_is_reverse_charge} " if mfilt_is_reverse_charge else ""

	mfilt_is_export_with_gst = 0 if filters.filt_is_export_with_gst == None else filters.filt_is_export_with_gst
	where_is_export_with_gst = f" and is_export_with_gst = {mfilt_is_export_with_gst} " if mfilt_is_export_with_gst else ""

	mfilt_doc_status = '' if filters.filt_doc_status == None else filters.filt_doc_status
	if mfilt_doc_status == 'Submitted + Draft' :
		where_status = f" and docstatus in (0,1) " if mfilt_doc_status else ""
	elif mfilt_doc_status == 'Only Submitted' :
		where_status = f" and docstatus in (1) " if mfilt_doc_status else ""
	else :
		where_status = f" and status='{mfilt_doc_status}' " if mfilt_doc_status else ""


	mfilt_custom_tds_base = '' if filters.filt_custom_tds_base == None else filters.filt_custom_tds_base
	where_tds_base = f" and tds_base = '{mfilt_custom_tds_base}' " if mfilt_custom_tds_base else ""

	mcompany = '' if filters.company == None else filters.company
	where_company = f" and company = '{mcompany}'  " if mcompany else ""

	where_other = where_supplier+  where_hns_dim_account+ where_hns_dim_employee+ where_hns_dim_premise+ \
				where_hns_dim_vehicle+ where_hns_dim_department+ where_expense_account+ where_item+     \
				where_is_return+ where_is_debit_note+ where_reverse_charge+ where_hns_dim_sales_order+  where_status+ where_company

	###rappe.msgprint(msg=f"data-16 = {where_other}",title='debug' )
					
	where_date =  f" and  Transaction_Date >= '{mfilt_fdat}' and Transaction_Date <='{mfilt_tdat}' " if mfilt_fdat else ""

	###mfilt_employee = ", ".join([f"'{code}'" for code in mfilt_employee])
	###where_employee =  f" and  a.employee IN ({mfilt_employee})" if mfilt_employee else ""


	# ... (previous code remains unchanged)

	#========================== START PERFORMANCE LOG 
	# log_report_header = report_name
	# mfilt_user = '' if filters.filt_user == None else filters.filt_user
	# msession_id = frappe.utils.nowtime()[0:5]
	# muser_name = frappe.session.user
	# #where_cond = user_cond+except_cond
	# mstart_time = frappe.utils.now()
	# log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": mfilt_repo_choice,\
	# 										"session_milestone":"00-Start","remark":"period dates thru api","filter_condition":"",\
	# 										"session_id":msession_id,"user_name":muser_name})
	# log_data.insert()
	# frappe.db.commit() 
	#========================== END  PERFORMANCE LOG 


	sql_report_data = None


	# sql_report_data =f" select date_format(b.Transaction_Date,'%d-%b-%y') Transaction_Date,b.supplier,b.supplier_name, \
	# 					ifnull(a.item_code,'') item_code,ifnull(a.item_name,'') item_name,ifnull(a.qty,0) qty,ifnull(a.uom,'') uom, \
	# 					ifnull(a.rate,0) rate,ifnull(a.amount,0) amount,ifnull(a.idx,0) idx,b.name, \
	# 				is_free_item,igst_rate,igst_amount,cgst_rate,cgst_amount,sgst_rate,sgst_amount,cess_rate,cess_amount \
	# 				,date_format(b.schedule_date,'%d-%b-%y') schedule_date,\
	# 				(case when b.apply_tds=0 then 'No' else 'Yes' end) apply_tds ,\
	# 				(case when b.is_subcontracted=0 then 'No' else 'Yes' end) is_subcontracted,ifnull(b.currency,'') currency,\
	# 				ifnull(b.tax_category,'') tax_category,ifnull(b.taxes_and_charges,'') taxes_and_charges,ifnull(b.shipping_rule,'') shipping_rule, \
	# 				ifnull(b.incoterm,'') incoterm,(case when a.idx = 1 then ifnull(b.additional_discount_percentage,0) else 0 end) additional_discount_percentage,\
	# 				(case when a.idx=1 then b.discount_amount else 0 end) discount_amount, \
	# 				ifnull(b.place_of_supply,'') place_of_supply,ifnull(b.payment_terms_template,'') payment_terms_template, \
	# 				ifnull(b.tc_name,'') tc_name,ifnull(terms,'') terms, b.is_internal_supplier, \
	# 				ifnull(a.item_tax_template,''),a.is_free_item,a.igst_rate,a.igst_amount,a.cgst_rate,\
	# 				a.cgst_amount,a.sgst_rate,a.sgst_amount\
	# 				"+hns.set_additional_fields(filters.filt_repo_choice,report_name)+"    \
	# 				from `tabPurchase Order Item` a left join `tabPurchase Order` b on b.name=a.parent "\
    #                 +hns.add_join_table(filters.filt_repo_choice,report_name)+ f" \
	# 				where 1=1 "+ where_date+ where_other +  hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
	# 				hns.add_custom_filters(report_name,filters)

	sql_report_data = f" select x.* "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
            			f" from HnsView_purchase_order_Purchase_Order_Details_DynaRep x where 1=1 "\
						+ where_date+ where_other + hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
							hns.add_custom_filters(report_name,filters) 
 
	sql_report_data=sql_report_data


	###frappe.msgprint(msg=f"data-104 = {sql_report_data}",title='debug' )

	if mfilt_doc_type ==  "Purchase Order" :        
		sql_data = sql_report_data+ ' order by transaction_date,name'

	###	frappe.msgprint(msg=f"data-104 = {sql_data}",title='debug' )
 
	det_report_data = frappe.db.sql(sql_data, as_dict=True)

	hns.show_report_query(report_name,sql_data)
	report_data = det_report_data
	col_string = []
	col_string = hns.set_df_column("Transaction_Date","Posting Date","Data",'left',100)
	col_string = col_string+hns.set_df_column("supplier","Supplier Code","Link",'left',150,0,"Supplier",0)
	col_string = col_string+hns.set_df_column("supplier_name","Supplier Name","Data",'left',200)
	col_string = col_string+hns.set_df_column("item_code","Item Code","Link",'left',150,0,"Item",0)
	col_string = col_string+hns.set_df_column("item_name","Item Name","Data",'left',150)
	col_string = col_string+hns.set_df_column("qty","Qty","Float",'right',50)
	col_string = col_string+hns.set_df_column("uom","Uom","Data",'left',75)
	col_string = col_string+hns.set_df_column("rate","Rate","Float",'right',75)
	col_string = col_string+hns.set_df_column("amount","Amount","Float",'left',150,2)
	col_string = col_string+hns.set_df_column("idx","Item Sl No.","Int",'left',50)
	col_string = col_string+hns.set_df_column("name","Doc.No.","Link",'left',150,0,"Purchase Order")

	col_string = col_string+hns.set_df_column("item_tax_template","Item Tax","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("is_free_item","Free Item","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("igst_rate","IGST Rate","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("igst_amount","IGST Amt","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("cgst_rate","CGST Rate","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("cgst_amount","CGST Amt","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("sgst_rate","SGST Rate","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("sgst_amount","SGST Amt","Data",'left',100,0,"",0)

	col_string = col_string+hns.set_df_column("expense_account","Expense Account","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("sales_order","Sales Order","Data",'left',100,0,"",0)
	col_string = col_string+hns.set_df_column("sales_order_packed_item","SO Packed Item","Data",'left',100,0,"",0)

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
	# hns.gen_default_report_choice(col_string,mreport_name,"Date Wise Purchase Order")

	# #para = hns.get_report_col_list(report_data,mreport_name,filters.filt_repo_choice)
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
		# 													"session_milestone":"99-End","remark":"period dates thru api","filter_condition":mfilt_period,\
		# 													"session_id":msession_id,"user_name":muser_name,"time_secs":mtime_in_seconds})
		# log_data.insert()
		# frappe.db.commit() 
		#------------    	

	# 	return data		
	# else :
	# 	frappe.msgprint(msg=f" <b>****</b> = Default Report Choice Generation...<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...",title='Alert...!!! ' ) 
			

