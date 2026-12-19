import frappe
import secrets
from hns_common_report.utils.report_common_report_func import hns_common_report_fun as common_fun
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter
from hns_common_report.utils.dynamic_field import add_dynamic_fields as add_custom_field
from hns_common_report.hns_common_reports.doctype.hns_report_choice_details.hns_report_choice_details import (
    get_col_list,df_column,default_report_choice,date_formate_change,pivot_date_formate_change
)
from erpnext.accounts.utils import get_balance_on
import re
from frappe.utils import getdate
from datetime import timedelta
import pandas as pd
from frappe.boot import get_bootinfo
import json
 
class hns_common_report(common_fun):
    
	def show_report_query(report, query):
		if report and query:
			data = frappe.cache().get_value("global_report_queries") or {}
			data[report] = query
			frappe.cache().set_value("global_report_queries", data)

	def add_join_table(name,report=None):
		filters = {"variant":name}
		if report:
			filters["report_name"] = report     
		add_join_table = frappe.db.get_value("Hns Report Choice Details",filters,["join_table"])
		if add_join_table:
			add_join_table = add_join_table
		else:
			add_join_table = ""
		return " "+add_join_table
  

	def set_additional_fields(name,report=None):
		filters = {"variant":name}
		if report:
			filters["report_name"] = report
		madditional_fields = frappe.db.get_value("Hns Report Choice Details",filters,["additional_fields"])
		if madditional_fields:
			if madditional_fields[0] != ",":
				madditional_fields = "," + madditional_fields
		else:
			madditional_fields = ""
		return madditional_fields

	def set_preset_filters(name,report=None):
		filters = {"variant":name}
		if report:
			filters["report_name"] = report
		mpreset_filters = frappe.db.get_value("Hns Report Choice Details",filters,["preset_filters"])
		if mpreset_filters:
			if mpreset_filters[0:3] != "and":
				mpreset_filters = "and " + mpreset_filters
		else:
			mpreset_filters = ""

		return " "+mpreset_filters
  
	def add_custom_filters(report_name,filters):

		if isinstance(filters,str):
			filters = json.loads(filters)
   
		custom_flt = frappe.db.get_all("Hns Report Custom Filters",filters={"parent":report_name,"ignore_report_filters":0},fields=["fieldname","fieldtype","condition","query_fieldname"])
		custom_filters = ""
		if custom_flt:
			for cf in custom_flt:
				if filter_value := filters.get(cf.fieldname):
					query_field = cf.query_fieldname if cf.query_fieldname else cf.fieldname
					if cf.fieldtype in ["Link","Data","Date","Datetime","Select","Time"]:
						filter_value = f"'{filter_value}'"
					elif cf.fieldtype in ["MultiSelectList"]:
						filter_value = ','.join(filter_value).replace(",","','")
						filter_value = f"('{filter_value}')"
					custom_filters += f" and {query_field} {cf.condition} {filter_value} "
		return custom_filters
	
	def get_report_col_list(report_data,report,base_report_name):		
		return get_col_list(report_data,report,base_report_name)
	
	def set_df_column(fieldname,label,fieldtype,align="left",width=120,precision=2,options='',show_column=1,group="",total=1,ar_index=1,ref_doctype="",link_field=""): 
		return df_column(fieldname,label,fieldtype,align,width,precision,options,show_column,group,total,ar_index,ref_doctype,link_field)
	
	def gen_default_report_choice(report_column,report,base_report_name):
		return default_report_choice(report_column,report,base_report_name)

	#---
	def hns_trn_link(mvoucher_type,mvno) :	
		site_url= frappe.utils.get_url()
		retval = '' 
		if mvoucher_type == 'Purchase Invoice' : 
			mvch_type_url = 'purchase-invoice'
		elif mvoucher_type == 'Sales Invoice' : 
			mvch_type_url = 'sales-invoice'
		elif mvoucher_type == 'Journal Entry' : 
			mvch_type_url = 'journal-entry'
		elif mvoucher_type == 'Payment Entry' : 
			mvch_type_url = 'payment-entry'
		elif mvoucher_type == 'Purchase Receipt' : 
			mvch_type_url = 'purchase_receipt'     
		elif mvoucher_type == 'Stock Entry' : 
			mvch_type_url = 'stock-entry' 
		elif mvoucher_type == 'Credit Note' : 
			mvch_type_url = 'credit_note'         
		#---    
		elif mvoucher_type == 'Hns Provisional Entry' : 
			mvch_type_url = 'hns-provisional-gl-entry' 
		#---    
		elif mvoucher_type == 'Delivery Note' :
			mvch_type_url = 'delivery-note' 
		elif mvoucher_type == 'Stock Reconciliation' : 
			mvch_type_url = 'stock-reconciliation'
		elif mvoucher_type == 'Subcontracting Receipt' : 
			mvch_type_url = 'subcontracting-receipt'
		elif mvoucher_type == 'Period Closing Voucher' : 
			mvch_type_url = 'period-closing-voucher'
		#Start New Development 05/08/2024 
		else : 
			mvoucher_type=mvoucher_type.lower()
			mvoucher_type=mvoucher_type.replace(' ','-')
			mvch_type_url = mvoucher_type		
		#END		
		#---
		#----- 
		trn_url = f"{site_url}/app/{mvch_type_url}/{mvno}"
		retval = f'<h5><a href= "{trn_url}"   target= "_blank"  ><u>View</u></a></h5> ' 
		return retval 	

		#---

	def hns_period_dates(mperiod,mode='dates',date_fld='') : 
		if len(mperiod)>0 : 
			sql_period = f"select period,from_date,upto_date  from `tabHns Period Master`  where period = '{mperiod}' "
			period_data = frappe.db.sql(sql_period, as_dict=True)
			#-------
			for row in period_data :
				if row.get('period') == mperiod :
					mfilt_fdat = row.get('from_date')
					mfilt_tdat = row.get('upto_date')
					break
			if mfilt_fdat == None or mfilt_tdat == None :
				tmp = common_fun.spl_period(mperiod)
				mfilt_fdat = tmp[0]
				mfilt_tdat = tmp[1]
        
			#-----------
			if mode == 'dates':
				retval2 = (mfilt_fdat,mfilt_tdat)
			elif mode == 'where_cond' : 
				retval2 = f" and {date_fld}>= '{mfilt_fdat}' and {date_fld}<= '{mfilt_tdat}'  "
			elif mode == 'dates_days' :
				mdays = frappe.utils.date_diff(mfilt_tdat,mfilt_fdat)
				retval2 = (mfilt_fdat,mfilt_tdat,mdays)
			elif mode == 'remark' :
				mfilt_fdat_fmt = common_fun.hns_date_2_fmtdate(mfilt_fdat,'ddmmmyy')
				mfilt_tdat_fmt = common_fun.hns_date_2_fmtdate(mfilt_tdat,'ddmmmyy')
				#---- 
				period_rmk = f"{mfilt_fdat_fmt} Upto: {mfilt_fdat_fmt} "
				retval2 = period_rmk
			#-----------
		return retval2
	
	def hns_prev_n_days(date=None, days=1, holiday_list=None, mode=None):
		loop_idx = 1
		considered_dates = []
		if not date:
			date = getdate()
		else:
			date = getdate(date)

		if days == 0:
			base_date = date
			considered_dates.append(base_date)
		else:
			base_date = date - timedelta(days=1)
			date = date - timedelta(days=1)

		previous_date = date

		if not holiday_list and frappe.db.count('Holiday List') > 0:
			holiday_lists = frappe.db.get_all("Holiday List", limit=1)
			holiday_list = holiday_lists[0].name

		while loop_idx <= days:
			previous_date = date

			if frappe.db.exists("Holiday", {
				'parent' : holiday_list,
				'holiday_date' : previous_date
			}):
				previous_date = previous_date - timedelta(days=1)
			else:
				if len(considered_dates) < days and previous_date not in considered_dates:
					considered_dates.append(previous_date)

				previous_date = previous_date - timedelta(days=1)

				loop_idx += 1
				
			date = previous_date
			if loop_idx == days and len(considered_dates) == days:
				break

		first_date = considered_dates[days-1]

		return first_date, base_date, considered_dates
	
	def report_data_dump(inside_raw_report_data,header_parameters,detail_parameters): 
		
		#frappe.msgprint(msg=f" inside raw_report_data => {inside_raw_report_data}   ",title='debug ' )		
		def insert_report_data(detailed_recs,main_group_fld_val,insert_parameters): 
			# used in Generic MIS Report (INA)
			
			mdate_time= f"{frappe.utils.now()}"
			mdate_time=mdate_time[0:24]
			mrun_time=frappe.utils.now()[11:16]
			mrun_date=frappe.utils.now()[0:10]  
			# fdate_time = mdate_time
			mdoctype = "Hns Report Data Dump"
			#----- 
			data_dump_parameters= insert_parameters.split(',')
			total_parameters = len(data_dump_parameters)
			i=0
			#frappe.msgprint(msg=f" data_dump_parameters = {data_dump_parameters}  ",title='debug ' )
			while i< total_parameters : 
				tmp_parameters = data_dump_parameters[i]
				tmp_parameter = tmp_parameters.split('=')
				if 'report_name=' in tmp_parameters : 
					mreport_name = tmp_parameter[1]
				elif 'period=' in tmp_parameters : 
					mperiod = tmp_parameter[1]
				elif 'filter1=' in tmp_parameters : 
					mfilter1 = tmp_parameter[1]
				i=i+1

			doc_handle = frappe.get_doc({
				"doctype":mdoctype,
				"report_name": mreport_name,
				"user":muser,
				"run_date":mrun_date,
				"run_time":mrun_time,
				"main_field_value":main_group_fld_val,
				"period":mperiod,
				"filter1":mfilter1,
				"record_id":mdate_time
				
				})
			doc_handle.insert()
			doc_handle.save()
			frappe.db.commit()
			#----- 
			#frappe.msgprint(msg=f"detailed_recs : {detailed_recs} ",title='debug ' )     
			doc = frappe.get_doc(mdoctype,{"record_id":mdate_time})
			for detailed_recs_row in detailed_recs : 
				doc.append("details",{
					"sort_order":'xx',
					"group":detailed_recs_row.get('group'),
					"date1":detailed_recs_row.get('date1'),
					"date2":detailed_recs_row.get('date2'),
					"date3":detailed_recs_row.get('date3'),
					"ref1":detailed_recs_row.get('ref1'),
					"ref2":detailed_recs_row.get('ref2'),
					"ref3":detailed_recs_row.get('ref3'),
					"rmk1":detailed_recs_row.get('rmk1'),
					"rmk2":detailed_recs_row.get('rmk2'),
					"rmk3":detailed_recs_row.get('rmk3'),
					"val1":detailed_recs_row.get('val1'),
					"val2":detailed_recs_row.get('val2'),
					"val3":detailed_recs_row.get('val3'),
					"val4":detailed_recs_row.get('val4'),
					"val5":detailed_recs_row.get('val5'),
					}
				)
				doc.save()
			frappe.db.commit()
		
			#=======================================================================
			return ''
		

		def add_group_data(raw_report_data_row): 
			#frappe.msgprint(msg=f" raw_report_data_row = {raw_report_data_row}  ",title='debug ' )
			tmp_group_data = []
			tmp_group_data = [{\
				'group':raw_report_data_row.get(group),\
				'date1':raw_report_data_row.get(fld_date1),\
				'date2':raw_report_data_row.get(fld_date2),\
				'date3':raw_report_data_row.get(fld_date3),\
				'ref1':raw_report_data_row.get(fld_ref1),\
				'ref2':raw_report_data_row.get(fld_ref2),\
				'ref3':raw_report_data_row.get(fld_ref3),\
				'rmk1':raw_report_data_row.get(fld_rmk1),\
				'rmk2':raw_report_data_row.get(fld_rmk2),\
				'rmk3':raw_report_data_row.get(fld_rmk3),\
				'val1':raw_report_data_row.get(fld_val1),\
				'val2':raw_report_data_row.get(fld_val2),\
				'val3':raw_report_data_row.get(fld_val3),\
				'val4':raw_report_data_row.get(fld_val4),\
				'val5':raw_report_data_row.get(fld_val5)\
			}]
			return tmp_group_data
			
		
		#======================== header_parameters
		# mdoctype = "Hns Report Data Dump"
		muser = frappe.session.user
		data_dump_parameters= header_parameters.split(',')
		total_parameters = len(data_dump_parameters)
		i=0
		while i<total_parameters : 
			tmp_parameters = data_dump_parameters[i]
			#frappe.msgprint(msg=f" tmp_parameters = {tmp_parameters}  ",title='debug ' )
			if 'main_group_fld=' in tmp_parameters : 
				tmp_parameter = tmp_parameters.split('=')
				main_group_fld = tmp_parameter[1]
			i=i+1
		#------ 


		#======================== detail_parameters
		muser = frappe.session.user
		#---- 
		fld_date1=''
		fld_date2=fld_date3=fld_date1
		#---- 
		fld_ref1=''
		fld_ref2=fld_ref3=fld_ref1
		#---- 
		fld_rmk1=''
		fld_rmk2=fld_rmk3=fld_rmk1
		#---- 
		fld_val1=''
		fld_val2=fld_val3=fld_val4=fld_val5=fld_val1
		#---- 
		data_dump_parameters= detail_parameters.split(',')
		total_parameters = len(data_dump_parameters)
		i=0
		while i<total_parameters : 
			tmp_parameters = data_dump_parameters[i]
			tmp_parameter = tmp_parameters.split('=')
			#frappe.msgprint(msg=f" tmp_parameters = {tmp_parameters}  ",title='debug ' )
			if 'group=' in tmp_parameters : 
				group = tmp_parameter[1]
			#---- 
			elif 'date1=' in tmp_parameters : 
				fld_date1 = tmp_parameter[1]
			elif 'date2=' in tmp_parameters : 
				fld_date2 = tmp_parameter[1]
			elif 'date3=' in tmp_parameters : 
				fld_date3 = tmp_parameter[1]
			#----- 
			elif 'ref1=' in tmp_parameters : 
				fld_ref1 = tmp_parameter[1]
			elif 'ref2=' in tmp_parameters : 
				fld_ref2 = tmp_parameter[1]
			elif 'ref3=' in tmp_parameters : 
				fld_ref3 = tmp_parameter[1]
			#----- 
			elif 'rmk1=' in tmp_parameters : 
				fld_rmk1 = tmp_parameter[1]
			elif 'rmk2=' in tmp_parameters : 
				fld_rmk2 = tmp_parameter[1]
			elif 'rmk3=' in tmp_parameters : 
				fld_rmk3 = tmp_parameter[1]
			#---- 
			elif 'val1=' in tmp_parameters : 
				fld_val1 = tmp_parameter[1]
			elif 'val2=' in tmp_parameters : 
				fld_val2 = tmp_parameter[1]
			elif 'val3=' in tmp_parameters : 
				fld_val3 = tmp_parameter[1]
			elif 'val4=' in tmp_parameters : 
				fld_val4 = tmp_parameter[1]
			elif 'val5=' in tmp_parameters : 
				fld_val5 = tmp_parameter[1]
			i=i+1
		#------
		omain_group_val = '~~~'
		for raw_report_data_row in inside_raw_report_data :
			mcounter = 1
			if omain_group_val == '~~~' :
				omain_group_val = raw_report_data_row.get(main_group_fld)
				group_data =add_group_data(raw_report_data_row)
				#frappe.msgprint(msg=f" main_group_fld = {main_group_fld} omain_group_val = {omain_group_val}  ",title='debug ' )
			elif omain_group_val  == raw_report_data_row.get(main_group_fld):  #--- repeat 
				group_data =group_data +add_group_data(raw_report_data_row)
			else   :   #--------- new group 
				#frappe.msgprint(msg=f" group_data = {group_data}  ",title='debug ' )
				tmp = insert_report_data(group_data,omain_group_val,header_parameters)
				#---------- 
				omain_group_val = raw_report_data_row.get(main_group_fld)
				group_data =add_group_data(raw_report_data_row)
			mcounter = mcounter  + 1 
		#============= end of for loop 
		tmp = insert_report_data(group_data,omain_group_val,header_parameters)
		#=======================================================================
		

	"""
	used in reports for division factors 
	"""
	def factor_in_words(num,mode='with_brackets'): 
		retval = f'(in {num} )'
		if num == 10000000  : 
			retval = '(Crores)' 
		if num == 1000000  :
			retval = '(10 Lacs)' 
		if num == 100000  :
			retval = '(Lacs)' 
		if num == 10000  :
			retval = '(10K)' 
		if num == 1000  :
			retval = '(K)' 
		if num == 100  :
			retval = "(100's)"
		if num == 10  :
			retval = "(10's)" 
		if num == 1  :
			retval = '' 

		return retval

	#To get Financial year first date
	def acyr_fdat(mdate) : #akb dev
		f_mm=mdate[5:7]
		if int(f_mm)>3 :
			s_dd='01'
			s_mm='04'
			s_yyyy=mdate[0:4]
		else :
			s_dd='01'
			s_mm='04'
			s_yyyy=int(mdate[0:4])-1
		yr_opn_dt= x=str(s_yyyy)+'-'+s_mm+'-'+s_dd
		###===============<<< END Finding Opening Date for given Period >>>================================
		#whr_ob_all =  f" and  (posting_date  < '{mdate}' or report_type='Yes')"
		
		retval = yr_opn_dt
		return retval


	def hns_top_n(data_set,sort_field,top_n,tot_fld_list,descr_fld):
		
		data_set =  sorted(data_set , key=lambda item: item[sort_field], reverse=True)
		fld_list = tot_fld_list.split(',')
		tot_flds = len(fld_list)
		i=1
		for row in data_set : 
			row.update({'rank_srno':i})
			i = i +1 
		j=0
		#tot_val_dict = []
		tot_val_dict = {}
		while j<tot_flds :
			tmp_fld = fld_list[j]
			tot_val = 0
			i=1
			for row in data_set : 
				if i>top_n :
					tmp_val = row.get(tmp_fld)
					tot_val = tot_val+tmp_val
				i = i +1 
			tot_val_dict.update({tmp_fld:tot_val})
			#tot_val_dict=tot_val_dict+[{tmp_fld:tot_val}]
			j = j +1
		tot_val_dict = [tot_val_dict]
		#------ to get the filtered records below top_n rank 
		data_set_new = [record for record in data_set if record['rank_srno'] <= top_n ]
		#data_set_new.append({descr_fld:mdescr_fld,tmp_fld:tot_val1})
		data_set_new = data_set_new+tot_val_dict
		#frappe.msgprint(msg=f" tot_val_dict  = {tot_val_dict}   ",title='debug ' )
		return data_set_new	
	
	def hns_mn(mcode,doctype='Customer',ret_fld=''):
		i=1
		while i<100  : 
			if doctype == 'Customer' : 
				ret_fld = 'customer_name' if ret_fld == '' else ret_fld
			elif doctype == 'Supplier' : 
				ret_fld = 'supplier_name' if ret_fld == '' else ret_fld
			elif doctype == 'Employee' : 
				ret_fld = 'employee_name' if ret_fld == '' else ret_fld
			elif doctype == 'Account' : 
				ret_fld = 'account_name' if ret_fld == '' else ret_fld
			#----- 
			sql_master = f"select {ret_fld} from tab{doctype}  where name = '{mcode}' "
			master_data = frappe.db.sql(sql_master, as_list=True);    
			#---- 
			retval = mcode
			ret_rows = len(master_data)
			if len(master_data)>0  : 
				master_name = master_data[0]
				retval = master_name.pop(0)
			if ret_rows>=1 :        
				break
			else : 
				if i==1 : 
					doctype = 'Supplier'
					ret_fld = 'supplier_name'
				elif i==2 : 
					doctype = 'Employee'
					ret_fld = 'employee_name'
				elif i==3 : 
					doctype = 'Account'
					ret_fld = 'account_name'
				else : 
					break
			i=i+1
		return retval
	
	#format_html(long_line,width=0)
	def format_html(long_line,width=0):
		if long_line == None : long_line=''
		mbal_width = len(long_line)
		new_line =''
		mstart=0
		if width>0 :
			while mbal_width > width : 
				new_line = new_line+long_line[mstart:mstart+width]+'<br>'
				mbal_width = mbal_width-width
				mstart = mstart+width
			return new_line
		else :
			new_line = long_line.replace(chr(10), "<br>")
			return new_line	 
	
	def hns_get_ledger_bal(account=None,
		date=None,
		company=None,
		start_date=None,
		account_type=None,
		in_account_currency=True,
		cost_center=None,
	):
		ignore_account_permission=True,
		party_type = None
		party = None

		if account and frappe.db.exists("Customer",account):
			party = account
			party_type = "Customer"
		
		if account and frappe.db.exists("Supplier",account):
			party = account
			party_type = "Supplier"

		if account and frappe.db.exists("Employee",account):
			party = account
			party_type = "Employee"		

		if account and frappe.db.exists("Account",account):
			account = account
		else:
			account = None

		if not (account_type and company):
			account_type = None

		return get_balance_on(
			account=account,
			date=date,
			party_type=party_type,
			party=party,
			company=company,
			in_account_currency=in_account_currency,
			cost_center=cost_center,
			ignore_account_permission=ignore_account_permission,
			account_type=account_type,
			start_date=start_date
		)
	# New Function for Customer, Supplier and Account balance: New function: Old functions are- hns_custbal / hns_supbal / hns_acbal
	#---
	def hns_get_gl_balance(fdate,tdate,company,party):
		if fdate :
			fdate = fdate
		else :
			fdate = '1900-01-01'
		if party != 'Account' :
			return dict(
						frappe.db.get_all(
							"GL Entry",
							fields=["party", "sum(debit -  credit)"],
							filters={"posting_date": ("between",(fdate,tdate)), "is_cancelled": 0, "company": company},
							group_by="party",
							as_list=1,
						)
					)
		else :
			return dict(
						frappe.db.get_all(
							"GL Entry",
							fields=["account", "sum(debit -  credit)"],
							filters={"posting_date": ("between",(fdate,tdate)), "is_cancelled": 0, "company": company},
							group_by="account",
							as_list=1,
						)
					)
	#--- Below is old function for Customer,Supplier and Account balance (new is hns_get_gl_balance)
	# def hns_cust_party_group_bal(customer_pty_group,company='',fdat='',tdat=frappe.utils.now(),mmode='') :  (- low priority - ) 
	def hns_custbal(customer,company='',fdat='',tdat=frappe.utils.now(),mmode='') :
		mcustomer=customer
		mtdat=tdat
		if fdat=='' : 
			return_sql=f"select sum(debit-credit) cust_balance from `tabGL Entry` where party_type='customer' and party='{mcustomer}' and posting_date<='{mtdat}' and is_cancelled = 0 and company = '{company}' "
		else : 
			return_sql=f"select sum(debit-credit) cust_balance from `tabGL Entry` where party_type='customer' and party='{mcustomer}' and posting_date>='{fdat}' and posting_date<='{mtdat}' and is_cancelled = 0 and company = '{company}' "
		cust_balance = frappe.db.sql(return_sql,as_list=True)
		cust_balance=0 if cust_balance == None else cust_balance[0][0]
		return cust_balance	
	def hns_supbal(supplier,company = '',tdat=frappe.utils.now()) :
		msupplier=supplier
		mtdat=tdat
		return_sql=f"select sum(debit-credit) supl_balance from `tabGL Entry` where party_type='supplier' and party='{msupplier}' and posting_date<='{mtdat}'  and is_cancelled = 0 and company = '{company}' "
		supl_balance = frappe.db.sql(return_sql,as_list=True)
		supl_balance=0 if supl_balance == None else supl_balance[0][0]
		return supl_balance
	def hns_acbal(company,account_no,tdat=frappe.utils.now()) :
		maccount_no=account_no
		mtdat=tdat
		return_sql=f"select sum(debit-credit) ac_balance from `tabGL Entry` where company='{company}' and account='{maccount_no}' and posting_date<='{mtdat}'  and is_cancelled = 0 "
		ac_balance = frappe.db.sql(return_sql,as_list=True)
		ac_balance=0 if ac_balance == None else ac_balance[0][0]
		return ac_balance
	#---
	def hns_tdet(doctype,name_value,ret_fld_list,mode='numeric') :
		return
		#usage : 
		# hns_tdet('sales invoice item','SAL-2425-1004','item,qty,amount','string_comma')  => comma separated values from child
		# hns_tdet('sales invoice item','SAL-2425-1004','item,qty,amount','string_nline')  => values from child each row in new line 
		# hns_tdet('sales invoice item','SAL-2425-1004','takas','count')
		# hns_tdet('sales invoice item','SAL-2425-1004','cops','sum')
		# hns_tdet('sales invoice item','SAL-2425-1004','rate','average')
		# hns_tdet('sales invoice item','SAL-2425-1004','delivery_date','max')
		# hns_tdet('sales invoice item','SAL-2425-1004','delivery_date','min')


		# mdoctype=doctype
		# # mname_field=name_field
		# mreturn_fld=return_field
		# mmode=mode
		# if mmode == 'string' :
		# 	maction_mode='group_concat'
		# elif mmode == 'numeric' :
		# 	maction_mode='sum'
		# return_sql=f"select {maction_mode}({mreturn_fld}) from `tab{mdoctype}` where parent='{name_field}' group by parent"
		# mreturn_fld = frappe.db.sql(return_sql,as_list=True)
		# return mreturn_fld[0][0]
	
	#Random Function	
	def hns_random(parameter_string='n~2'):
		para_array = parameter_string.split('~')
		return_type = para_array[0]
		return_length = para_array[1]
		if return_type == 'n'  : 
			random_string = ''.join(secrets.choice('0123456789') for _ in range(int(return_length)))
		elif return_type == 'an' : 
			random_string = ''.join(secrets.choice('0123456789abcdefghijklmnopqrstuvwxyz') for _ in range(int(return_length)))
		else  : 
			random_string = ''.join(secrets.choice() for _ in range(return_length))

		return random_string
	#end Random Function
	#==================
	#To return the time diff in various formats
	#hns_time_diff(end_time, start_time,mode)
	#mode : hms/hm/secs/mins/hrs
	#end_time , start time in string format
	#==================
	def hns_time_diff(end_time, start_time,mode):
		tmp = end_time.split(':')
		hours1 = tmp[0]
		minutes1 = tmp[1]
		seconds1 = tmp[2]  if end_time.count(':')==2  else   '0'            
		#-------------
		tmp = start_time.split(':')
		hours2 = tmp[0]
		minutes2 = tmp[1]
		seconds2 = tmp[2] if start_time.count(':')==2  else   '0' 
		#-----------  Calculate time in seconds
		tot_secs1 = int(hours1) * 3600 + int(minutes1) * 60 + int(seconds1)
		tot_secs2 = int(hours2) * 3600 + int(minutes2) * 60 + int(seconds2)
		#----
		diff_secs = abs(tot_secs1 - tot_secs2)
		prefix = '' if tot_secs1>= tot_secs2 else '-'
		mult_fact = 1 if tot_secs1>= tot_secs2 else -1
		#---- Convert the difference back to HH:MM:SS format
		hours_diff = diff_secs // 3600
		minutes_diff = (diff_secs % 3600) // 60
		seconds_diff = diff_secs % 60
		if mode == 'hms' : 
			retval = f"{prefix}{hours_diff:02d}:{minutes_diff:02d}:{seconds_diff:02d}"
		elif mode == 'hm' : 
			retval = f"{prefix}{hours_diff:02d}:{minutes_diff:02d}"
		elif mode == 'secs' : 
			retval = mult_fact*diff_secs
		elif mode == 'mins' : 
			retval = mult_fact*diff_secs/60
		elif mode == 'hrs' :
			retval = mult_fact*diff_secs/3600
		return retval
	
	#=================================
	def period_dates(mperiod,mode='dates',date_fld=''):
		if len(mperiod)>0 : 
			sql_period = f"select period,from_date,upto_date  from tabHns Period Master  where period = '{mperiod}' "
			#frappe.msgprint(msg=f" sql_period  = {sql_period}",title='Debug ' )
			period_data = frappe.db.sql(sql_period, as_dict=True);
			#-------
			for row in period_data :
				if row.get('period') == mperiod :
					mfilt_fdat = row.get('from_date')
					mfilt_tdat = row.get('upto_date')
					break
			if mfilt_fdat == None or mfilt_tdat == None :  
				tmp = common_fun.spl_period(mperiod)
				mfilt_fdat = tmp[0]
				mfilt_tdat = tmp[1]
			#-----------
			if mode == 'dates' : 
				retval2 = (mfilt_fdat,mfilt_tdat)
			elif mode == 'where_cond' : 
				retval2 = f" and {date_fld}>= '{mfilt_fdat}' and {date_fld}<= '{mfilt_tdat}'  "
			elif mode == 'remark' : 
				mfilt_fdat_fmt = common_fun.hns_date_2_fmtdate(mfilt_fdat,'ddmmmyy')
				mfilt_tdat_fmt = common_fun.hns_date_2_fmtdate(mfilt_tdat,'ddmmmyy')
				#---- 
				period_rmk = f"{mfilt_fdat_fmt} Upto: {mfilt_fdat_fmt} "
				retval2 = period_rmk
			#-----------
		return retval2

	#=============
	#HNS_STR(num,decimals,mode)
	#tmp = hns_str(83,6,'zero')   => 000083
	#tmp = hns_str(83745.657,2)  =>83745.66
	#tmp = hns_str(83745.65786 ,3, comma)  =>83,745.658
	#=============
	def hns_str(num,deci,mode='plain'): 
		num=float(num)
		bold_on=''
		bold_off = '' 
		if '~bold' in mode :
			mode = mode.split('~')[0]
			bold_on = '<b>'
			bold_off = '</b>'
		#----- 
		if mode == 'plain' :
			retval = f"{num:.{deci}f}"
		elif mode == 'comma' :
			retval = f"{num:,.{deci}f}"
		elif mode == 'zero' :
			num = int(num)
			retval = f"{num:0{deci}d}"
		#---- 
		return bold_on+retval+bold_off


	def hns_join_dict(dict1,dict2,fld_list1,fld_list2): 
		len_dict1 = len(dict1)
		len_dict2 = len(dict2)
		#------ 
		max_rows = len_dict1 if len_dict1>len_dict2 else len_dict2
		blank_rows = 0 if  len_dict1>len_dict2 else len_dict2 - len_dict1
		i=1
		for row in dict1 : 
			row.update({'index_id':i})
			i=i+1
		#---------- 
		i=1
		for row in dict2 : 
			row.update({'index_id':i})
			i=i+1
		#-------------------- 
		flds1 = fld_list1.split(',')
		max_flds1 = len(flds1)
		#---
		flds2 = fld_list2.split(',')
		max_flds2 = len(flds2)
		#--------------------- 
		new_dict=[]
		blank_row= [{}]
		for row in dict1 :
			mindex_id = row.get('index_id')
			new_row = {'index_id':mindex_id}
			i=0
			while i<max_flds1 : 
				tmp_fld_orig = flds1[i]
				tmp_fld_new = flds1[i]+'_1'
				tmp_val = row.get(tmp_fld_orig)
				new_row.update({tmp_fld_new:tmp_val})
				i=i+1
			#------- 
			new_row=[new_row]
			new_dict=new_dict+new_row
		#----
		if blank_rows>0 :
			start=len_dict1
			i=1
			while  i<=blank_rows :
				blank_row = {'index_id':start+i}
				blank_row = [blank_row]
				new_dict=new_dict+blank_row
				i=i+1
		#------ 
		row_sr = 1
		for row in new_dict :
			new_row = {}
			mindex_id = row.get('index_id')
			
			for row_second in dict2 :  				
				mindex_id2 = row_second.get('index_id')
				if mindex_id2 == mindex_id :
					i=0
					while i<max_flds2 : 
						tmp_fld_orig = flds2[i]
						tmp_fld_new = flds2[i]+'_2'
						tmp_val = row_second.get(tmp_fld_orig)
						new_row.update({tmp_fld_new:tmp_val})
						i=i+1
					break
					#----- 
			###frappe.msgprint(msg=f" 779  = {new_row}||{row_second}",title='Debug ' )
			row.update(new_row)
			row_sr = row_sr+1

		#frappe.msgprint(msg=f" 783 = {new_dict}||",title='Debug ' )

		return new_dict	

	def hns_update_report_choice(mreport_name,mreport_choice_list):
		mrep_choice_doctype =  'Hns Report Choice Details'
		
		all_report_choices = mreport_choice_list.split(',')
		max_choices = len(all_report_choices)
		i = 0 		
		# print("Line 482",max_choices,all_report_choices)
		while i<max_choices:
			tmp_rep_choice = all_report_choices[i].strip()
			
			if not frappe.db.exists(mrep_choice_doctype, {"report_choice":tmp_rep_choice,"report_name":mreport_name}):
				mrep_choice_doc = frappe.get_doc({
					"doctype": mrep_choice_doctype,
					"report_name": mreport_name,
					"report_choice": tmp_rep_choice,
					"variant":tmp_rep_choice,
					"allow_all_users":1 , 
					"tmp_rep_choice":1 , 
					"report_id" : f"{mreport_name} - {tmp_rep_choice} - {tmp_rep_choice}"					
					})
				mrep_choice_doc.insert(ignore_permissions=True)
				mrep_choice_doc.save(ignore_permissions=True)
				mrep_choice_doc.db_update()
				frappe.db.commit()
			i = i+1
		
		return  ''


	def hns_datetime(mdate,parameters=''):
		#return_format='string/object/float/int'
		return_format='string'
		mode=''
		retval = ''
		if len(f"{mdate}") == 0 : 
			mdate= frappe.utils.now()  
		if len(parameters)>0 :
			parameters_list = parameters.split(',')
			para_nos = len(parameters_list)
			i=0
			while i< para_nos : 
				tmp_parameter = parameters_list[i]
				#frappe.msgprint(msg=f" tmp_parameter = {tmp_parameter} ",title='debug ' )
				if 'return_format=' in tmp_parameter :            
					return_format=tmp_parameter.split('return_format=')[1]
				if 'mode=' in tmp_parameter :            
					mode=tmp_parameter.split('mode=')[1]
				i=i+1
		if mode==None : 
			mode = 'now_str'
		#---- 
		if mdate == 'now' : 
			retval=frappe.utils.now()
		elif mdate == 'today' : 
			retval=frappe.utils.today()
		elif mode == 'datestamp' : 
			retval = frappe.utils.get_timestamp(mdate)
			if return_format == 'int' : 
				retval = int(retval)
		elif mode == 'now_stamp' : 
			datestamp = frappe.utils.get_timestamp()
			datestamp=int(datestamp)
			time_str = f"{frappe.utils.now()}"
			time_str = time_str[11:19]
			time_str = time_str.replace(':','')
			retval = f'{datestamp}{time_str}'
		elif mode == 'decode_timestamp' : 
			retval == ''  
		#----- 
		if return_format == 'string' : 
			retval=f"{retval}"
		#------ 
		return retval
		
		
		# tmp = hns_datetime('now_stamp','return_format=string')
		# log(tmp)   
  
	
	def create_pivot_header_cols(mmax_columns,col_label='.',col_data_type='Data',col_align='Right',col_width=100,col_precision=2):
		ret_pivot_header_column_dict = []
		cur_col = 1
		while cur_col<= mmax_columns : 
			ccur_col = str(cur_col)
			col_label = ccur_col
			ret_pivot_header_column_dict=ret_pivot_header_column_dict+common_fun.create_cols("header_val"+ccur_col,col_label,col_data_type,col_align,col_width,col_precision)
			cur_col=cur_col+1
		return ret_pivot_header_column_dict	


	def hns_pivot_report(function_data,function_parameters):
		 
		#==================================================
		# version : 18 jun 24
		# Bug recified inc ase orf single record report
		#------------------------------------
		# version : 14 jun 24
		# Total field loop end without posting data in last row solved.
		# Totaling also tuned as for extra loop.
		#--------------------
		# VERSION : 31 may 24
		# SORTING THE HEADER 
		# parameter :  no_sort_header
		# BUG NOT FOUND - RCOLUMN 1 & 10 NO TOTALS ??? 
		# Bug also in Grand Total in 540 and 545 watt
		#=================================================
		grp_fld_list=''
		subgrp_fld_list=''
		header_fld=''
		data_fld = '' 
		parameter_list=''
		no_totals = 0
		no_sort_header = 0
		#    
		parameters_array=function_parameters.split('~')
		para_nos = len(parameters_array)
		i=0
		while i<para_nos :
			tmp_para_string = parameters_array[i]
			if  'group_fld_list=' in tmp_para_string  : 
				grp_fld_list = tmp_para_string.split('group_fld_list=')[1]
			elif  'subgrp_fld_list=' in tmp_para_string  : 
				subgrp_fld_list = tmp_para_string.split('subgrp_fld_list=')[1]
			elif  'header_fld_list=' in tmp_para_string  : 
				header_fld = tmp_para_string.split('header_fld_list=')[1]
			elif  'data_fld_list=' in tmp_para_string  : 
				data_fld = tmp_para_string.split('data_fld_list=')[1]
			elif  'parameter_list=' in tmp_para_string  : 
				parameter_list = tmp_para_string.split('parameter_list=')[1]
			
			#------ end of if condition
			i=i+1
		#------------  end of while loop
		if 'no_sort_header' in parameter_list : 
			no_sort_header = 1
		#---- 

		tmp_header = [{}]
		tmp_group_tot = []
		tmp_rows = [{}]
		return_data = [{}]
		#----
		grp_fld = grp_fld_list
		subgrp_fld = subgrp_fld_list

		#---- 
		ogrp_val = '~~~'
		osubgrp_val = '~~~'
		header_val1 = ''
		header_val2 =header_val3 = header_val4 = header_val5  = header_val6 = header_val7= header_val8= header_val9= header_val10= header_val11= header_val12 = header_val13 = header_val14 = header_val15 = header_val16 = header_val17 = header_val18 = header_val19 = header_val1
		header_val_string = ''
		group_header_string = ''
		#------
		data_val1 = 0
		data_val2 =data_val3 = data_val4 = data_val5  = data_val6 = data_val7 = data_val8 = data_val9 = data_val10 = data_val11 = data_val12 = data_val13 = data_val14 = data_val15 = data_val16 = data_val17 = data_val18 = data_val19 = data_val1
		new_size = 0

		#---- 
		group_tot1 = 0
		group_tot2 =group_tot3 = group_tot4 = group_tot5  = group_tot6  = group_tot7 = group_tot8 = group_tot9 = group_tot10 = group_tot11 = group_tot12 = group_tot13  = group_tot14 = group_tot15 = group_tot16 = group_tot17 = group_tot18 = group_tot19  = group_tot1
		#---- 
		grand_tot1 = 0 
		grand_tot2 =grand_tot3 = grand_tot4 = grand_tot5  = grand_tot6  = grand_tot7 = grand_tot8 = grand_tot9 = grand_tot10 = grand_tot11 = grand_tot12 = grand_tot13 = grand_tot14= grand_tot15= grand_tot16= grand_tot17= grand_tot18= grand_tot19 = grand_tot1
		#---- 
		group_total = 0
		grand_total = 0
		#----
		group_changed = 1
		subgrp_changed = 1 
		first_time = 1
		#===================  TO GENERATE THE PIVOT HEADER xxx

		for row in function_data : 
			if row.get('header_fld') == None :
				tmp = '' 
				row.update({'header_fld':tmp})

		sorted_function_data = function_data
		#    sorted_function_data =  sorted(function_data , key=lambda item: item[header_fld])

		
		#====================== GENERATING THE HEADER STRING 
		f_data_index = 0
		for row in sorted_function_data  :
			tmp = '' if row.get(header_fld) == None else row.get(header_fld)
			cur_header_val = '<b>'+tmp+'</b>'
			if cur_header_val not in header_val_string : 
				header_val_string = header_val_string + cur_header_val+','
		header_val_string = header_val_string[0:len(header_val_string)-1]

		#====================== SORTING AND GENERATING THE HEADER STRING 
		if no_sort_header == 0 :
			tmp_array = header_val_string.split(',')
			header_val_string = ','.join(sorted(tmp_array))
		#--------------- 
		header_val_array = header_val_string.split(',')
	
		#====================== CREATING THE HEADER VALUES 
		i=0
		while i<len(header_val_array)  : 
			cur_header_val = header_val_array[i]
			if i == 0  : 
				header_val1 = cur_header_val
			elif i == 1  :  
				header_val2 = cur_header_val                        
			elif i == 2   : 
				header_val3 = cur_header_val                        
			elif i == 3   : 
				header_val4 = cur_header_val                        
			elif i == 4   : 
				header_val5 = cur_header_val                        
			elif i == 5   : 
				header_val6 = cur_header_val                        
			elif i == 6   : 
				header_val7 = cur_header_val                        
			elif i == 7   : 
				header_val8 = cur_header_val                        
			elif i == 8   : 
				header_val9 = cur_header_val                        
			elif i == 9   : 
				header_val10 = cur_header_val                        
			elif i == 10   : 
				header_val11 = cur_header_val                        
			elif i == 11   : 
				header_val12 = cur_header_val                        
			elif i == 12   : 
				header_val13 = cur_header_val                        
			elif i == 13  : 
				header_val14 = cur_header_val                        
			elif i == 14   : 
				header_val15 = cur_header_val                        
			elif i == 15   : 
				header_val16 = cur_header_val                        
			elif i == 16  : 
				header_val17 = cur_header_val                        
			elif i == 17   : 
				header_val18 = cur_header_val                        
			else     : 
				header_val19 = 'Mixed'    
			#------
			i=i+1
		#========= end while 
				
		#================================ END FOR row in function_data  :
		return_data = [{grp_fld:'',subgrp_fld:'',   \
							'header_val1':header_val1,'header_val2':header_val2,'header_val3':header_val3,\
							'header_val4':header_val4,'header_val5':header_val5,'header_val6':header_val6,\
							'header_val7':header_val7,'header_val8':header_val8,'header_val9':header_val9,\
							'header_val10':header_val10,'header_val11':header_val11,'header_val12':header_val12,\
							'header_val13':header_val13,'header_val14':header_val14,'header_val15':header_val15,\
							'header_val16':header_val16,'header_val17':header_val17,'header_val18':header_val18,\
							'header_val19':header_val19,\
							"formatter":'blue~big~bold'}]
	#-1
		counter_val=0
		counter_val_1 = 0
		while counter_val < 2 :
	#=1


			for row in function_data  :
				tmp = '' if row.get(header_fld) == None else row.get(header_fld)
				cur_header_val = '<b>'+tmp+'</b>'
				tmp = 0 if row.get(data_fld) == None else row.get(data_fld)
				cur_data_value = tmp
				#---
				tmp = '' if row.get(grp_fld) == None else row.get(grp_fld)
				new_grp_val = tmp
				new_subgrp_val=row.get(subgrp_fld)
		
				if ogrp_val ==  '~~~' : 
					ogrp_val = new_grp_val
					osubgrp_val = new_subgrp_val
					group_total = 0
					group_changed = 0
					subgrp_changed = 0
				elif ogrp_val == new_grp_val and osubgrp_val == new_subgrp_val :
					group_changed = 0
					subgrp_changed = 0 
				elif ogrp_val == new_grp_val and osubgrp_val != new_subgrp_val :
					group_changed =  0
					subgrp_changed = 1 
				elif ogrp_val != new_grp_val  :
					group_changed =  1
					subgrp_changed = 1 

				#----------------
				
	#-4
				if group_changed == 1 or subgrp_changed ==  1 or (counter_val==0 and len(function_data) == 1):   #------ change of any group / subgroup
					if len(function_data) == 1 : 
						cgroup_tot1 = row.get('qty')
					else :
						cgroup_tot1 = common_fun.cstr(group_tot1)
	#=4                
					cgroup_tot2 = common_fun.cstr(group_tot2)
					cgroup_tot3 = common_fun.cstr(group_tot3)
					cgroup_tot4 = common_fun.cstr(group_tot4)
					cgroup_tot5 = common_fun.cstr(group_tot5)
					cgroup_tot6 = common_fun.cstr(group_tot6)
					cgroup_tot7 = common_fun.cstr(group_tot7)
					cgroup_tot8 = common_fun.cstr(group_tot8)
					cgroup_tot9 = common_fun.cstr(group_tot9)
					cgroup_tot10 = common_fun.cstr(group_tot10)
					cgroup_tot11 = common_fun.cstr(group_tot11)
					cgroup_tot12 = common_fun.cstr(group_tot12)
					cgroup_tot13 = common_fun.cstr(group_tot13)
					cgroup_tot14 = common_fun.cstr(group_tot14)
					cgroup_tot15 = common_fun.cstr(group_tot15)
					cgroup_tot16 = common_fun.cstr(group_tot16)
					cgroup_tot17 = common_fun.cstr(group_tot17)
					cgroup_tot18 = common_fun.cstr(group_tot18)
					cgroup_tot19 = common_fun.cstr(group_tot19)
					#----- 
					if first_time == 1 : 
						first_time = 0 
						tmp_grp_val = ogrp_val
					elif subgrp_changed == 1 and  group_changed == 0 : 
						tmp_grp_val = '' 
					else : 
						tmp_grp_val = ogrp_val
					#---- 
					tmp_group_tot = [{grp_fld:ogrp_val,subgrp_fld:osubgrp_val
								,data_fld :row.get(data_fld) ,\
								'header_val1':cgroup_tot1,'header_val2':cgroup_tot2,'header_val3':cgroup_tot3,\
								'header_val4':cgroup_tot4,'header_val5':cgroup_tot5,'header_val6':cgroup_tot6,\
								'header_val7':cgroup_tot7,'header_val8':cgroup_tot8,'header_val9':cgroup_tot9,\
								'header_val10':cgroup_tot10,'header_val11':cgroup_tot11,'header_val12':cgroup_tot12,\
								'header_val13':cgroup_tot13,'header_val14':cgroup_tot14,'header_val15':cgroup_tot15,\
								'header_val16':cgroup_tot16,'header_val17':cgroup_tot17,'header_val18':cgroup_tot18,\
								'header_val19':cgroup_tot19,\
								"formatter":'standard'}]                                
					return_data = return_data + tmp_group_tot  
					group_header_string = ''
					
					#---- 
					if group_changed == 1 : 
						group_changed = 0 
						subgrp_changed = 0 
					elif subgrp_changed == 1 : 
						subgrp_changed = 0 
					#---- 
					new_size = 0
					tmp_header = []
					tmp_rows = []
					#--- 
					group_total = 0
					group_tot1 = 0 
					group_tot2 =group_tot3 = group_tot4 = group_tot5  = group_tot6  = group_tot7 = group_tot8 = group_tot9 = group_tot10 = group_tot11 = group_tot12 = group_tot13  = group_tot14 = group_tot15 = group_tot16 = group_tot17 = group_tot18 = group_tot19 = group_tot1
					#---- 
					ogrp_val = new_grp_val 
					osubgrp_val = new_subgrp_val
					#-- 
					new_grp_val = row.get(grp_fld)
					new_subgrp_val=row.get(subgrp_fld)
				#------
				group_header_string = group_header_string + cur_header_val+','
				data_val1 = 0
				data_val2 =data_val3 = data_val4 = data_val5  = data_val6 = data_val7 = data_val8 = data_val9 = data_val10 = data_val11 = data_val12 = data_val13 = data_val14 = data_val15 = data_val16 = data_val17 = data_val18 = data_val19 = data_val1
				#----- 
	#-3
				counter_val_1 = counter_val_1 + 1
	#=3
				if header_val1 == cur_header_val : 
					data_val1 = cur_data_value
					group_tot1 = group_tot1+cur_data_value
					if counter_val_1>1 :
						grand_tot1 = grand_tot1+cur_data_value
				elif header_val2 == cur_header_val : 
					data_val2 = cur_data_value
					group_tot2 = group_tot2+cur_data_value
					if counter_val_1>1 :
						grand_tot2 = grand_tot2+cur_data_value
				elif header_val3 == cur_header_val : 
					data_val3 = cur_data_value
					group_tot3 = group_tot3+cur_data_value
					if counter_val_1>1 :
						grand_tot3 = grand_tot3+cur_data_value
				elif header_val4 == cur_header_val : 
					data_val4 = cur_data_value
					group_tot4 = group_tot4+cur_data_value
					if counter_val_1>1 :
						grand_tot4 = grand_tot4+cur_data_value
				elif header_val5 == cur_header_val : 
					data_val5 = cur_data_value
					group_tot5 = group_tot5+cur_data_value
					if counter_val_1>1 :
						grand_tot5 = grand_tot5+cur_data_value
				elif header_val6 == cur_header_val : 
					data_val6 = cur_data_value
					group_tot6 = group_tot6+cur_data_value
					if counter_val_1>1 :
						grand_tot6 = grand_tot6+cur_data_value
				elif header_val7 == cur_header_val : 
					data_val7 = cur_data_value
					group_tot7 = group_tot7+cur_data_value
					if counter_val_1>1 :
						grand_tot7 = grand_tot7+cur_data_value
				elif header_val8 == cur_header_val : 
					data_val8 = cur_data_value
					group_tot8 = group_tot8+cur_data_value
					if counter_val_1>1 :
						grand_tot8 = grand_tot8+cur_data_value
				
				elif header_val9 == cur_header_val : 
					data_val9 = cur_data_value
					group_tot9 = group_tot9+cur_data_value
					if counter_val_1>1 :
						grand_tot9 = grand_tot9+cur_data_value
				
				elif header_val10 == cur_header_val : 
					data_val10 = cur_data_value
					group_tot10 = group_tot10+cur_data_value
					if counter_val_1>1 :
						grand_tot10 = grand_tot10+cur_data_value
				
				elif header_val11 == cur_header_val : 
					data_val11 = cur_data_value
					group_tot11 = group_tot11+cur_data_value
					if counter_val_1>1 :
						grand_tot11 = grand_tot11+cur_data_value
				elif header_val12 == cur_header_val : 
					data_val12 = cur_data_value
					group_tot12 = group_tot12+cur_data_value
					if counter_val_1>1 :
						grand_tot12 = grand_tot12+cur_data_value
				elif header_val13 == cur_header_val : 
					data_val13 = cur_data_value
					group_tot13 = group_tot13+cur_data_value
					if counter_val_1>1 :    
						grand_tot13 = grand_tot13+cur_data_value
				elif header_val14 == cur_header_val : 
					data_val14 = cur_data_value
					group_tot14 = group_tot14+cur_data_value
					if counter_val_1>1 :
						grand_tot14 = grand_tot14+cur_data_value
				elif header_val15 == cur_header_val : 
					data_val15 = cur_data_value
					group_tot15 = group_tot15+cur_data_value
					if counter_val_1>1 :
						grand_tot15 = grand_tot15+cur_data_value
				elif header_val16 == cur_header_val : 
					data_val16 = cur_data_value
					group_tot16 = group_tot16+cur_data_value
					if counter_val_1>1 :
						grand_tot16 = grand_tot16+cur_data_value
				elif header_val17 == cur_header_val : 
					data_val17 = cur_data_value
					group_tot17 = group_tot17+cur_data_value
					if counter_val_1>1 :
						grand_tot17 = grand_tot17+cur_data_value
				elif header_val18 == cur_header_val : 
					data_val18 = cur_data_value
					group_tot18 = group_tot18+cur_data_value
					if counter_val_1>1 :
						grand_tot18 = grand_tot18+cur_data_value
				else  :  #---- MIXED      
					data_val19 = cur_data_value
					group_tot19 = group_tot19+cur_data_value
					if counter_val_1>1 :
						grand_tot19 = grand_tot19+cur_data_value
				#------ 
				group_total = group_total+cur_data_value
				#----- 
				grand_total = grand_total+cur_data_value
				#----- 
				ogrp_val = new_grp_val 
				osubgrp_val = new_subgrp_val
				
	#-2
				if counter_val==1 :
					break
			counter_val=counter_val+1
	#=2
		#=====================  END OF LOOP FOR row in function_data
			
		cgrand_tot1 = common_fun.cstr(grand_tot1)
		cgrand_tot2 = common_fun.cstr(grand_tot2)
		cgrand_tot3 = common_fun.cstr(grand_tot3)
		cgrand_tot4 = common_fun.cstr(grand_tot4)
		cgrand_tot5 = common_fun.cstr(grand_tot5)
		cgrand_tot6 = common_fun.cstr(grand_tot6)
		cgrand_tot7 = common_fun.cstr(grand_tot7)
		cgrand_tot8 = common_fun.cstr(grand_tot8)
		cgrand_tot9 = common_fun.cstr(grand_tot9)
		cgrand_tot10 = common_fun.cstr(grand_tot10)
		cgrand_tot11 = common_fun.cstr(grand_tot11)
		cgrand_tot12 = common_fun.cstr(grand_tot12)
		cgrand_tot13 = common_fun.cstr(grand_tot13)
		cgrand_tot14 = common_fun.cstr(grand_tot14)
		cgrand_tot15 = common_fun.cstr(grand_tot15)
		cgrand_tot16 = common_fun.cstr(grand_tot16)
		cgrand_tot17 = common_fun.cstr(grand_tot17)
		cgrand_tot18 = common_fun.cstr(grand_tot18)
		cgrand_tot19 = common_fun.cstr(grand_tot19)
		#--------------- 
		
		grand_tot_dict = [{grp_fld:'Grand Total',subgrp_fld:'',data_fld :grand_total,\
											'header_val1':cgrand_tot1,'header_val2':cgrand_tot2,'header_val3':cgrand_tot3,\
											'header_val4':cgrand_tot4,'header_val5':cgrand_tot5,'header_val6':cgrand_tot6,\
											'header_val7':cgrand_tot7,'header_val8':cgrand_tot8,'header_val9':cgrand_tot9,\
											'header_val10':cgrand_tot10,'header_val11':cgrand_tot11,'header_val12':cgrand_tot12,\
											'header_val13':cgrand_tot13,'header_val14':cgrand_tot14,'header_val15':cgrand_tot15,\
											'header_val16':cgrand_tot16,'header_val17':cgrand_tot17,'header_val18':cgrand_tot18,\
											'header_val19':cgrand_tot19,\
											"formatter":'red~big~bold'}]
		if no_totals == 0 :
	#-11
			return_data = return_data + grand_tot_dict
	#=11
		return return_data
	

	def get_chart_data_dyn(data,columns_string,legend_string,mfilt_graph_type):
		#================================================ 
		# Created : 20 May 24 
		# USAGE :  chart_data = get_chart_data_dyn(chart_sql,"group_name,rate,amt,qty",mchart_group_by)
		#================================================ 
		column_array = columns_string.split(',')
		#---- 
		legend_string = columns_string if len(legend_string) == 0 else legend_string
		legend_array = legend_string.split(',')
		#---- 
		if isinstance(data, str): 
			data = frappe.db.sql(data, as_dict=1)
		datasets = []
		datasets2 = []
		datasets3 = []
		datasets4 = []
		datasets5 = []
		datasets6 = []
		labels = []
		#
		tot_flds = len(column_array)-1  #---- 1 label tot_flds => data fields
		if tot_flds<=0  :
			retval ={}
		else : 
			label =column_array[0]
			chart_name = legend_array[0]
			fld1 = column_array[1]
			if tot_flds>=2 : 
				fld2 = column_array[2]
			if tot_flds>=3 : 
				fld3 = column_array[3]
			if tot_flds>=4 : 
				fld4 = column_array[4]
			if tot_flds>=5 : 
				fld5 = column_array[5]
			if tot_flds>=6 : 
				fld6 = column_array[6]
			#-- 
			for row in data:
				labels.append(row.get(label).upper())
				datasets.append(row.get(fld1))
				if tot_flds>=2 : 
					datasets2.append(row.get(fld2))
				if tot_flds>=3 : 
					datasets3.append(row.get(fld3))
				if tot_flds>=4 : 
					datasets4.append(row.get(fld4))
				if tot_flds>=5 : 
					datasets5.append(row.get(fld5))
				if tot_flds>=6 : 
					datasets6.append(row.get(fld6))
			#------------------------
			if tot_flds==1 : 
				chart = {"data": {"labels": labels, "datasets": [{'name':legend_array[1], 'values':datasets} ] } } 
			if tot_flds==2 : 
				chart = {"data": {"labels": labels, "datasets": [{'name':legend_array[1],'values':datasets},{'name':legend_array[2],'values':datasets2} ] }}
			if tot_flds==3 : 
				chart = {"data": {"labels": labels, "datasets": [{'name':legend_array[1],'values':datasets},{'name':legend_array[2],'values':datasets2},{'name':legend_array[3],'values':datasets3} ] }}
			if tot_flds==4 : 
				chart = {"data": {"labels": labels, "datasets": [{'name':legend_array[1],'values':datasets},{'name':legend_array[2],'values':datasets2},{'name':legend_array[3],'values':datasets3},{'name':legend_array[4],'values':datasets4}  ] }}
			
			if tot_flds==5 : 
				chart = {"data": {"labels": labels, "datasets": [{'name':legend_array[1],'values':datasets},{'name':legend_array[2],'values':datasets2},{'name':legend_array[3],'values':datasets3},{'name':legend_array[4],'values':datasets4},{'name':legend_array[5],'values':datasets5}  ] }}
			if tot_flds==6 : 
				chart = {"data": {"labels": labels, "datasets": [{'name':legend_array[1],'values':datasets},{'name':legend_array[2],'values':datasets2},{'name':legend_array[3],'values':datasets3},{'name':legend_array[4],'values':datasets4},{'name':legend_array[5],'values':datasets5},{'name':legend_array[6],'values':datasets6}  ] }}
			#------- 
			chart["type"] = mfilt_graph_type.lower()
			chart["colors"] = ['red','blue','green','yellow','purple','black']
			chart["title"] = chart_name.upper()
			#chart["height"] = 480
			chart["truncateLegends"] = True 
			chart["valuesOverPoints"] = 1 
			#chart["isNavigable"] = 1
			#chart["stacked"] = 1 
			chart["axisOptions"] = {"IsSeries" :False , "heatline" : 1,"spline" : 1} 
			retval = chart
		#===========================  end of if 
		return retval 


	def hns_pre_pivot_report(function_data,function_parameters): 
		#============================================================================
		# VERSION : 31ST MAY 23
		#tmp_header_field = 'header_fld_list=size'
		#tmp_data_field = 'data_fld_list=qty'
		#tmp_parameters = 'parameter_list=no_sort_header'
		#report_parameters = f"{tmp_header_field}~{tmp_data_field}~{tmp_parameters}"
		#tmp_final_report_data = hns_pre_pivot_report(report_data,report_parameters)
		#============================================================================

		grp_fld_list=''
		subgrp_fld_list=''
		header_fld=''
		data_fld = '' 
		parameter_list=''
		no_totals = 0
		no_sort_header = 0 
		#    
		parameters_array=function_parameters.split('~')
		para_nos = len(parameters_array)
		i=0
		while i<para_nos :
			tmp_para_string = parameters_array[i]
			if  'header_fld_list=' in tmp_para_string  : 
				header_fld = tmp_para_string.split('header_fld_list=')[1]
			elif  'data_fld_list=' in tmp_para_string  : 
				data_fld = tmp_para_string.split('data_fld_list=')[1]
			elif  'parameter_list=' in tmp_para_string  : 
				parameter_list = tmp_para_string.split('parameter_list=')[1]
			
			#------ end of if condition
			i=i+1
		#------------  end of while loop
		if 'no_sort_header' in parameter_list : 
			no_sort_header = 1
		#---- 
		#frappe.msgprint(msg=f" grp_fld_list = {grp_fld_list}   ",title='debug ' )  
		tmp_header = [{}]
		tmp_group_tot = []
		tmp_rows = [{}]
		return_data = [{}]
		#----
		grp_fld = grp_fld_list
		subgrp_fld = subgrp_fld_list
		#---- 
		header_val1 = ''
		header_val2 =header_val3 = header_val4 = header_val5  = header_val6 = header_val7= header_val8= header_val9= header_val10= header_val11= header_val12 = header_val13 = header_val14 = header_val15 = header_val16 = header_val17 = header_val18 = header_val19 = header_val1
		header_val_string = ''
		group_header_string = ''
		#------
		data_val1 = 0
		data_val2 =data_val3 = data_val4 = data_val5  = data_val6 = data_val7 = data_val8 = data_val9 = data_val10 = data_val11 = data_val12 = data_val13 = data_val14 = data_val15 = data_val16 = data_val17 = data_val18 = data_val19 = data_val1
		new_size = 0
		group_changed = 1
		subgrp_changed = 1 
		first_time = 1
		#===================  TO GENERATE THE PIVOT HEADER 
		
		for row in function_data : 
			if row.get('header_fld') == None : 
				tmp = '-' 
				row.update({'header_fld':tmp})
		sorted_function_data = function_data

		#====================== GENERATING THE HEADER STRING 
		for row in sorted_function_data  :
			tmp = '' if row.get(header_fld) == None else row.get(header_fld)
			cur_header_val = '<b>'+tmp+'</b>'
			if cur_header_val not in header_val_string : 
				header_val_string = header_val_string + cur_header_val+','
		header_val_string = header_val_string[0:len(header_val_string)-1]
		#====================== SORTING AND GENERATING THE HEADER STRING 
		if no_sort_header == 0 : 
			tmp_array = header_val_string.split(',')
			header_val_string = ','.join(sorted(tmp_array))
		header_val_array = header_val_string.split(',')
		#====================== CREATING THE HEADER VALUES 
		i=0
		while i<len(header_val_array)  : 
			cur_header_val = header_val_array[i]                        
			if i == 0  : 
				header_val1 = cur_header_val
			elif i == 1  :  
				header_val2 = cur_header_val                        
			elif i == 2   : 
				header_val3 = cur_header_val                        
			elif i == 3   : 
				header_val4 = cur_header_val                        
			elif i == 4   : 
				header_val5 = cur_header_val                        
			elif i == 5   : 
				header_val6 = cur_header_val                        
			elif i == 6   : 
				header_val7 = cur_header_val                        
			elif i == 7   : 
				header_val8 = cur_header_val                        
			elif i == 8   : 
				header_val9 = cur_header_val                        
			elif i == 9   : 
				header_val10 = cur_header_val                        
			elif i == 10   : 
				header_val11 = cur_header_val                        
			elif i == 11   : 
				header_val12 = cur_header_val                        
			elif i == 12   : 
				header_val13 = cur_header_val                        
			elif i == 13  : 
				header_val14 = cur_header_val                        
			elif i == 14   : 
				header_val15 = cur_header_val                        
			elif i == 15   : 
				header_val16 = cur_header_val                        
			elif i == 16  : 
				header_val17 = cur_header_val                        
			elif i == 17   : 
				header_val18 = cur_header_val                        
			else     : 
				header_val19 = 'Mixed'    
			#------
			i=i+1
		#========= end while 
		#================================ END FOR row in function_data  :
		pivot_header_data = [{grp_fld:'',subgrp_fld:'',   \
							'header_val1':header_val1,'header_val2':header_val2,'header_val3':header_val3,\
							'header_val4':header_val4,'header_val5':header_val5,'header_val6':header_val6,\
							'header_val7':header_val7,'header_val8':header_val8,'header_val9':header_val9,\
							'header_val10':header_val10,'header_val11':header_val11,'header_val12':header_val12,\
							'header_val13':header_val13,'header_val14':header_val14,'header_val15':header_val15,\
							'header_val16':header_val16,'header_val17':header_val17,'header_val18':header_val18,\
							'header_val19':header_val19,\
							"formatter":'blue~big~bold'}]

		#frappe.msgprint(msg=f" return_data = {return_data}   ",title='debug ' )  
		for row in sorted_function_data  :
			tmp = '' if row.get(header_fld) == None else row.get(header_fld)
			cur_header_val = '<b>'+tmp+'</b>'
			#----- 
			tmp = '-' if row.get(data_fld) == None else row.get(data_fld)
			cur_data_value = tmp
			#------
			data_val1 = 0
			data_val2 =data_val3 = data_val4 = data_val5  = data_val6 = data_val7 = data_val8 = data_val9 = data_val10 = data_val11 = data_val12 = data_val13 = data_val14 = data_val15 = data_val16 = data_val17 = data_val18 = data_val19 = data_val1
			#----- 
			if header_val1 == cur_header_val : 
				row.update({'header_val1':cur_data_value})
			elif header_val2 == cur_header_val : 
				row.update({'header_val2':cur_data_value})
				data_val2 = cur_data_value
			elif header_val3 == cur_header_val : 
				row.update({'header_val3':cur_data_value})
				data_val3 = cur_data_value
			elif header_val4 == cur_header_val : 
				row.update({'header_val4':cur_data_value})
			elif header_val5 == cur_header_val : 
				row.update({'header_val5':cur_data_value})
			elif header_val6 == cur_header_val : 
				row.update({'header_val6':cur_data_value})
			elif header_val7 == cur_header_val : 
				row.update({'header_val7':cur_data_value})
			elif header_val8 == cur_header_val : 
				row.update({'header_val8':cur_data_value})
			elif header_val9 == cur_header_val : 
				row.update({'header_val9':cur_data_value})
			elif header_val10 == cur_header_val : 
				row.update({'header_val10':cur_data_value})
			elif header_val11 == cur_header_val : 
				row.update({'header_val11':cur_data_value})
			elif header_val12 == cur_header_val : 
				row.update({'header_val12':cur_data_value})
			elif header_val13 == cur_header_val : 
				row.update({'header_val13':cur_data_value})
			elif header_val14 == cur_header_val : 
				row.update({'header_val14':cur_data_value})
			elif header_val15 == cur_header_val : 
				row.update({'header_val15':cur_data_value})
			elif header_val16 == cur_header_val : 
				row.update({'header_val16':cur_data_value})
			elif header_val17 == cur_header_val : 
				row.update({'header_val17':cur_data_value})
			elif header_val18 == cur_header_val : 
				row.update({'header_val18':cur_data_value})
			else  :  #---- MIXED      if header_val10 == cur_header_val : 
				row.update({'header_val19':cur_data_value})
			#----------------
			#frappe.msgprint(msg=f" tmp_group_tot = {tmp_group_tot}   ",title='debug ' )  
		#=====================  END OF LOOP FOR row in function_data
		return_data = pivot_header_data  + sorted_function_data
		#return_data =  sorted_function_data
		return return_data




	def hns_cross_tab_report(function_data,function_parameters): 
		grp_fld_list=''
		subgrp_fld_list=''
		header_fld=''
		data_fld = '' 
		parameter_list=''
		#    
		parameters_array=function_parameters.split('~')
		para_nos = len(parameters_array)
		i=0
		while i<para_nos :
			tmp_para_string = parameters_array[i]
			if  'group_fld_list=' in tmp_para_string  : 
				grp_fld_list = tmp_para_string.split('group_fld_list=')[1]
			elif  'subgrp_fld_list=' in tmp_para_string  : 
				subgrp_fld_list = tmp_para_string.split('subgrp_fld_list=')[1]
			elif  'header_fld_list=' in tmp_para_string  : 
				header_fld = tmp_para_string.split('header_fld_list=')[1]
			elif  'data_fld_list=' in tmp_para_string  : 
				data_fld = tmp_para_string.split('data_fld_list=')[1]
			elif  'parameter_list=' in tmp_para_string  : 
				parameter_list = tmp_para_string.split('parameter_list=')[1]
			
			#------ end of if condition
			i=i+1
		#------------  end of while loop
		#frappe.msgprint(msg=f" grp_fld_list = {grp_fld_list}   ",title='debug ' )  
		tmp_header = [{}]
		tmp_group_tot = []
		tmp_rows = [{}]
		return_data = [{}]
		#----
		grp_fld = grp_fld_list
		subgrp_fld = subgrp_fld_list
		#---- 
		ogrp_val = '~~~'
		osubgrp_val = '~~~'
		header_val1 = ''
		header_val2 =header_val3 = header_val4 = header_val5  = header_val6 = header_val1
		header_val_string = ''
		#------
		data_val1 = 0
		data_val2 =data_val3 = data_val4 = data_val5  = data_val6 = data_val1
		new_size = 0
		#---- 
		#grand_tot1 = 0 
		#grand_tot2 =grand_tot3 = grand_tot4 = grand_tot5  = grand_tot6 = grand_tot1
		#---- 
		group_tot1 = 0 
		group_tot2 =group_tot3 = group_tot4 = group_tot5  = group_tot6 = group_tot1
		#---- 
		cgroup_tot1 = ''
		cgroup_tot2 =cgroup_tot3 = cgroup_tot4 = cgroup_tot5  = cgroup_tot6 = cgroup_tot1
		#---- 
		subgrp_tot1 = 0 
		subgrp_tot2 =subgrp_tot3 = subgrp_tot4 = subgrp_tot5  = subgrp_tot6 = subgrp_tot1
		#---- 
		csubgrp_tot1 = ''
		csubgrp_tot2 =csubgrp_tot3 = csubgrp_tot4 = csubgrp_tot5  = csubgrp_tot6 = csubgrp_tot1
		#---- 
		group_total = 0
		grand_total = 0
		#----
		group_changed = 1
		subgrp_changed = 1 
		first_time = 1
		for row in function_data  :
			cur_header_val = row.get(header_fld)
			cur_data_value = row.get(data_fld)
			#---
			new_grp_val = row.get(grp_fld)
			new_subgrp_val=row.get(subgrp_fld)
			if ogrp_val ==  '~~~' : 
				ogrp_val = new_grp_val
				osubgrp_val = new_subgrp_val
				group_total = 0
				group_changed = 0
				subgrp_changed = 0 
			elif ogrp_val == new_grp_val and osubgrp_val == new_subgrp_val :
				group_changed = 0
				subgrp_changed = 0 
			elif ogrp_val == new_grp_val and osubgrp_val != new_subgrp_val :
				group_changed =  0
				subgrp_changed = 1 
			elif ogrp_val != new_grp_val  :
				group_changed =  1
				subgrp_changed = 1 
			#------ 
			#---
			if 1==1   : 
				if cur_header_val in header_val_string : 
					new_size = 0
				if group_changed == 1 or subgrp_changed ==  1 : 
					nothing = 1
				else :   # if ogrp_val == new_grp_val and osubgrp_val == new_subgrp_val : 
					new_size = 1
					header_val_string = header_val_string + cur_header_val+','
				"""
				else : 
					new_size = 1
					header_val_string =''
				"""
				#----- 
				# frappe.msgprint(msg=f" cur_header_val : {cur_header_val} header_val_string : {header_val_string}   Old :  {ogrp_val} - {osubgrp_val}    New : {new_grp_val} - {new_subgrp_val} ",title='debug ' ) 
				#---
				if new_size == 1 : 
					if len(header_val1) == 0  : 
						header_val1 = cur_header_val                        
					elif len(header_val2) == 0  : 
						header_val2 = cur_header_val                        
					elif len(header_val1) == 0  : 
						header_val3 = cur_header_val                        
					elif len(header_val3) == 0  : 
						header_val3 = cur_header_val                        
					elif len(header_val4) == 0  : 
						header_val4 = cur_header_val                        
					elif len(header_val5) == 0  : 
						header_val5 = cur_header_val                        
					elif len(header_val6) == 0  : 
						header_val6 = cur_header_val    
			#----------------
			if group_changed == 1 or subgrp_changed ==  1  :   #------ change of any group / subgroup
				cgroup_tot1 = common_fun.cstr(group_tot1)
				cgroup_tot2 = common_fun.cstr(group_tot2)
				cgroup_tot3 = common_fun.cstr(group_tot3)
				cgroup_tot4 = common_fun.cstr(group_tot4)
				cgroup_tot5 = common_fun.cstr(group_tot5)
				cgroup_tot6 = common_fun.cstr(group_tot6)
				#----- 
				if first_time == 1 : 
					first_time = 0 
					tmp_grp_val = ogrp_val
				elif subgrp_changed == 1 and  group_changed == 0 : 
					tmp_grp_val = '' 
				else : 
					tmp_grp_val = ogrp_val
				#---- 
				#frappe.msgprint(msg=f" tmp : ( subgrp_changed : {subgrp_changed} {tmp_grp_val} ----- Old :  {ogrp_val} - {osubgrp_val}    New : {new_grp_val} - {new_subgrp_val} ",title='debug ' ) 
				tmp_header = [{grp_fld:ogrp_val,subgrp_fld:osubgrp_val,header_fld :header_val_string ,   \
									'header_val1':header_val1,'header_val2':header_val2,'header_val3':header_val3,\
									'header_val4':header_val4,'header_val5':header_val5,'header_val6':header_val6,\
									"formatter":'blue~big~bold'}]
				tmp_group_tot = [{grp_fld:'',subgrp_fld:'',data_fld :group_total ,\
											'header_val1':cgroup_tot1,'header_val2':cgroup_tot2,'header_val3':cgroup_tot3,\
											'header_val4':cgroup_tot4,'header_val5':cgroup_tot5,'header_val6':cgroup_tot6,\
											"formatter":'red'}]
				#tmp_rows = tmp_rows + [{'header_val1':data_val1,'header_val2':data_val2,'header_val3':data_val3,'header_val4':data_val4,'header_val5':data_val5,'header_val6':data_val6}]
				#frappe.msgprint(msg=f" tmp_header = {tmp_header}   ",title='debug ' )  
				return_data = return_data + tmp_header + tmp_group_tot
				#---- 
				if group_changed == 1 : 
					group_changed = 0 
					subgrp_changed = 0 
				elif subgrp_changed == 1 : 
					subgrp_changed = 0 
				#---- 
				new_size = 0
				tmp_header = []
				tmp_rows = []
				#--- 
				header_val1 = ''
				header_val2 =header_val3 = header_val4 = header_val5  = header_val6 = header_val1
				header_val_string = ''
				#---- 
				group_total = 0
				group_tot1 = 0 
				group_tot2 =group_tot3 = group_tot4 = group_tot5  = group_tot6 = group_tot1
				#---- 
				ogrp_val = new_grp_val 
				osubgrp_val = new_subgrp_val
				#-- 
				new_grp_val = row.get(grp_fld)
				new_subgrp_val=row.get(subgrp_fld)
				#---------- 
				header_val_string =  cur_header_val+','
				header_val1 = cur_header_val
			#----------- 
			data_val1 = 0
			data_val2 =data_val3 = data_val4 = data_val5  = data_val6 = data_val1
			#-------- 
			if header_val1 == cur_header_val : 
				data_val1 = cur_data_value
				group_tot1 = group_tot1+cur_data_value
			elif header_val2 == cur_header_val : 
				data_val2 = cur_data_value
				group_tot2 = group_tot2+cur_data_value
			elif header_val3 == cur_header_val : 
				data_val3 = cur_data_value
				group_tot3 = group_tot3+cur_data_value
			elif header_val4 == cur_header_val : 
				data_val4 = cur_data_value
				group_tot4 = group_tot4+cur_data_value
			elif header_val5 == cur_header_val : 
				data_val5 = cur_data_value
				group_tot5 = group_tot5+cur_data_value
			elif header_val6 == cur_header_val : 
				data_val6 = cur_data_value
				group_tot6 = group_tot6+cur_data_value
			#------ 
			group_total = group_total+cur_data_value
			#----- 
			grand_total = grand_total+cur_data_value
			#---------
			#----- 
			ogrp_val = new_grp_val 
			osubgrp_val = new_subgrp_val
		#=====================  END OF LOOP FOR row in function_data
		return_data = return_data + [{grp_fld:'Grand Total',subgrp_fld:'',data_fld :grand_total,"formatter":'red~big~bold'}]
		return return_data

	# def create_summary_data(combo_sql,grp_name): 
	# 	blank_data = [{}]
	# 	tmp_data = frappe.db.sql(combo_sql, as_dict=True)
	# 	tmp_data =  sorted(tmp_data , key=lambda item: item['total'], reverse=True)
	# 	#---------
	# 	tot_amount1 = 0 
	# 	tot_amount2 = 0 
	# 	tot_qty1 = 0 
	# 	combo_hdr=[{'group_name':'<b>'+grp_name+'</b>'}]
	# 	for row in tmp_data : 
	# 		camount1  = row.get('total')
	# 		camount2  = row.get('grand_total')
	# 		cqty1 = row.get('total_qty')
	# 		if camount1 == None : camount1=0
	# 		if camount2 == None : camount2=0
	# 		if cqty1 == None : cqty1=0
	# 		tot_amount1 = tot_amount1+camount1
	# 		tot_amount2 = tot_amount2+camount2
	# 		tot_qty1 = tot_qty1+cqty1
	# 		#---- 
	# 		method_url = api_url+'hns_common_fun.cstr'
	# 		number_list = str(tot_amount1)+','+str(tot_amount2) +','+str(tot_qty1) 
	# 		data = {'number_list':number_list,'decimals':0,'mode':'in'}
	# 		response = frappe.make_post_request(method_url,data = data,headers=headers)
	# 		response = response['retval']
	# 		#--- 
	# 		ctot_amount1 = response[0]
	# 		ctot_amount2 = response[1]
	# 		ctot_qty1 = response[2]
	# 	combo_ftr = [{'group_name':'<b>Totals</b>','total':ctot_amount1,'grand_total':ctot_amount2,'total_qty':ctot_qty1}]
	# 	for row in tmp_data : 
	# 		ctot_per = round(row.get('total')*100/tot_amount1,0)
	# 		cgrand_tot_per = round(row.get('grand_total')*100/tot_amount2,0)
	# 		ctot_qty_per = round(row.get('total_qty')*100/tot_qty1,0)
	# 		#------------
	# 		ctotal = row.get('total')
	# 		cgrand_total = row.get('grand_total')
	# 		ctotal_qty = row.get('total_qty')
	# 		#--- 
	# 		method_url = api_url+'hns_common_fun.cstr'
	# 		number_list = str(ctotal)+','+str(cgrand_total) +','+str(ctotal_qty) 
	# 		data = {'number_list':number_list,'decimals':0,'mode':'in'}
	# 		response = frappe.make_post_request(method_url,data = data,headers=headers)
	# 		response = response['retval']
	# 		#--- 
	# 		ctotal = response[0]
	# 		cgrand_total = response[1]
	# 		ctotal_qty = response[2]
	# 		#----- 
	# 		row.update({'total':ctotal})
	# 		row.update({'grand_total':cgrand_total})
	# 		row.update({'total_qty':ctotal_qty})
	# 		#------------
	# 		row.update({'total_per':ctot_per})
	# 		row.update({'total_qty_per':ctot_qty_per})
	# 		row.update({'grand_total_per':cgrand_tot_per})
	# 	tmp_data = combo_hdr+tmp_data+combo_ftr+blank_data
	# 	return tmp_data
	
	def hns_report_grp_subgrp_old(report_data,parameters,optional_parameters1='',optional_parameters2='',bold=True):
		
		#======= 
		#version : 18 jun 24 
		#Bug rectified in Group and SubGroup totalling
		#-------
		#version : 14 jun 24 : 3:44 pm
		#Totalling bugs rectified
		#version : 16 may 24 : 4:12 pm 
		#introduced new parameter : only_report_summary - thus you can print only summary also 
		#fine tuned the summary option for only group reports -earlier it was good for reports with gorup + subgroups
		#improved the reading of HNS PARAMETERS : earlier it was using link 
		#introduced HEADERS FOR GROUP (optional)
		#intoduced the FORMATTER OPTION : for coloured group, subgroup totals 
		#group header_parameter_list = 2 modes : a.string b.dynamic column value as header (format : column_name=Label)
		#introduced option of GROUP_PAGE_EJECT - achieved through FORMATTER in the client code section
		#function compatible with FLOAT TOTAL COLUMNS instead of the earlier DATA TOTAL COLUMNS (STRING BASED) => removed comma string in totals 
		#fine tuned totals & everything for group / subgroup both options
		#suppress group / subgroup headers when  group / subgroup separate columns
		#new option  =>show_report_summary :  append report summary (useful when Group & Subgroup in report) 
		#developed for trial balance 
		#----- for function being called through api call  
		#report_data= frappe.form_dict.report_data
		#report_data = json.loads(report_data)
		#parameters= frappe.form_dict.parameters
		#----- global parameters
		mdefault_grand_total_format = read_parameter("Group Subgroup Totals Format","default_grand_total_format")
		mdefault_group_total_format = read_parameter("Group Subgroup Totals Format","default_group_total_format")
		mdefault_subgroup_total_format = read_parameter("Group Subgroup Totals Format","default_subgroup_total_format")
		mdefault_row_format = read_parameter("Group Subgroup Totals Format","default_row_format")
		mdefault_std_label = read_parameter("Group Subgroup Totals Format","default_std_label")
		group_f_symb = ""
		group_t_symb = ""
		sub_group_f_symb = ""
		sub_group_t_symb = ""
		sub_group_f_symb = ""
		grand_f_symb = ""
		grand_t_symb = ""
		group_hdr = ""
		sub_group_hdr = ""
		if mdefault_std_label.lower() == "true":
			group_f_symb = "<=="
			group_t_symb = "==>"
			sub_group_f_symb = "<="
			sub_group_t_symb = "=>"
			grand_f_symb = "<=="
			grand_t_symb = "==>"
			group_hdr = "===="			
			sub_group_hdr = "=="
		mgroup_header_format = 'green'
		mgrand_total_format = 'big~red'
		mgroup_total_format = 'maroon'
		msubgroup_total_format = 'blue'
		mrow_format = 'large'
		mcompact_group_total_name = 'yes'
		mbold_on = "<b>" if bold== True else ""
		mbold_off = "</b>" if bold== True else ""
		# print("Line 1570 ",mbold_on)
		#------- 
		
		def group_header(header_mode,header_label,header_fld,header_details): 
			#----- function to print the group header ONLY in case the GROUP_HEADERS is ON 
			header_label = '' if header_label==None else header_label
			header_fld = '' if header_fld == None else header_fld
			header_details = '' if header_details == None else header_details
			#--
			if header_mode == 'column' : 
				#---- in this mode (when "=" is in the header parameter string) the header is a data column from the group
				header_data =  [{'sort_order':nsort_order+'aa',main_fld:header_label+': '+row.get(header_fld),"formatter":mgroup_header_format}]
			else :
				header_data = [{'sort_order':nsort_order+'aa',main_fld:header_details,"formatter":mgroup_header_format}]
			return header_data
		
		
		
		###======== <<< Start Hns Global Parameter Table table reading : 20/04/2024 >>> ======================

		para_hdr_name='Global - Group Subgroup Totals Format'
		para_record_details = frappe.get_doc('Hns Parameters', {'mode':'Global','global_system_name':'Group Subgroup Totals Format'})
		
		for row in para_record_details.parameters :
			if row.get('parameter_name')=='default_grand_total_format':
				mgrand_total_format=row.get('parameter_value')
			elif row.get('parameter_name')=='default_group_total_format':
				mgroup_total_format=row.get('parameter_value')        
			elif row.get('parameter_name')=='default_subgroup_total_format':
				msubgroup_total_format=row.get('parameter_value')         
			elif row.get('parameter_name')=='default_row_format':
				mrow_format=row.get('parameter_value')         
			elif row.get('parameter_name')=='default_group_header_format':
				mgroup_header_format=row.get('parameter_value')        
			elif row.get('parameter_name')=='compact_group_total_name':
				mcompact_group_total_name = row.get('parameter_value')         
		
		###======== <<< End Parameter Table Data Incorporation >>> ======================    
		#==========================   START OF PARAMETER STRING PROCESSING 
		#mgroup_total_format = 'green~page_eject'
		#mgroup_total_format = 'maroon~bold~big'
		#----- 
		parameters = parameters.split(',')
		tot_para = len(parameters)
		#--- 
		mode=parameters[0]
		grp_fld=parameters[1]
		subgrp_fld=parameters[2]
		main_fld=parameters[3]
		tot_fld1=''
		tot_fld2=tot_fld3=tot_fld4=tot_fld5=tot_fld6=tot_fld7=tot_fld8=tot_fld9=tot_fld10=tot_fld11=tot_fld12=tot_fld13=tot_fld14=tot_fld15=tot_fld16=tot_fld17=tot_fld18=tot_fld19=tot_fld1 
		if tot_para >4 : 
			tot_fld1=parameters[4]
			tot_fld1=tot_fld1.strip()
		if tot_para >5 : 
			tot_fld2=parameters[5]
			tot_fld2=tot_fld2.strip()
		if tot_para >6 : 
			tot_fld3=parameters[6]
			tot_fld3=tot_fld3.strip()
		if tot_para >7 : 
			tot_fld4=parameters[7]
			tot_fld4=tot_fld4.strip()
		if tot_para >8 : 
			tot_fld5=parameters[8]
			tot_fld5=tot_fld5.strip()
		if tot_para >9 : 
			tot_fld6=parameters[9]
			tot_fld6=tot_fld6.strip()
		if tot_para >10 : 
			tot_fld7=parameters[10]
			tot_fld7=tot_fld7.strip()
		if tot_para >11 : 
			tot_fld8=parameters[11]
			tot_fld8=tot_fld8.strip()
		if tot_para >12 : 
			tot_fld9=parameters[12]
			tot_fld9=tot_fld9.strip()
		if tot_para >13 : 
			tot_fld10=parameters[13]
			tot_fld10=tot_fld10.strip()
		if tot_para >14 : 
			tot_fld11=parameters[14]
			tot_fld11=tot_fld11.strip()
		if tot_para >15 : 
			tot_fld12=parameters[15]
			tot_fld12=tot_fld12.strip()
		if tot_para >16 : 
			tot_fld13=parameters[16]
			tot_fld13=tot_fld13.strip()
		if tot_para >17 : 
			tot_fld14=parameters[17]
			tot_fld14=tot_fld14.strip()
		if tot_para >18 : 
			tot_fld15=parameters[18]
			tot_fld15=tot_fld15.strip()
		if tot_para >19 : 
			tot_fld16=parameters[19]
			tot_fld16=tot_fld16.strip()
		if tot_para >20 : 
			tot_fld17=parameters[20]
			tot_fld17=tot_fld17.strip()
		if tot_para >21 : 
			tot_fld18=parameters[21]
			tot_fld18=tot_fld18.strip()
		if tot_para >22 : 
			tot_fld19=parameters[22]
			tot_fld19=tot_fld19.strip()
		
		#------ 
		deci=0 
		omode = mode 
		tmp = mode.split('~')
		mode = tmp[0]
		#no_totals_option = 0 
		#no_sub_totals_option = 0 
		no_totals_option = 0 
		no_sub_totals_option = 0 
		#no_grp_totals_option = 0


		group_page_eject = 0 
		mshow_grp_subgrp_summary = 0 
		monly_grp_subgrp_summary = 0    
		report_subgroup = 1 if len(subgrp_fld)>0 else 0
		
		#----- 
		if 'no_totals' in omode : 
			no_totals_option = 1
		if 'no_sub_totals' in omode : 
			no_sub_totals_option = 1
		#if 'no_subgrp_totals' in omode :
		#	no_grp_totals_option = 1	
		
		
		if 'group_page_eject' in omode : 
			group_page_eject = 1
			#---------- required to add page eject in format if group page eject option selected 
			mgroup_total_format = mgroup_total_format+'~page_eject'
		if 'decimals=' in omode : 
			tmp_decimals = omode.split('decimals=')
			tmp_decimals = tmp_decimals[1]
			tmp_decimals = tmp_decimals.split('~')[0]
			deci = int(tmp_decimals)
		if 'show_report_summary' in omode : 
			mshow_grp_subgrp_summary = 1     
		if 'only_report_summary' in omode : 
			monly_grp_subgrp_summary = 1     	
		
		mformatter_col_tot = 5
		mformatter_col_fld = ""		
		for a in omode.split('~'):
			if re.search('formatter_col:',a):				
				if a[0:14] == "formatter_col:":
					ar = a.split(':')					
					mformatter_col_tot= ar[1]					
			if re.search('formatter_fld:',a):
				if a[0:14] == "formatter_fld:":
					ar = a.split(':')
					mformatter_col_fld= ar[1]
		
		#======================================  END OF PARAMETER STRING PROCESSING 
		
		#======================================  START OF OPTIONAL PARAMETER STRING PROCESSING 
		header_parameter_list=''
		formatter_parameter_list=''
		
		if len(optional_parameters1)>0 : 
			if 'header_parameters=' in optional_parameters1 : 
				header_parameter_list = optional_parameters1.split('header_parameters=')[1]
			if 'formatter_parameters=' in optional_parameters1 : 
				formatter_parameter_list = optional_parameters1.split('formatter_parameters=')[1]
		if len(optional_parameters2)>0 : 
			if 'header_parameters=' in optional_parameters2 : 
				header_parameter_list = optional_parameters2.split('header_parameters=')[1]
			if 'formatter_parameters=' in optional_parameters2 : 
				formatter_parameter_list = optional_parameters2.split('formatter_parameters=')[1]

		#====================================== START OF FORMATTER PARAMETERS PROCESSING
		###===== <<< START Of Change >>> ======================================================================
		if len(formatter_parameter_list)> 0 : 
			tmp_array = formatter_parameter_list.split(',')
			len_array = len(tmp_array)
			i=0

			while i<len_array : 
				tmp_parameter  = tmp_array[i]
				if 'group_total_format=' in tmp_parameter and 'subgroup_total_format=' not in tmp_parameter  :
					mgroup_total_format = tmp_parameter.split('group_total_format=')[1].lower()
				if 'subgroup_total_format=' in tmp_parameter  :
					msubgroup_total_format = tmp_parameter.split('subgroup_total_format=')[1].lower()
				if 'grand_total_format=' in tmp_parameter  :
					mgrand_total_format = tmp_parameter.split('grand_total_format=')[1].lower()
				if 'row_format=' in tmp_parameter  :
					mrow_format = tmp_parameter.split('row_format=')[1].lower()
					
				i=i+1
				
		###===== <<< END Of Change >>> ======================================================================
		mgrp_header_format = f"{mgroup_total_format}~merge_print_col-formatter_col:{str(mformatter_col_tot)}"     
		msubgrp_header_format = f"{msubgroup_total_format}~merge_print_col-formatter_col:{str(mformatter_col_tot)}"  
  
		if mformatter_col_fld:
			mgrp_header_format = f"{mgrp_header_format}-formatter_fld:{mformatter_col_fld}"
			msubgrp_header_format = f"{msubgrp_header_format}-formatter_fld:{mformatter_col_fld}"
		
		#====================================== START OF HEADER PARAMETERS PROCESSING
		mprint_header = 0 if header_parameter_list==''   else 1
		header_parameters= header_parameter_list.split(',')
		header_lines = len(header_parameters)
		#---- 
		header_fld1 = ''
		header_fld2 = header_fld3 = header_fld4 = header_fld5 = header_fld1
		#---- 
		header_label1=''
		header_label2=header_label3=header_label4=header_label5=header_label1
		#--- 
		header1 = 0 
		header2 = header3 = header4 = header5 = header1
		#--- 
		header_details1 = ''
		header_details2 = header_details3 = header_details4 = header_details5 = header_details1
		#---- 
		if header_lines>=1  :
			header1 = 1 
			header_mode1 = 'string'
			if '=' in header_parameters[0] : 
				header_mode1 = 'column'
				header_details = header_parameters[0].split('=')    
				header_fld1 = header_details[0]
				header_label1 = header_details[1]
			else : 
				header_mode1 = 'string'
				header_details1 = header_parameters[0]
		if header_lines>=2  :
			header2 = 1 
			header_mode2 = 'string'
			if '=' in header_parameters[1] : 
				header_mode2 = 'column'
				header_details = header_parameters[1].split('=')    
				header_fld2 = header_details[0]
				header_label2 = header_details[1]
			else : 
				header_mode2 = 'string'
				header_details2 = header_parameters[1]
		if header_lines>=3  :
			header3 = 1 
			header_mode3 = 'string'
			if '=' in header_parameters[2] : 
				header_mode3 = 'column'
				header_details = header_parameters[2].split('=')    
				header_fld3 = header_details[0]
				header_label3 = header_details[1]
			else : 
				header_mode3 = 'string'
				header_details3 = header_parameters[2]
		if header_lines>=4  :
			header4 = 1 
			header_mode4 = 'string'
			if '=' in header_parameters[3] : 
				header_mode4 = 'column'
				header_details = header_parameters[3].split('=')    
				header_fld4 = header_details[0]
				header_label4 = header_details[1]
			else : 
				header_mode4 = 'string'
				header_details4 = header_parameters[3]
		if header_lines>=5  :
			header5 = 1 
			header_mode5 = 'string'
			if '=' in header_parameters[4] : 
				header_mode5 = 'column'
				header_details = header_parameters[4].split('=')    
				header_fld5 = header_details[0]
				header_label5 = header_details[1]
			else : 
				header_mode5 = 'string'
				header_details5 = header_parameters[4]
		#==============================================================  END OF HEADER OPTION 
		row_num=1
		for row in report_data : 
			row.update({'sort_order':f"{row_num:0{6}}f"  })  
			row_num =row_num+1
		#-----
		ogrp_head='~~~'
		tot1 = 0
		tot2 = tot3 = tot4=tot5=tot6=tot7=tot8=tot9=tot10=tot11=tot12=tot13=tot14=tot15=tot16=tot17=tot18=tot19=tot1
		#----------
		gtot1 = 0
		gtot2 = gtot3 = gtot4=gtot5=gtot6=gtot7=gtot8=gtot9=gtot10=gtot11=gtot12=gtot13=gtot14=gtot15=gtot16=gtot17=gtot18=gtot19=gtot1
		#----------
		#max_tot_cols = 0
		no_totals = 0
		if len(tot_fld1) == 0 :
			max_tot_cols = 0
			no_totals = 1
		elif len(tot_fld2) == 0 :
			max_tot_cols = 1
		elif len(tot_fld3) == 0 : 
			max_tot_cols = 2
		elif len(tot_fld4) == 0 : 
			max_tot_cols = 3
		elif len(tot_fld5) == 0 : 
			max_tot_cols = 4
		elif len(tot_fld6) == 0 : 
			max_tot_cols = 5
		elif len(tot_fld7) == 0 : 
			max_tot_cols = 6
		elif len(tot_fld8) == 0 : 
			max_tot_cols = 7
		elif len(tot_fld9) == 0 : 
			max_tot_cols = 8

		elif len(tot_fld10) == 0 : 
			max_tot_cols = 9
		
		elif len(tot_fld11) == 0 : 
			max_tot_cols = 10

		elif len(tot_fld12) == 0 : 
			max_tot_cols = 11
		elif len(tot_fld13) == 0 : 
			max_tot_cols = 12
		elif len(tot_fld14) == 0 : 
			max_tot_cols = 13
		elif len(tot_fld15) == 0 : 
			max_tot_cols = 14
		elif len(tot_fld16) == 0 : 
			max_tot_cols = 15
		elif len(tot_fld17) == 0 :
			max_tot_cols = 16
		elif len(tot_fld18) == 0 : 
			max_tot_cols = 17
		elif len(tot_fld19) == 0 : 
			max_tot_cols = 18
		else  : 
			max_tot_cols = 19
			
		#----- 
		no_totals = 1 if no_totals_option == 1 else no_totals
		
		#---------------
		osort_order=''
		summary_data = [{'sort_order':'<p style="text-align: left;">',grp_fld:''}]
		heading_data = [{'sort_order':'<p style="text-align: left;">',grp_fld:''}]
		super_summary_data = []
		super_heading_data = []
		#------------- group processing

		for row in report_data :
			
			if ogrp_head=='~~~' :   #-----first loop 
				ogrp_head=row.get(grp_fld)
				if ogrp_head == None : ogrp_head=''
				if len(ogrp_head)>0 :
					row.update({grp_fld:mbold_on+ogrp_head.upper()+mbold_off,"formatter":mrow_format})
					#row.update({grp_fld:mbold_on+ogrp_head+mbold_off,"formatter":mrow_format})
				#-----
				osort_order  = row.get('sort_order')
			
				if len(ogrp_head)>0 :
					nsort_order = osort_order[:6]
					if mprint_header == 1 : 
						blank_header = [{'sort_order':nsort_order+'aa'}]
						if header1 == 1 : 
							header_data = group_header(header_mode1,header_label1,header_fld1,header_details1)
						if header2 == 1 : 
							header_data = header_data+group_header(header_mode2,header_label2,header_fld2,header_details2)
						if header3 == 1 : 
							header_data = header_data+group_header(header_mode3,header_label3,header_fld3,header_details3)
						if header4 == 1 : 
							header_data = header_data+group_header(header_mode4,header_label4,header_fld4,header_details4)
						if header5 == 1 : 
							header_data = header_data+group_header(header_mode5,header_label5,header_fld5,header_details5)
						#---- 
						heading_data = blank_header+header_data+heading_data+blank_header
					else : 
					
						#------ 
						if mdefault_std_label.lower() == "true":
							msummary_group_name =  '<b>=== '+ogrp_head.upper()+ ' ===</b>  '
							#msummary_group_name =  '<b>=== '+ogrp_head+ ' ===</b>  '
						else:
							msummary_group_name =  mbold_on+ogrp_head.upper()+ mbold_off
							#msummary_group_name =  mbold_on+ogrp_head+ mbold_off

						heading_data.append({'sort_order':nsort_order+'aa',main_fld:msummary_group_name,"formatter":mgrp_header_format})
					#----- 
					if report_subgroup == 1 : 
						super_heading_data.append({'sort_order':nsort_order+'aa',main_fld:'<b>'+ogrp_head.upper()+ '</b>'}) 
						#super_heading_data.append({'sort_order':nsort_order+'aa',main_fld:'<b>'+ogrp_head+ '</b>'}) 

			elif ogrp_head == row.get(grp_fld)  :    # or ogrp_head== None : # or ogrp_head=='' :
				osort_order  = row.get('sort_order')
				ogrp_head  = row.get(grp_fld)
				if ogrp_head == None : ogrp_head=''
				row.update({grp_fld:'',"formatter":mrow_format})
			else :  
				if no_totals  == 0 and len(ogrp_head)>0:     #---- and no_grp_totals_option == 0
					group_total_name = '<b><i>'+group_f_symb+' Group Total '+group_t_symb+'</b></i>  ' if mcompact_group_total_name == 'yes'   else '<b><i>'+group_f_symb+' Group Total '+ogrp_head.upper()+ '  '+group_t_symb+'</b></i>  '
					#group_total_name = '<b><i>'+group_f_symb+' Group Total '+group_t_symb+'</b></i>  ' if mcompact_group_total_name == 'yes'   else '<b><i>'+group_f_symb+' Group Total '+ogrp_head+ '  '+group_t_symb+'</b></i>  '
					
					summary_data.append({'sort_order':osort_order+'zz',main_fld:group_total_name , \
							tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,\
							tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7,tot_fld8:tot8,tot_fld9:tot9,\
							tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
							tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
							"formatter":mgroup_total_format})

					#------ 
					if report_subgroup == 0 :  
						msummary_group_name =  ogrp_head  
					else : 
						msummary_group_name =  '<b><i>'+group_f_symb+' Group Total '+ '</b></i>  '
					#---- 
					super_summary_data.append({'sort_order':osort_order+'zz',main_fld:msummary_group_name, \
							tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,\
							tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7,tot_fld8:tot8,tot_fld9:tot9,\
							tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
							tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
							"formatter":mgroup_total_format})   

				#-----
				ogrp_head=row.get(grp_fld)
				if ogrp_head == None :  ogrp_head = ''
				#-----
				if len(ogrp_head)>0 : 
					#row.update({grp_fld:'',"formatter":mrow_format})
					row.update({grp_fld:mbold_on+ogrp_head.upper()+mbold_off,"formatter":mrow_format})
					#row.update({grp_fld:mbold_on+ogrp_head+mbold_off,"formatter":mrow_format})
				#-----
				osort_order  = row.get('sort_order')
				#-----
				if len(ogrp_head)>0 : 
					nsort_order = osort_order[:6]
					if mprint_header == 1 : 
						blank_header = [{'sort_order':nsort_order+'aa'}]
						if header1 == 1 : 
							header_data = group_header(header_mode1,header_label1,header_fld1,header_details1)
						if header2 == 1 : 
							header_data = header_data+group_header(header_mode2,header_label2,header_fld2,header_details2)
						if header3 == 1 : 
							header_data = header_data+group_header(header_mode3,header_label3,header_fld3,header_details3)
						if header4 == 1 : 
							header_data = header_data+group_header(header_mode4,header_label4,header_fld4,header_details4)
						if header5 == 1 : 
							header_data = header_data+group_header(header_mode5,header_label5,header_fld5,header_details5)
						#---- 
						heading_data = blank_header+header_data+heading_data+blank_header
					else : 
						heading_data.append({'sort_order':nsort_order+'aa',main_fld:'<b>'+group_hdr+' '+ogrp_head.upper()+ ' '+group_hdr+'</b>  ', \
						#heading_data.append({'sort_order':nsort_order+'aa',main_fld:'<b>'+group_hdr+' '+ogrp_head+ ' '+group_hdr+'</b>  ', \
							"formatter":mgrp_header_format})
					if report_subgroup == 1 : 
						super_heading_data.append({'sort_order':nsort_order+'aa',main_fld:'<b>'+ogrp_head.upper()+'</b>  '})
						#super_heading_data.append({'sort_order':nsort_order+'aa',main_fld:'<b>'+ogrp_head+'</b>  '})
				#------ 
				tot1 = 0
				tot2 = tot3 = tot4=tot5=tot6=tot7=tot8=tot9=tot10=tot11=tot12=tot13=tot14=tot15=tot16=tot17=tot18=tot19=tot1
				
			#---- xxx
		#-1
			if  no_totals == 0 : 
				if max_tot_cols>=1 :
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld1) == None else row.get(tot_fld1),'float')					
					# print("Line 1996 ",tot_fld1,"-",row.get(tot_fld1))
					# tmp= row.get(tot_fld1).replace(',',"") 	
					# tmp = common_fun.hns_numeric('' if tmp == None else tmp,'float')
					tmp = common_fun.data_validate(row,tot_fld1)
					tot1 = tot1+tmp
					gtot1 = gtot1 +tmp
				
				if max_tot_cols>=2 :
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld2) == None else row.get(tot_fld2),'float')\
					# tmp= row.get(tot_fld2).replace(',',"") 					
					tmp = common_fun.data_validate(row,tot_fld2)
					tot2 = tot2+tmp
					gtot2 = gtot2 +tmp

				if max_tot_cols>=3 :
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld3) == None else row.get(tot_fld3),'float')
					# tmp= row.get(tot_fld3).replace(',',"")
					tmp = common_fun.data_validate(row,tot_fld3)
					tot3 = tot3+tmp
					gtot3 = gtot3 +tmp
				if max_tot_cols>=4 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld4) == None else row.get(tot_fld4),'float')
					# tmp= row.get(tot_fld4).replace(',',"") 					
					tmp = common_fun.data_validate(row,tot_fld4)
					tot4 = tot4+tmp
					gtot4 = gtot4 +tmp
				if max_tot_cols>=5 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld5) == None else row.get(tot_fld5),'float')
					# tmp= row.get(tot_fld5).replace(',',"")
					tmp = common_fun.data_validate(row,tot_fld5)
					tot5 = tot5+tmp
					gtot5 = gtot5 +tmp
				if max_tot_cols>=6 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld6) == None else row.get(tot_fld6),'float')
					# tmp= row.get(tot_fld6).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld6)
					tot6 = tot6+tmp
					gtot6 = gtot6 +tmp
				if max_tot_cols>=7 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld7) == None else row.get(tot_fld7),'float')
					# tmp= row.get(tot_fld7).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld7)
					tot7 = tot7+tmp
					gtot7 = gtot7 +tmp
				if max_tot_cols>=8 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld8) == None else row.get(tot_fld8),'float')
					# tmp= row.get(tot_fld8).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld8)
					tot8 = tot8+tmp
					gtot8 = gtot8 +tmp
				if max_tot_cols>=9 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld9) == None else row.get(tot_fld9),'float')
					# tmp= row.get(tot_fld9).replace(',',"")
					tmp = common_fun.data_validate(row,tot_fld9)
					tot9 = tot9+tmp
					gtot9 = gtot9 +tmp
				
				if max_tot_cols>=10 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld10) == None else row.get(tot_fld10),'float')
					# tmp= row.get(tot_fld10).replace(',',"")
					tmp = common_fun.data_validate(row,tot_fld10)
					tot10 = tot10+tmp
					gtot10 = gtot10 +tmp
					
				if max_tot_cols>=11 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld11) == None else row.get(tot_fld11),'float')
					# tmp= row.get(tot_fld11).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld11)
					tot11 = tot11+tmp
					gtot11 = gtot11 +tmp
				if max_tot_cols>=12 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld12) == None else row.get(tot_fld12),'float')
					# tmp= row.get(tot_fld12).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld12)
					tot12 = tot12+tmp
					gtot12 = gtot12 +tmp
				if max_tot_cols>=13 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld13) == None else row.get(tot_fld13),'float')
					# tmp= row.get(tot_fld13).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld13)
					tot13 = tot13+tmp
					gtot13 = gtot13 +tmp
				if max_tot_cols>=14 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld14) == None else row.get(tot_fld14),'float')
					# tmp= row.get(tot_fld14).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld14)
					tot14 = tot14+tmp
					gtot14 = gtot14 +tmp
				if max_tot_cols>=15 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld15) == None else row.get(tot_fld15),'float')
					# tmp= row.get(tot_fld15).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld15)
					tot15 = tot15+tmp
					gtot15 = gtot15 +tmp
				if max_tot_cols>=16 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld16) == None else row.get(tot_fld16),'float')
					# tmp= row.get(tot_fld16).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld16)
					tot16 = tot16+tmp
					gtot16 = gtot16 +tmp
				if max_tot_cols>=17 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld17) == None else row.get(tot_fld17),'float')
					# tmp= row.get(tot_fld17).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld17)
					tot17 = tot17+tmp
					gtot17 = gtot17 +tmp
				if max_tot_cols>=18 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld18) == None else row.get(tot_fld18),'float')
					# tmp= row.get(tot_fld18).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld18)
					tot18 = tot18+tmp
					gtot18 = gtot18 +tmp
				if max_tot_cols>=19 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld19) == None else row.get(tot_fld19),'float')
					# tmp= row.get(tot_fld19).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld19)
					tot19 = tot19+tmp
					gtot19 = gtot19 +tmp
		#=1          
			#----
		if no_totals == 0 :
			if no_sub_totals_option == 0 :
				#group_total_name =   '<b><i> '+group_f_symb+' Group Total '+group_t_symb+'</b></i>  ' if mcompact_group_total_name == 'yes' else '<b><i> **** Group Total '+ogrp_head.upper()+ '  '+group_t_symb+'</b></i>  '
				group_total_name =   '<b><i> '+group_f_symb+' Group Total '+group_t_symb+'</b></i>  ' if mcompact_group_total_name == 'yes' else '<b><i> **** Group Total '+ogrp_head+ '  '+group_t_symb+'</b></i>  '

				summary_data.append({'sort_order':osort_order+'zz',main_fld:group_total_name,  \
							tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,\
							tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7,tot_fld8:tot8,tot_fld9:tot9,\
							tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
							tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
							"formatter":mgroup_total_format})
				if report_subgroup == 1 : 
					'<b><i>Group Total </b></i>  '
				else: 
					if report_subgroup == 0 : 
						msummary_group_name =  ogrp_head
					else:
						msummary_group_name =  '<b><i>'+group_f_symb+' Group Total '+ '</b></i>  '
					#----- 
					super_summary_data.append({'sort_order':osort_order+'zz',main_fld:msummary_group_name,  \
								tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,\
								tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7,tot_fld8:tot8,tot_fld9:tot9,\
								tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
								tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
								"formatter":mgroup_total_format})
			#---------------
			summary_data.append({'sort_order':osort_order+'zz',main_fld:'<b><i> '+grand_f_symb+' Grand Total '+grand_t_symb+' </b></i>  ',  \
							tot_fld1:gtot1,tot_fld2:gtot2,tot_fld3:gtot3,tot_fld4:gtot4,\
							tot_fld5:gtot5,tot_fld6:gtot6,tot_fld7:gtot7,tot_fld8:gtot8,tot_fld9:gtot9,\
							
							tot_fld10:gtot10,tot_fld11:gtot11,tot_fld12:gtot12,tot_fld13:gtot13,tot_fld14:gtot14,\
							tot_fld15:gtot15,tot_fld16:gtot16,tot_fld17:gtot17,tot_fld18:gtot18,tot_fld19:gtot19,\
							"formatter":mgrand_total_format})
			super_summary_data.append({'sort_order':osort_order+'zz',main_fld:'<b><i>Grand Total '+ ' '+grand_t_symb+'</b></i>  ',  \
							tot_fld1:gtot1,tot_fld2:gtot2,tot_fld3:gtot3,tot_fld4:gtot4,\
							tot_fld5:gtot5,tot_fld6:gtot6,tot_fld7:gtot7,tot_fld8:gtot8,tot_fld9:gtot9,\
							tot_fld10:gtot10,tot_fld11:gtot11,tot_fld12:gtot12,tot_fld13:gtot13,tot_fld14:gtot14,\
							tot_fld15:gtot15,tot_fld16:gtot16,tot_fld17:gtot17,tot_fld18:gtot18,tot_fld19:gtot19,\
							"formatter":mgrand_total_format})
			#---------------


		if report_subgroup == 1: 
			#============================== sub group processing 
			osort_order=''
			osubgrp_head = '' 
			#------ 
			for row in report_data : 
				if osubgrp_head=='~~~' :   #-----first loop 
					osubgrp_head=row.get(subgrp_fld)
					if osubgrp_head == None : osubgrp_head=''
					if len(osubgrp_head)>0 : 
						row.update({subgrp_fld:mbold_on+osubgrp_head.upper()+mbold_off,"formatter":mrow_format})
						#row.update({subgrp_fld:mbold_on+osubgrp_head+mbold_off,"formatter":mrow_format})

					#-----
					osort_order  = row.get('sort_order')
					nsort_order = osort_order[:6]
					if len(osubgrp_head)>0 : 
						#subgroup_total_name = '<b><i> <= Sub Total =></b></i>  ' if mcompact_group_total_name == 'yes' else  '<b><i> <= Sub Total '+osubgrp_head.upper()+ ' =></b></i>  '
						heading_data.append({'sort_order':nsort_order+'bb',main_fld: '<b>'+sub_group_hdr+' '+osubgrp_head.upper()+ ' '+sub_group_hdr+'</b>',"formatter":msubgrp_header_format})
						#heading_data.append({'sort_order':nsort_order+'bb',main_fld: '<b>'+sub_group_hdr+' '+osubgrp_head+ ' '+sub_group_hdr+'</b>',"formatter":msubgrp_header_format})

				elif osubgrp_head == row.get(subgrp_fld):
					osort_order  = row.get('sort_order')
					osubgrp_head  = row.get(subgrp_fld)
					if osubgrp_head == None : osubgrp_head=''
					row.update({subgrp_fld:'',"formatter":mrow_format})
				else :  
					if len(osubgrp_head)>0 and no_totals_option == 0 and no_sub_totals_option == 0 : 
						subgroup_total_name = '<b><i> '+sub_group_f_symb+' Sub Total '+sub_group_t_symb+'</b></i>  '  if mcompact_group_total_name == 'yes' else  '<b><i> '+sub_group_f_symb+' Sub Total '+osubgrp_head.upper()+ ' '+sub_group_t_symb+'</b></i>  '
						#subgroup_total_name = '<b><i> '+sub_group_f_symb+' Sub Total '+sub_group_t_symb+'</b></i>  '  if mcompact_group_total_name == 'yes' else  '<b><i> '+sub_group_f_symb+' Sub Total '+osubgrp_head+ ' '+sub_group_t_symb+'</b></i>  '

						summary_data.append({'sort_order':osort_order+'yy',main_fld:subgroup_total_name, \
							tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7, \
							tot_fld8:tot8,tot_fld9:tot9,\
							tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
							tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
							"formatter":msubgroup_total_format})
						super_summary_data.append({'sort_order':osort_order+'yy',main_fld:osubgrp_head, \
							tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7, \
							tot_fld8:tot8,tot_fld9:tot9,\
							tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
							tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
							"formatter":msubgroup_total_format})
					osubgrp_head=row.get(subgrp_fld)
					#-----
					osubgrp_head  = row.get(subgrp_fld)
					if osubgrp_head == None : osubgrp_head=''
					if len(osubgrp_head)>0 : 
						row.update({subgrp_fld:mbold_on+osubgrp_head.upper()+mbold_off,"formatter":mrow_format})
						#row.update({subgrp_fld:mbold_on+osubgrp_head+mbold_off,"formatter":mrow_format})
					#-----
					osort_order  = row.get('sort_order')
					#-----
					nsort_order = osort_order[:6]
					if len(osubgrp_head)>0 : 
						heading_data.append({'sort_order':nsort_order+'bb',main_fld:'<b>'+sub_group_hdr+' '+osubgrp_head.upper()+ ' '+sub_group_hdr+'</b>  ',"formatter":msubgrp_header_format})
						#heading_data.append({'sort_order':nsort_order+'bb',main_fld:'<b>'+sub_group_hdr+' '+osubgrp_head+ ' '+sub_group_hdr+'</b>  ',"formatter":msubgrp_header_format})
					#------ 
					tot1 = 0
					tot2 = tot3 = tot4=tot5=tot6=tot7=tot8=tot9=tot10=tot11=tot12=tot13=tot14=tot15=tot16=tot17=tot18=tot19=tot1
				
				#----
				if max_tot_cols>=1 :
					tmp = common_fun.hns_numeric('' if row.get(tot_fld1) == None else row.get(tot_fld1),'float')
					tot1 = tot1+tmp
					gtot1 = gtot1 +tmp
				if max_tot_cols>=2 :
					tmp = common_fun.hns_numeric('' if row.get(tot_fld2) == None else row.get(tot_fld2),'float')
					tot2 = tot2+tmp
					gtot2 = gtot2 +tmp
				if max_tot_cols>=3 :
					tmp = common_fun.hns_numeric('' if row.get(tot_fld3) == None else row.get(tot_fld3),'float')
					tot3 = tot3+tmp
					gtot3 = gtot3 +tmp
				if max_tot_cols>=4 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld4) == None else row.get(tot_fld4),'float')
					tot4 = tot4+tmp
					gtot4 = gtot4 +tmp
				if max_tot_cols>=5 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld5) == None else row.get(tot_fld5),'float')
					tot5 = tot5+tmp
					gtot5 = gtot5 +tmp
				if max_tot_cols>=6 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld6) == None else row.get(tot_fld6),'float')
					tot6 = tot6+tmp
					gtot6 = gtot6 +tmp
				if max_tot_cols>=7 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld7) == None else row.get(tot_fld7),'float')
					tot7 = tot7+tmp
					gtot7 = gtot7 +tmp
				if max_tot_cols>=8 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld8) == None else row.get(tot_fld8),'float')
					tot8 = tot8+tmp
					gtot8 = gtot8 +tmp
				if max_tot_cols>=9 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld9) == None else row.get(tot_fld9),'float')
					tot9 = tot9+tmp
					gtot9 = gtot9 +tmp

				if max_tot_cols>=10 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld10) == None else row.get(tot_fld10),'float')
					tot10 = tot10+tmp
					gtot10 = gtot10 +tmp

				if max_tot_cols>=11 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld11) == None else row.get(tot_fld11),'float')
					tot11 = tot11+tmp
					gtot11 = gtot11 +tmp
				if max_tot_cols>=12 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld12) == None else row.get(tot_fld12),'float')
					tot12 = tot12+tmp
					gtot12 = gtot12 +tmp
				if max_tot_cols>=13 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld13) == None else row.get(tot_fld13),'float')
					tot13 = tot13+tmp
					gtot13 = gtot13 +tmp
				if max_tot_cols>=14 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld14) == None else row.get(tot_fld14),'float')
					tot14 = tot14+tmp
					gtot14 = gtot14 +tmp
				if max_tot_cols>=15 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld15) == None else row.get(tot_fld15),'float')
					tot15 = tot15+tmp
					gtot15 = gtot15 +tmp
				if max_tot_cols>=16 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld16) == None else row.get(tot_fld16),'float')
					tot16 = tot16+tmp
					gtot16 = gtot16 +tmp
				if max_tot_cols>=17 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld17) == None else row.get(tot_fld17),'float')
					tot17 = tot17+tmp
					gtot17 = gtot17 +tmp
				if max_tot_cols>=18 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld18) == None else row.get(tot_fld18),'float')
					tot18 = tot18+tmp
					gtot18 = gtot18 +tmp
				if max_tot_cols>=19 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld19) == None else row.get(tot_fld19),'float')
					tot19 = tot19+tmp
					gtot19 = gtot19 +tmp
				#----

			if len(osort_order) > 0 and no_totals == 0  : 
				subgroup_total_name = '<b><i> '+sub_group_f_symb+' Sub Total '+sub_group_t_symb+'</b></i>  ' if mcompact_group_total_name == 'yes'  else  '<b><i> '+sub_group_f_symb+' Sub Total '+osubgrp_head.upper()+ ' '+sub_group_t_symb+'</b></i>  '
				#subgroup_total_name = '<b><i> '+sub_group_f_symb+' Sub Total '+sub_group_t_symb+'</b></i>  ' if mcompact_group_total_name == 'yes'  else  '<b><i> '+sub_group_f_symb+' Sub Total '+osubgrp_head+ ' '+sub_group_t_symb+'</b></i>  '

				summary_data.append({'sort_order':osort_order+'yy',main_fld:subgroup_total_name,  \
						tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7, \
						tot_fld8:tot8,tot_fld9:tot9,\
						tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
						tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
						"formatter":msubgroup_total_format})
				super_summary_data.append({'sort_order':osort_order+'yy',main_fld:osubgrp_head,  \
						tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7, \
						tot_fld8:tot8,tot_fld9:tot9,\
						tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
						tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
						"formatter":msubgroup_total_format})
			#---------------

		#-----------------  
		if mode == 'merged'  : 
			report_data = report_data+summary_data+heading_data
			for row in report_data :
				if grp_fld in row : 
					del row[grp_fld]

		else:
			report_data = report_data+summary_data

		#--------- 
		report_data =  sorted(report_data , key=lambda item: item['sort_order'])
				
		#----- 
		super_summary = []
		if mshow_grp_subgrp_summary == 1 : 
			super_summary = super_summary_data+super_heading_data
			super_summary =  sorted(super_summary , key=lambda item: item['sort_order'])
			super_summary = [{main_fld:mbold_on+'*** REPORT SUMMARY  *** '+mbold_off}]+super_summary
		#----- 
		if monly_grp_subgrp_summary == 1 : 
			super_summary = super_summary_data+super_heading_data
			super_summary =  sorted(super_summary , key=lambda item: item['sort_order'])
			# super_summary = [{main_fld:mbold_on+'*** REPORT SUMMARY  *** '+mbold_off}]+super_summary			
			report_data = super_summary
		else :     
			report_data = report_data+super_summary

		new_report_data = report_data          		
		return new_report_data
	
	def hns_report_grp_subgrp(report_data,parameters,optional_parameters1='',optional_parameters2='',bold=True):

		if not report_data:
			return []

		#=======
		#version : 18 jun 24 
		#Bug rectified in Group and SubGroup totalling
		#-------
		#version : 14 jun 24 : 3:44 pm
		#Totalling bugs rectified
		#version : 16 may 24 : 4:12 pm
		#introduced new parameter : only_report_summary - thus you can print only summary also
		#fine tuned the summary option for only group reports -earlier it was good for reports with gorup + subgroups
		#improved the reading of HNS PARAMETERS : earlier it was using link
		#introduced HEADERS FOR GROUP (optional)
		#intoduced the FORMATTER OPTION : for coloured group, subgroup totals
		#group header_parameter_list = 2 modes : a.string b.dynamic column value as header (format : column_name=Label)
		#introduced option of GROUP_PAGE_EJECT - achieved through FORMATTER in the client code section
		#function compatible with FLOAT TOTAL COLUMNS instead of the earlier DATA TOTAL COLUMNS (STRING BASED) => removed comma string in totals 
		#fine tuned totals & everything for group / subgroup both options
		#suppress group / subgroup headers when  group / subgroup separate columns
		#new option  =>show_report_summary :  append report summary (useful when Group & Subgroup in report) 
		#developed for trial balance 
		#----- for function being called through api call  
		#report_data= frappe.form_dict.report_data
		#report_data = json.loads(report_data)
		#parameters= frappe.form_dict.parameters
		#----- global parameters
		mdefault_grand_total_format = read_parameter("Group Subgroup Totals Format","default_grand_total_format")
		mdefault_group_total_format = read_parameter("Group Subgroup Totals Format","default_group_total_format")
		mdefault_subgroup_total_format = read_parameter("Group Subgroup Totals Format","default_subgroup_total_format")
		mdefault_row_format = read_parameter("Group Subgroup Totals Format","default_row_format")
		mdefault_std_label = read_parameter("Group Subgroup Totals Format","default_std_label")
		group_f_symb = ""
		group_t_symb = ""
		sub_group_f_symb = ""
		sub_group_t_symb = ""
		sub_group_f_symb = ""
		grand_f_symb = ""
		grand_t_symb = ""
		group_hdr = ""
		sub_group_hdr = ""
		if mdefault_std_label.lower() == "true":
			group_f_symb = "<=="
			group_t_symb = "==>"
			sub_group_f_symb = "<="
			sub_group_t_symb = "=>"
			grand_f_symb = "<=="
			grand_t_symb = "==>"
			group_hdr = "===="			
			sub_group_hdr = "=="
		mgroup_header_format = 'green'
		mgrand_total_format = 'big~red'
		mgroup_total_format = 'maroon'
		msubgroup_total_format = 'blue'
		mrow_format = 'large'
		mcompact_group_total_name = 'yes'
		mbold_on = "" #"<b>" if bold== True else ""
		mbold_off = "" #"</b>" if bold== True else ""
		# print("Line 1570 ",mbold_on)
		#------- 
		
		def group_header(header_mode,header_label,header_fld,header_details): 
			#----- function to print the group header ONLY in case the GROUP_HEADERS is ON 
			header_label = '' if header_label==None else header_label
			header_fld = '' if header_fld == None else header_fld
			header_details = '' if header_details == None else header_details
			#--
			if header_mode == 'column' : 
				#---- in this mode (when "=" is in the header parameter string) the header is a data column from the group
				header_data =  [{'sort_order':nsort_order+'aa',main_fld:header_label+': '+row.get(header_fld),"formatter":mgroup_header_format}]
			else :
				header_data = [{'sort_order':nsort_order+'aa',main_fld:header_details,"formatter":mgroup_header_format}]
			return header_data
		
		
		
		###======== <<< Start Hns Global Parameter Table table reading : 20/04/2024 >>> ======================

		para_hdr_name='Global - Group Subgroup Totals Format'
		para_record_details = frappe.get_doc('Hns Parameters', {'mode':'Global','global_system_name':'Group Subgroup Totals Format'})
		
		for row in para_record_details.parameters :
			if row.get('parameter_name')=='default_grand_total_format':
				mgrand_total_format=row.get('parameter_value')
			elif row.get('parameter_name')=='default_group_total_format':
				mgroup_total_format=row.get('parameter_value')        
			elif row.get('parameter_name')=='default_subgroup_total_format':
				msubgroup_total_format=row.get('parameter_value')         
			elif row.get('parameter_name')=='default_row_format':
				mrow_format=row.get('parameter_value')         
			elif row.get('parameter_name')=='default_group_header_format':
				mgroup_header_format=row.get('parameter_value')        
			elif row.get('parameter_name')=='compact_group_total_name':
				mcompact_group_total_name = row.get('parameter_value')         
		

		###======== <<< End Parameter Table Data Incorporation >>> ======================    
		#==========================   START OF PARAMETER STRING PROCESSING 
		#mgroup_total_format = 'green~page_eject'
		#mgroup_total_format = 'maroon~bold~big'
		#----- 
		parameters = parameters.split(',')
		tot_para = len(parameters)
		#--- 
		mode=parameters[0]
		grp_fld=parameters[1]
		subgrp_fld=parameters[2]
		main_fld=parameters[3]
		tot_fld1=''
		tot_fld2=tot_fld3=tot_fld4=tot_fld5=tot_fld6=tot_fld7=tot_fld8=tot_fld9=tot_fld10=tot_fld11=tot_fld12=tot_fld13=tot_fld14=tot_fld15=tot_fld16=tot_fld17=tot_fld18=tot_fld19=tot_fld20=tot_fld21=tot_fld22=tot_fld23=tot_fld24=tot_fld25=tot_fld1 
		if tot_para >4 : 
			tot_fld1=parameters[4]
			tot_fld1=tot_fld1.strip()
		if tot_para >5 : 
			tot_fld2=parameters[5]
			tot_fld2=tot_fld2.strip()
		if tot_para >6 : 
			tot_fld3=parameters[6]
			tot_fld3=tot_fld3.strip()
		if tot_para >7 : 
			tot_fld4=parameters[7]
			tot_fld4=tot_fld4.strip()
		if tot_para >8 : 
			tot_fld5=parameters[8]
			tot_fld5=tot_fld5.strip()
		if tot_para >9 : 
			tot_fld6=parameters[9]
			tot_fld6=tot_fld6.strip()
		if tot_para >10 : 
			tot_fld7=parameters[10]
			tot_fld7=tot_fld7.strip()
		if tot_para >11 : 
			tot_fld8=parameters[11]
			tot_fld8=tot_fld8.strip()
		if tot_para >12 : 
			tot_fld9=parameters[12]
			tot_fld9=tot_fld9.strip()
		if tot_para >13 : 
			tot_fld10=parameters[13]
			tot_fld10=tot_fld10.strip()
		if tot_para >14 : 
			tot_fld11=parameters[14]
			tot_fld11=tot_fld11.strip()
		if tot_para >15 : 
			tot_fld12=parameters[15]
			tot_fld12=tot_fld12.strip()
		if tot_para >16 : 
			tot_fld13=parameters[16]
			tot_fld13=tot_fld13.strip()
		if tot_para >17 : 
			tot_fld14=parameters[17]
			tot_fld14=tot_fld14.strip()
		if tot_para >18 : 
			tot_fld15=parameters[18]
			tot_fld15=tot_fld15.strip()
		if tot_para >19 : 
			tot_fld16=parameters[19]
			tot_fld16=tot_fld16.strip()
		if tot_para >20 : 
			tot_fld17=parameters[20]
			tot_fld17=tot_fld17.strip()
		if tot_para >21 : 
			tot_fld18=parameters[21]
			tot_fld18=tot_fld18.strip()
		if tot_para >22 : 
			tot_fld19=parameters[22]
			tot_fld19=tot_fld19.strip()
		if tot_para >22 : 
			tot_fld19=parameters[22]
			tot_fld19=tot_fld19.strip()
		if tot_para >22 : 
			tot_fld19=parameters[22]
			tot_fld19=tot_fld19.strip()
		if tot_para >23 : 
			tot_fld20=parameters[23]
			tot_fld20=tot_fld20.strip()
		if tot_para >24 : 
			tot_fld21=parameters[24]
			tot_fld21=tot_fld21.strip()
		if tot_para >25 : 
			tot_fld22=parameters[25]
			tot_fld22=tot_fld22.strip()
		if tot_para >26 : 
			tot_fld23=parameters[26]
			tot_fld23=tot_fld23.strip()																				
		if tot_para >27 : 
			tot_fld24=parameters[27]
			tot_fld24=tot_fld24.strip()																				
		if tot_para >28 : 
			tot_fld25=parameters[28]
			tot_fld25=tot_fld25.strip()																							
		#------ 
		deci=0 
		omode = mode 
		tmp = mode.split('~')
		mode = tmp[0]
		#no_totals_option = 0 
		#no_sub_totals_option = 0 
		no_totals_option = 0 
		no_sub_totals_option = 0 
		#no_grp_totals_option = 0


		group_page_eject = 0 
		mshow_grp_subgrp_summary = 0 
		monly_grp_subgrp_summary = 0    
		report_subgroup = 1 if len(subgrp_fld)>0 else 0
		
		#----- 
		if 'no_totals' in omode : 
			no_totals_option = 1
		if 'no_sub_totals' in omode : 
			no_sub_totals_option = 1
		#if 'no_subgrp_totals' in omode :
		#	no_grp_totals_option = 1	
		
		
		if 'group_page_eject' in omode : 
			group_page_eject = 1
			#---------- required to add page eject in format if group page eject option selected 
			mgroup_total_format = mgroup_total_format+'~page_eject'
		if 'decimals=' in omode : 
			tmp_decimals = omode.split('decimals=')
			tmp_decimals = tmp_decimals[1]
			tmp_decimals = tmp_decimals.split('~')[0]
			deci = int(tmp_decimals)
		if 'show_report_summary' in omode : 
			mshow_grp_subgrp_summary = 1     
		if 'only_report_summary' in omode : 
			monly_grp_subgrp_summary = 1     	
		
		mformatter_col_tot = 5
		mformatter_col_fld = ""		
		for a in omode.split('~'):
			if re.search('formatter_col:',a):				
				if a[0:14] == "formatter_col:":
					ar = a.split(':')					
					mformatter_col_tot= ar[1]					
			if re.search('formatter_fld:',a):
				if a[0:14] == "formatter_fld:":
					ar = a.split(':')
					mformatter_col_fld= ar[1]
		
		#======================================  END OF PARAMETER STRING PROCESSING 
		
		#======================================  START OF OPTIONAL PARAMETER STRING PROCESSING 
		header_parameter_list=''
		formatter_parameter_list=''
		
		if len(optional_parameters1)>0 : 
			if 'header_parameters=' in optional_parameters1 : 
				header_parameter_list = optional_parameters1.split('header_parameters=')[1]
			if 'formatter_parameters=' in optional_parameters1 : 
				formatter_parameter_list = optional_parameters1.split('formatter_parameters=')[1]
		if len(optional_parameters2)>0 : 
			if 'header_parameters=' in optional_parameters2 : 
				header_parameter_list = optional_parameters2.split('header_parameters=')[1]
			if 'formatter_parameters=' in optional_parameters2 : 
				formatter_parameter_list = optional_parameters2.split('formatter_parameters=')[1]

		#====================================== START OF FORMATTER PARAMETERS PROCESSING
		###===== <<< START Of Change >>> ======================================================================
		if len(formatter_parameter_list)> 0 : 
			tmp_array = formatter_parameter_list.split(',')
			len_array = len(tmp_array)
			i=0

			while i<len_array : 
				tmp_parameter  = tmp_array[i]
				if 'group_total_format=' in tmp_parameter and 'subgroup_total_format=' not in tmp_parameter  :
					mgroup_total_format = tmp_parameter.split('group_total_format=')[1].lower()
				if 'subgroup_total_format=' in tmp_parameter  :
					msubgroup_total_format = tmp_parameter.split('subgroup_total_format=')[1].lower()
				if 'grand_total_format=' in tmp_parameter  :
					mgrand_total_format = tmp_parameter.split('grand_total_format=')[1].lower()
				if 'row_format=' in tmp_parameter  :
					mrow_format = tmp_parameter.split('row_format=')[1].lower()
					
				i=i+1
				
		###===== <<< END Of Change >>> ======================================================================
		# mgrp_header_format = f"{mgroup_total_format}~merge_print_col-formatter_col:{str(mformatter_col_tot)}-formatter_fld:{mformatter_col_fld}"
		# msubgrp_header_format = f"{msubgroup_total_format}~merge_print_col-formatter_col:{str(mformatter_col_tot)}-formatter_fld:{mformatter_col_fld}"
  
		mgrp_header_format = f"{mgroup_total_format}~merge_print_col-formatter_col:{str(mformatter_col_tot)}"     
		msubgrp_header_format = f"{msubgroup_total_format}~merge_print_col-formatter_col:{str(mformatter_col_tot)}"  
  
		if mformatter_col_fld:
			mgrp_header_format = f"{mgrp_header_format}-formatter_fld:{mformatter_col_fld}"
			msubgrp_header_format = f"{msubgrp_header_format}-formatter_fld:{mformatter_col_fld}"  
			
		# mgrand_total_format = mgrand_total_format + '~italic'
		# mgroup_total_format = mgroup_total_format + '~italic'
		# msubgroup_total_format = msubgroup_total_format + '~italic'

		#====================================== START OF HEADER PARAMETERS PROCESSING
		mprint_header = 0 if header_parameter_list==''   else 1
		header_parameters= header_parameter_list.split(',')
		header_lines = len(header_parameters)
		#---- 
		header_fld1 = ''
		header_fld2 = header_fld3 = header_fld4 = header_fld5 = header_fld1
		#---- 
		header_label1=''
		header_label2=header_label3=header_label4=header_label5=header_label1
		#--- 
		header1 = 0 
		header2 = header3 = header4 = header5 = header1
		#--- 
		header_details1 = ''
		header_details2 = header_details3 = header_details4 = header_details5 = header_details1
		#---- 
		if header_lines>=1  :
			header1 = 1 
			header_mode1 = 'string'
			if '=' in header_parameters[0] : 
				header_mode1 = 'column'
				header_details = header_parameters[0].split('=')    
				header_fld1 = header_details[0]
				header_label1 = header_details[1]
			else : 
				header_mode1 = 'string'
				header_details1 = header_parameters[0]
		if header_lines>=2  :
			header2 = 1 
			header_mode2 = 'string'
			if '=' in header_parameters[1] : 
				header_mode2 = 'column'
				header_details = header_parameters[1].split('=')    
				header_fld2 = header_details[0]
				header_label2 = header_details[1]
			else : 
				header_mode2 = 'string'
				header_details2 = header_parameters[1]
		if header_lines>=3  :
			header3 = 1 
			header_mode3 = 'string'
			if '=' in header_parameters[2] : 
				header_mode3 = 'column'
				header_details = header_parameters[2].split('=')    
				header_fld3 = header_details[0]
				header_label3 = header_details[1]
			else : 
				header_mode3 = 'string'
				header_details3 = header_parameters[2]
		if header_lines>=4  :
			header4 = 1 
			header_mode4 = 'string'
			if '=' in header_parameters[3] : 
				header_mode4 = 'column'
				header_details = header_parameters[3].split('=')    
				header_fld4 = header_details[0]
				header_label4 = header_details[1]
			else : 
				header_mode4 = 'string'
				header_details4 = header_parameters[3]
		if header_lines>=5  :
			header5 = 1 
			header_mode5 = 'string'
			if '=' in header_parameters[4] : 
				header_mode5 = 'column'
				header_details = header_parameters[4].split('=')    
				header_fld5 = header_details[0]
				header_label5 = header_details[1]
			else : 
				header_mode5 = 'string'
				header_details5 = header_parameters[4]
		#==============================================================  END OF HEADER OPTION 
		row_num=1
		for row in report_data : 
			row.update({'sort_order':f"{row_num:0{6}}f"  })  
			row_num =row_num+1
		#-----
		ogrp_head='~~~'
		tot1 = 0
		tot2 = tot3 = tot4=tot5=tot6=tot7=tot8=tot9=tot10=tot11=tot12=tot13=tot14=tot15=tot16=tot17=tot18=tot19=tot20=tot21=tot22=tot23=tot24=tot25=tot1
		#----------
		gtot1 = 0
		gtot2 = gtot3 = gtot4=gtot5=gtot6=gtot7=gtot8=gtot9=gtot10=gtot11=gtot12=gtot13=gtot14=gtot15=gtot16=gtot17=gtot18=gtot19=gtot20=gtot21=gtot22=gtot23=gtot24=gtot25=gtot1
		#----------
		#max_tot_cols = 0
		no_totals = 0
		if len(tot_fld1) == 0 :
			max_tot_cols = 0
			no_totals = 1
		elif len(tot_fld2) == 0 :
			max_tot_cols = 1
		elif len(tot_fld3) == 0 : 
			max_tot_cols = 2
		elif len(tot_fld4) == 0 : 
			max_tot_cols = 3
		elif len(tot_fld5) == 0 : 
			max_tot_cols = 4
		elif len(tot_fld6) == 0 : 
			max_tot_cols = 5
		elif len(tot_fld7) == 0 : 
			max_tot_cols = 6
		elif len(tot_fld8) == 0 : 
			max_tot_cols = 7
		elif len(tot_fld9) == 0 : 
			max_tot_cols = 8

		elif len(tot_fld10) == 0 : 
			max_tot_cols = 9
		
		elif len(tot_fld11) == 0 : 
			max_tot_cols = 10

		elif len(tot_fld12) == 0 : 
			max_tot_cols = 11
		elif len(tot_fld13) == 0 : 
			max_tot_cols = 12
		elif len(tot_fld14) == 0 : 
			max_tot_cols = 13
		elif len(tot_fld15) == 0 : 
			max_tot_cols = 14
		elif len(tot_fld16) == 0 : 
			max_tot_cols = 15
		elif len(tot_fld17) == 0 :
			max_tot_cols = 16
		elif len(tot_fld18) == 0 : 
			max_tot_cols = 17
		elif len(tot_fld19) == 0 : 
			max_tot_cols = 18
		elif len(tot_fld20) == 0 : 
			max_tot_cols = 19
		elif len(tot_fld21) == 0 : 
			max_tot_cols = 20
		elif len(tot_fld22) == 0 : 
			max_tot_cols = 21
		elif len(tot_fld23) == 0 : 
			max_tot_cols = 22
		elif len(tot_fld24) == 0 : 
			max_tot_cols = 23
		elif len(tot_fld25) == 0 : 
			max_tot_cols = 24
		else  : 
			max_tot_cols = 25
			
		#----- 
		no_totals = 1 if no_totals_option == 1 else no_totals
		
		#---------------
		osort_order=''
		summary_data = []#[{'sort_order':'<p style="text-align: left;">',grp_fld:''}]
		heading_data = []#[{'sort_order':'<p style="text-align: left;">',grp_fld:''}]
		super_summary_data = []
		super_heading_data = []
		#------------- group processing

		for row in report_data :
			
			if ogrp_head=='~~~' :   #-----first loop 
				ogrp_head=row.get(grp_fld)
				# print("Line no 3176 : ", ogrp_head)
				if ogrp_head == None : ogrp_head=''
				if len(ogrp_head)>0 :
					row.update({grp_fld:mbold_on+ogrp_head.upper()+mbold_off,"formatter":mrow_format})
					#row.update({grp_fld:mbold_on+ogrp_head+mbold_off,"formatter":mrow_format})
				#-----
				osort_order  = row.get('sort_order')
			
				if len(ogrp_head)>0 :
					nsort_order = osort_order[:6]
					if mprint_header == 1 : 
						blank_header = [{'sort_order':nsort_order+'aa'}]
						if header1 == 1 : 
							header_data = group_header(header_mode1,header_label1,header_fld1,header_details1)
						if header2 == 1 : 
							header_data = header_data+group_header(header_mode2,header_label2,header_fld2,header_details2)
						if header3 == 1 : 
							header_data = header_data+group_header(header_mode3,header_label3,header_fld3,header_details3)
						if header4 == 1 : 
							header_data = header_data+group_header(header_mode4,header_label4,header_fld4,header_details4)
						if header5 == 1 : 
							header_data = header_data+group_header(header_mode5,header_label5,header_fld5,header_details5)
						#---- 
						heading_data = blank_header+header_data+heading_data+blank_header
					else : 
					
						#------ 
						if mdefault_std_label.lower() == "true":
							msummary_group_name =  '=== '+ogrp_head.upper()+ ' ===' #'<b>=== '+ogrp_head.upper()+ ' ===</b>  '
							#msummary_group_name =  '<b>=== '+ogrp_head+ ' ===</b>  '
						else:
							msummary_group_name =  mbold_on+ogrp_head.upper()+ mbold_off
							#msummary_group_name =  mbold_on+ogrp_head+ mbold_off

						heading_data.append({'sort_order':nsort_order+'aa',main_fld:msummary_group_name,"formatter":mgrp_header_format})
					#----- 
					if report_subgroup == 1 : 
						super_heading_data.append({'sort_order':nsort_order+'aa',main_fld:ogrp_head.upper(),"formatter":mgrp_header_format})
						# super_heading_data.append({'sort_order':nsort_order+'aa',main_fld:'<b>'+ogrp_head.upper()+ '</b>'}) 

			elif ogrp_head == row.get(grp_fld)  :    # or ogrp_head== None : # or ogrp_head=='' :
				osort_order  = row.get('sort_order')
				ogrp_head  = row.get(grp_fld)
				if ogrp_head == None : ogrp_head=''
				if not report_subgroup == 1:
					row.update({grp_fld:'',"formatter":mrow_format})
				else:					
					row.update({grp_fld:mbold_on+ogrp_head.upper()+mbold_off,"formatter":mrow_format})
			else :  
				if no_totals  == 0 and len(ogrp_head)>0:     #---- and no_grp_totals_option == 0
					group_total_name = '<i>'+group_f_symb+' Group Total '+group_t_symb+'</i>  ' if mcompact_group_total_name == 'yes'   else '<i>'+group_f_symb+' Group Total '+ogrp_head.upper()+ '  '+group_t_symb+'</i>  '
					# group_total_name = '<b><i>'+group_f_symb+' Group Total '+group_t_symb+'</b></i>  ' if mcompact_group_total_name == 'yes'   else '<b><i>'+group_f_symb+' Group Total '+ogrp_head.upper()+ '  '+group_t_symb+'</b></i>  '
					
					summary_data.append({'sort_order':osort_order+'zz',main_fld:group_total_name , \
							tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,\
							tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7,tot_fld8:tot8,tot_fld9:tot9,\
							tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
							tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
							tot_fld20:tot20,tot_fld21:tot21,tot_fld22:tot22,tot_fld23:tot23,tot_fld24:tot24,tot_fld25:tot25,\
							"formatter":mgroup_total_format})

					#------ 
					if report_subgroup == 0 :  
						msummary_group_name =  ogrp_head  
					else : 
						msummary_group_name =  '<i>'+group_f_symb+' Group Total '+ '</i>  '
						# msummary_group_name =  '<b><i>'+group_f_symb+' Group Total '+ '</b></i>  '
					#---- 
					super_summary_data.append({'sort_order':osort_order+'zz',main_fld:msummary_group_name, \
							tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,\
							tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7,tot_fld8:tot8,tot_fld9:tot9,\
							tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
							tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
							tot_fld20:tot20,tot_fld21:tot21,tot_fld22:tot22,tot_fld23:tot23,tot_fld24:tot24,tot_fld25:tot25,\
							"formatter":mgroup_total_format})   

				#-----
				ogrp_head=row.get(grp_fld)
				if ogrp_head == None :  ogrp_head = ''
				#-----
				if len(ogrp_head)>0 : 
					#row.update({grp_fld:'',"formatter":mrow_format})
					row.update({grp_fld:mbold_on+ogrp_head.upper()+mbold_off,"formatter":mrow_format})
					#row.update({grp_fld:mbold_on+ogrp_head+mbold_off,"formatter":mrow_format})
				#-----
				osort_order  = row.get('sort_order')
				#-----
				if len(ogrp_head)>0 :
					nsort_order = osort_order[:6]
					if mprint_header == 1 : 
						blank_header = [{'sort_order':nsort_order+'aa'}]
						if header1 == 1 : 
							header_data = group_header(header_mode1,header_label1,header_fld1,header_details1)
						if header2 == 1 : 
							header_data = header_data+group_header(header_mode2,header_label2,header_fld2,header_details2)
						if header3 == 1 : 
							header_data = header_data+group_header(header_mode3,header_label3,header_fld3,header_details3)
						if header4 == 1 : 
							header_data = header_data+group_header(header_mode4,header_label4,header_fld4,header_details4)
						if header5 == 1 : 
							header_data = header_data+group_header(header_mode5,header_label5,header_fld5,header_details5)
						#---- 
						heading_data = blank_header+header_data+heading_data+blank_header
					else : 
						# heading_data.append({'sort_order':nsort_order+'aa',main_fld:'<b>'+group_hdr+' '+ogrp_head.upper()+ ' '+group_hdr+'</b>  ', \
						heading_data.append({'sort_order':nsort_order+'aa',main_fld:group_hdr+' '+ogrp_head.upper()+ ' '+group_hdr, \
						#heading_data.append({'sort_order':nsort_order+'aa',main_fld:'<b>'+group_hdr+' '+ogrp_head+ ' '+group_hdr+'</b>  ', \
							"formatter":mgrp_header_format})
					if report_subgroup == 1 : 
						super_heading_data.append({'sort_order':nsort_order+'aa',main_fld:ogrp_head.upper(),"formatter":mgrp_header_format})
						# super_heading_data.append({'sort_order':nsort_order+'aa',main_fld:'<b>'+ogrp_head.upper()+'</b>  '})
						
				#------ 
				tot1 = 0				
				tot2 = tot3 = tot4=tot5=tot6=tot7=tot8=tot9=tot10=tot11=tot12=tot13=tot14=tot15=tot16=tot17=tot18=tot19=tot20=tot21=tot22=tot23=tot24=tot25=tot1
				
			#---- xxx
		#-1
			if  no_totals == 0 : 
				if max_tot_cols>=1 :
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld1) == None else row.get(tot_fld1),'float')					
					# print("Line 1996 ",tot_fld1,"-",row.get(tot_fld1))
					# tmp= row.get(tot_fld1).replace(',',"") 	
					# tmp = common_fun.hns_numeric('' if tmp == None else tmp,'float')
					tmp = common_fun.data_validate(row,tot_fld1)
					tot1 = tot1+tmp
					gtot1 = gtot1 +tmp
				
				if max_tot_cols>=2 :
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld2) == None else row.get(tot_fld2),'float')\
					# tmp= row.get(tot_fld2).replace(',',"") 					
					tmp = common_fun.data_validate(row,tot_fld2)
					tot2 = tot2+tmp
					gtot2 = gtot2 +tmp

				if max_tot_cols>=3 :
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld3) == None else row.get(tot_fld3),'float')
					# tmp= row.get(tot_fld3).replace(',',"")
					tmp = common_fun.data_validate(row,tot_fld3)
					tot3 = tot3+tmp
					gtot3 = gtot3 +tmp
				if max_tot_cols>=4 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld4) == None else row.get(tot_fld4),'float')
					# tmp= row.get(tot_fld4).replace(',',"") 					
					tmp = common_fun.data_validate(row,tot_fld4)
					tot4 = tot4+tmp
					gtot4 = gtot4 +tmp
				if max_tot_cols>=5 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld5) == None else row.get(tot_fld5),'float')
					# tmp= row.get(tot_fld5).replace(',',"")
					tmp = common_fun.data_validate(row,tot_fld5)
					tot5 = tot5+tmp
					gtot5 = gtot5 +tmp
				if max_tot_cols>=6 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld6) == None else row.get(tot_fld6),'float')
					# tmp= row.get(tot_fld6).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld6)
					tot6 = tot6+tmp
					gtot6 = gtot6 +tmp
				if max_tot_cols>=7 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld7) == None else row.get(tot_fld7),'float')
					# tmp= row.get(tot_fld7).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld7)
					tot7 = tot7+tmp
					gtot7 = gtot7 +tmp
				if max_tot_cols>=8 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld8) == None else row.get(tot_fld8),'float')
					# tmp= row.get(tot_fld8).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld8)
					tot8 = tot8+tmp
					gtot8 = gtot8 +tmp
				if max_tot_cols>=9 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld9) == None else row.get(tot_fld9),'float')
					# tmp= row.get(tot_fld9).replace(',',"")
					tmp = common_fun.data_validate(row,tot_fld9)
					tot9 = tot9+tmp
					gtot9 = gtot9 +tmp
				
				if max_tot_cols>=10 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld10) == None else row.get(tot_fld10),'float')
					# tmp= row.get(tot_fld10).replace(',',"")
					tmp = common_fun.data_validate(row,tot_fld10)
					tot10 = tot10+tmp
					gtot10 = gtot10 +tmp
					
				if max_tot_cols>=11 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld11) == None else row.get(tot_fld11),'float')
					# tmp= row.get(tot_fld11).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld11)
					tot11 = tot11+tmp
					gtot11 = gtot11 +tmp
				if max_tot_cols>=12 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld12) == None else row.get(tot_fld12),'float')
					# tmp= row.get(tot_fld12).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld12)
					tot12 = tot12+tmp
					gtot12 = gtot12 +tmp
				if max_tot_cols>=13 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld13) == None else row.get(tot_fld13),'float')
					# tmp= row.get(tot_fld13).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld13)
					tot13 = tot13+tmp
					gtot13 = gtot13 +tmp
				if max_tot_cols>=14 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld14) == None else row.get(tot_fld14),'float')
					# tmp= row.get(tot_fld14).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld14)
					tot14 = tot14+tmp
					gtot14 = gtot14 +tmp
				if max_tot_cols>=15 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld15) == None else row.get(tot_fld15),'float')
					# tmp= row.get(tot_fld15).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld15)
					tot15 = tot15+tmp
					gtot15 = gtot15 +tmp
				if max_tot_cols>=16 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld16) == None else row.get(tot_fld16),'float')
					# tmp= row.get(tot_fld16).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld16)
					tot16 = tot16+tmp
					gtot16 = gtot16 +tmp
				if max_tot_cols>=17 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld17) == None else row.get(tot_fld17),'float')
					# tmp= row.get(tot_fld17).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld17)
					tot17 = tot17+tmp
					gtot17 = gtot17 +tmp
				if max_tot_cols>=18 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld18) == None else row.get(tot_fld18),'float')
					# tmp= row.get(tot_fld18).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld18)
					tot18 = tot18+tmp
					gtot18 = gtot18 +tmp
				if max_tot_cols>=19 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld19) == None else row.get(tot_fld19),'float')
					# tmp= row.get(tot_fld19).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld19)
					tot19 = tot19+tmp
					gtot19 = gtot19 +tmp
				if max_tot_cols>=20 : 
					tmp = common_fun.data_validate(row,tot_fld20)
					tot20 = tot20+tmp
					gtot20 = gtot20 +tmp
				if max_tot_cols>=21 : 
					tmp = common_fun.data_validate(row,tot_fld21)
					tot21 = tot21+tmp
					gtot21 = gtot21 +tmp
				if max_tot_cols>=22 : 
					tmp = common_fun.data_validate(row,tot_fld22)
					tot22 = tot22+tmp
					gtot22 = gtot22 +tmp
				if max_tot_cols>=23 : 
					tmp = common_fun.data_validate(row,tot_fld23)
					tot23 = tot23+tmp
					gtot23 = gtot23 +tmp
				if max_tot_cols>=24 : 
					tmp = common_fun.data_validate(row,tot_fld24)
					tot24 = tot24+tmp
					gtot24 = gtot24 +tmp
				if max_tot_cols>=25 : 
					tmp = common_fun.data_validate(row,tot_fld25)
					tot25 = tot25+tmp
					gtot25 = gtot25 +tmp					
		#=1          
			#----
		if no_totals == 0 :
			if no_sub_totals_option == 0 :
				group_total_name =   '<i> '+group_f_symb+' Group Total '+group_t_symb+'</i>  ' if mcompact_group_total_name == 'yes' else '<i> **** Group Total '+ogrp_head+ '  '+group_t_symb+'</i>  '
				# group_total_name =   '<b><i> '+group_f_symb+' Group Total '+group_t_symb+'</b></i>  ' if mcompact_group_total_name == 'yes' else '<b><i> **** Group Total '+ogrp_head+ '  '+group_t_symb+'</b></i>  '

				summary_data.append({'sort_order':osort_order+'zz',main_fld:group_total_name,  \
							tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,\
							tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7,tot_fld8:tot8,tot_fld9:tot9,\
							tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
							tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
							tot_fld20:tot20,tot_fld21:tot21,tot_fld22:tot22,tot_fld23:tot23,tot_fld24:tot24,tot_fld25:tot25,\
							"formatter":mgroup_total_format})			


				if report_subgroup == 0 :  
					msummary_group_name =  ogrp_head  
				else : 
					msummary_group_name =  '<i>'+group_f_symb+' Group Total '+ '</i>  '						
					# msummary_group_name =  '<b><i>'+group_f_symb+' Group Total '+ '</b></i>  '						

				super_summary_data.append({'sort_order':osort_order+'zz',main_fld:msummary_group_name,  \
					tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,\
					tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7,tot_fld8:tot8,tot_fld9:tot9,\
					tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
					tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
					tot_fld20:tot20,tot_fld21:tot21,tot_fld22:tot22,tot_fld23:tot23,tot_fld24:tot24,tot_fld25:tot25,\
					"formatter":mgroup_total_format})
				
				
					#----- 
					# super_summary_data.append({'sort_order':osort_order+'zz',main_fld:msummary_group_name,  \
					# 			tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,\
					# 			tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7,tot_fld8:tot8,tot_fld9:tot9,\
					# 			tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
					# 			tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
					# 			"formatter":mgroup_total_format})
			#---------------
			summary_data.append({'sort_order':osort_order+'zz',main_fld:'<i> '+grand_f_symb+' Grand Total '+grand_t_symb+'</i>  ',  \
							tot_fld1:gtot1,tot_fld2:gtot2,tot_fld3:gtot3,tot_fld4:gtot4,\
							tot_fld5:gtot5,tot_fld6:gtot6,tot_fld7:gtot7,tot_fld8:gtot8,tot_fld9:gtot9,\
							
							tot_fld10:gtot10,tot_fld11:gtot11,tot_fld12:gtot12,tot_fld13:gtot13,tot_fld14:gtot14,\
							tot_fld15:gtot15,tot_fld16:gtot16,tot_fld17:gtot17,tot_fld18:gtot18,tot_fld19:gtot19,\
							tot_fld20:gtot20,tot_fld21:gtot21,tot_fld22:gtot22,tot_fld23:gtot23,tot_fld24:gtot24,tot_fld25:gtot25,\
							"formatter":mgrand_total_format})
			super_summary_data.append({'sort_order':osort_order+'zz',main_fld:'<i>Grand Total '+ ' '+grand_t_symb+'</i>  ',  \
							tot_fld1:gtot1,tot_fld2:gtot2,tot_fld3:gtot3,tot_fld4:gtot4,\
							tot_fld5:gtot5,tot_fld6:gtot6,tot_fld7:gtot7,tot_fld8:gtot8,tot_fld9:gtot9,\
							tot_fld10:gtot10,tot_fld11:gtot11,tot_fld12:gtot12,tot_fld13:gtot13,tot_fld14:gtot14,\
							tot_fld15:gtot15,tot_fld16:gtot16,tot_fld17:gtot17,tot_fld18:gtot18,tot_fld19:gtot19,\
							tot_fld20:gtot20,tot_fld21:gtot21,tot_fld22:gtot22,tot_fld23:gtot23,tot_fld24:gtot24,tot_fld25:gtot25,\
							"formatter":mgrand_total_format})
			#---------------


		if report_subgroup == 1:
			#============================== sub group processing
			osort_order=''
			osubgrp_head = ''
			ogrp_head = ''
			#------
			for row in report_data:
				# print("Line 3400,",row)
				# print("Line 3401,",row.get("doc_no"),'*',osubgrp_head,'*',row.get(subgrp_fld) ,'*', ogrp_head,'*' , row.get(grp_fld))
				# print("Line 3402,",len(osubgrp_head),len(row.get(subgrp_fld)) ,'*', len(ogrp_head),'*' , len(row.get(grp_fld)))

				if osubgrp_head=='~~~' :   #-----first loop 
					osubgrp_head=row.get(subgrp_fld)
					ogrp_head = row.get(grp_fld)
					if osubgrp_head == None : osubgrp_head=''
					if ogrp_head is None: ogrp_head=''
					# print("Line 3408,",osubgrp_head,row.get(subgrp_fld) , ogrp_head , row.get(grp_fld))
					if len(osubgrp_head)>0 : 
						row.update({subgrp_fld:mbold_on+osubgrp_head.upper()+mbold_off,"formatter":mrow_format})
						#row.update({subgrp_fld:mbold_on+osubgrp_head+mbold_off,"formatter":mrow_format})

					#-----
					osort_order  = row.get('sort_order')
					nsort_order = osort_order[:6]
					if len(osubgrp_head)>0 : 
						#subgroup_total_name = '<b><i> <= Sub Total =></b></i>  ' if mcompact_group_total_name == 'yes' else  '<b><i> <= Sub Total '+osubgrp_head.upper()+ ' =></b></i>  '
						heading_data.append({'sort_order':nsort_order+'bb',main_fld: sub_group_hdr+' '+osubgrp_head.upper()+ ' '+sub_group_hdr,"formatter":msubgrp_header_format})
						#heading_data.append({'sort_order':nsort_order+'bb',main_fld: '<b>'+sub_group_hdr+' '+osubgrp_head+ ' '+sub_group_hdr+'</b>',"formatter":msubgrp_header_format})

				elif osubgrp_head == row.get(subgrp_fld) and ogrp_head == row.get(grp_fld):
					osort_order  = row.get('sort_order')
					osubgrp_head  = row.get(subgrp_fld)
					ogrp_head = row.get(grp_fld)
					if osubgrp_head == None : osubgrp_head=''
					if ogrp_head is None : ogrp_head=''
					row.update({subgrp_fld:'',"formatter":mrow_format})
					row.update({grp_fld:'',"formatter":mrow_format})
				else :  
					if len(osubgrp_head)>0 and no_totals_option == 0 and no_sub_totals_option == 0 : 
						subgroup_total_name = '<i> '+sub_group_f_symb+' Sub Total '+sub_group_t_symb+'</i>  '  if mcompact_group_total_name == 'yes' else  '<i> '+sub_group_f_symb+' Sub Total '+osubgrp_head.upper()+ ' '+sub_group_t_symb+'</i>  '
						# subgroup_total_name = '<b><i> '+sub_group_f_symb+' Sub Total '+sub_group_t_symb+'</b></i>  '  if mcompact_group_total_name == 'yes' else  '<b><i> '+sub_group_f_symb+' Sub Total '+osubgrp_head.upper()+ ' '+sub_group_t_symb+'</b></i>  '

						summary_data.append({'sort_order':osort_order+'yy',main_fld:subgroup_total_name, \
							tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7, \
							tot_fld8:tot8,tot_fld9:tot9,\
							tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
							tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
							tot_fld20:tot20,tot_fld21:tot21,tot_fld22:tot22,tot_fld23:tot23,tot_fld24:tot24,tot_fld25:tot25,\
							"formatter":msubgroup_total_format})
						super_summary_data.append({'sort_order':osort_order+'yy',main_fld:osubgrp_head, \
							tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7, \
							tot_fld8:tot8,tot_fld9:tot9,\
							tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
							tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
							tot_fld20:tot20,tot_fld21:tot21,tot_fld22:tot22,tot_fld23:tot23,tot_fld24:tot24,tot_fld25:tot25,\
							"formatter":msubgroup_total_format})
					osubgrp_head=row.get(subgrp_fld)
					ogrp_head = row.get(grp_fld)
					#-----					
					if osubgrp_head == None : osubgrp_head=''
					if ogrp_head == None : ogrp_head=''
					if len(osubgrp_head)>0 : 
						row.update({subgrp_fld:mbold_on+osubgrp_head.upper()+mbold_off,"formatter":mrow_format})
						#row.update({subgrp_fld:mbold_on+osubgrp_head+mbold_off,"formatter":mrow_format})
					#-----
					osort_order  = row.get('sort_order')
					#-----
					nsort_order = osort_order[:6]
					if len(osubgrp_head)>0 : 
						heading_data.append({'sort_order':nsort_order+'bb',main_fld:sub_group_hdr+' '+osubgrp_head.upper()+ ' '+sub_group_hdr,"formatter":msubgrp_header_format})
						#heading_data.append({'sort_order':nsort_order+'bb',main_fld:'<b>'+sub_group_hdr+' '+osubgrp_head+ ' '+sub_group_hdr+'</b>  ',"formatter":msubgrp_header_format})
					#------ 
					tot1 = 0					
					tot2 = tot3 = tot4=tot5=tot6=tot7=tot8=tot9=tot10=tot11=tot12=tot13=tot14=tot15=tot16=tot17=tot18=tot19=tot20=tot21=tot22=tot23=tot24=tot25=tot1
				
				#----
				if max_tot_cols>=1 :
					tmp = common_fun.hns_numeric('' if row.get(tot_fld1) == None else row.get(tot_fld1),'float')
					tot1 = tot1+tmp
					gtot1 = gtot1 +tmp
				if max_tot_cols>=2 :
					tmp = common_fun.hns_numeric('' if row.get(tot_fld2) == None else row.get(tot_fld2),'float')
					tot2 = tot2+tmp
					gtot2 = gtot2 +tmp
				if max_tot_cols>=3 :
					tmp = common_fun.hns_numeric('' if row.get(tot_fld3) == None else row.get(tot_fld3),'float')
					tot3 = tot3+tmp
					gtot3 = gtot3 +tmp
				if max_tot_cols>=4 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld4) == None else row.get(tot_fld4),'float')
					tot4 = tot4+tmp
					gtot4 = gtot4 +tmp
				if max_tot_cols>=5 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld5) == None else row.get(tot_fld5),'float')
					tot5 = tot5+tmp
					gtot5 = gtot5 +tmp
				if max_tot_cols>=6 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld6) == None else row.get(tot_fld6),'float')
					tot6 = tot6+tmp
					gtot6 = gtot6 +tmp
				if max_tot_cols>=7 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld7) == None else row.get(tot_fld7),'float')
					tot7 = tot7+tmp
					gtot7 = gtot7 +tmp
				if max_tot_cols>=8 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld8) == None else row.get(tot_fld8),'float')
					tot8 = tot8+tmp
					gtot8 = gtot8 +tmp
				if max_tot_cols>=9 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld9) == None else row.get(tot_fld9),'float')
					tot9 = tot9+tmp
					gtot9 = gtot9 +tmp

				if max_tot_cols>=10 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld10) == None else row.get(tot_fld10),'float')
					tot10 = tot10+tmp
					gtot10 = gtot10 +tmp

				if max_tot_cols>=11 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld11) == None else row.get(tot_fld11),'float')
					tot11 = tot11+tmp
					gtot11 = gtot11 +tmp
				if max_tot_cols>=12 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld12) == None else row.get(tot_fld12),'float')
					tot12 = tot12+tmp
					gtot12 = gtot12 +tmp
				if max_tot_cols>=13 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld13) == None else row.get(tot_fld13),'float')
					tot13 = tot13+tmp
					gtot13 = gtot13 +tmp
				if max_tot_cols>=14 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld14) == None else row.get(tot_fld14),'float')
					tot14 = tot14+tmp
					gtot14 = gtot14 +tmp
				if max_tot_cols>=15 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld15) == None else row.get(tot_fld15),'float')
					tot15 = tot15+tmp
					gtot15 = gtot15 +tmp
				if max_tot_cols>=16 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld16) == None else row.get(tot_fld16),'float')
					tot16 = tot16+tmp
					gtot16 = gtot16 +tmp
				if max_tot_cols>=17 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld17) == None else row.get(tot_fld17),'float')
					tot17 = tot17+tmp
					gtot17 = gtot17 +tmp
				if max_tot_cols>=18 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld18) == None else row.get(tot_fld18),'float')
					tot18 = tot18+tmp
					gtot18 = gtot18 +tmp
				if max_tot_cols>=19 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld19) == None else row.get(tot_fld19),'float')
					tot19 = tot19+tmp
					gtot19 = gtot19 +tmp
				if max_tot_cols>=20 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld19) == None else row.get(tot_fld20),'float')
					tot20 = tot20+tmp
					gtot20 = gtot20 +tmp
				if max_tot_cols>=21 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld19) == None else row.get(tot_fld21),'float')
					tot21 = tot21+tmp
					gtot21 = gtot21 +tmp
				if max_tot_cols>=22 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld19) == None else row.get(tot_fld22),'float')
					tot22 = tot22+tmp
					gtot22 = gtot22 +tmp
				if max_tot_cols>=23 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld19) == None else row.get(tot_fld23),'float')
					tot23 = tot23+tmp
					gtot23 = gtot23 +tmp
				if max_tot_cols>=24 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld19) == None else row.get(tot_fld24),'float')
					tot24 = tot24+tmp
					gtot24 = gtot24 +tmp
				if max_tot_cols>=25 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld19) == None else row.get(tot_fld25),'float')
					tot25 = tot25+tmp
					gtot25 = gtot25 +tmp						
				#----

			# print("Line 3535",osort_order,no_totals)
			if len(osort_order) > 0 and no_totals == 0:
				subgroup_total_name = '<i> '+sub_group_f_symb+' Sub Total '+sub_group_t_symb+'</i>  ' if mcompact_group_total_name == 'yes'  else  '<i> '+sub_group_f_symb+' Sub Total '+osubgrp_head.upper()+ ' '+sub_group_t_symb+'</i>  '
				# subgroup_total_name = '<b><i> '+sub_group_f_symb+' Sub Total '+sub_group_t_symb+'</b></i>  ' if mcompact_group_total_name == 'yes'  else  '<b><i> '+sub_group_f_symb+' Sub Total '+osubgrp_head.upper()+ ' '+sub_group_t_symb+'</b></i>  '

				summary_data.append({'sort_order':osort_order+'yy',main_fld:subgroup_total_name,  \
						tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7, \
						tot_fld8:tot8,tot_fld9:tot9,\
						tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
						tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
						tot_fld20:tot20,tot_fld21:tot21,tot_fld22:tot22,tot_fld23:tot23,tot_fld24:tot24,tot_fld25:tot25,\
						"formatter":msubgroup_total_format})
				super_summary_data.append({'sort_order':osort_order+'yy',main_fld:osubgrp_head,  \
						tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7, \
						tot_fld8:tot8,tot_fld9:tot9,\
						tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
						tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
						tot_fld20:tot20,tot_fld21:tot21,tot_fld22:tot22,tot_fld23:tot23,tot_fld24:tot24,tot_fld25:tot25,\
						"formatter":msubgroup_total_format})
				# print("Line 3552",super_summary_data)
			#---------------
		# print("Line 3569 ",summary_data)
		# print("Line 3570 ",super_summary_data)
		#-----------------
		if mode == 'merged':
			report_data = report_data+summary_data+heading_data
			for row in report_data:
				if grp_fld in row:
					del row[grp_fld]

		else:
			report_data = report_data+summary_data

		#--------- 
		report_data =  sorted(report_data , key=lambda item: item['sort_order'])

		#----- 
		super_summary = []
		# print("Line 3585 ",super_summary_data)
		# print("Line 3585 ",super_heading_data)
		if mshow_grp_subgrp_summary == 1:
			super_summary = super_summary_data+super_heading_data
			super_summary =  sorted(super_summary , key=lambda item: item['sort_order'])
			blank_row = [{'sort_order':'<p style="text-align: left;">',grp_fld:''}]
			super_summary = blank_row + [{main_fld:'*** REPORT SUMMARY  ***',"formatter":"bold"}]+super_summary
		#----- 
		if monly_grp_subgrp_summary == 1:
			super_summary = super_summary_data+super_heading_data
			super_summary =  sorted(super_summary , key=lambda item: item['sort_order'])
			# super_summary = [{main_fld:mbold_on+'*** REPORT SUMMARY  *** '+mbold_off}]+super_summary			
			report_data = super_summary
		else:
			report_data = report_data+super_summary

		new_report_data = report_data
		return new_report_data

