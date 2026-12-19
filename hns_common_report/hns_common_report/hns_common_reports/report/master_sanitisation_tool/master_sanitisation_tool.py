# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 16 jan 26
# Converted to Standard 
# 01 Jun 25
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
	#---AKB
	report_columns = None
	report_data  = None
	report_header = 'Sensitization Tool to Update Master Names'
	chart = None
	report_card_summary = None

	mfilt_action_mode = filters.filt_action_mode
	mdim_field = filters.filt_select_dim
	mfilt_mst_type = filters.filt_mst_type
	mfilt_company = '%' if filters.filt_company == None else filters.filt_company
	#-------------

	#---------
	dim_report_columns=[]
	#-------------
	gen_report_columns=[]
	if mfilt_mst_type == 'Account'   : 
		spl_report_columns=[
			"Account Name:data:250",
			"Account::250"
		]
	if mfilt_mst_type == 'Customer' :
		spl_report_columns=[
			"Customer::200",
			"Customer Name::200"
		]
	if mfilt_mst_type == 'Supplier' :
		spl_report_columns=[
			"Supplier::200",
			"Supplier Name::200"
		]
	#--------------------------------
	#report_columns = dim_report_columns+spl_report_columns+gen_report_columns
	report_columns =  spl_report_columns

	#------------ for detailed report (default) 
	if mfilt_mst_type == 'Account'   : 
		sql_flds = " Select name account, account_name "
		sql_from = " from `tabAccount` p "  
		#sql_where = f" where (account_name like concat('%',chr(39),'%') or name like concat('%',chr(39),'%')) and company like '{mfilt_company}' " 
		sql_where = f" where (LOCATE(chr(39), name)>0 or LOCATE(chr(39), account_name)>0) and company like '{mfilt_company}'  "    
		sql_report_data  = sql_flds+sql_from +sql_where

	elif mfilt_mst_type == 'Customer'   : 
		sql_flds = " name customer, customer_name" 
		sql_from = " from `tabCustomer` p  "  
		#sql_where = f" where (customer_name like concat('%',chr(39),'%') or name like concat('%',chr(39),'%'))   " 
		sql_where = f" where (LOCATE(chr(39), name)>0 or LOCATE(chr(39), customer_name)>0)  "     
		sql_report_data  = "select "+sql_flds+sql_from + sql_where+" order by customer_name "

	elif mfilt_mst_type == 'Supplier'   : 
		sql_flds = " name supplier, supplier_name " 
		sql_from = " from `tabSupplier` p  "  
		#sql_where = f" where (supplier_name like concat('%',chr(39),'%') or name like concat('%',chr(39),'%') ) " 
		sql_where = f" where (LOCATE(chr(39), name)>0 or LOCATE(chr(39), supplier_name)>0)  "  
		sql_report_data  = "select "+sql_flds+sql_from + sql_where+" order by supplier_name "

	#frappe.msgprint(msg=f" sql_report_data = {sql_report_data}   ",title='debug ' ) 
	#-------------------
	report_header = sql_report_data
	report_data = frappe.db.sql(sql_report_data, as_dict=True);
	#--------
	#frappe.msgprint(msg=f" report_data = {report_data}   ",title='debug ' ) 
	###===========================================================================================================
	###----------- Actual Update setion starts heare ---------------------------------

	mcounter = 0

	#---
	if mfilt_action_mode == 'Update' and mfilt_mst_type =='Account' : 
		for row in report_data : 
			maccount = row.get('account')
			maccount_name = row.get('account_name') 

			#------------
			if maccount_name == None :
				maccount_name=''
			if len(maccount_name)>0 :
				updt_name = frappe.get_doc("Account", {"name":maccount })
			
				if updt_name:
					#updt_name.name=maccount.replace("'", " ") # ID field can not be updated so this command not possible.
					updt_name.account_name=maccount_name.replace("'", " ")
		
					mcounter = mcounter+1 
					updt_name.save()
					frappe.db.commit()
	#--- 
	#---
	if mfilt_action_mode == 'Update' and mfilt_mst_type =='Customer' : 
		for row in report_data : 
			mcustomer = row.get('customer')
			mcustomer_name = row.get('customer_name') 

			#------------
			if mcustomer_name == None :
				mcustomer_name=''
			if len(mcustomer_name)>0 :
				updt_name = frappe.get_doc("Customer", {"name":mcustomer })
			
				if updt_name:
					updt_name.customer_name=mcustomer_name.replace("'", " ")
		
					mcounter = mcounter+1 
					updt_name.save()
					frappe.db.commit()
	#--- 
	#---
	if mfilt_action_mode == 'Update' and mfilt_mst_type =='Supplier' : 
		for row in report_data : 
			msupplier = row.get('supplier')
			msupplier_name = row.get('supplier_name') 

			
			#------------
			if msupplier_name == None :
				msupplier_name=''
			if len(msupplier_name)>0 :
				updt_name = frappe.get_doc("Supplier", {"name":msupplier })
			
				if updt_name:
					updt_name.supplier_name=msupplier_name.replace("'", " ")
		
					mcounter = mcounter+1 
					updt_name.save()
					frappe.db.commit()
	#--- 
	report_header = 'Total Entry = '+str(mcounter)

	data = report_columns,report_data,report_header,chart,report_card_summary


	return  data
