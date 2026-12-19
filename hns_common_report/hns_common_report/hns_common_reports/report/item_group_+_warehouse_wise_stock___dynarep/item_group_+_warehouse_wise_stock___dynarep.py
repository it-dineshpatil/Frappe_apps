# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt
 
# import frappe
#======================================
# ver 26 Jun 26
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
	report_header = 'Item Group + Warehouse Wise Stock - DynaRep'
	mreport_name ='Item Group + Warehouse Wise Stock - DynaRep'
	report_name = mreport_name
	chart = None
	report_card_summary = None

	mfilt_repo_type = filters.filt_repo_type
	mfilt_period = filters.filt_period
	mfilt_fdat = filters.from_date
	mfilt_tdat = filters.to_date
	mfilt_company = filters.company
	mfilt_warehouse = filters.warehouse
	mfilt_itemgroup = filters.item_group


	if mfilt_fdat and mfilt_tdat and mfilt_tdat >= mfilt_fdat :

		mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
		if mrep_choi :
			mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
		else :
			mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice

		todatefilter =  f" and  t1.posting_date  <= '{mfilt_tdat}'" if mfilt_tdat else ""
		
		where_company = f""
		if mfilt_company :
			where_company =  f" and  x.company = '{mfilt_company}'" if mfilt_company else ""
		
		warehousefilter = f""
		if mfilt_warehouse :
			warehouse = ", ".join([f"'{code}'" for code in mfilt_warehouse])
			warehousefilter =  f" and  x.warehouse IN ({warehouse})" if mfilt_warehouse else ""
		
		itemgrpfiter = f""
		if mfilt_itemgroup :
			itemgrp = ", ".join([f"'{code}'" for code in mfilt_itemgroup])
			itemgrpfiter =  f" and  x.item_group IN ({itemgrp})" if mfilt_itemgroup else ""
		
		
		sql = None 
		sql = " select * "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
     						f" from HnsView_stock_ledger_entry_Warehouse_Wise_Stock_DynaRep x \
					Where 1=1 " + warehousefilter + itemgrpfiter + where_company \
					+ hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
						hns.add_custom_filters(report_name,filters)       
         			# f" Group by item_group, warehouse \
					# Having sum(qty) !=0 "
		det_report_data = frappe.db.sql(sql, as_dict=True);
		##frappe.msgprint(f"{sql}")
		
		
		
		report_data = det_report_data
		col_string = []
		col_string = hns.set_df_column("warehouse","Warehouse","Link",'left',200,0,'Warehouse')
		col_string = col_string+hns.set_df_column("item_group","Item Group","Link",'left',200,0,'Hns Item Category')
		col_string = col_string+hns.set_df_column("qty","Qty","Float",'right',110)

		hns.show_report_query(report_name,sql) 

		result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
		return result








		# hns.gen_default_report_choice(col_string,"Item Group+ Warehouse Wise Stock - DynaRep Dom Tex Trade","Register Report")
		
		# para = hns.get_report_col_list(report_data,"Item Group+ Warehouse Wise Stock - DynaRep Dom Tex Trade",mfilt_repo_choice)
		# log(para[0])
		# log(para[1])
		# log(para[2])
		# log(para[3])
		# ##frappe.msgprint(f"{para[2]}")    
		# ar = hns.gen_pivot_report(report_data,pivot_args = para[3],display_col_list=para[2])
		# log(ar)
		# data = ar[0],ar[1]  
			