###============================================================================================
# BETA ==============
	def hns_report_grp_subgrp_beta(report_data,parameters,optional_parameters1='',optional_parameters2='',bold=True):		
		mdefault_std_label = read_parameter("Group Subgroup Totals Format","default_std_label")
		group_f_symb = ""
		group_t_symb = ""
		sub_group_f_symb = ""
		sub_group_t_symb = ""
		sub_group_f_symb = ""
		grand_f_symb = ""
		grand_t_symb = ""
		group_hdr = ""
		sub_group_hdr = ""
		if mdefault_std_label.lower() == "true":
			group_f_symb = "<=="
			group_t_symb = "==>"
			sub_group_f_symb = "<="
			sub_group_t_symb = "=>"
			grand_f_symb = "<=="
			grand_t_symb = "==>"
			group_hdr = "===="			
			sub_group_hdr = "=="
		mgroup_header_format = 'green'
		mgrand_total_format = 'big~red'
		mgroup_total_format = 'maroon'
		msubgroup_total_format = 'blue'
		mrow_format = 'large'
		mcompact_group_total_name = 'yes'
		mbold_on = "<b>" if bold== True else ""
		mbold_off = "</b>" if bold== True else ""
		#------- 
		
		def group_header(header_mode,header_label,header_fld,header_details): 
			#----- function to print the group header ONLY in case the GROUP_HEADERS is ON 
			header_label = '' if header_label==None else header_label
			header_fld = '' if header_fld == None else header_fld
			header_details = '' if header_details == None else header_details
			#--
			if header_mode == 'column' :
				#---- in this mode (when "=" is in the header parameter string) the header is a data column from the group
				header_data =  [{'sort_order':nsort_order+'aa',main_fld:header_label+': '+row.get(header_fld),"formatter":mgroup_header_format}]
			else :
				header_data = [{'sort_order':nsort_order+'aa',main_fld:header_details,"formatter":mgroup_header_format}]
			return header_data
		
		
		
		###======== <<< Start Hns Global Parameter Table table reading : 20/04/2024 >>> ======================

		# para_hdr_name='Global - Group Subgroup Totals Format'
		para_record_details = frappe.get_doc('Hns Parameters', {'mode':'Global','global_system_name':'Group Subgroup Totals Format'})
		
		for row in para_record_details.parameters :
			if row.get('parameter_name')=='default_grand_total_format':
				mgrand_total_format=row.get('parameter_value')
			elif row.get('parameter_name')=='default_group_total_format':
				mgroup_total_format=row.get('parameter_value')        
			elif row.get('parameter_name')=='default_subgroup_total_format':
				msubgroup_total_format=row.get('parameter_value')         
			elif row.get('parameter_name')=='default_row_format':
				mrow_format=row.get('parameter_value')         
			elif row.get('parameter_name')=='default_group_header_format':
				mgroup_header_format=row.get('parameter_value')        
			elif row.get('parameter_name')=='compact_group_total_name':
				mcompact_group_total_name = row.get('parameter_value')         
		
		###======== <<< End Parameter Table Data Incorporation >>> ======================    
		#==========================   START OF PARAMETER STRING PROCESSING 
		#mgroup_total_format = 'green~page_eject'
		#mgroup_total_format = 'maroon~bold~big'
		#----- 
		parameters = parameters.split(',')
		tot_para = len(parameters)
		#--- 
		mode=parameters[0]
		grp_fld=parameters[1]
		subgrp_fld=parameters[2]
		main_fld=parameters[3]
		
		tot_fld1=''
		tot_fld2=tot_fld3=tot_fld4=tot_fld5=tot_fld6=tot_fld7=tot_fld8=tot_fld9=tot_fld10=tot_fld11=tot_fld12=tot_fld13=tot_fld14=tot_fld15=tot_fld16=tot_fld17=tot_fld18=tot_fld19=tot_fld1 
		if tot_para >4 : 
			tot_fld1=parameters[4]
			tot_fld1=tot_fld1.strip()
		if tot_para >5 : 
			tot_fld2=parameters[5]
			tot_fld2=tot_fld2.strip()
		if tot_para >6 : 
			tot_fld3=parameters[6]
			tot_fld3=tot_fld3.strip()
		if tot_para >7 : 
			tot_fld4=parameters[7]
			tot_fld4=tot_fld4.strip()
		if tot_para >8 : 
			tot_fld5=parameters[8]
			tot_fld5=tot_fld5.strip()
		if tot_para >9 : 
			tot_fld6=parameters[9]
			tot_fld6=tot_fld6.strip()
		if tot_para >10 : 
			tot_fld7=parameters[10]
			tot_fld7=tot_fld7.strip()
		if tot_para >11 : 
			tot_fld8=parameters[11]
			tot_fld8=tot_fld8.strip()
		if tot_para >12 : 
			tot_fld9=parameters[12]
			tot_fld9=tot_fld9.strip()
		if tot_para >13 : 
			tot_fld10=parameters[13]
			tot_fld10=tot_fld10.strip()
		if tot_para >14 : 
			tot_fld11=parameters[14]
			tot_fld11=tot_fld11.strip()
		if tot_para >15 : 
			tot_fld12=parameters[15]
			tot_fld12=tot_fld12.strip()
		if tot_para >16 : 
			tot_fld13=parameters[16]
			tot_fld13=tot_fld13.strip()
		if tot_para >17 : 
			tot_fld14=parameters[17]
			tot_fld14=tot_fld14.strip()
		if tot_para >18 : 
			tot_fld15=parameters[18]
			tot_fld15=tot_fld15.strip()
		if tot_para >19 : 
			tot_fld16=parameters[19]
			tot_fld16=tot_fld16.strip()
		if tot_para >20 : 
			tot_fld17=parameters[20]
			tot_fld17=tot_fld17.strip()
		if tot_para >21 : 
			tot_fld18=parameters[21]
			tot_fld18=tot_fld18.strip()
		if tot_para >22 : 
			tot_fld19=parameters[22]
			tot_fld19=tot_fld19.strip()
		
		#------ 
		deci=0 
		omode = mode 
		tmp = mode.split('~')
		mode = tmp[0]
		no_totals_option = 0 
		no_sub_totals_option = 0 
		no_grp_totals_option = 0


		group_page_eject = 0 
		mshow_grp_subgrp_summary = 0 
		monly_grp_subgrp_summary = 0    
		report_subgroup = 1 if len(subgrp_fld)>0 else 0

		#----- 
		if 'no_totals' in omode : 
			no_totals_option = 1
		if 'no_sub_totals' in omode : 
			no_sub_totals_option = 1
		if 'no_grp_totals' in omode :
			no_grp_totals_option = 1	
		
		if 'group_page_eject' in omode : 
			# group_page_eject = 1
			#---------- required to add page eject in format if group page eject option selected 
			mgroup_total_format = mgroup_total_format+'~page_eject'
		if 'decimals=' in omode : 
			tmp_decimals = omode.split('decimals=')
			tmp_decimals = tmp_decimals[1]
			tmp_decimals = tmp_decimals.split('~')[0]
			# deci = int(tmp_decimals)
		if 'show_report_summary' in omode : 
			mshow_grp_subgrp_summary = 1     
		if 'only_report_summary' in omode:
			monly_grp_subgrp_summary = 1

		mformatter_col_tot = 5
		mformatter_col_fld = ""		
		for a in omode.split('~'):

			if re.search('formatter_col:',a):				
				if a[0:14] == "formatter_col:":
					ar = a.split(':')					
					mformatter_col_tot= ar[1]					
			if re.search('formatter_fld:',a):
				if a[0:14] == "formatter_fld:":
					ar = a.split(':')
					mformatter_col_fld= ar[1]
		#======================================  END OF PARAMETER STRING PROCESSING 
		
		#======================================  START OF OPTIONAL PARAMETER STRING PROCESSING 
		header_parameter_list=''
		formatter_parameter_list=''
		
		if len(optional_parameters1)>0 : 
			if 'header_parameters=' in optional_parameters1 : 
				header_parameter_list = optional_parameters1.split('header_parameters=')[1]
			if 'formatter_parameters=' in optional_parameters1 : 
				formatter_parameter_list = optional_parameters1.split('formatter_parameters=')[1]
		if len(optional_parameters2)>0 : 
			if 'header_parameters=' in optional_parameters2 : 
				header_parameter_list = optional_parameters2.split('header_parameters=')[1]
			if 'formatter_parameters=' in optional_parameters2 : 
				formatter_parameter_list = optional_parameters2.split('formatter_parameters=')[1]

		#====================================== START OF FORMATTER PARAMETERS PROCESSING
		###===== <<< START Of Change >>> ======================================================================
		if len(formatter_parameter_list)> 0 : 
			tmp_array = formatter_parameter_list.split(',')
			len_array = len(tmp_array)
			i=0

			while i<len_array : 
				tmp_parameter  = tmp_array[i]
				if 'group_total_format=' in tmp_parameter and 'subgroup_total_format=' not in tmp_parameter  :
					mgroup_total_format = tmp_parameter.split('group_total_format=')[1].lower()
				if 'subgroup_total_format=' in tmp_parameter  :
					msubgroup_total_format = tmp_parameter.split('subgroup_total_format=')[1].lower()
				if 'grand_total_format=' in tmp_parameter  :
					mgrand_total_format = tmp_parameter.split('grand_total_format=')[1].lower()
				if 'row_format=' in tmp_parameter  :
					mrow_format = tmp_parameter.split('row_format=')[1].lower()
					
				i=i+1
	
		###===== <<< END Of Change >>> ======================================================================
		mgrp_header_format = f"{mgroup_total_format}~merge_print_col-formatter_col:{str(mformatter_col_tot)}-formatter_fld:{mformatter_col_fld}"
		msubgrp_header_format = f"{msubgroup_total_format}~merge_print_col-formatter_col:{str(mformatter_col_tot)}-formatter_fld:{mformatter_col_fld}"
			
		#====================================== START OF HEADER PARAMETERS PROCESSING
		mprint_header = 0 if header_parameter_list==''   else 1
		header_parameters= header_parameter_list.split(',')
		header_lines = len(header_parameters)
		#---- 
		header_fld1 = ''
		header_fld2 = header_fld3 = header_fld4 = header_fld5 = header_fld1
		#---- 
		header_label1=''
		header_label2=header_label3=header_label4=header_label5=header_label1
		#--- 
		header1 = 0 
		header2 = header3 = header4 = header5 = header1
		#--- 
		header_details1 = ''
		header_details2 = header_details3 = header_details4 = header_details5 = header_details1
		#---- 
		if header_lines>=1  :
			header1 = 1 
			header_mode1 = 'string'
			if '=' in header_parameters[0] : 
				header_mode1 = 'column'
				header_details = header_parameters[0].split('=')    
				header_fld1 = header_details[0]
				header_label1 = header_details[1]
			else : 
				header_mode1 = 'string'
				header_details1 = header_parameters[0]
		if header_lines>=2  :
			header2 = 1 
			header_mode2 = 'string'
			if '=' in header_parameters[1] : 
				header_mode2 = 'column'
				header_details = header_parameters[1].split('=')    
				header_fld2 = header_details[0]
				header_label2 = header_details[1]
			else : 
				header_mode2 = 'string'
				header_details2 = header_parameters[1]
		if header_lines>=3  :
			header3 = 1 
			header_mode3 = 'string'
			if '=' in header_parameters[2] : 
				header_mode3 = 'column'
				header_details = header_parameters[2].split('=')    
				header_fld3 = header_details[0]
				header_label3 = header_details[1]
			else : 
				header_mode3 = 'string'
				header_details3 = header_parameters[2]
		if header_lines>=4  :
			header4 = 1 
			header_mode4 = 'string'
			if '=' in header_parameters[3] : 
				header_mode4 = 'column'
				header_details = header_parameters[3].split('=')    
				header_fld4 = header_details[0]
				header_label4 = header_details[1]
			else : 
				header_mode4 = 'string'
				header_details4 = header_parameters[3]
		if header_lines>=5  :
			header5 = 1 
			header_mode5 = 'string'
			if '=' in header_parameters[4] : 
				header_mode5 = 'column'
				header_details = header_parameters[4].split('=')    
				header_fld5 = header_details[0]
				header_label5 = header_details[1]
			else : 
				header_mode5 = 'string'
				header_details5 = header_parameters[4]
											

		#==============================================================  END OF HEADER OPTION 
		row_num=1
		for row in report_data : 
			row.update({'sort_order':f"{row_num:0{6}}f"  })  
			row_num =row_num+1
		#-----
		ogrp_head='~~~'
		tot1 = 0
		tot2 = tot3 = tot4=tot5=tot6=tot7=tot8=tot9=tot10=tot11=tot12=tot13=tot14=tot15=tot16=tot17=tot18=tot19=tot1
		#----------
		gtot1 = 0
		gtot2 = gtot3 = gtot4=gtot5=gtot6=gtot7=gtot8=gtot9=gtot10=gtot11=gtot12=gtot13=gtot14=gtot15=gtot16=gtot17=gtot18=gtot19=gtot1
		#----------
		#max_tot_cols = 0
		no_totals = 0
		if len(tot_fld1) == 0 :
			max_tot_cols = 0
			no_totals = 1
		elif len(tot_fld2) == 0 :
			max_tot_cols = 1
		elif len(tot_fld3) == 0 : 
			max_tot_cols = 2
		elif len(tot_fld4) == 0 : 
			max_tot_cols = 3
		elif len(tot_fld5) == 0 : 
			max_tot_cols = 4
		elif len(tot_fld6) == 0 : 
			max_tot_cols = 5
		elif len(tot_fld7) == 0 : 
			max_tot_cols = 6
		elif len(tot_fld8) == 0 : 
			max_tot_cols = 7
		elif len(tot_fld9) == 0 : 
			max_tot_cols = 8
	
		elif len(tot_fld10) == 0 : 
			max_tot_cols = 9
		
		elif len(tot_fld11) == 0 : 
			max_tot_cols = 10

		elif len(tot_fld12) == 0 : 
			max_tot_cols = 11
		elif len(tot_fld13) == 0 : 
			max_tot_cols = 12
		elif len(tot_fld14) == 0 : 
			max_tot_cols = 13
		elif len(tot_fld15) == 0 : 
			max_tot_cols = 14
		elif len(tot_fld16) == 0 : 
			max_tot_cols = 15
		elif len(tot_fld17) == 0 :
			max_tot_cols = 16
		elif len(tot_fld18) == 0 : 
			max_tot_cols = 17
		elif len(tot_fld19) == 0 : 
			max_tot_cols = 18
		else  : 
			max_tot_cols = 19
			
		#----- 
		no_totals = 1 if no_totals_option == 1 else no_totals
		
		#---------------
		osort_order=''
		summary_data = [{'sort_order':'<p style="text-align: left;">',grp_fld:''}]
		heading_data = [{'sort_order':'<p style="text-align: left;">',grp_fld:''}]
		super_summary_data = []
		super_heading_data = []
		#------------- group processing
		akb_rnd=0

		### OK 23102024 frappe.msgprint(msg=f" DEF-3275 / 3022 = {report_data}   ",title='debug ' ) 

		for row in report_data :
			# print("Line 3026:", row.get(grp_fld))
			akb_rnd=akb_rnd+1

			if ogrp_head=='~~~' :   #-----first loop 
				ogrp_head=row.get(grp_fld)
				if ogrp_head == None : ogrp_head=''
				if len(ogrp_head)>0 :
					row.update({grp_fld:mbold_on+ogrp_head.upper()+mbold_off,"formatter":mrow_format})
				#-----
				osort_order  = row.get('sort_order')
			
				if len(ogrp_head)>0 :
					nsort_order = osort_order[:6]
					if mprint_header == 1 : 
						blank_header = [{'sort_order':nsort_order+'aa'}]
						if header1 == 1 : 
							header_data = group_header(header_mode1,header_label1,header_fld1,header_details1)
						if header2 == 1 : 
							header_data = header_data+group_header(header_mode2,header_label2,header_fld2,header_details2)
						if header3 == 1 : 
							header_data = header_data+group_header(header_mode3,header_label3,header_fld3,header_details3)
						if header4 == 1 : 
							header_data = header_data+group_header(header_mode4,header_label4,header_fld4,header_details4)
						if header5 == 1 : 
							header_data = header_data+group_header(header_mode5,header_label5,header_fld5,header_details5)
						#---- 
						heading_data = blank_header+header_data+heading_data+blank_header

					else :
						#------ 
						if mdefault_std_label.lower() == "true":
							msummary_group_name =  '<b>=== '+ogrp_head.upper()+ ' ===</b>  '
						else:
							msummary_group_name =  mbold_on+ogrp_head.upper()+ mbold_off

						heading_data.append({'sort_order':nsort_order+'aa',main_fld:msummary_group_name,"formatter":mgrp_header_format})

					#----- 
					if report_subgroup == 1 : 
						super_heading_data.append({'sort_order':nsort_order+'aa',main_fld:'<b>'+ogrp_head.upper()+ '</b>'}) 

			elif ogrp_head == row.get(grp_fld)  :    # or ogrp_head== None : # or ogrp_head=='' :
				osort_order  = row.get('sort_order')
				ogrp_head  = row.get(grp_fld)
				if ogrp_head == None : ogrp_head=''
				row.update({grp_fld:'',"formatter":mrow_format})
				#row.update({grp_fld:'XXYYZZ',"formatter":mrow_format})

			else :  
				#if no_totals  == 0 and len(ogrp_head)>0 and no_grp_totals_option == 0 :
				if no_totals_option == 0 and len(ogrp_head)>0 and no_grp_totals_option == 0 :
					group_total_name = '<b><i>'+group_f_symb+' Group Total '+group_t_symb+'</b></i>  ' if mcompact_group_total_name == 'yes'   else '<b><i>'+group_f_symb+' Group Total '+ogrp_head.upper()+ '  '+group_t_symb+'</b></i>  '
					summary_data.append({'sort_order':osort_order+'zza',main_fld:group_total_name , \
							tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,\
							tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7,tot_fld8:tot8,tot_fld9:tot9,\
							tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
							tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
							"formatter":mgroup_total_format})
					#------
					if report_subgroup == 0 :  
						msummary_group_name =  ogrp_head  
					else :
						msummary_group_name =  '<b><i>'+group_f_symb+' Group Total '+ '</b></i>  '
					#----
					super_summary_data.append({'sort_order':osort_order+'zza',main_fld:msummary_group_name, \
							tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,\
							tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7,tot_fld8:tot8,tot_fld9:tot9,\
							tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
							tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
							"formatter":mgroup_total_format})   
				
				#-----
				ogrp_head=row.get(grp_fld)
				if ogrp_head == None :  ogrp_head = ''
				#-----
				if len(ogrp_head)>0 : 
					#row.update({grp_fld:'',"formatter":mrow_format})
					row.update({grp_fld:mbold_on+ogrp_head.upper()+mbold_off,"formatter":mrow_format})
				
				#-----
				osort_order  = row.get('sort_order')

				#-----
				if len(ogrp_head)>0 : 
					nsort_order = osort_order[:6]
					if mprint_header == 1 : 
						blank_header = [{'sort_order':nsort_order+'aa'}]
						if header1 == 1 : 
							header_data = group_header(header_mode1,header_label1,header_fld1,header_details1)
						if header2 == 1 : 
							header_data = header_data+group_header(header_mode2,header_label2,header_fld2,header_details2)
						if header3 == 1 : 
							header_data = header_data+group_header(header_mode3,header_label3,header_fld3,header_details3)
						if header4 == 1 : 
							header_data = header_data+group_header(header_mode4,header_label4,header_fld4,header_details4)
						if header5 == 1 : 
							header_data = header_data+group_header(header_mode5,header_label5,header_fld5,header_details5)
						#---- 
						heading_data = blank_header+header_data+heading_data+blank_header
					else : 
						heading_data.append({'sort_order':nsort_order+'aa',main_fld:'<b>'+group_hdr+' '+ogrp_head.upper()+ ' '+group_hdr+'</b>  ', \
							"formatter":mgrp_header_format})
					if report_subgroup == 1 : 
						super_heading_data.append({'sort_order':nsort_order+'aa',main_fld:'<b>'+ogrp_head.upper()+'</b>  '})
			
				#------ 
				tot1 = 0
				tot2 = tot3 = tot4=tot5=tot6=tot7=tot8=tot9=tot10=tot11=tot12=tot13=tot14=tot15=tot16=tot17=tot18=tot19=tot1

			

			#---- xxx
	#-1
			### XXXXX frappe.msgprint(msg=f" ln-3026:  {report_data}     ",title='Debug !!! ' )

			if  no_totals == 0 : 
				if max_tot_cols>=1 :
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld1) == None else row.get(tot_fld1),'float')					
					# print("Line 1996 ",tot_fld1,"-",row.get(tot_fld1))
					# tmp= row.get(tot_fld1).replace(',',"") 	
					# tmp = common_fun.hns_numeric('' if tmp == None else tmp,'float')
					tmp = common_fun.data_validate(row,tot_fld1)
					tot1 = tot1+tmp
					gtot1 = gtot1 +tmp
				
				if max_tot_cols>=2 :
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld2) == None else row.get(tot_fld2),'float')\
					# tmp= row.get(tot_fld2).replace(',',"") 					
					tmp = common_fun.data_validate(row,tot_fld2)
					tot2 = tot2+tmp
					gtot2 = gtot2 +tmp

				if max_tot_cols>=3 :
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld3) == None else row.get(tot_fld3),'float')
					# tmp= row.get(tot_fld3).replace(',',"")
					tmp = common_fun.data_validate(row,tot_fld3)
					tot3 = tot3+tmp
					gtot3 = gtot3 +tmp
				if max_tot_cols>=4 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld4) == None else row.get(tot_fld4),'float')
					# tmp= row.get(tot_fld4).replace(',',"") 					
					tmp = common_fun.data_validate(row,tot_fld4)
					tot4 = tot4+tmp
					gtot4 = gtot4 +tmp
				if max_tot_cols>=5 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld5) == None else row.get(tot_fld5),'float')
					# tmp= row.get(tot_fld5).replace(',',"")
					tmp = common_fun.data_validate(row,tot_fld5)
					tot5 = tot5+tmp
					gtot5 = gtot5 +tmp
				if max_tot_cols>=6 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld6) == None else row.get(tot_fld6),'float')
					# tmp= row.get(tot_fld6).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld6)
					tot6 = tot6+tmp
					gtot6 = gtot6 +tmp
				if max_tot_cols>=7 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld7) == None else row.get(tot_fld7),'float')
					# tmp= row.get(tot_fld7).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld7)
					tot7 = tot7+tmp
					gtot7 = gtot7 +tmp
				if max_tot_cols>=8 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld8) == None else row.get(tot_fld8),'float')
					# tmp= row.get(tot_fld8).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld8)
					tot8 = tot8+tmp
					gtot8 = gtot8 +tmp
				if max_tot_cols>=9 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld9) == None else row.get(tot_fld9),'float')
					# tmp= row.get(tot_fld9).replace(',',"")
					tmp = common_fun.data_validate(row,tot_fld9)
					tot9 = tot9+tmp
					gtot9 = gtot9 +tmp

				if max_tot_cols>=10 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld10) == None else row.get(tot_fld10),'float')
					# tmp= row.get(tot_fld10).replace(',',"")
					tmp = common_fun.data_validate(row,tot_fld10)
					tot10 = tot10+tmp
					gtot10 = gtot10 +tmp
					
				if max_tot_cols>=11 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld11) == None else row.get(tot_fld11),'float')
					# tmp= row.get(tot_fld11).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld11)
					tot11 = tot11+tmp
					gtot11 = gtot11 +tmp
				if max_tot_cols>=12 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld12) == None else row.get(tot_fld12),'float')
					# tmp= row.get(tot_fld12).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld12)
					tot12 = tot12+tmp
					gtot12 = gtot12 +tmp
				if max_tot_cols>=13 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld13) == None else row.get(tot_fld13),'float')
					# tmp= row.get(tot_fld13).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld13)
					tot13 = tot13+tmp
					gtot13 = gtot13 +tmp
				if max_tot_cols>=14 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld14) == None else row.get(tot_fld14),'float')
					# tmp= row.get(tot_fld14).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld14)
					tot14 = tot14+tmp
					gtot14 = gtot14 +tmp
				if max_tot_cols>=15 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld15) == None else row.get(tot_fld15),'float')
					# tmp= row.get(tot_fld15).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld15)
					tot15 = tot15+tmp
					gtot15 = gtot15 +tmp
				if max_tot_cols>=16 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld16) == None else row.get(tot_fld16),'float')
					# tmp= row.get(tot_fld16).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld16)
					tot16 = tot16+tmp
					gtot16 = gtot16 +tmp
				if max_tot_cols>=17 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld17) == None else row.get(tot_fld17),'float')
					# tmp= row.get(tot_fld17).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld17)
					tot17 = tot17+tmp
					gtot17 = gtot17 +tmp
				if max_tot_cols>=18 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld18) == None else row.get(tot_fld18),'float')
					# tmp= row.get(tot_fld18).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld18)
					tot18 = tot18+tmp
					gtot18 = gtot18 +tmp
				
				
				if max_tot_cols>=19 : 
					###tmp = common_fun.hns_numeric('' if row.get(tot_fld19) == None else row.get(tot_fld19),'float')
					# tmp= row.get(tot_fld19).replace(',',"") 
					tmp = common_fun.data_validate(row,tot_fld19)
					tot19 = tot19+tmp
					gtot19 = gtot19 +tmp
								
			# frappe.msgprint(msg=f" ln-3273:  {row} | {akb_rnd}    ",title='Debug !!! ' )
			###==============================================================================================
			#=1          
			#----
			###frappe.msgprint(msg=f" ln-3277 OK Data:  {report_data}    ",title='Debug !!! ' )

		#if no_totals == 0 :
		if no_totals_option == 0 :
			#if no_sub_totals_option == 0 and no_grp_totals_option == 0 :
			if no_grp_totals_option == 0 :
				group_total_name =   '<b><i> '+group_f_symb+' Group Total '+group_t_symb+'</b></i>  ' if mcompact_group_total_name == 'yes' else '<b><i> **** Group Total '+ogrp_head.upper()+ '  '+group_t_symb+'</b></i>  '
				
				if 'show_report_summary' in omode :
					summary_data.append({'sort_order':osort_order+'zza',main_fld:group_total_name,  \
								tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,\
								tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7,tot_fld8:tot8,tot_fld9:tot9,\
								tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
								tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
								"formatter":mgroup_total_format})

				if report_subgroup == 1 :
					'<b><i>Group Total </b></i>  '
				else:
					if report_subgroup == 0 :
						msummary_group_name =  ogrp_head
					else:
						msummary_group_name =  '<b><i>'+group_f_symb+' Group Total '+ '</b></i>  '
				#----- 
				super_summary_data.append({'sort_order':osort_order+'zza',main_fld:msummary_group_name,  \
							tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,\
							tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7,tot_fld8:tot8,tot_fld9:tot9,\
							tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
							tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
							"formatter":mgroup_total_format})
			#---------------
			summary_data.append({'sort_order':osort_order+'zzz',main_fld:'<b><i> '+grand_f_symb+' Grand Total '+grand_t_symb+' </b></i>  ',  \
							tot_fld1:gtot1,tot_fld2:gtot2,tot_fld3:gtot3,tot_fld4:gtot4,\
							tot_fld5:gtot5,tot_fld6:gtot6,tot_fld7:gtot7,tot_fld8:gtot8,tot_fld9:gtot9,\
							
							tot_fld10:gtot10,tot_fld11:gtot11,tot_fld12:gtot12,tot_fld13:gtot13,tot_fld14:gtot14,\
							tot_fld15:gtot15,tot_fld16:gtot16,tot_fld17:gtot17,tot_fld18:gtot18,tot_fld19:gtot19,\
							"formatter":mgrand_total_format})

			super_summary_data.append({'sort_order':osort_order+'zzz',main_fld:'<b><i>Grand Total '+ ' '+grand_t_symb+'</b></i>  ',  \
							tot_fld1:gtot1,tot_fld2:gtot2,tot_fld3:gtot3,tot_fld4:gtot4,\
							tot_fld5:gtot5,tot_fld6:gtot6,tot_fld7:gtot7,tot_fld8:gtot8,tot_fld9:gtot9,\
							tot_fld10:gtot10,tot_fld11:gtot11,tot_fld12:gtot12,tot_fld13:gtot13,tot_fld14:gtot14,\
							tot_fld15:gtot15,tot_fld16:gtot16,tot_fld17:gtot17,tot_fld18:gtot18,tot_fld19:gtot19,\
							"formatter":mgrand_total_format})
			#---------------
		
		###beta_para

		if report_subgroup == 1  : 
			#============================== sub group processing 
			osort_order=''
			osubgrp_head = '' 
			#------ 
			akb_rnd = 0		#Row count check variable

			#frappe.msgprint(msg=f" ln-3328  : {report_data}    ",title='Debug !!! ' )
			ogrp_head = ''		#akb
			for row in report_data : 
				akb_rnd	= akb_rnd+1
				###frappe.msgprint(msg=f" ln-3332  : {akb_rnd}||{osubgrp_head} ||{row} |||{row.get(grp_fld)}   ",title='Debug !!! ' )
					 
				if osubgrp_head=='~~~' :   #-----first loop 
					osubgrp_head=row.get(subgrp_fld)
					if osubgrp_head == None : osubgrp_head=''
					if len(osubgrp_head)>0 : 
						row.update({subgrp_fld:mbold_on+osubgrp_head.upper()+mbold_off,"formatter":mrow_format})
					#-----
					osort_order  = row.get('sort_order')
					nsort_order = osort_order[:6]
					if len(osubgrp_head)>0 : 
						#subgroup_total_name = '<b><i> <= Sub Total =></b></i>  ' if mcompact_group_total_name == 'yes' else  '<b><i> <= Sub Total '+osubgrp_head.upper()+ ' =></b></i>  '
						heading_data.append({'sort_order':nsort_order+'bb',main_fld: '<b>'+sub_group_hdr+' '+osubgrp_head.upper()+ ' '+sub_group_hdr+'</b>',"formatter":msubgrp_header_format})
