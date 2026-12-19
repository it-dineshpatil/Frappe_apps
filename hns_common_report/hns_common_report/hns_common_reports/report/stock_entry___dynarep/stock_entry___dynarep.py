# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
#======================================
# ver 11 Jub 26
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

def execute(filters=None):
	mreport_name= 'Stock Entry - DynaRep'	
	report_name = mreport_name
	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None


	mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice
	mcompany = '' if filters.company == None else filters.company
	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat


	mfilt_stock_entry_type = '' if filters.filt_stock_entry_type == None else filters.filt_stock_entry_type
	mfilt_stock_entry_type = ", ".join([f"'{code}'" for code in mfilt_stock_entry_type])
	where_stock_entry_type =  f" and  stock_entry_type IN ({mfilt_stock_entry_type})" if mfilt_stock_entry_type else ""


	mfilt_item_group = '' if filters.filt_item_group == None else filters.filt_item_group
	mfilt_item_group = ", ".join([f"'{code}'" for code in mfilt_item_group])
	where_item_group =  f" and  x.item_group IN ({mfilt_item_group})" if mfilt_item_group else ""

	mfilt_item = '' if filters.filt_item == None else filters.filt_item
	mfilt_item = ", ".join([f"'{code}'" for code in mfilt_item])
	where_item =  f" and  x.item_code IN ({mfilt_item}) " if mfilt_item else ""

	mfilt_sales_order = '' if filters.filt_sales_order == None else filters.filt_sales_order
	mfilt_sales_order = ", ".join([f"'{code}'" for code in mfilt_sales_order])
	where_sales_order =  f" and  custom_hns_dim_sales_order IN ({mfilt_sales_order})" if mfilt_sales_order else ""


	mfilt_from_warehouse = '' if filters.filt_from_warehouse == None else filters.filt_from_warehouse
	mfilt_from_warehouse = ", ".join([f"'{code}'" for code in mfilt_from_warehouse])
	where_from_warehouse =  f" and  x.s_warehouse IN ({mfilt_from_warehouse})" if mfilt_from_warehouse else ""

	mfilt_to_warehouse = '' if filters.filt_to_warehouse == None else filters.filt_to_warehouse
	mfilt_to_warehouse = ", ".join([f"'{code}'" for code in mfilt_to_warehouse])
	where_to_warehouse =  f" and  x.t_warehouse  IN ({mfilt_to_warehouse})" if mfilt_to_warehouse else ""

	mfilt_work_order = '' if filters.filt_work_order == None else filters.filt_work_order
	mfilt_work_order = ", ".join([f"'{code}'" for code in mfilt_work_order])
	where_work_order =  f" and x.work_order IN ({mfilt_work_order})" if mfilt_work_order else ""


	#mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	#if mrep_choi :
	#    mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	#else :
	#    mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice



	where_other = where_item_group + where_item + where_sales_order + where_stock_entry_type + where_from_warehouse + \
				where_to_warehouse + where_work_order
	where_date =  f" and x.company = '{mcompany}' and  posting_date >= '{mfilt_fdat}' and posting_date <='{mfilt_tdat}' " if mfilt_fdat else ""

	###frappe.msgprint(msg=f"data-16 = {where_date}",title='debug' )




	# ... (previous code remains unchanged)


	sql_report_data = None


	sql_report_data =f" select * "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
     						f" from HnsView_stock_entry_Stock_Entry_DynaRep as x " \
							+hns.add_join_table(filters.filt_repo_choice)+ f" \
						where 1=1 "+where_date+ where_other + hns.set_preset_filters(filters.filt_repo_choice) + hns.add_custom_filters(report_name,filters)


	#frappe.msgprint(msg=f"data-104 = {sql_report_data}",title='debug' )

	sql_data = sql_report_data
	det_report_data = frappe.db.sql(sql_data, as_dict=True);



	report_data = det_report_data
	col_string = []

	col_string = hns.set_df_column("voucher_no","Voucher No","Link",'left',150,0,"Stock Entry",1)
	col_string = col_string+hns.set_df_column("voucher_date","Voucher Dt.","Data",'left',175,0,"",1)
	col_string = col_string+hns.set_df_column("item_source_warehouse","From Warehouse","Data",'left',200,0,'',1)
	col_string = col_string+hns.set_df_column("item_target_warehouse","To Warehouse","Data",'left',200,0,'',1)
	col_string = col_string+hns.set_df_column("item_code","Item Code","Link",'left',150,0,"Item",1)
	col_string = col_string+hns.set_df_column("item_name","Item Name","Data",'left',250,0,'',1)
	col_string = col_string+hns.set_df_column("item_group","Item group","Link",'left',150,0,"Item",1)
	col_string = col_string+hns.set_df_column("qty","Quantity","Float",'rite',120,2,'',1)
	col_string = col_string+hns.set_df_column("stock_uom","UOM","Data",'left',150,0,"",1)
	col_string = col_string+hns.set_df_column("basic_rate","Basic Rate","Float",'rite',120,2,'',1)   
	col_string = col_string+hns.set_df_column("basic_amount","Basic Amount","Float",'rite',120,2,'',1)  
	col_string = col_string+hns.set_df_column("remarks","Remarks","Data",'left',200,0,'',1)
	col_string = col_string+hns.set_df_column("serial_no","Serial Nos.","Data",'left',200,2,'',1)
	col_string = col_string+hns.set_df_column("batch_no","Batch Nos.","Data",'left',200,2,'',1)    
	col_string = col_string+hns.set_df_column("work_order","Work Order No.","Link",'left',150,0,"Work Order",0)
	col_string = col_string+hns.set_df_column("stock_entry_type","Entry Type","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("production_item","Item to Produce",'Link','left',200,2,'Item',0)
	col_string = col_string+hns.set_df_column("prod_item_name","Item Name to Produce","Data",'left',250,2,'',0)
	col_string = col_string+hns.set_df_column("bom_no","BOM","Link",'left',250,2,'BOM',0)
	col_string = col_string+hns.set_df_column("valuation_rate","Valuation Rate","Float",'left',120,2,'',0)


		

	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1

	hns.show_report_query(mreport_name,sql_data) 

	result1  = hns.gen_report(report_data,mreport_name,'Material Transfer',col_string)
	result2  = hns.gen_report(report_data,mreport_name,'Material Transfer For Production',col_string)
 
	result  = hns.gen_report(report_data,mreport_name,filters.filt_repo_choice,col_string)
 
	###rappe.msgprint(msg=f"data-000 = {result}",title='debug' )
	
	return result	
