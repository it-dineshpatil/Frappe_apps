# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 09 Dec 25
# external doctype join function added
# All DynaRep functions also activated 
# ver 09 jan 25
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
	global hns_trn_link, mstart_time

	report_name = 'Day Book - DynaRep'
	report_columns = None
	report_data  = None
	report_header = 'Ledger '
	chart = None
	report_card_summary = None
	###======================================================================================

	#*****************
	# Filters 
	#*****************
	mfilt_company = '' if filters.filt_company == None else filters.filt_company
	mfilt_doctype = '' if filters.filt_doctype == None else filters.filt_doctype
	mfilt_fdat = '01-04-1900' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat = '' if filters.filt_tdat == None else filters.filt_tdat
	mrepeated_account_party = 0 if filters.repeated_account_party == None else filters.repeated_account_party
	mfilt_save = '' if filters.filt_save == None  else filters.filt_save
	mfilt_actype = '' if filters.filt_actype == None else filters.filt_actype
	mfdate = frappe.utils.formatdate(mfilt_fdat, "dd MMMM YYYY")
	mtdate = frappe.utils.formatdate(mfilt_tdat, "dd MMMM YYYY")

	mshow_anote =  0 if filters.show_anote == None else filters.show_anote
	mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice
	mshow_interest =  0 if filters.show_interest == None else filters.show_interest
	mshow_cancelled =  0 if filters.show_cancelled == None else filters.show_cancelled

	mfilt_value = '' if filters.filt_value == None else filters.filt_value #Account Group
	mfilt_customer_group = '' if filters.filt_customer_group == None else filters.filt_customer_group
	mfilt_supplier_group = '' if filters.filt_supplier_group == None else filters.filt_supplier_group

	mshow_ac_pty_name = '' if filters.show_ac_pty_name == None else filters.show_ac_pty_name

	##=========================================================================================================================


	#**************************
	#Lock for Select Account (Mandetory)
	#**************************
	if mfilt_doctype=='Account' and mfilt_value == '' :
		frappe.msgprint(msg=f" Error = Please provide Account ",title='Alert...!!! ' ) 

	else :    
		
		#*************************
		# Report Choice 
		#*************************
		#repo_choices = 'Day Book Standard'
		#-------                     
		#mreport_choice_details = hns.hns_update_report_choice('Day Book - DynaRep',repo_choices)    
		##=========================================================================================================================
		

		#========================== START PERFORMANCE LOG 
		log_report_header = report_name
		mfilt_user = '' if filters.filt_user == None else filters.filt_user
		msession_id = frappe.utils.nowtime()[0:5]
		muser_name = frappe.session.user
		#where_cond = user_cond+except_cond
		mstart_time = frappe.utils.now()
		log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": mfilt_repo_choice,\
												"session_milestone":"00-Start","remark":"period dates thru api","filter_condition":"",\
												"session_id":msession_id,"user_name":muser_name})
		log_data.insert()
		frappe.db.commit() 
		#========================== END  PERFORMANCE LOG 
		
		
		#*****************************
		# SQL Data Generation 
		#*****************************
		mselect = f" select unix_timestamp(date(posting_date)) numeric_date,a.name gl_entry_no,a.creation,a.docstatus,a.idx,a.posting_date ,a.transaction_date,a.account,a.party_type,a.party,round(debit,2) debit,round(a.credit,2) credit, \
					f.name against,a.voucher_type,a.voucher_subtype,a.voucher_no,a.remarks,a.is_opening,a.fiscal_year,a.company,a.is_cancelled \
					,(b.name) as grp_name,'' against_name "
		mselect_a = f" ,a.cost_center,a.debit_in_account_currency,a.credit_in_account_currency,a.account_currency,a.against_voucher_type,a.against_voucher\
					,a.is_advance "
		mselect_b = f" ,ext.custom_hns_dim_account,ext.custom_hns_dim_employee,ext.custom_hns_dim_department, \
					ext.custom_hns_dim_premise,ext.custom_hns_dim_vehicle,a.custom_hns_qty,'' custom_hns_dim_sales_order, \
					a.custom_hns_doc_remarks,a.custom_hns_notes,a.custom_hns_domain,a.custom_hns_sub_transaction_mode "
		
		mform = f" from `tabGL Entry` a left join `tabHns GL Entry Ext` ext on a.voucher_no=ext.ref_voucher "
		mjoin_a = f" left join `tabAccount` b on a.account=b.name "
		mjoin_aa = f" left join `tabAccount` bb on b.parent_account=bb.name "
		mjoin_b = f" left join `tabCustomer` c on a.party=c.name "
		mjoin_c = f" left join `tabSupplier` d on a.party=d.name "
		mjoin_d = f" left join `tabEmployee` e on a.party=e.name "
		mjoin_e = f" left join (select name,account_name from `tabAccount` \
								union all \
								select name,customer_name from `tabCustomer` \
								union all \
								select name,supplier_name from `tabSupplier` \
								union all \
								select name,employee_name from `tabEmployee` ) f on a.against=f.name " \
						+hns.add_join_table(filters.filt_repo_choice)+ f" "

		mwhere_a = ''
		mwhere_b = ''
		mwhere_c = ''
		mwhere = f" where a.company = '{mfilt_company}' and a.posting_date <= '{mfilt_tdat}' and is_cancelled={mshow_cancelled} "
		order_by =''
		if mfilt_doctype == "Account"  :
			mwhere_a = '' if mfilt_value == '' else f" and a.account= '{mfilt_value}' and bb.is_group=1 "
			mwhere_b = '' if mfilt_actype == '' else f" and b.root_type = '{mfilt_actype}' "
			mwhere_c = '' #if mfilt_value == '' else f" and b.parent_account='{mfilt_value}' "
			###order_by = f" order by posting_date,account,voucher_no "
			order_by = f" order by grp_name,posting_date "
			
		###stage_a_sql = mselect+ mselect_a+ mselect_b + mform+ mjoin_a+ mjoin_aa+ mjoin_b+ mjoin_c+ mjoin_d+ mwhere+ mwhere_a + mwhere_b + mwhere_c + order_by
		stage_a_sql = mselect+ mselect_a+ mselect_b + hns.set_additional_fields(filters.filt_repo_choice)  + mform+ mjoin_a+ mjoin_aa+ mjoin_b+ mjoin_c+ mjoin_d+ mjoin_e + mwhere+ mwhere_a + mwhere_b + mwhere_c + hns.set_preset_filters(filters.filt_repo_choice) + order_by
		
		###frappe.msgprint(msg=f" Test-000 = {stage_a_sql}",title='debug ' ) 
		stage_a_dict_a = frappe.db.sql(stage_a_sql,as_dict=True);
		
		### OK #  frappe.msgprint(msg=f" Test-000 = {stage_a_sql}",title='debug ' ) 
		
		#**************************
		# Filtering Transaction Data
		#**************************
		stage_a_dict=[]
		for row in stage_a_dict_a :
			if frappe.utils.getdate(row.get('posting_date'))>= frappe.utils.getdate(mfilt_fdat)  :
				stage_a_dict.append({'gl_entry_no':row.get('gl_entry_no'),'creation':row.get('creation'),'docstatus':row.get('docstatus'),\
				'idx':row.get('idx'),'posting_date':row.get('posting_date'),'transaction_date':row.get('transaction_date'),'account':row.get('account'),\
				'party_type':row.get('party_type'),'party':row.get('party'),'debit':row.get('debit'),'credit':row.get('credit'),'against':row.get('against'),\
				'voucher_type':row.get('voucher_type'),'voucher_subtype':row.get('voucher_subtype'),'voucher_no':row.get('voucher_no'),\
				'remarks':row.get('remarks'),'is_opening':row.get('is_opening'),'fiscal_year':row.get('fiscal_year'),'company':row.get('company'),\
				'is_cancelled':row.get('is_cancelled'),'grp_name':row.get('grp_name'),'cost_center':row.get('cost_center'),'debit_in_account_currency':row.get('debit_in_account_currency'),\
				'credit_in_account_currency':row.get('credit_in_account_currency'),'account_currency':row.get('account_currency'),\
				'against_voucher_type':row.get('against_voucher_type'),'against_voucher':row.get('against_voucher'),'is_advance':row.get('is_advance'),\
				'custom_hns_dim_account':row.get('custom_hns_dim_account'),'custom_hns_dim_employee':row.get('custom_hns_dim_employee'),\
				'custom_hns_dim_department':row.get('custom_hns_dim_department'),\
				'custom_hns_dim_premise':row.get('custom_hns_dim_premise'),'custom_hns_dim_vehicle':row.get('custom_hns_dim_vehicle'),\
				'custom_hns_qty':row.get('custom_hns_qty'),'custom_hns_dim_sales_order':row.get('custom_hns_dim_sales_order'),\
				'custom_hns_doc_remarks':row.get('custom_hns_doc_remarks'),'custom_hns_notes':row.get('custom_hns_notes'),'custom_hns_domain':row.get('custom_hns_domain'),\
				'custom_hns_sub_transaction_mode':row.get('custom_hns_sub_transaction_mode'),'numeric_date':row.get('numeric_date')})
			
		#***************************************
		# Add Transaction serial numbers 
		#***************************************
		if mfilt_doctype == 'Account' :
			#stage_a_dict_z = sorted(stage_a_dict, key=lambda x: (x['account']), reverse=False)
			stage_a_dict_z = sorted(stage_a_dict, key=lambda x: (x['posting_date']), reverse=False)
		
		### OK #frappe.msgprint(msg=f" Test-141 = {stage_a_dict_z}",title='debug ' )   
			
	
		mcnt = 0
		mposting_date = ''
		for row in stage_a_dict_z :
			if mfilt_doctype == 'Account' :
				if mposting_date != row.get('posting_date')   :
					mposting_date = row.get('posting_date')
					mcnt= 1
					mcnt1 = hns.hns_str(mcnt,7,mode='zero')
					row.update({'srno':mcnt1})                  #Seral Number added to transactions
				else :
					mcnt=mcnt + 1
					mcnt1 = hns.hns_str(mcnt,7,mode='zero')
					row.update({'srno':mcnt1})                  #Seral Number added to transactions

		stage_a_dict_111 = stage_a_dict_z
		
		### OK #frappe.msgprint(msg=f" Test-199 = {row}",title='debug ' ) 

		##======================================  
		
		#*************************************************
		#Summary creation sql for Opening and Closing Data
		#*************************************************
		
		data_summary_sql_account =f" select distinct z.posting_date,unix_timestamp(z.posting_date) numeric_date, \
				(select sum(credit) day_total_cr from `tabGL Entry` a where a.posting_date=z.posting_date \
					and a.account='{mfilt_value}' and company='{mfilt_company}' and is_cancelled=0) day_total_cr,\
				(select sum(debit) day_total_dr from `tabGL Entry` a where a.posting_date=z.posting_date \
					and a.account='{mfilt_value}' and company='{mfilt_company}' and is_cancelled=0) day_total_dr,\
				(select (case when sum(credit)-sum(debit) >0 then sum(credit)-sum(debit) else 0 end) cr_bal \
					from `tabGL Entry` a \
					where a.posting_date < z.posting_date and a.account='{mfilt_value}' and company='{mfilt_company}' \
						and is_cancelled=0) day_ob_cr,    \
				(select (case when sum(debit)-sum(credit)>0 then sum(debit)-sum(credit) else 0 end) dr_bal \
					from `tabGL Entry` a \
					where a.posting_date < z.posting_date \
						and a.account='{mfilt_value}' and company='{mfilt_company}' and is_cancelled=0) day_ob_dr ,  \
				(select (case when sum(credit)-sum(debit) >0 then sum(credit)-sum(debit) else 0 end) cr_bal \
					from `tabGL Entry` a \
					where a.posting_date <= z.posting_date and a.account='{mfilt_value}' and company='{mfilt_company}' \
						and is_cancelled=0) day_cb_cr,    \
				(select (case when sum(debit)-sum(credit)>0 then sum(debit)-sum(credit) else 0 end) dr_bal \
					from `tabGL Entry` a \
					where a.posting_date <= z.posting_date \
						and a.account='{mfilt_value}' and company='{mfilt_company}' and is_cancelled=0) day_cb_dr \
			from `tabGL Entry` z \
			where z.account='{mfilt_value}' and z.company = '{mfilt_company}' and z.posting_date>='{mfilt_fdat}' \
			and z.posting_date<='{mfilt_tdat}'  and z.is_cancelled = 0 \
			order by numeric_date "
		
		#***********
		# OB 
		#***********
		if mfilt_doctype == "Account" :
			mob_sql = f" select posting_date,numeric_date,\
						day_ob_dr debit,\
						day_ob_cr credit,\
						'<b>Opening Balance ==></b>' against \
						from ("+ data_summary_sql_account +f") zzz where day_ob_dr+day_ob_cr != 0 "
			
			###frappe.msgprint(msg=f" Test-111 = {mob_sql}",title='debug ' ) 
			mob_data = frappe.db.sql(mob_sql,as_dict=True);

		for row in mob_data :
			row.update({'srno':'00'})
		
		### OK #    for row in mob_data : frappe.msgprint(msg=f" Test-262 = {mob_sql}",title='debug ' )    
		
		##======================================

		
		#***********
		# CB 
		#***********
		if mfilt_doctype == "Account" :
			mtot_sql = f" select posting_date,numeric_date,\
						day_total_dr debit,\
						day_total_cr credit,\
						'<b>Day Total ===></b>' against \
						from ("+ data_summary_sql_account + ") zzz where day_total_dr+day_total_cr != 0 "
		
		### OK #    for row in mob_data : frappe.msgprint(msg=f" Test-255 = {mtot_sql}",title='debug ' )    
			
			###for row in mob_data : frappe.msgprint(msg=f" chk-333 = {mtot_sql}",title='debug ' )  
			mtot_data = frappe.db.sql(mtot_sql,as_dict=True);
			
		for row in mtot_data :
			row.update({'srno':'9999999999'})

		if mfilt_doctype == "Account" :
			mcb_sql = f" select posting_date,numeric_date,\
						day_cb_dr debit,\
						day_cb_cr credit,\
						'<b>Closing Balance ====></b>' against \
						from ("+ data_summary_sql_account + ") zzz where day_cb_dr+day_cb_cr != 0 "
		
		###for row in mob_data : frappe.msgprint(msg=f" chk-444 = {mcb_sql}",title='debug ' )  
		mcb_data = frappe.db.sql(mcb_sql,as_dict=True);     
		
		for row in mcb_data :
			row.update({'srno':'999999999999'})
		
		
		### OK #    frappe.msgprint(msg=f" Test-287 = {mcb_sql}",title='debug ' )  
		
		##======================================
		
		#******************
		# Heading 
		#******************
		if mfilt_doctype == "Account" :
			mhd_sql = f" select '' posting_date,unix_timestamp(posting_date) numeric_date,concat('<b>',date_format(posting_date,'%d-%b-%y'),'</b>') against  from   (" + mcb_sql + f") xyz   group by posting_date "
		
			### : frappe.msgprint(msg=f" chk-555 = {mhd_sql}",title='debug ' )  
			mhd_data = frappe.db.sql(mhd_sql,as_dict=True);
		
		

			
		for row in mhd_data :
			row.update({'srno':'0'})

		##======================================     

		#*******************************
		# Date Separatore Line
		#*******************************
		
		if mfilt_doctype == "Account" :
			mseparator_sql = f" select posting_date,unix_timestamp(posting_date) numeric_date,' ' against  from   ( " + mcb_sql + f" ) xyz   group by posting_date,numeric_date "
			
			###frappe.msgprint(msg=f" chk-666 = {mhd_sql}",title='debug ') 
			mseparator_data = frappe.db.sql(mseparator_sql,as_dict=True);
		
		

		for row in mseparator_data :
			row.update({'srno':'999999999999'})
	
		###combined_data = mhd_data + mob_data + stage_a_dict_111 + mcb_data + mseparator_data
		combined_data = mhd_data + mob_data + stage_a_dict_111 + mtot_data +mcb_data 
		

			
		### OK #frappe.msgprint(msg=f" Test-321 = {combined_data}",title='debug ' )  
		
		###frappe.get_all(combined_data,fields=["name","custom_hns_avg_cost","custom_hns_avg_net_cost","custom_hns_avg_purchase_rate","custom_hns_avg_net_purchase_rate"],filters={"custom_hns_avg_cost+custom_hns_avg_net_cost=0 and item_group='Finished Good' "})
		
		#**************************************
		# Combined data processing for : None or Null data, Referances, Detail columns, Links.
		#**************************************
		for row in combined_data :
			mvariant=frappe.db.get_value("Hns Report Choice Details",{'variant':mfilt_repo_choice,'report_name':'Day Book - DynaRep'},'name')
			mvoucher_type = row.get('voucher_type')
			mvoucher_no = row.get('voucher_no')
			mafter_tds_amt = 0
			mactual_bill_amt = 0
			mtds_amt = 0
			mtds_rate = 0
			mgl_details = '' 
			mrun_bal = 0
			
			if row.get('srno') == None or row.get('srno') == '' :
				row.update({'srno':'0'})
			
			
			###if row.get('account') == None :
			###    row.update({'account':''})
			if row.get('posting_date') == None :
				row.update({'posting_date':''})            
				
				
			if row.get('party') == None :
				row.update({'party':''})
			if row.get('against') == None :
				row.update({'against':''})
			if row.get('srno') =='0' :
				row.update({'repo_choi_link':mvariant})
			if row.get('is_cancelled') == 1 : 
				row.update({'is_cancelled':'Yes'})
			else :
				row.update({'is_cancelled':' '})
		### Adjustment details and Check Number (referance)
			if row.get('voucher_type')== 'Payment Entry' :
				mcustom_hns_notes= frappe.db.get_value(mvoucher_type,mvoucher_no,'custom_hns_notes')
				mreference_no= frappe.db.get_value(mvoucher_type,mvoucher_no,'reference_no')
				row.update({'payment_ref':mcustom_hns_notes})
				row.update({'reference_no':mreference_no})
			if row.get('voucher_type')== 'Purchase Invoice' :
				mreference_no= frappe.db.get_value(mvoucher_type,mvoucher_no,'bill_no')
				mreference_dt= frappe.db.get_value(mvoucher_type,mvoucher_no,'bill_date')
				row.update({'reference_no':mreference_no})
				row.update({'reference_dt':mreference_dt})
		### ===
		### Invoice,Item and TDS details
			if row.get('voucher_type')== 'Purchase Invoice' or row.get('voucher_type')== 'Sales Invoice'    :
				cdoc_record = frappe.get_doc(mvoucher_type, mvoucher_no)
				minvoice_detail = f" Item Total= {cdoc_record.total} Final amount = {cdoc_record.rounded_total} "
				for rtds in cdoc_record.taxes :
					mtds_rate= rtds.rate
					mafter_tds_amt = round(rtds.base_total,0)
					mactual_bill_amt = round(rtds.tax_amount,0)+cdoc_record.rounded_total
					mtds_amt = round(rtds.base_tax_amount,0)
				
				### OK #frappe.msgprint(msg=f" Test-339 = {cdoc_record} ||{cdoc_record.tax_withholding_category} ",title='debug ' ) 

				###mtds_details = f" TDS Category: {cdoc_record.tax_withholding_category} \n Bill Amount after TDS Deduction {mafter_tds_amt} = {mactual_bill_amt} - {mtds_amt} (TDS @ {mtds_rate}) "
				mtds_details = f" Bill Amount after TDS Deduction {mafter_tds_amt} = {mactual_bill_amt} - {mtds_amt} (TDS @ {mtds_rate}) "

					
				row.update({'invoice_details':minvoice_detail})
				row.update({'tds_details':mtds_details})
			
				for ritem in cdoc_record.items :
					mitems_name = ritem.item_name
					mitems_name = '' if mitems_name == None else mitems_name[0:40]
					mitem_details = f"{ritem.base_net_amount} => {mitems_name} \n"
				row.update({'item_details':mitem_details})
		### === 
		### Voucher Link
			if row.get('voucher_no') :
				mvoucher_link = hns.hns_trn_link(mvoucher_type,mvoucher_no)
				row.update({'voucher_link':mvoucher_link}) 
		### ===
		### GL Details        
			sql_gl_entry = f"select account,credit,debit,date_format(creation,'%d-%b-%y') as creation,owner from `tabGL Entry` where voucher_type='{mvoucher_type}' and voucher_no = '{mvoucher_no}' "
			
			###frappe.msgprint(msg=f" chk-777 = {sql_gl_entry}",title='debug ' ) 
			gl_entry_recordset = frappe.db.sql(sql_gl_entry, as_dict=True);
			
			if row.get('srno') != '0' and row.get('srno') != '00' and row.get('srno') != '9999999' and row.get('srno') != '999999999999':
				#mgl_details = f" <br> "  #----- blank row_a before GL Posting details
				for row_gl in gl_entry_recordset : 
				

					tmp_account ='' if row_gl.get('account') == None else row_gl.get('account')
					###tmp_posting_date ='' if row_gl.get('posting_date') == None else row_gl.get('posting_date')
					
					tmp_account_name = '' if hns.hns_mn(tmp_account,'Account') == None else hns.hns_mn(tmp_account,'Account')
					tmp_credit = '' if row_gl.get('credit') == None else row_gl.get('credit')
					tmp_debit  = '' if row_gl.get('debit') == None else row_gl.get('debit')
					tmp_owner = '' if row_gl.get('owner') == None else row_gl.get('owner')
					tmp_creation ='' if f"{row_gl.get('creation')}"[0:16] == None else f"{row_gl.get('creation')}"[0:16]
					#---- 
					tmp_amt = f"{tmp_credit} (Cr)" if tmp_debit == 0 else f"{tmp_debit} (Dr)"
					mgl_details = mgl_details+ f"<br> Amt: {tmp_amt} =>{tmp_account_name}  "                
				
				if gl_entry_recordset :
					mgl_details = mgl_details+ f"<br> By :{tmp_owner} On: {tmp_creation}  " 
					row.update({'gl_details':mgl_details})
		### ====   
		#---          
		
		### OK #frappe.msgprint(msg=f" Test-434 = {combined_data}",title='debug ' ) 
		
		#*********************
		# Data Sorting
		#*********************
		if mfilt_doctype == 'Account' :
			#sorted_data = sorted(combined_data, key=lambda x: (x['posting_date'], x['srno']), reverse=False)
			sorted_data = sorted(combined_data, key=lambda x: (x['numeric_date'], x['srno']), reverse=False)
		
		report_data = sorted_data
		

			
		"""
		#*************************************************
		# Running Balance and Interest and Details Columns
		#*************************************************
		mprev_bal = 0
		mdays = 0
		mint = 0 
		mtot_int = 0
		mrun_bal = 0
		
		for row in report_data :
			mrun_bal = 0 if 'Closing Balance' in row.get('against') or row.get('against') == None else mrun_bal
			mint_rate = 0 if filters.interest_rate == None else filters.interest_rate
		
			###if row.get('srno')>='00' and row.get('srno')<'9999999'   :
			if row.get('srno')>='00' and row.get('srno')<'999999999999'   :
				mdebit = 0 if row.get('debit') == None else row.get('debit')
				mcredit = 0 if row.get('credit') == None else row.get('credit')
				mrun_bal = mrun_bal + int(mdebit) - int(mcredit)
				mposting_dt = row.get('posting_date')
				
				if row.get('srno') == '0000001':
					mprev_date = f" {mfilt_fdat} " 
				if mprev_date == None :
					mdays = 0
				else :
					mdays = frappe.utils.date_diff(mposting_dt,mprev_date)
				mint = float(mprev_bal)*float(mdays)*float(mint_rate)/36500
			
			row.update({'running_balance': mrun_bal})   
			row.update({'interest':mint})
			
			if mprev_bal != 0 and 'Closing Balance' not in row.get('against') :
				row.update({'days':mdays})
		
			mprev_bal = mrun_bal
			mprev_date = row.get('posting_date')
		
			
			if row.get('srno') != '9999999999' and row.get('interest') == None :
				mtot_int = mtot_int + mint
				
			
			if 'Closing Balance' in row.get('against') :
				row.update({'interest':mtot_int})
				mtot_int = 0
				mdays = 0 
				mint = 0
		### ===

		for row in report_data :
			if row.get('srno')=='999999999999' :
				row.update({'against': '<div class="page-break">'  + '' + '</div>'})

		for row in report_data :
			if row.get('invoice_details') == None :
				row.update({'invoice_details':''})
			if row.get('tds_details') == None :
				row.update({'tds_details':''})   
			if row.get('item_details') == None :
				row.update({'item_details':''})  
			
			if row.get('srno') =='0' :
				row.update({'posting_date': '<span style="font-size:13px;color:black;"><b>' + str(row.get('posting_date'))+'</b></span>' })
				row.update({'party': '<span style="font-size:13px;color:black;"><b>' + row.get('party')+'</b></span>' })
				row.update({'against': '<span style="font-size:13px;color:black;"><b>' + row.get('against') + '</b></span>'})
				
				
			if 'Opening Balance' in row.get('against') :
				row.update({'against': '<span style="font-size:13px;"><b>' + row.get('against') + '</b></span>'})
				#row.update({'account': '<span style="font-size:13px;">' + row.get('account')+'</span>'+' <br>'+mfdate+' To '+mtdate  })
				row.update({'account': '<span style="font-size:13px;">' + ''+'</span>'})
				#row.update({'debit': '<span style="font-size:13px;align:right;"><b>' + str(row.get('debit')) + '</b></span>'})  
				#row.update({'credit': '<span style="font-size:13px;align:right;"><b>' + str(row.get('credit')) + '</b></span>'})        
			
			if mrepeated_account_party == 0 and row.get('srno') != '0'   :
				row.update({'account': '<span style="font-size:16px;">' + '' + '</span>'})
				row.update({'party': '<span style="font-size:16px;">' + '' + '</span>'})
				
			if 'Closing Balance' in row.get('against') : 
				row.update({'against': '<span style="font-size:14px;"><b>' + row.get('against') + '</b></span>'})
				#row.update({'debit': '<span style="font-size:14px;align:right;"><b>' + str(row.get('debit')) + '</b></span>'})  
				#row.update({'credit': '<span style="font-size:14px;align:right;"><b>' + str(row.get('credit')) + '</b></span>'})        
		
			if row.get('posting_date'):
				mvoucher_type = '' if row.get('voucher_type') == None else row.get('voucher_type')
				mvoucher_subtype = '' if row.get('voucher_subtype') == None else row.get('voucher_subtype')
				mvoucher_no = '' if row.get('voucher_no') == None else row.get('voucher_no')  
				mremarks = ' \n ' if row.get('remarks') == None else ' \n '+row.get('remarks')
				minvoice_details = '' if row.get('invoice_details') == None else row.get('invoice_details')
				mtds_details = '' if row.get('tds_details') == None else row.get('tds_details')
				mitem_details = '' if row.get('item_details') == None else row.get('item_details')
				mgl_details = '' if row.get('gl_details') == None else row.get('gl_details')
				
				manote = '<b>'+mvoucher_type+'/'+mvoucher_subtype +'</b> :'+mvoucher_no+' <b> Remarks: </b>'+ mremarks+'\n <b> Invoice Details: </b>'+minvoice_details+'\n <b> TDS Details: </b>'+mtds_details+'\n <b> Itame Details: </b>'+mitem_details+'\n <b> GL Details: </b>'+mgl_details
				
				row.update({'anote':manote})
			"""
	###======================================================================================================================    
		
		#**********************************
		# Report Column Definitions
		#**********************************
		#report_choice_details = frappe.get_doc('Hns Report Choice Details', {'report_name':'Day Book - DynaRep','variant':mfilt_repo_choice})
		#mfilt_repo_choice = report_choice_details.variant
		#mreport_columns = '' if report_choice_details.report_columns == None else report_choice_details.report_columns
		

		#---==========================================================================================---
		###=== <<< START Report Choice Utilisation PART-V >>> ================================
		mvoucher_type=''
		col_string=[]

		if mfilt_repo_choice == 'Day Book Standard':      
			
			if mfilt_doctype == "Account" :
				#col_string = col_string+hns.set_df_column("against","Against","Data",'left',250,0,"",1)
				col_string = col_string+hns.set_df_column("ac_party_name","Against","Data",'left',250,0,"",1)
				
				col_string = col_string+hns.set_df_column("debit","Debit","Float",'right',150,0,"",1)
				col_string = col_string+hns.set_df_column("credit","Credit","Float",'right',150,2,"",1)
				
				col_string = col_string+hns.set_df_column("srno","Sr #","Data",'left',150,0,"",0)                

				col_string = col_string+hns.set_df_column("account","Account","Data",'left',150,0,"",0)

				col_string = col_string+hns.set_df_column("days","Int Days","Float",'right',150,2,"",0)
				col_string = col_string+hns.set_df_column("int","Interest","Float",'right',150,2,"",0)

				col_string = col_string+hns.set_df_column("voucher_type","Voucher Type","Data",'left',150,0,"",0)
				col_string = col_string+hns.set_df_column("voucher_subtype","Voucher Sub-Type","Data",'left',150,0,"",0)
				col_string = col_string+hns.set_df_column("gl_details","GL Details","Data",'left',200,0,"",0)
				
				col_string = col_string+hns.set_df_column("voucher_no","Voucher No","Data",'left',150,0,"",0)
				col_string = col_string+hns.set_df_column("voucher_link","Voucher Link","Data",'left',75,0,"",0)
				
				col_string = col_string+hns.set_df_column("remarks","Remarks","Data",'left',200,0,"",0)
				col_string = col_string+hns.set_df_column("is_cancelled","Cancelled","Data",'left',50,0,"",0)
				col_string = col_string+hns.set_df_column("payment_ref","Adj.Reference","Data",'left',150,0,"",0)
				
				col_string = col_string+hns.set_df_column("reference_dt","Reference Date","Data",'left',150,0,"",0)
				
				col_string = col_string+hns.set_df_column("repo_choi_link","Report Choice Link","Link",'left',150,0,'Hns Report Choice Details',0)
			
			else :

				col_string = col_string+hns.create_cols("party","Party","Data",'left',150)
				#col_string = col_string+hns.create_cols("posting_date","Posting Dt","Data",'left',125)
				
				###col_string = col_string+hns.create_cols("against","Against","Data",'left',250)
				col_string = col_string+hns.create_cols("ac_party_name","Against","Data",'left',250)
				
				col_string = col_string+hns.create_cols("debit","Debit","Float",'right',150,2)
				col_string = col_string+hns.create_cols("credit","Credit","Float",'right',150,2)
				
				col_string = col_string+hns.create_cols("days","Int Days","Data",'right',150)
				col_string = col_string+hns.create_cols("int","Interest","Float",'right',150,2)
				
				col_string = col_string+hns.create_cols("invoice_details","Invoice Details","Data",'left',200)

				col_string = col_string+hns.create_cols("voucher_type","Voucher Type","Data",'left',150)
				col_string = col_string+hns.create_cols("voucher_subtype","Voucher Sub-Type","Data",'left',150)
				col_string = col_string+hns.create_cols("gl_details","GL Details","Data",'left',200)
					
				col_string = col_string+hns.create_cols("voucher_no","Voucher No","Data",'left',150)
				col_string = col_string+hns.create_cols("voucher_link","Voucher Link","Data",'left',75)
					
				col_string = col_string+hns.create_cols("remarks","Remarks","Data",'left',200)
				col_string = col_string+hns.create_cols("is_cancelled","Cancelled","Data",'left',50)
				col_string = col_string+hns.create_cols("payment_ref","Adj.Reference","Data",'left',150)
				col_string = col_string+hns.create_cols("reference_no","Reference","Data",'left',150)
				col_string = col_string+hns.create_cols("reference_dt","Reference Date","Data",'left',150)
						
				col_string = col_string+hns.create_cols("srno","Sr #","Data",'left',150)
				col_string = col_string+hns.create_cols("repo_choi_link","Report Choice Link","Link",'left',150,0,'Hns Report Choice Details')
		
		if mfilt_repo_choice == 'Default Report Columns':
			col_string=[]

		report_columns = col_string
		##=======================================================================
		###frappe.msgprint(msg=f" Test-569 = {report_data}",title='debug ' )
		mac_grp = frappe.db.get_value("Account",{"name":mfilt_value},"parent_account")

		for row in report_data:
			if  ('Bank' in mac_grp or 'Cash' in mac_grp) and row.get('credit') and row.get('credit')>0 :
				mob = 'red~large'
				mcl = 'red~bold~large'
			else :    
				mob = 'blue~bold'
				mcl = 'green~bold'  
				
				
				
			mtot = 'maroon~bold'
			
			if row.get('srno') == '00':
				row.update({'formatter':mob})
			if row.get('srno') == '9999999999':
				row.update({'formatter':mtot})
			if row.get('srno') == '999999999999':
				row.update({'formatter':mcl})   

				
		#********
		# Message
		#********
		frappe.msgprint(msg=f" No. of records in Report Data: = {len(report_data)}",title='Info ' ) 
		
		###    frappe.msgprint(msg=f" Test-000 = {report_data}",title='debug ' ) 
		
		#********
		#DynaRep
		#********
		hns.gen_default_report_choice(col_string,'Day Book - DynaRep',"Day Book Standard") 
		para = hns.get_report_col_list(report_data,'Day Book - DynaRep',filters.filt_repo_choice)
		
		mname = ''
		for row in report_data :
		
			#frappe.msgprint(msg=f" ln-000 = {row}   ",title='debug ' )  
			
			if row.get('against') :
				mname = frappe.db.get_value('Account', row.get('against'), ['account_name']) if frappe.db.get_value('Account', row.get('against'), ['account_name']) else mname
				mname = frappe.db.get_value('Customer', row.get('against'), ['customer_name']) if frappe.db.get_value('Customer', row.get('against'), ['customer_name']) else mname
				mname = frappe.db.get_value('Supplier', row.get('against'), ['supplier_name']) if frappe.db.get_value('Supplier', row.get('against'), ['supplier_name']) else mname
				mname = frappe.db.get_value('Employee', row.get('against'), ['employee_name']) if frappe.db.get_value('Employee', row.get('against'), ['employee_name']) else mname

				if mname and mshow_ac_pty_name == 1 :
					row.update({'ac_party_name':mname})
				else :
					row.update({'ac_party_name':row.get('against')})
			mname = ''
			#frappe.msgprint(msg=f" ln-111 = {row}   ",title='debug ' )  
			
		###frappe.msgprint(msg=f" Test-000 = {report_data}",title='debug ' )  
			
		#**************************
		# Final Report Data
		#**************************
		data = para[2],report_data 
		#data = report_columns,report_data,report_header,chart,report_card_summary
		##=======================================================================


		return data	


	


	""" ### START Comment ================================================================
	#******************
	# Data Saving
	#******************


	###--- Start of Data Export Part ======================================================================================================
	if mfilt_doctype == "Account" :
		mfilt_value = mfilt_value
	if mfilt_doctype == "Customer" :
		mfilt_value = mfilt_customer_group
	if mfilt_doctype == "Supplier" :
		mfilt_value = mfilt_supplier_group
	###====================================================
	if mfilt_save == 1 : 
		fmt_fdat = hns.hns_date_2_fmtdate(mfilt_fdat,'ddmmmyy')
		fmt_tdat = hns.hns_date_2_fmtdate(mfilt_tdat,'ddmmmyy')
		fmt_dat = fmt_fdat +' to '+ fmt_tdat
		muser = frappe.session.user
		mledger_name = f"{mfilt_value}~{mfilt_actype}~{mfilt_doctype}~{muser}~{fmt_dat}~{mfilt_company}"
		
		mdoctype = "Hns Multi Ledger"
		#cur_dt = frappe.utils.get_datetime()
		
		if frappe.db.get_value("Hns Multi Ledger",{'ledger_name':mledger_name},'name') :
			delete_record = frappe.db.get_value("Hns Multi Ledger",{'ledger_name':mledger_name},'name') 
			frappe.delete_doc(mdoctype,delete_record)
			frappe.db.commit()
		

		#---- 
		attn_doc = frappe.get_doc({
			"doctype": mdoctype,    
			"company": mfilt_company, 
			"ledger_name": mledger_name,
			"user_id": muser,
			"period": fmt_dat
		})
		attn_doc.insert()
		attn_doc.save()
		frappe.db.commit()
		
		doc = frappe.get_doc("Hns Multi Ledger",{"ledger_name":mledger_name})

		for row in report_data :
			
			if row.get('srno') : 
				doc.append("ledger_details",{
					"ledger_type":mfilt_doctype,
					"ledger_group":mfilt_value,
					"account_type":mfilt_actype, #To add new filter
					"account":row.get('account'),
					"party":row.get('party'),
					"debit":row.get('debit'),
					"credit":row.get('credit'),
					"posting_date":row.get('posting_date'),
					"document_status":row.get('docstatus'),
					"against":row.get('against'),
					"voucher_type":row.get('voucher_type'),
					"voucher_subtype":row.get('voucher_subtype'),
					"voucher_no":row.get('voucher_no'),
					"remarks":row.get('remarks'),
					"is_cancelled":row.get('is_cancelled'),
					"srno":row.get('srno'),
					"invoice_details":row.get('invoice_details'),
					"tds_details":row.get('tds_details'),
					"gl_details":row.get('gl_details'),
					"running_balance":row.get('running_balance'),
					"int_rate":row.get('minterest_rate'),
					"interest":row.get('interest'),
					"days":row.get('days'),
						}
					)
				
			doc.save()
			frappe.db.commit()





			

				
	###---End of Data Export Part ================================================================================================
	""" ### END Comment ================================================================

	frappe.db.set_value("Report","Day Book - DynaRep","prepared_report",0)
	frappe.db.commit() 

	
	