###============ START Undert checking =======================================================				
				#elif osubgrp_head == row.get(subgrp_fld):
				elif osubgrp_head == row.get(subgrp_fld) and ogrp_head == row.get(grp_fld) :	#akb
					osort_order  = row.get('sort_order')
					osubgrp_head  = row.get(subgrp_fld)
					if osubgrp_head == None : osubgrp_head=''
					row.update({subgrp_fld:'',"formatter":mrow_format})

###============ END Undert checking =======================================================

				else :  
					if len(osubgrp_head)>0 and no_totals_option == 0 and no_sub_totals_option == 0 : 
						subgroup_total_name = '<b><i> '+sub_group_f_symb+' Sub Total '+sub_group_t_symb+'</b></i>  '  if mcompact_group_total_name == 'yes' else  '<b><i> '+sub_group_f_symb+' Sub Total '+osubgrp_head.upper()+ ' '+sub_group_t_symb+'</b></i>  '
						summary_data.append({'sort_order':osort_order+'yy',main_fld:subgroup_total_name, \
							tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7, \
							tot_fld8:tot8,tot_fld9:tot9,\
							tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
							tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
							"formatter":msubgroup_total_format})
						super_summary_data.append({'sort_order':osort_order+'yy',main_fld:osubgrp_head, \
							tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7, \
							tot_fld8:tot8,tot_fld9:tot9,\
							tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
							tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
							"formatter":msubgroup_total_format})
					osubgrp_head=row.get(subgrp_fld)

										
					###frappe.msgprint(msg=f" ln-3370  : {akb_rnd}| {row}    ",title='Debug !!! ' )			
					#=============================================================================

					#-----
					osubgrp_head  = row.get(subgrp_fld)
					if osubgrp_head == None : osubgrp_head=''
					if len(osubgrp_head)>0 : 
						row.update({subgrp_fld:mbold_on+osubgrp_head.upper()+mbold_off,"formatter":mrow_format})
					#-----
					osort_order  = row.get('sort_order')
					#-----
					nsort_order = osort_order[:6]
					if len(osubgrp_head)>0 : 
						heading_data.append({'sort_order':nsort_order+'bb',main_fld:'<b>'+sub_group_hdr+' '+osubgrp_head.upper()+ ' '+sub_group_hdr+'</b>  ',"formatter":msubgrp_header_format})

														
					###frappe.msgprint(msg=f" ln-3386  :  {akb_rnd}| {row}    ",title='Debug !!! ' )			
					#=============================================================================

					#------ 
					tot1 = 0
					tot2 = tot3 = tot4=tot5=tot6=tot7=tot8=tot9=tot10=tot11=tot12=tot13=tot14=tot15=tot16=tot17=tot18=tot19=tot1
		
				#----
				if max_tot_cols>=1 :
					tmp = common_fun.hns_numeric('' if row.get(tot_fld1) == None else row.get(tot_fld1),'float')
					tot1 = tot1+tmp
					gtot1 = gtot1 +tmp
				if max_tot_cols>=2 :
					tmp = common_fun.hns_numeric('' if row.get(tot_fld2) == None else row.get(tot_fld2),'float')
					tot2 = tot2+tmp
					gtot2 = gtot2 +tmp
				if max_tot_cols>=3 :
					tmp = common_fun.hns_numeric('' if row.get(tot_fld3) == None else row.get(tot_fld3),'float')
					tot3 = tot3+tmp
					gtot3 = gtot3 +tmp
				if max_tot_cols>=4 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld4) == None else row.get(tot_fld4),'float')
					tot4 = tot4+tmp
					gtot4 = gtot4 +tmp
				if max_tot_cols>=5 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld5) == None else row.get(tot_fld5),'float')
					tot5 = tot5+tmp
					gtot5 = gtot5 +tmp
				if max_tot_cols>=6 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld6) == None else row.get(tot_fld6),'float')
					tot6 = tot6+tmp
					gtot6 = gtot6 +tmp
				if max_tot_cols>=7 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld7) == None else row.get(tot_fld7),'float')
					tot7 = tot7+tmp
					gtot7 = gtot7 +tmp
				if max_tot_cols>=8 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld8) == None else row.get(tot_fld8),'float')
					tot8 = tot8+tmp
					gtot8 = gtot8 +tmp
				if max_tot_cols>=9 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld9) == None else row.get(tot_fld9),'float')
					tot9 = tot9+tmp
					gtot9 = gtot9 +tmp

				if max_tot_cols>=10 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld10) == None else row.get(tot_fld10),'float')
					tot10 = tot10+tmp
					gtot10 = gtot10 +tmp

				if max_tot_cols>=11 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld11) == None else row.get(tot_fld11),'float')
					tot11 = tot11+tmp
					gtot11 = gtot11 +tmp
				if max_tot_cols>=12 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld12) == None else row.get(tot_fld12),'float')
					tot12 = tot12+tmp
					gtot12 = gtot12 +tmp
				if max_tot_cols>=13 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld13) == None else row.get(tot_fld13),'float')
					tot13 = tot13+tmp
					gtot13 = gtot13 +tmp
				if max_tot_cols>=14 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld14) == None else row.get(tot_fld14),'float')
					tot14 = tot14+tmp
					gtot14 = gtot14 +tmp
				if max_tot_cols>=15 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld15) == None else row.get(tot_fld15),'float')
					tot15 = tot15+tmp
					gtot15 = gtot15 +tmp
				if max_tot_cols>=16 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld16) == None else row.get(tot_fld16),'float')
					tot16 = tot16+tmp
					gtot16 = gtot16 +tmp
				if max_tot_cols>=17 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld17) == None else row.get(tot_fld17),'float')
					tot17 = tot17+tmp
					gtot17 = gtot17 +tmp
				if max_tot_cols>=18 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld18) == None else row.get(tot_fld18),'float')
					tot18 = tot18+tmp
					gtot18 = gtot18 +tmp
				if max_tot_cols>=19 : 
					tmp = common_fun.hns_numeric('' if row.get(tot_fld19) == None else row.get(tot_fld19),'float')
					tot19 = tot19+tmp
					gtot19 = gtot19 +tmp
				

				ogrp_head = row.get(grp_fld)	#akb
				###frappe.msgprint(msg=f" ln-3469  : {akb_rnd}| {row}    ",title='Debug !!! ' )
				#----
			# frappe.msgprint(msg=f" ln-3480:  {row}     ",title='Debug !!! ' )

			##if len(osort_order) > 0 and no_totals == 0  and no_sub_totals_option == 0 : 
			if len(osubgrp_head)>0 and no_totals_option == 0  and no_sub_totals_option == 0 : 
				subgroup_total_name = '<b><i> '+sub_group_f_symb+' Sub Total '+sub_group_t_symb+'</b></i>  ' if mcompact_group_total_name == 'yes'  else  '<b><i> '+sub_group_f_symb+' Sub Total '+osubgrp_head.upper()+ ' '+sub_group_t_symb+'</b></i>  '
				summary_data.append({'sort_order':osort_order+'yy',main_fld:subgroup_total_name,  \
						tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7, \
						tot_fld8:tot8,tot_fld9:tot9,\
						tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
						tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
						"formatter":msubgroup_total_format})
				super_summary_data.append({'sort_order':osort_order+'yy',main_fld:osubgrp_head,  \
						tot_fld1:tot1,tot_fld2:tot2,tot_fld3:tot3,tot_fld4:tot4,tot_fld5:tot5,tot_fld6:tot6,tot_fld7:tot7, \
						tot_fld8:tot8,tot_fld9:tot9,\
						tot_fld10:tot10,tot_fld11:tot11,tot_fld12:tot12,tot_fld13:tot13,tot_fld14:tot14,\
						tot_fld15:tot15,tot_fld16:tot16,tot_fld17:tot17,tot_fld18:tot18,tot_fld19:tot19,\
						"formatter":msubgroup_total_format})
			#---------------					
		#-----------------
		if mode == 'merged'  :
			report_data = report_data+summary_data+heading_data
			for row in report_data :
				if grp_fld in row :
					del row[grp_fld]
		else:
			report_data = report_data+summary_data


		###frappe.msgprint(msg=f" ln-3512  : {report_data}   ",title='Debug !!! ' )

		#--------- 
		report_data =  sorted(report_data , key=lambda item: item['sort_order'])

		###frappe.msgprint(msg=f" ln-3516  : {report_data}   ",title='Debug !!! ' )

		#----- 
		super_summary = []
		if mshow_grp_subgrp_summary == 1 : 
			super_summary = super_summary_data+super_heading_data
			super_summary =  sorted(super_summary , key=lambda item: item['sort_order'])
			super_summary = [{main_fld:mbold_on+'*** REPORT SUMMARY  *** '+mbold_off}]+super_summary
		#----- 
		if monly_grp_subgrp_summary == 1 :
			super_summary = super_summary_data+super_heading_data
			super_summary =  sorted(super_summary , key=lambda item: item['sort_order'])
			# super_summary = [{main_fld:mbold_on+'*** REPORT SUMMARY  *** '+mbold_off}]+super_summary			
			report_data = super_summary
		else :
			# print("Line 3565:", report_data)
			report_data = report_data+super_summary

		new_report_data = report_data
		return new_report_data

	def gen_pivot_report(
        data,
        values: list[str] | None = None,
        rows:list[str] | None = None,
        columns: list[str] | None = None,
        tot_func="sum",
        display_col_list:list[str] | None = None,
        pivot_args:list[str] | None = None,
        remove_zero_row_total = True,
        remove_zero_col_total = True,
        margin=True,
        dropna=True,        
    ):
		"""data: The DataFrame you're working with.\n
		values: The column(s) you want to aggregate (typically numeric columns).\n
		index: The column(s) you want to use as the index (rows in the pivot table).\n
		columns: The column(s) to use as columns in the pivot table.\n
		aggfunc: The aggregation function to use (e.g., sum, mean, count, etc.). Default is sum.\n
		fill_value: Value to replace missing values with.\n
		margins: Add subtotals or grand totals.\n
		dropna: Whether to exclude columns that have only NaN values.\n\n
		Example : \n
		values = "amt" or values=['score', 'amt']
		rows=['name', 'age'],\n
		aggfunc={'score': ['sum', 'std']})"""
		
		indexes = rows or []
		columns = columns or []
		values = values or []
		pivot_col = []
		ord_data_fld = [] 
		pivot_col_type = []
		mdate_formate = []
		# print("Line 4649")
		if isinstance(tot_func,str):
			if tot_func == "avg":
				tot_func = "mean"
    
		if pivot_args:
			if pivot_args[0].get("aggfunc"):
				if isinstance(pivot_args[0].get("aggfunc"),dict):
					tot_func = {}
					for k,v in pivot_args[0].get("aggfunc").items():						
						tot_func[k] = v if v != "avg" else "mean"
					pivot_args[0]["aggfunc"] = tot_func
				elif isinstance(pivot_args[0].get("aggfunc"),str):
					if pivot_args[0].get("aggfunc") == "avg":
						pivot_args[0]["aggfunc"] = "mean"
      
			values = pivot_args[0].get("values") or values
			indexes = pivot_args[0].get("row") or indexes
			columns = pivot_args[0].get("columns") or columns
			tot_func = pivot_args[0].get("aggfunc") or tot_func
			ord_data_fld = pivot_args[0].get("sort") or indexes
			custom_field = pivot_args[0].get("custom_field") 
			unique_col_data = pivot_args[0].get("pivot_unique_data")
			remove_zero_row_total = pivot_args[0].get("remove_zero_row_total") if pivot_args[0].get("remove_zero_row_total") is not None else remove_zero_row_total
			remove_zero_col_total = pivot_args[0].get("remove_zero_col_total") if pivot_args[0].get("remove_zero_col_total") is not None else remove_zero_col_total
			margin = pivot_args[0].get("margin") if pivot_args[0].get("margin") is not None else margin
			if pivot_args[0].get("date_formate_change"):
				mdate_formate = pivot_args[0].get("date_formate_change")
				# print("Line 4661",type(mdate_formate),mdate_formate)
		# print("Line 4675",data,values,indexes,columns)
		if not data or not (indexes and columns and values):
			return []  
		
		if isinstance(columns,str):
			columns = columns.split(",")
   
		if isinstance(indexes,str):
			indexes = indexes.split(",")
   
		if isinstance(values,str):
			values = values.split(",")
  
		# rep_col_data,grp_para,col = get_col_list(data,report,base_report_name)

		pure_data = [dict(d) for d in data]
	
		if display_col_list:
			# print("Line 4694")
			pivot_col_type = [d for d in display_col_list if dict(d).get('fieldname') in values]
			pivot_col_type = pivot_col_type[0].get("fieldtype")
			pivot_col = [d for d in display_col_list]
		else:
			pivot_col_type = "Float"

		if len(values) == 1:
			values = values[0]
		# print("Line 4703 ",pure_data[0])
		mpivot_date_format = {}
		mMonth_Col = {}
		if mdate_formate and columns:
			mpivot_date_format = {k: v for k, v in mdate_formate.items() if k in columns}
			if mpivot_date_format:
				for c in columns:
					if mdate_formate.get(c):
						mdate_formate.pop(c)
				if not mdate_formate:
					# print("Line 4713",mpivot_date_format)
					pure_data,mMonth_Col = date_formate_change(mpivot_date_format,pure_data,mMonth_Col)
     
		df = pd.DataFrame(pure_data)

		mDate_Ord = False

		# if custom_field:      
		# 	df = add_custom_field(df,custom_field) 
   
		if mdate_formate:
			df = pivot_date_formate_change(df,mdate_formate)
   
		pivot_data = pd.pivot_table(
				df,
				values=values,
				index=indexes,
				columns=columns,
				aggfunc=tot_func,
				fill_value=0,
				margins=margin,
				margins_name="Total",
				dropna=dropna
		)
       
		if margin:
			if remove_zero_row_total:
				## Drop rows where row total is zero (excluding grand total row)
				# Row total column: works for both flat and MultiIndex columns
				# total_cols = pivot_data.xs("Total", level=1, axis=1)
				if isinstance(pivot_data.columns, pd.MultiIndex):
					total_cols = pivot_data.xs("Total", level=1, axis=1)
				else:
					total_cols = pivot_data[["Total"]]    
     
				# Grand-total row has "Total" in the first index level
				is_grand_total = pivot_data.index.get_level_values(0) == "Total"
					
				# pivot_data = pivot_data[(total_cols.sum(axis=1) != 0) | (pivot_data.index == "Total")]
				pivot_data = pivot_data[(total_cols.sum(axis=1) != 0) | is_grand_total]
			if remove_zero_col_total:
				pivot_data = pivot_data.loc[:, pivot_data.sum() != 0]  
		
		if ord_data_fld:
			for c in ord_data_fld:
				if c[0] == "-"  and c[1:] in columns and isinstance(values,str):
					cols = list(pivot_data.columns)
					cols_sorted = sorted([c for c in cols if c != 'Total'], reverse=True) 
					if margin:
						cols_sorted = cols_sorted + ['Total'] 
					pivot_data = pivot_data[cols_sorted]
					# pivot_data = pivot_data[sorted(pivot_data.columns, reverse=True)]
     
		pivot_columns_list = pivot_data.columns.tolist()
		pivot_reset = pivot_data.reset_index() 		


		if unique_col_data:
			# print("Line 4856")		
			# --- Suppress repeated values ---
			for col in unique_col_data:  # only apply to grouping/index columns
				pivot_reset[col] = pivot_reset[col].where(pivot_reset[col] != pivot_reset[col].shift())
			
			# --- Clean NaN (replace with blank for reporting) ---
			pivot_reset[indexes] = pivot_reset[indexes].fillna("")
  
		# Convert to records		
		result = pivot_reset.to_dict('records')
		# frappe.log_error(message=f"Column : {pivot_columns_list}\nord_data : {result}", title="Line 4830")
		a_result = []
		tot_row = {}
		# print("Line 4867")
		for row in result:
			new_row = {}
			int_flag = True
			for k, v in row.items():
				if v == "Total" and margin:
					int_flag = False
					tot_row.update({"formatter":"bold"})
				
				if int_flag:
					new_row.update({common_fun.pivot_col_merge(k,mMonth_Col): v})
				else:
					tot_row.update({common_fun.pivot_col_merge(k,mMonth_Col): v})

			if int_flag:
				a_result.append(new_row)
		# print("Line 4883",a_result)
		if pivot_columns_list:			
			# col_pivot =  pivot_columns_list[0]
			# if isinstance(col_pivot,tuple):
			# 	if len(col) == 1:
			if pivot_columns_list[0] and isinstance(pivot_columns_list[0],tuple):
				# print("Line 4898",pivot_columns_list)
				# Step 1: Split totals and normal month columns
				normal_cols = [c for c in pivot_columns_list if c[1].lower() != 'total']
				total_cols = [c for c in pivot_columns_list if c[1].lower() == 'total']
				# print("Line 4901",normal_cols,mMonth_Col)
				# Step 2: Find all unique months and fields dynamically
				#months = sorted({common_fun.pivot_col_merge(c[1],mMonth_Col) for c in normal_cols})
				mreverse = False
				for o in ord_data_fld:
					if o[0] == "-" and o == columns[0]:
						mreverse = True
						break
				months = sorted({c[1] for c in normal_cols},reverse=mreverse)
				fields = {c[0] for c in pivot_columns_list} # sorted({c[0] for c in pivot_columns_list})
				
				# Step 3: Create ordered tuples (month first, then field)
				month_field_pairs = [(common_fun.pivot_col_merge(m,mMonth_Col), f) for m in months for f in fields if (f, m) in normal_cols]

				# Step 4: Add totals at the end (Total, field)
				total_pairs = [('total', f) for f in fields if (f, 'Total') in total_cols]

				# Step 5: Combine    
				final_cols = month_field_pairs + total_pairs     
	
	
				pivot_columns_list = [f"{c[0]}^^{c[1]}" for c in final_cols]
			else:
				# print("Line 4888")
				pivot_columns_list = [common_fun.pivot_col_merge(p,mMonth_Col) for p in pivot_columns_list]
			# print("Line 4890")
			pivot_col += [common_fun.gen_pivot_column(p,p,pivot_col_type) for p in pivot_columns_list]
			# print("Line 4892")
		rep_data = a_result		
  
		if margin:
			rep_data.append(tot_row)
		# frappe.log_error(message=f"Column : {pivot_col}\nord_data : {rep_data}", title="Line 4893")
		return pivot_col,rep_data
	     
	
	def gen_group_report(data,filter, args):
		"""
		Build report with flexible grouping + custom aggregations.

		Parameters:
		- df: pandas DataFrame
		- group_fields: list of fields to group by (1 or more)
		- agg_rules: dict {field_name: aggregation_function}
			Example: {"Values1": "mean", "Values2": "sum", "Values3": "count"}
		- group_field_name: str all group value add in this field
		Returns:
		- dictionary report with details + subtotals + grand total
		"""
		if not data:
			return []

		agg_rules = args[0].get("rep_col_calc_list")
		group_field_name = args[0].get("group_show_on")
		group_fields = args[0].get("rep_grp_list")
		rep_grp_total = args[0].get("rep_grp_total")
		rep_field_color = args[0].get("rep_field_color")
		mdate_formate = args[0].get("date_formate_change")
		mreport_mode = args[0].get("report_mode")
		txt_totals_list = args[0].get("txt_totals_list")
		custom_field = args[0].get("custom_field")
		running_field = args[0].get("running_field")  
		ag_details = args[0].get("aging_details")
		hide_report_total = args[0].get("hide_report_total", 0)
		

		report_data = [dict(d) for d in data]

		df = pd.DataFrame(report_data).fillna("")
 

		# if custom_field:
		# 	df = add_custom_field(df,custom_field)
		
		if mdate_formate:
			df = pivot_date_formate_change(df,mdate_formate)
   
		if running_field:
			run_field = running_field.split(",")
			common_fun.add_running_total(df,run_field[0],run_field[1],group_fields)

		if ag_details:
			common_fun.add_aging_field(
				df,
    			ag_details["aging_range"],
				ag_details["value_field_for_aging"],
				ag_details["date_field_for_aging"],
				ag_details["aging_days_field"],
				ag_details["reference_date"],
				ag_details["aging_column_prefix"].lower() if ag_details["aging_column_prefix"] else ""
       		)
		# print("4952")
		# if group_fields:
		# print("4955",agg_rules)
		report = recurse_group(df, group_fields,agg_rules,rep_grp_total,rep_field_color,txt_totals_list)
		# Grand total Add
		if not hide_report_total:
			grand_total = apply_agg(df,agg_rules)
			grand_total.update({"formatter":'red~big~bold'})		
			report["Grand Total"] = grand_total  
		report = flatten_report(report, group_field_name,agg_rules,mreport_mode,rep_grp_total,txt_totals_list,group_fields)

		return report

	def column_bypass_check(def_col_list,report_column):
		"""Check columns to bypass ar_index setting"""
		column_bypass = []
		for col in def_col_list:
			if col.get("ar_index") == 0:
				column_bypass.append(col.get("fieldname"))
		for col in report_column:
			if col.get("fieldname") in column_bypass:
				col.update({"ar_index":0})
		return report_column

	def gen_report(report_data,report_name,report_variant,def_col_list,filter={}):
		"""Generate report based on report type (Pivot/Group)"""

		default_report_choice(def_col_list,report_name,report_variant)
     
		# para = get_col_list(report_data,report_name,report_variant,def_col_list)		
		data,para,display_col,args = get_col_list(report_data,report_name,report_variant,def_col_list)		
  
		# Apply custom filters
		if filter:
			data = hns_common_report.apply_custom_filters(data,filter)
  
		mreport_mode = frappe.db.get_value("Hns Report Choice Details",{"report_name":report_name,"variant":report_variant},["report_mode"])

		if mreport_mode == "Pivot":
			final_report_data =  hns_common_report.gen_pivot_report(data,pivot_args = args,display_col_list=display_col)
			columns = hns_common_report.column_bypass_check(def_col_list,final_report_data[0])
			return columns,final_report_data[1]

		elif mreport_mode == "Cross Tab":
			return hns_common_report.gen_cross_tab(
				raw_data = data,
				display_col_list = display_col,
				args = args    			
			)
   
		else:
			final_report_data = hns_common_report.gen_group_report(data,filter,args)
			columns = display_col #hns_common_report.column_bypass_check(def_col_list,para[2])			
			return columns,final_report_data


	def group_pivot(data):
		
		# data = [{'group_name': 'Manila Dyeing & Printing Mills', 'sub_group': 'QJ0004', 'attribute': 'HR-EMP-00001', 'qty': 1943.0}, {'group_name': '21ST CENTURY FASHIONS PVT LTD', 'sub_group': '00001', 'attribute': 'HR-EMP-00001', 'qty': 300.0}, {'group_name': '21ST CENTURY FASHIONS PVT LTD', 'sub_group': '00002', 'attribute': 'HR-EMP-00001', 'qty': 520.0}, {'group_name': '21ST CENTURY FASHIONS PVT LTD', 'sub_group': '60*60', 'attribute': 'HR-EMP-00001', 'qty': 204.0}, {'group_name': '21ST CENTURY FASHIONS PVT LTD', 'sub_group': '60*60', 'attribute': 'HR-EMP-00003', 'qty': 220.0}, {'group_name': '21ST CENTURY FASHIONS PVT LTD', 'sub_group': 'Aishwarya', 'attribute': 'HR-EMP-00001', 'qty': 90.0}, {'group_name': '21ST CENTURY FASHIONS PVT LTD', 'sub_group': 'Dani', 'attribute': 'HR-EMP-00001', 'qty': 0.0}, {'group_name': '21ST CENTURY FASHIONS PVT LTD', 'sub_group': 'Q101001', 'attribute': 'HR-EMP-00007', 'qty': 430.0}, {'group_name': '21ST CENTURY FASHIONS PVT LTD', 'sub_group': 'Q60001', 'attribute': 'HR-EMP-00001', 'qty': 1540.0}, {'group_name': '21ST CENTURY FASHIONS PVT LTD', 'sub_group': 'Q60001', 'attribute': 'HR-EMP-00003', 'qty': 5311.69}, {'group_name': '21ST CENTURY FASHIONS PVT LTD', 'sub_group': 'Q60001', 'attribute': 'HR-EMP-00007', 'qty': 490.0}, {'group_name': '21ST CENTURY FASHIONS PVT LTD', 'sub_group': 'QJ0002', 'attribute': 'HR-EMP-00001', 'qty': 300.0}, {'group_name': '21ST CENTURY FASHIONS PVT LTD', 'sub_group': 'QJ0002', 'attribute': 'HR-EMP-00004', 'qty': 160.0}, {'group_name': '21ST CENTURY FASHIONS PVT LTD', 'sub_group': 'QJ0003', 'attribute': 'HR-EMP-00001', 'qty': 370.0}, {'group_name': '21ST CENTURY FASHIONS PVT LTD', 'sub_group': 'QJ0003', 'attribute': 'HR-EMP-00004', 'qty': 741.0}, {'group_name': '21ST CENTURY FASHIONS PVT LTD', 'sub_group': 'QP0001', 'attribute': 'HR-EMP-00001', 'qty': 300.0}, {'group_name': '21ST CENTURY FASHIONS PVT LTD', 'sub_group': 'T0001', 'attribute': 'HR-EMP-00001', 'qty': 0.0}, {'group_name': 'A. P. KHANNA TEXTILES P. LTD.', 'sub_group': '00002', 'attribute': 'HR-EMP-00003', 'qty': 1032.0}, {'group_name': 'A. P. KHANNA TEXTILES P. LTD.', 'sub_group': 'Dani', 'attribute': 'HR-EMP-00003', 'qty': 1071.0}, {'group_name': 'A. P. KHANNA TEXTILES P. LTD.', 'sub_group': 'QB0001', 'attribute': 'HR-EMP-00001', 'qty': 312.0}, {'group_name': 'AADESH NX (SURAT)', 'sub_group': '00002', 'attribute': 'HR-EMP-00003', 'qty': 654.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': None, 'attribute': None, 'qty': 660.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': None, 'attribute': 'HR-EMP-00001', 'qty': 450.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': None, 'attribute': 'HR-EMP-00003', 'qty': 600.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': None, 'attribute': 'HR-EMP-00004', 'qty': 600.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'Q101001', 'attribute': 'HR-EMP-00001', 'qty': 2292.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'Q101001', 'attribute': 'HR-EMP-00003', 'qty': 101.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'Q101001', 'attribute': 'HR-EMP-00007', 'qty': 300.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'Q111002', 'attribute': 'HR-EMP-00001', 'qty': 200.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'Q111002', 'attribute': 'HR-EMP-00007', 'qty': 300.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'Q121001', 'attribute': 'HR-EMP-00007', 'qty': 250.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'Q60001', 'attribute': 'HR-EMP-00001', 'qty': 10.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'Q60001', 'attribute': 'HR-EMP-00003', 'qty': 300.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'Q60001', 'attribute': 'HR-EMP-00004', 'qty': 493.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'Q60001', 'attribute': 'HR-EMP-00005', 'qty': 864.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'Q60001', 'attribute': 'HR-EMP-00007', 'qty': 300.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'QB0001', 'attribute': 'HR-EMP-00001', 'qty': 300.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'QB0001', 'attribute': 'HR-EMP-00003', 'qty': 300.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'QB0001', 'attribute': 'HR-EMP-00004', 'qty': 496.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'QB0001', 'attribute': 'HR-EMP-00007', 'qty': 500.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'QD0001', 'attribute': 'HR-EMP-00001', 'qty': 1131.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'QG0001', 'attribute': 'HR-EMP-00001', 'qty': 300.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'QG0001', 'attribute': 'HR-EMP-00007', 'qty': 337.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'QJ0002', 'attribute': 'HR-EMP-00001', 'qty': 216.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'QJ0002', 'attribute': 'HR-EMP-00007', 'qty': 503.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'QJ0003', 'attribute': 'HR-EMP-00001', 'qty': 307.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'QJ0004', 'attribute': 'HR-EMP-00007', 'qty': 300.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'QJ0007', 'attribute': 'HR-EMP-00007', 'qty': 1020.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'QP0001', 'attribute': 'HR-EMP-00001', 'qty': 787.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'QP0001', 'attribute': 'HR-EMP-00007', 'qty': 500.0}, {'group_name': 'AADHYA TEXTILE', 'sub_group': 'QY0002', 'attribute': 'HR-EMP-00001', 'qty': 409.0}, {'group_name': 'AAKASH  DIGITEX  (SURAT)', 'sub_group': 'QS0001', 'attribute': 'HR-EMP-00005', 'qty': 2220.0}, {'group_name': 'AAKASH  DIGITEX  (SURAT)', 'sub_group': 'QY0002', 'attribute': 'HR-EMP-00004', 'qty': 322.0}, {'group_name': 'ABC PVT.LTD.', 'sub_group': 'QB0001', 'attribute': 'HR-EMP-00005', 'qty': 420.0}, {'group_name': 'ABC PVT.LTD.', 'sub_group': 'QJ0002', 'attribute': 'HR-EMP-00005', 'qty': 350.0}, {'group_name': 'ABC PVT.LTD.', 'sub_group': 'QJ0004', 'attribute': 'HR-EMP-00006', 'qty': 650.0}, {'group_name': 'ABC PVT.LTD.', 'sub_group': 'T0001', 'attribute': 'HR-EMP-00005', 'qty': 244.0}, {'group_name': 'AMRIT PRINTS', 'sub_group': '60*60', 'attribute': 'HR-EMP-00004', 'qty': 635.0}, {'group_name': 'AMRITA FABRICS', 'sub_group': '60*60', 'attribute': 'HR-EMP-00001', 'qty': 212.0}, {'group_name': 'AMRITA FABRICS', 'sub_group': '60*60', 'attribute': 'HR-EMP-00003', 'qty': 600.0}, {'group_name': 'AMRITA FABRICS', 'sub_group': 'Dani', 'attribute': 'HR-EMP-00001', 'qty': 800.0}, {'group_name': 'AMRITA FABRICS', 'sub_group': 'Dani', 'attribute': 'HR-EMP-00004', 'qty': 123.0}, {'group_name': 'ANKIT FABRICS', 'sub_group': '60*60', 'attribute': 'HR-EMP-00001', 'qty': 679.0}, {'group_name': 'ANKIT FABRICS', 'sub_group': '60*60', 'attribute': 'HR-EMP-00004', 'qty': 350.0}, {'group_name': 'ANORA FASHION PVT. LTD (MUMBAI', 'sub_group': '60*60', 'attribute': 'HR-EMP-00001', 'qty': 955.0}, {'group_name': 'ANORA FASHION PVT. LTD (MUMBAI', 'sub_group': 'QJ0003', 'attribute': 'HR-EMP-00004', 'qty': 219.0}, {'group_name': 'ANORA FASHION PVT. LTD (MUMBAI', 'sub_group': 'QP0001', 'attribute': 'HR-EMP-00001', 'qty': 330.0}, {'group_name': 'APRANA LIFE STYLE', 'sub_group': '60*60', 'attribute': 'HR-EMP-00001', 'qty': 649.0}, {'group_name': 'ARCHNA DYEING & PRINTING MILLS', 'sub_group': 'QP0001', 'attribute': 'HR-EMP-00004', 'qty': 322.0}, {'group_name': 'ARIHANT CREATIVE TEXTILES', 'sub_group': 'Dani', 'attribute': 'HR-EMP-00003', 'qty': 779.0}, {'group_name': 'ASHOK SHIRSAT', 'sub_group': '00002', 'attribute': 'HR-EMP-00001', 'qty': 910.0}, {'group_name': 'ASHOK SHIRSAT', 'sub_group': '60*60', 'attribute': 'HR-EMP-00001', 'qty': 920.0}, {'group_name': 'ASHOK SHIRSAT', 'sub_group': '60*60', 'attribute': 'HR-EMP-00003', 'qty': 750.0}, {'group_name': 'ASHOK SHIRSAT', 'sub_group': 'Q101001', 'attribute': 'HR-EMP-00001', 'qty': 633.0}, {'group_name': 'ASHOK SHIRSAT', 'sub_group': 'Q101001', 'attribute': 'HR-EMP-00004', 'qty': 2264.0}, {'group_name': 'ASHOK SHIRSAT', 'sub_group': 'QG0001', 'attribute': 'HR-EMP-00003', 'qty': 300.0}, {'group_name': 'ASHOK SHIRSAT', 'sub_group': 'QJ0003', 'attribute': 'HR-EMP-00004', 'qty': 486.0}, {'group_name': 'ASHOK SHIRSAT', 'sub_group': 'QP0001', 'attribute': 'HR-EMP-00004', 'qty': 1371.0}, {'group_name': 'ATRI TEX FAB', 'sub_group': 'Q60001', 'attribute': 'HR-EMP-00003', 'qty': 397.0}, {'group_name': 'ATRI TEX FAB', 'sub_group': 'QJ0002', 'attribute': 'HR-EMP-00004', 'qty': 230.0}, {'group_name': 'BIRLA CELLULOSIC', 'sub_group': 'Dani', 'attribute': 'HR-EMP-00003', 'qty': 795.0}, {'group_name': 'Dhruvs', 'sub_group': 'Q60001', 'attribute': 'HR-EMP-00001', 'qty': 2700.0}, {'group_name': 'Dhruvs', 'sub_group': 'QB0001', 'attribute': 'HR-EMP-00001', 'qty': 360.0}, {'group_name': 'GOKUL TEX PRINT (SACHIN)', 'sub_group': '00002', 'attribute': 'HR-EMP-00003', 'qty': 800.0}, {'group_name': 'JOYOUS TRENDZ ', 'sub_group': '60*60', 'attribute': 'HR-EMP-00001', 'qty': 167.0}, {'group_name': 'JOYOUS TRENDZ ', 'sub_group': '60*60', 'attribute': 'HR-EMP-00003', 'qty': 450.0}, {'group_name': 'KAMINI SILK MILLS ', 'sub_group': '60*60', 'attribute': 'HR-EMP-00001', 'qty': 0.0}, {'group_name': 'KAMINI SILK MILLS ', 'sub_group': 'Dani', 'attribute': 'HR-EMP-00001', 'qty': 0.0}, {'group_name': 'MURTUZA (SURAT)', 'sub_group': 'Q60001', 'attribute': 'HR-EMP-00001', 'qty': 2400.5}, {'group_name': 'PRANAV TEX', 'sub_group': 'Q60001', 'attribute': 'HR-EMP-00001', 'qty': 700.0}, {'group_name': 'PRANAV TEX', 'sub_group': 'Q60001', 'attribute': 'HR-EMP-00005', 'qty': 1163.5}, {'group_name': 'SHIVAM FASHION', 'sub_group': '60*60', 'attribute': 'HR-EMP-00004', 'qty': 786.0}, {'group_name': 'SHIVAM TEXTILES', 'sub_group': 'Q101001', 'attribute': 'HR-EMP-00001', 'qty': 570.0}, {'group_name': 'SHIVAM TEXTILES', 'sub_group': 'Q60001', 'attribute': 'HR-EMP-00001', 'qty': 55.0}, {'group_name': 'SHIVAM TEXTILES', 'sub_group': 'Q60001', 'attribute': 'HR-EMP-00003', 'qty': 1080.0}, {'group_name': 'SHIVAM TEXTILES', 'sub_group': 'Q60001', 'attribute': 'HR-EMP-00004', 'qty': 1044.0}, {'group_name': 'SHIVAM TEXTILES', 'sub_group': 'QB0001', 'attribute': 'HR-EMP-00004', 'qty': 1476.0}, {'group_name': 'SHIVAM TEXTILES', 'sub_group': 'QG0001', 'attribute': 'HR-EMP-00001', 'qty': 360.0}, {'group_name': 'SHIVAM TEXTILES', 'sub_group': 'QG0001', 'attribute': 'HR-EMP-00004', 'qty': 468.0}, {'group_name': 'SHIVAM TEXTILES', 'sub_group': 'QH0001', 'attribute': 'HR-EMP-00004', 'qty': 105.0}]

		# if isinstance(data,str):
		# 	data = json.loads(data)	

		raw = frappe.db.sql("""
			select 
				customer_name as group_name,
				qual as sub_group,
				reg as attribute,
				mts_rec as qty
			from `tabGrey Inward`
			group by customer_name, qual, reg
			order by customer_name, qual, reg
			limit 100
		""", as_dict=True)

		# Step 1: Clean data
		cleaned = []
		for r in raw:
			cleaned.append({
				"group": r.get("group_name") or "Unknown",
				"sub": r.get("sub_group") or "Unknown",
				"attr": r.get("attribute") or "Unknown",
				"qty": r.get("qty") or 0
			})

		# Step 2: Unique attributes
		attr_set = set()
		for r in cleaned:
			attr_set.add(r["attr"])

		attrs = sorted(list(attr_set))

		MAX_COL = 10
		attrs = attrs[:MAX_COL]

		# Step 3: Column map
		attr_map = {}
		FIXED_COLUMNS = []

		i = 0
		while i < len(attrs):
			col = "A" + str(i + 1)
			FIXED_COLUMNS.append(col)
			attr_map[attrs[i]] = col
			i += 1

		# Step 4: Columns
		columns = [{
			"label": "Particulars",
			"fieldname": "particulars",
			"fieldtype": "Data",
			"width": 250
		}]

		for col in FIXED_COLUMNS:
			columns.append({
				"label": col,
				"fieldname": col,
				"fieldtype": "Float",
				"width": 100
			})

		columns.append({
			"label": "Total",
			"fieldname": "total",
			"fieldtype": "Float",
			"width": 120
		})

		# Step 5: Build data map (NO +=)
		data_map = {}

		for r in cleaned:
			g = r["group"]
			s = r["sub"]
			a = r["attr"]
			q = r["qty"]

			if a not in attr_map:
				continue

			if g not in data_map:
				data_map[g] = {}

			if s not in data_map[g]:
				data_map[g][s] = {}

			current = data_map[g][s].get(a, 0)
			data_map[g][s][a] = current + q

		# Step 6: Build report data
		data = []

		for g in data_map:

			data.append({"particulars": g})

			# Header
			header = {"particulars": ""}
			for a in attr_map:
				header[attr_map[a]] = a
			data.append(header)

			group_total = {}

			for s in data_map[g]:
				row = {"particulars": "   " + str(s)}
				total = 0

				for a in data_map[g][s]:
					val = data_map[g][s][a]
					col = attr_map[a]

					row[col] = val
					total = total + val

					current = group_total.get(col, 0)
					group_total[col] = current + val

				row["total"] = total
				data.append(row)

			# Total row
			total_row = {"particulars": "   Total"}
			total_sum = 0

			for col in FIXED_COLUMNS:
				val = group_total.get(col, 0)
				total_row[col] = val
				total_sum = total_sum + val

			total_row["total"] = total_sum
			data.append(total_row)

		return columns, data

	def gen_cross_tab(
		raw_data,
		display_col_list=None,
		args=None
	):

		def r(v):
			return round(v or 0, decimal)

		group_field = args[0].get("group_field"),
		row_fields = args[0].get("row_fields"),
		column_fields = args[0].get("column_fields"),
		value_field = args[0].get("value_field"),
		add_row_total = args[0].get("add_row_total"),
		add_col_total = args[0].get("add_col_total"),
		decimal = args.get("decimal") or 2,
		mcustom_field = args[0].get("custom_field")
  
		data_map = {}
		cros_data = [dict(d) for d in raw_data]  
		df = pd.DataFrame(cros_data) 

		# if mcustom_field:
		# 	df = add_custom_field(df,mcustom_field) 
  
		raw_data = df.to_dict(orient="records")

		# 🔹 Build structure
		for row in raw_data:
			g = row.get(group_field) or "Unknown"
			row_key = tuple(row.get(f) or "Unknown" for f in row_fields)
			col_key = tuple(row.get(f) or "Unknown" for f in column_fields)

			val = r(row.get(value_field))

			data_map.setdefault(g, {})
			data_map[g].setdefault(row_key, {})

			prev = data_map[g][row_key].get(col_key, 0)
			data_map[g][row_key][col_key] = r(prev + val)

		# 🔹 Max columns
		max_cols = 0
		for g in data_map:
			cols = set()
			for rk in data_map[g]:
				cols.update(data_map[g][rk].keys())
			max_cols = max(max_cols, len(cols))

		FIXED_COLUMNS = ["A" + str(i+1) for i in range(max_cols)]

		# 🔹 Columns
		columns = []

		# for rf in row_fields:
		# 	columns.append({
		# 		"label": rf.replace("_", " ").title(),
		# 		"fieldname": rf,
		# 		"width": 180,
		# 	})

		if add_row_total:
			display_col_list.append({
				"label": ".",
				"fieldname": "total_col",
				"width": 120,
    			"ar_index":0
			})

		for col in FIXED_COLUMNS:
			display_col_list.append({
				"label": ".",
				"fieldname": col,
				"fieldtype": "Data",
				"width": 90,
    			"ar_index":0
			})

		data = []

		# 🔥 GRAND TOTAL INIT
		grand_total = {}
		grand_sum = 0

		# 🔹 Build report
		for g in data_map:

			group_rows = data_map[g]

			# 🔹 Columns per group
			group_cols = []
			seen = set()

			for rk in group_rows:
				for ck in group_rows[rk]:
					if ck not in seen:
						seen.add(ck)
						group_cols.append(ck)

			# 🔹 Header rows
			headers = []
			for lvl in range(len(column_fields)):
				headers.append({"row_type": f"h{lvl+1}"})

			attr_map = {}

			for i, col_key in enumerate(group_cols):
				col_name = FIXED_COLUMNS[i]
				attr_map[col_key] = col_name

				for lvl, val in enumerate(col_key):
					headers[lvl][col_name] = val

			# 🔥 COLSPAN LOGIC
			for lvl in range(len(column_fields) - 1):

				prev_val = None
				span_count = 0
				start_col = None

				for col_key in group_cols:
					val = col_key[lvl]
					col = attr_map[col_key]

					if val != prev_val:
						if start_col:
							headers[lvl][f"{start_col}_colspan"] = span_count

						prev_val = val
						start_col = col
						span_count = 1
						headers[lvl][col] = val

					else:
						span_count += 1
						headers[lvl][col] = None

				if start_col:
					headers[lvl][f"{start_col}_colspan"] = span_count

			# 🔴 Group name
			headers[-1][row_fields[0]] = g

			if add_row_total:
				headers[-1]["total_col"] = "Total"

			data.extend(headers)

			group_total = {}

			# 🔹 Data rows
			for rk in sorted(group_rows.keys()):

				row_data = {"row_type": "data"}

				for i, rf in enumerate(row_fields):
					row_data[rf] = rk[i]

				total = 0

				for ck in group_rows[rk]:
					col = attr_map[ck]
					val = r(group_rows[rk][ck])

					row_data[col] = val

					total += val
					group_total[col] = r(group_total.get(col, 0) + val)

				if add_row_total:
					row_data["total_col"] = r(total)

				data.append(row_data)

			# 🟠 GROUP TOTAL
			if add_col_total:
				total_row = {"row_type": "group_total"}
			
				total_row[row_fields[0]] = "Total"
				for rf in row_fields[1:]:
					total_row[rf] = ""
			
				total_sum = 0
			
				for col in FIXED_COLUMNS:
					val = group_total.get(col)
			
					# 🔥 Skip zero / empty
					if val:
						val = r(val)
						total_row[col] = val
						total_sum += val
			
						# grand total
						grand_total[col] = r(grand_total.get(col, 0) + val)
					else:
						total_row[col] = ""   # blank instead of 0
			
				if add_row_total:
					total_row["total_col"] = r(total_sum)
					grand_sum += total_sum
			
				data.append(total_row)

		# 🔴 FINAL GRAND TOTAL
		if add_col_total:
			total_row = {"row_type": "grand_total"}

			total_row[row_fields[0]] = "Grand Total"
			for rf in row_fields[1:]:
				total_row[rf] = ""

			total_sum = 0

			for col in FIXED_COLUMNS:
				val = r(grand_total.get(col, 0))
				#total_row[col] = val
				total_sum += val

			if add_row_total:
				total_row["total_col"] = r(total_sum)

			data.append(total_row)

		return display_col_list, data

	
def recurse_group(data, fields,agg_rules,rep_grp_total,rep_field_color,txt_totals_list):
	"""Recursively group data by fields."""
	if not fields:  # no more grouping → return details
		details = data.to_dict(orient="records")
		for row in details:
			for field, color in rep_field_color.items():
				if field in row:
					row[f"{field}_formatter"] = color
		# print("line 4992",details)
		return {"Details": details}
	
	current_field = fields[0]
	result = {}
	# print("Line 4986",current_field)
	for key, subdf in data.groupby(current_field, sort=False):
		child = recurse_group(subdf, fields[1:],agg_rules,rep_grp_total,rep_field_color,txt_totals_list)

		# Subtotal using aggregation rules
		grp_name = getattr(subdf[current_field], "min")()
		# print("Line 4993",rep_grp_total,current_field)
		if rep_grp_total and current_field in rep_grp_total:
			subtotal = apply_agg(subdf,agg_rules,txt_totals_list if current_field in rep_grp_total[-1] else {})

			subtotal.update({"formatter":rep_field_color.get(current_field)})			
			if current_field in rep_grp_total[-1]:
				subtotal.update({"is_last_grp":1})
				subtotal.update({"last_grp_alias":grp_name})
			
			child[f"Sub Total"] = subtotal

		result[key] = child

		result[key]["formatter"] = rep_field_color.get(current_field)
		if rep_grp_total and current_field in rep_grp_total[-1]:
			result[key]["is_last_grp"] = 1

	return result

def apply_agg(subdf,agg_rules,txt_tot={}):
	"""Apply all aggregation rules to one group"""
	
	agg_rule = {}
	agg_rule.update(agg_rules)
	if txt_tot:
		agg_rule.update(txt_tot)
  
	result = {}
	# print("Line 5001",txt_tot,agg_rules,subdf)
	for col, func in agg_rule.items():		
		# print("Line 5024",col, func)
		func = "mean" if func == "avg" else func
		if func == "sum":
			subdf[col] = pd.to_numeric(subdf[col], errors="coerce")		
		val = getattr(subdf[col], func)()
		# convert numpy scalar to Python int/float
		if hasattr(val, "item"):
			val = val.item()
		result[col] = val
	return result


def flatten_report(report, level_names,agg_rules,mreport_mode,rep_grp_total,txt_totals_list,group_fields):
	"""	
	Parameters:
	- report: dict returned by build_report
	- level_names: list of names for grouping fields (e.g., ["Category","Subcategory","Region"])
	
	Returns:
	- List[dict]
	"""
	rows = []
	sum_rows = [{
		level_names:"*** REPORT SUMMARY  ***",
		"formatter":"bold",
		"rep_group_field":level_names
  	}]
	txt_tot = {}
	for k in txt_totals_list.keys():
		txt_tot[k] = ""
	# print("Line 5056",report)
	def walk(node):
		if not isinstance(node,dict): return ""
		for key, value in node.items():
			if key in ("Details","Total","Grand Total","Sub Total"):
				if key == "Details":
					for detail in value:
						rows.append(detail)
					# 	frappe.log_error("5441",detail)
					# frappe.log_error("5442",rows)
				else:
					# print("Line 5057",value)
					if value.get("last_grp_alias") and mreport_mode in ["Only Summary"]:
						row = {level_names: value.get("last_grp_alias")}
						s_row = {level_names: value.get("last_grp_alias")}
						value.pop("last_grp_alias")
						value.pop("is_last_grp")
						value.pop("formatter")
					else:
						row = {level_names: key}
						s_row = {level_names: key}					
					row.update(value)
					s_row.update(value)
					if value.get("last_grp_alias") and mreport_mode in ["Details+Summary"]:
						row.update(txt_tot)
						s_row.update({level_names: value.get("last_grp_alias")})
						s_row.pop("last_grp_alias")
						s_row.pop("is_last_grp")
						s_row.pop("formatter")
					sum_rows.append(s_row)
					# print("Line 5074",sum_rows)
					rows.append(row)
			else:
				row = {level_names: f"{key.upper()}"}
				if key not in ["formatter","is_last_grp"] and isinstance(value,dict):
					if value.get("is_last_grp") != 1 or mreport_mode in ["Details","Details+Summary"]:
						row.update({"formatter":value["formatter"],"rep_group_field":level_names})
						for col in agg_rules.keys():
							row[col] = 0
						rows.append(row)
						if value.get("is_last_grp") != 1 and mreport_mode in ["Only Summary","Details+Summary"]:
							sum_rows.append(row)
				walk(value)
	
	walk(report)
	if mreport_mode == "Details+Summary":
		return rows+(sum_rows if group_fields else [])
	elif mreport_mode == "Only Summary":
		return sum_rows[1:]
	else:
		return rows


def apply_filters(df, filters: dict):
    """
    Apply flexible filters to a DataFrame with SQL-style operators.
    
    Supported ops:
      =, !=, >, <, >=, <=, in, not in, like, not like
    """
    mask = pd.Series(True, index=df.index)
    
    for col, condition in filters.items():
        for op, value in condition.items():
            if op == "=":
                mask &= df[col] == value
            elif op == "!=":
                mask &= df[col] != value
            elif op.lower() == "in":
                mask &= df[col].isin(value)
            elif op.lower() == "not in":
                mask &= ~df[col].isin(value)
            elif op == ">":
                mask &= df[col] > value
            elif op == "<":
                mask &= df[col] < value
            elif op == ">=":
                mask &= df[col] >= value
            elif op == "<=":
                mask &= df[col] <= value
            elif op.lower() == "like":
                mask &= df[col].astype(str).str.contains(value, case=False, na=False)
            elif op.lower() == "not like":
                mask &= ~df[col].astype(str).str.contains(value, case=False, na=False)
    return df[mask]


@frappe.whitelist()
def pdf_report(report,columns,data,filters=None,filter_meta=None,print_preview="Auto"):
	from frappe.modules import get_module_path, scrub
	import os
	from frappe.utils import  get_html_format,getdate
	from hns_common_report.utils.jinja import default_formatter
	from frappe.utils.jinja_globals import is_rtl,bundled_asset
	from frappe.utils.pdf import get_pdf
	import base64
 
	is_numeric_field = ['Int', 'Float', 'Currency', 'Percent', 'Duration']
	bootinfo = frappe.cache.hget("bootinfo", frappe.session.user)
 
	# Jagruti - 23-07-26 - Changed for fav report download in vue app - Start
	if not bootinfo:
		bootinfo = get_bootinfo()
	# Jagruti - 23-07-26 - Changed for fav report download in vue app - End
 
	# frappe.log_error("5106 Boot Info in PDF Report", type(frappe.cache.hget("bootinfo", frappe.session.user)))
	check_box_flt_notshow = bootinfo.get("hns_report_print_filters_except_checkbox")
	print_settings = frappe.db.get_singles_dict("Print Settings")
 
	if isinstance(columns,str):
		columns = frappe.parse_json(columns) 
  
	if isinstance(data,str):
		data = frappe.parse_json(data)     
	
	filters = frappe.parse_json(filters) if filters else {}	
	filter_meta = frappe.parse_json(filter_meta) if filter_meta else {}	
 
	fin_filters = {}
	filter_html = "<br>"  
 
	# frappe.log_error("667",filter_meta.get("filters"))
	if filter_meta:
		for meta in filter_meta.get("filters"):      
			# frappe.log_error("669",f"{type(meta)}\n{meta}")
			if meta.get("fieldtype") == "Check" and check_box_flt_notshow == "1":
				continue

			if filters.get(meta.get("fieldname")):
				value = filters.get(meta["fieldname"])
				if meta.get("fieldtype") == "Date":
					value = getdate(value).strftime("%d-%m-%Y")				       
				fin_filters[meta["label"]] = value

				filter_html += f"""<div class="filter-row">\n<h6 style="margin-top: 0px !important;margin-bottom: 1px !important;"><b>{meta["label"]}: </b>{value}</h6>\n</div>"""
	
	module_path = get_module_path("hns_common")
	print_path = os.path.join(module_path, "html", scrub("hns_report_mail.html"))
	html_format = get_html_format(print_path)

	if print_preview == "Auto":
		landscape = "portrait" if len(columns)<=10 else "landscape"
		print_orientation = landscape
	else:
		landscape = print_preview
		print_orientation = print_preview		
	# frappe.log_error("Info Robot Line 691 ",data)
	content = frappe.render_template(html_format, {
		"title": report,
		"subtitle": filter_html,
		"filters": fin_filters, #applied_filters,
		"data": data,
		"columns": columns,
		# "report": result,
		"boot":bootinfo,
		"now_datetime":frappe.utils.data.now_datetime().strftime("%d-%m-%Y %H:%M:%S"),
		"default_formatter":default_formatter,
		"is_numeric_field":is_numeric_field
	})
	
	print_path = os.path.join(module_path, "html", scrub("hns_print_template.html"))
	html_format = get_html_format(print_path)
	mis_rtl = "rtl" if is_rtl() else "ltr"
	css_ref = f'{frappe.utils.get_url()}{bundled_asset("print.bundle.css",mis_rtl)}'
	# frappe.log_error("Line 710",content)
	html = frappe.render_template(html_format, {
		"title": report,
		"content": content,
		"base_url": frappe.utils.get_url(),
		"print_css": bootinfo.print_css,
		"print_settings": print_settings,
		"landscape": landscape,
		"columns": columns,
		"lang": bootinfo.lang,
		"layout_direction": mis_rtl,
		"can_use_smaller_font":  0,
		"css_ref":css_ref,
		"columns_length":len(columns),
	})	 
	
	try:
		pdf_content = get_pdf(html,{"orientation": print_orientation})
		return base64.b64encode(pdf_content).decode()
	except Exception as e:
		frappe.throw(f"PDF generation failed: {e}")
		return "" 
	

@frappe.whitelist()
def merge_pdf_base64(pdfs):
	import json
	from pypdf import PdfReader, PdfWriter
	import base64
	from io import BytesIO
	pdfs = json.loads(pdfs or "[]")
	writer = PdfWriter()

	for b64_pdf in pdfs:
		pdf_bytes = base64.b64decode(b64_pdf)
		reader = PdfReader(BytesIO(pdf_bytes))
		for page in reader.pages:
			writer.add_page(page)

	output = BytesIO()
	writer.write(output)
	merged_content = output.getvalue()

	return base64.b64encode(merged_content).decode("utf-8")
