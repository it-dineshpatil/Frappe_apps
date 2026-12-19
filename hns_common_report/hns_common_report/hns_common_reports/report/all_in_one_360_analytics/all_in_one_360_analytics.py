# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
#-------------------------------
# Finalised on 24 Feb 26
# Development Start date: 19 Feb 26
# Related all doctype links available in Doctype: MIS Report Template - Hns
## ID :  dhhevcloej for Nalanda
#===============================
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

	report_columns = None
	report_data  = None
	report_header = frappe.form_dict.report_name or 'All in One 360 Analytics'
	chart = None
	report_card_summary = None
	report_notes = '<brReport Notes:  <br>'
	msmall_col_width = '150'
	mbig_col_width = '250'
	maccount = filters.account
	
	#--------------------
	global hns_today,month_lastdate,spl_period,cstr



	#---
	mcompany = '' if filters.company == None else filters.company
	if filters.company and filters.filt_cust :		
		akb=1
	else :    
		frappe.throw(msg=f" Please select Company and Customer... ",title='debug ' )
	mfilt_cust = '' if filters.filt_cust == None else filters.filt_cust

		
	#===










	#===========================
	def report_run_details(options='') : 
		retval = 'Run Time : '+hns_today('now_formatted')+' User : '+frappe.session.user
		return retval  

	def cstr(number,decimals=0,mode='in') :
		other_groups=2
		if mode=='us' : other_groups=3
		int_num = int(number)
		deci_str=''
		last=''
		if decimals>0 and '.' in str(number) :
			deci_str = str(number).split('.')[1]
			if len(deci_str)<decimals : deci_str=deci_str+'000000000'
			deci_str = '.'+deci_str[:decimals]
		num_str = str(int_num)
		reversed_str = num_str[::-1]
		#--------  
		if len(reversed_str)>3 :
			last=reversed_str[:3]
			last=last[::-1]
			#----- 
			front=reversed_str[3:]
			count = 0
			comma_separated=''
			for char in front :
				comma_separated = comma_separated+char
				count = count+ 1
				if count % other_groups == 0 and count != len(front):
					comma_separated = comma_separated+','
			tmp =  comma_separated[::-1] 
			tmp = tmp+','+last+deci_str
		else  : 
			comma_separated = reversed_str
			tmp =  comma_separated[::-1] +deci_str
		#-------
		return  tmp
	#===========================
	def hns_today(mode='date') :        
		if mode == 'now'  : 
			sql = f"select now() as cur_date"
		elif mode == 'now_formatted' : 
			sql = f"select date_format(now(),'%d-%b-%y %H:%i') as cur_date"
		elif mode == 'date_ddmmmyy' : 
			sql = f"select date_format(curdate(),'%d-%b-%y') as cur_date"
		else  :
			sql = f"select curdate() as cur_date"
		#-----------    
		raw_data = frappe.db.sql(sql, as_dict=True) ; 
		for row in raw_data : 
			tmp = row.get('cur_date')
			break
		retval3 = f"{tmp}"
		return retval3
	#===========================
	def month_lastdate(mdat) :        
		sql = f"SELECT date_format('{mdat}','%m') as cur_mon, date_format('{mdat}','%Y') as cur_year "
		raw_data = frappe.db.sql(sql, as_dict=True) ; 
		for row in raw_data : 
			cmon = row.get('cur_mon')
			cyear = row.get('cur_year')
			break
		cmon = int(cmon)
		cyear = int(cyear) 
		#---- 
		if cmon ==12 : 
			nmon = 1
			nyear = cyear+1
		else :
			nmon = cmon+1
			nyear = cyear
		#---- 
		ndate  = str(nyear)+'-'+str(nmon)+'-01'
		sql = f"SELECT DATE_ADD('"+ndate+"', INTERVAL -1 DAY) as cur_date "
		raw_data = frappe.db.sql(sql, as_dict=True) ; 
		for row in raw_data : 
			tmp = row.get('cur_date')
			break
		retval = f"{tmp}"
		return retval 

	"""
	def spl_period(mode) : 
	#-----------------------------    
	# valid modes : ytd,current month,previous month,today,yesterday,last 365 days,last 30 days,last 7 days
	#-----------------------------    
		mode = mode.lower()
		if mode  == 'ytd'  : 
			sql = f"SELECT date_format(curdate(),'%m') as cur_mon, date_format(curdate(),'%Y') as cur_year "
			raw_data = frappe.db.sql(sql, as_dict=True) ; 
			for row in raw_data : 
				cmon = row.get('cur_mon')
				cyear = row.get('cur_year')
				break
			mmonth = int(cmon)
			myer = int(cyear) 
			#---- 
			if mmonth <=12 : 
				fdat = str(myer)+'-04-01' 
			else :
				fdat = str(myer-1)+'-04-01' 
			#---- 
			tdat = hns_today()
		elif mode  == 'previous month'  : 
			sql = f"SELECT date_format(curdate(),'%m') as cur_mon, date_format(curdate(),'%Y') as cur_year "
			raw_data = frappe.db.sql(sql, as_dict=True) ; 
			for row in raw_data : 
				cmon = row.get('cur_mon')
				cyear = row.get('cur_year')
				break
			cmonth = int(cmon)
			cyer = int(cyear) 
			#---- 
			if cmonth ==1 : 
				pmonth = 12
				pyear  = cyer -1
			else :
				pmonth = cmonth-1
				pyear  = cyer 
			#---- 
			pmonth= '0'+str(pmonth) if len(str(pmonth))==1 else str(pmonth)
			#fdat = str(pyear)+'-'+str(pmonth)+'-01' 
			fdat = str(pyear)+'-'+pmonth+'-01' 
			tdat = month_lastdate(fdat)
		else :
			if mode == 'today' : 
				mdays = 0      
			elif mode == 'yesterday' : 
				mdays = -1      
			elif mode == 'last 365 days' : 
				mdays = -365        
			elif mode == 'last 30 days' : 
				mdays = -30        
			elif mode == 'last 7 days' : 
				mdays = -7        
			elif mode == 'current month' : 
				sql = f"SELECT date_format(curdate(),'%d') as cur_date "
				raw_data = frappe.db.sql(sql, as_dict=True) ; 
				for row in raw_data : 
					tmp = row.get('cur_date')
					break
				mdays = (-1)*int(tmp)+1
			#----- 
			sql = f"SELECT DATE_ADD('"+hns_today()+"', INTERVAL "+str(mdays)+"  DAY) as cur_date "
			raw_data = frappe.db.sql(sql, as_dict=True) ; 
			for row in raw_data : 
				tmp = row.get('cur_date')
				break
			fdat = tmp
			tdat = hns_today()
		#-------- 		
		return fdat,tdat
	"""    
	#=================================
	def create_cols(sr,fld_name,fld_label,align,width) : 
		tmp_columns = [
			{
				'fieldname': fld_name+sr,
				'label': (fld_label),
				'fieldtype': 'Data',
				'align': align,
				'width': width
			},
		]
		return tmp_columns












	#------------ AKB 01/02/2024
	mfilt_user = '' if filters.filt_user == None else filters.filt_user

	msession_id = frappe.utils.nowtime()[0:5]
	muser_name = frappe.session.user
	mfilt_repo_type = "MIS"
	#where_cond = user_cond+except_cond
	# log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":report_header ,"report_selected": mfilt_repo_type,\
	#                   "session_milestone":"00-Start","remark":"period dates thru api","filter_condition":"",\
	#                   "session_id":msession_id,"user_name":muser_name})
	# log_data.insert()
	# frappe.db.commit() 



	#------------ 

	#--------------------
	mselect_mis_report ='' if filters.select_mis_report == None else filters.select_mis_report
	z_mselect_mis_report = mselect_mis_report
	mfilt_debug_mode = 0 if filters.filt_debug_mode == None else 1
	#-------
	sql_period = f"select period,from_date,upto_date  from `tabHns Period Master`  "
	period_data = frappe.db.sql(sql_period, as_dict=True);
	#-------
	sql_queries = f"select name,object_name,notes as where_condition,description   from `tabHns Object Master Details` where object_type = 'Preset Filters'  "
	queries_data = frappe.db.sql(sql_queries, as_dict=True);
	#-------
	blank_data = [{'big_col1':''}]

	#---24/02/2026

	#===


	if len(mselect_mis_report) == 0 : 
		frappe.msgprint(msg=f"It is compulsory to select the MIS Report",title='Important !!! ' )
	else   : 
		sql = f"select * from `tabMIS Report Template  - Hns` where name = '{mselect_mis_report}'"
		report_header_data =  frappe.db.sql(sql, as_dict=True);

		#----- getting info from MIS report header
		for row in report_header_data :
			mmax_big_columns = 4 if row.get('max_big_columns') == None else int(row.get('max_big_columns'))
			mmax_small_columns = 4 if row.get('max_small_columns') == None else int(row.get('max_small_columns'))
			mmax_med_columns = 4 if row.get('max_med_columns') == None else int(row.get('max_med_columns'))
			#---- 
			mbig_col_width = '300' if  row.get('big_column_width') == None else row.get('big_column_width')
			mmed_col_width = '200' if  row.get('med_column_width') == None else row.get('med_column_width')
			msmall_col_width = '150' if  row.get('small_column_width') == None else row.get('small_column_width')
			mmis_report_header = '' if  row.get('report_header') == None else row.get('report_header')
			mmis_report_description  = '' if  row.get('description') == None else row.get('description')
			break

		#--------------------
		tmp = '<h4 style="color:red;">'+mmis_report_header+'</h4><br>'+mmis_report_description
		report_data = [{'big_col1':tmp}]
		#--------------------
		report_columns = []
		report_columns = report_columns+create_cols('1','big_col','D','left',mbig_col_width)
		if mmax_big_columns >1 : 
			report_columns = report_columns+create_cols('2','big_col','D.','left',mbig_col_width)
		#----
		if mmax_med_columns >0 : 
			report_columns = report_columns+create_cols('1','med_col','...','left',mmed_col_width)
		#----
		report_columns = report_columns+create_cols('1','small_col','N','right',msmall_col_width)
		if mmax_small_columns >1 : 
			report_columns = report_columns+create_cols('2','small_col','N.','right',msmall_col_width)
		if mmax_small_columns >2 : 
			report_columns = report_columns+create_cols('3','small_col','N..','right',msmall_col_width)
		if mmax_small_columns >3 : 
			report_columns = report_columns+create_cols('4','small_col','N...','right',msmall_col_width)
	#---
		if mmax_small_columns >4 : 
			report_columns = report_columns+create_cols('5','small_col','N....','right',msmall_col_width)
		if mmax_small_columns >5 : 
			report_columns = report_columns+create_cols('6','small_col','N.....','right',msmall_col_width) 
		if mmax_small_columns >6 : 
			report_columns = report_columns+create_cols('7','small_col','N......','right',msmall_col_width)  
		if mmax_small_columns >7 : 
			report_columns = report_columns+create_cols('8','small_col','N.......','right',msmall_col_width) 
		if mmax_small_columns >8 : 
			report_columns = report_columns+create_cols('9','small_col','N........','right',msmall_col_width) 
		if mmax_small_columns >9 : 
			report_columns = report_columns+create_cols('10','small_col','N.........','right',msmall_col_width)        
	#===
		#----
		if mmax_med_columns >1 : 
			report_columns = report_columns+create_cols('2','med_col','O.','left',mmed_col_width)
		if mmax_med_columns >2 : 
			report_columns = report_columns+create_cols('3','med_col','O..','left',mmed_col_width)
		#----
		if mmax_big_columns >2 : 
			report_columns = report_columns+create_cols('3','big_col','D..','left',mbig_col_width)

		#------------- 
		sql = f"select * from `tabMIS Report Template Details` where parent = '{mselect_mis_report}' order by sort_order"
		subreports_list =  frappe.db.sql(sql, as_dict=True);
		
		subrep_ctr=1
		for row_subreports in subreports_list : 
			subreport_filter_descr = '' 
			cur_sub_report  =  row_subreports.get('sub_report_name')
			cur_sub_report_header  = row_subreports.get('report_header') 
			subreport_code=  row_subreports.get('sort_order')
			subreport_company = row_subreports.get('company')  if row_subreports.get('company') else mcompany #mcompany[0]
			subreport_where = '' if row_subreports.get('preset_filter')==None else   row_subreports.get('preset_filter')
			subreport_period = '' if row_subreports.get('period')==None else row_subreports.get('period')
			#---- 
			
			subreport_filter_descr = subreport_filter_descr+'Period : '+subreport_period+'.... <br>'+'Company = '+subreport_company+'.... <br>'

			if len(subreport_company)>0 : 
				company_where = f" and t.company like '%{subreport_company}%' "
				
			else :
				company_where = ' '
			##frappe.msgprint(msg=f"mfilt_company = {company_where}  subreport_company = {subreport_company}  ",title='debug ' )
			mwhere_cond=' where 1=1 '
			#-------
			
			
			if len(subreport_where)>0  :
				sql_queries = f"select name,object_name,notes as where_condition,description   \
						from `tabHns Object Master Details` \
						where object_type = 'Preset Filters'  "
				queries_data = frappe.db.sql(sql_queries, as_dict=True);

				#-------
				for row in queries_data :
					tmp = row.get('name')
					
					if  tmp == subreport_where : 
						tmp1 = row.get('where_condition')
					
					#--- New Function 
						
						for key,value in filters.items():
							mfld = "{"+key+"}"
							data_query = tmp1.replace(mfld,str(value))
							if key in tmp1 :
								break
						tmp1 = data_query
					#=== End
						
						mwhere_cond = f" where {tmp1}"
						mdescr = '' if row.get('description') == None else row.get('description')
						subreport_filter_descr = subreport_filter_descr+'Other Filters = '+mdescr+'<br>'
						break
			#------			
			mfilt_fdat = None 
			mfilt_tdat = None
			#---- 
	#02---
			if filters.user_period != None :
				subreport_period = filters.user_period
	##02---
			if len(subreport_period)>0 : 
				for row in period_data :
					if row.get('period') == subreport_period :
						mfilt_fdat = row.get('from_date')
						mfilt_tdat = row.get('upto_date')
						break
				if mfilt_fdat == None or mfilt_tdat == None :  
					tmp = hns.spl_period(subreport_period)
					mfilt_fdat = tmp[0]
					mfilt_tdat = tmp[1]
						
	#03---
			if filters.user_period == None and filters.user_fdat != None :
				mfilt_fdat = filters.user_fdat
			if filters.user_period == None and filters.user_tdat != None :
				mfilt_tdat = filters.user_tdat
			
	##03---
			m_topn = 0
			m_topn_limit = ""
			#--------
			cur_sql = f"select * from  `tabMIS Sub Report Template Hns` where name = '{cur_sub_report}' "
			#----
			#       frappe.msgprint(msg=f"cur_sql-377  : {cur_sql} ",title='debug ' )
			#----
			subreports_hdr_data  =  frappe.db.sql(cur_sql, as_dict=True);
			
						
			for row in subreports_hdr_data : 
				cur_from = row.get('from_condition') 
				cur_report_type = row.get('report_type') 
				cur_report_options = row.get('report_options') 
				cur_from = f" from {cur_from} "
				cur_group_by = '' if row.get('group_by') == None else ' group by '+row.get('group_by')
				cur_base_document = row.get('base_document')
				#frappe.msgprint(msg=f"cur_base_document  : {cur_base_document} ",title='debug ' )
				cur_order_by = '' if row.get('order_by') == None else ' order by '+row.get('order_by')
				cur_having_condition = '' if row.get('having_condition') ==  None else ' having '+ row.get('having_condition')
				cur_date_field = '' if row.get('date_field') == None else row.get('date_field')
				
				if row.get('report_options') :
					m_topn = str(row.get('report_options'))
					m_topn_limit = ' limit '+str(row.get('report_options'))          #for TopN used in limit
				
				
				
	#01---
					
				if len(cur_date_field)  >0 :
					cur_date_field = f"date_format({cur_date_field},'%Y-%m-%d') "
					cur_date_where =  f" and {cur_date_field} >= '{mfilt_fdat}' and {cur_date_field}<= '{mfilt_tdat}'  "
				else : 
					cur_date_where = '' 

	##01---
				cur_where = mwhere_cond + cur_date_where ###+ where_customer           
				#------ 
				sql_fld_list = f"select * from  `tabMIS Sub Report Template Details Hns` where parent =  '{cur_sub_report}' and (column_mode is null or column_mode = '1st Pass') "
				
				fld_list_data = frappe.db.sql(sql_fld_list, as_dict=True);
				
				#------ 
				cur_fld_list = '1 '
				cur_col_labels = {}  
				report_col_headers = []
				#---
				deci_col1 = 0
				deci_col2=deci_col3=deci_col4=deci_col5=deci_col6=deci_col7=deci_col8=deci_col9=deci_col10=deci_col1
				#---
				for row_flds in fld_list_data : 
					cur_fld = '' if row_flds.get('field_name') == None else row_flds.get('field_name')
					cur_column_label = '' if row_flds.get('column_label') == None else row_flds.get('column_label')
					cur_column_description = '' if row_flds.get('column_description') == None else row_flds.get('column_description')
					cur_column_name = '' if row_flds.get('column_name') == None else row_flds.get('column_name')
					cur_column_decimals = 0 if row_flds.get('column_decimals') == None else row_flds.get('column_decimals')
					if cur_column_name == 'small_col1' :
						deci_col1 = cur_column_decimals
					elif cur_column_name == 'small_col2' :
						deci_col2 = cur_column_decimals
					elif cur_column_name == 'small_col3' :
						deci_col3 = cur_column_decimals
					elif cur_column_name == 'small_col4' :
						deci_col4 = cur_column_decimals
	#---                    
					elif cur_column_name == 'small_col5' :
						deci_col5 = cur_column_decimals   
					elif cur_column_name == 'small_col6' :
						deci_col6 = cur_column_decimals 
					elif cur_column_name == 'small_col7' :
						deci_col7 = cur_column_decimals  
					elif cur_column_name == 'small_col8' :
						deci_col8 = cur_column_decimals 
					elif cur_column_name == 'small_col9' :
						deci_col9 = cur_column_decimals   
					elif cur_column_name == 'small_col11' :
						deci_col11 = cur_column_decimals                     
	#===                    
					#----- 
					cur_fld_list = cur_fld_list + ' , '+cur_fld+' as '+cur_column_name
					
					cur_col_labels.update({cur_column_name : '<b>'+cur_column_label+'</b><br> ( '+cur_column_description+' )','formatter':'maroon~bold'})
				report_col_headers =  [cur_col_labels]
			final_sql = f'select '+cur_fld_list+cur_from+cur_where+company_where+cur_group_by+cur_order_by + m_topn_limit
			
			
			

			"""
			#---START 21/02/2026
			if int(m_topn) > 0 :
				final_sql = f" with rep_cust360 as  \
								(  \
									Select  \
										row_number() over(order by small_col1 desc) id ,T0.* \
									from ( {final_sql} ) T0 ) \
								\
								select * from rep_cust360  \
									where id <= {m_topn}     \
								union all \
								select 'Others'  ,999999,sum(small_col1),sum(small_col2),sum(small_col3),sum(small_col4),sum(small_col5),sum(small_col6),sum(small_col6) \
									from rep_cust360  where id > {m_topn}  "
				
			else :
				final_sql = f" with rep_cust360 as  \
								(  \
									Select  \
										row_number() over(order by small_col1 desc) id ,T0.* \
									from ( {final_sql} ) T0 ) \
								\
								select *  from rep_cust360  \
									where id >= {m_topn}  " 
					
						
			#===END 21/02/2026
			###frappe.msgprint(msg=f"ln-521  : {final_sql} ",title='debug ' )
			"""




			
			# if mfilt_debug_mode == 1 :
			# frappe.msgprint(msg=f"final_sql-535  : {final_sql} ",title='debug ' )
   
			display_sql = '' if mfilt_debug_mode == 0 else '<br>'+final_sql
			report_header = report_header+display_sql
			tmp_report_data = frappe.db.sql(final_sql, as_dict=True);
			
			
			
			#------- 
			sql_fld_list = f"select * from  `tabMIS Sub Report Template Details Hns` where parent =  '{cur_sub_report}' and column_mode = '2nd Pass' "
			        
			fld_list_data_2ndpass = frappe.db.sql(sql_fld_list, as_dict=True);
			no_2ndpass = 0 
			for row in fld_list_data_2ndpass : 
				no_2ndpass = no_2ndpass+1
			
			
			#-------
			tot_col1 = 0
			tot_col2=tot_col3=tot_col4=tot_col5=tot_col6=tot_col7=tot_col8=tot_col9=tot_col10=tot_col1
			cur_col1=cur_col2=cur_col3=cur_col4=cur_col5=cur_col6=cur_col7=cur_col8=cur_col9=cur_col10=tot_col1
			#-------
			
			
			for row in tmp_report_data : 
				cur_col1 = 0 if row.get('small_col1') == None else row.get('small_col1')
				cur_col2 = 0 if row.get('small_col2') == None else row.get('small_col2')
				cur_col3 = 0 if row.get('small_col3') == None else row.get('small_col3')
				cur_col4 = 0 if row.get('small_col4') == None else row.get('small_col4')
				
	#---             
				cur_col5 = 0 if row.get('small_col5') == None else row.get('small_col5')
				cur_col6 = 0 if row.get('small_col6') == None else row.get('small_col6')
				cur_col7 = 0 if row.get('small_col7') == None else row.get('small_col7')
				cur_col8 = 0 if row.get('small_col8') == None else row.get('small_col8')
				cur_col9 = 0 if row.get('small_col9') == None else row.get('small_col9')
				cur_col10 = 0 if row.get('small_col10') == None else row.get('small_col10')
				
	#===             
				#------
				tot_col1 = tot_col1+cur_col1
				tot_col2 = tot_col2+cur_col2
				tot_col3 = tot_col3+cur_col3
				tot_col4 = tot_col4+cur_col4
	#--- 
				
				tot_col5 = tot_col5+cur_col5
				tot_col6 = tot_col6+cur_col6
				tot_col7 = tot_col7+cur_col7
				tot_col8 = tot_col8+cur_col8
				tot_col9 = tot_col9+cur_col9
				tot_col10 = tot_col10+cur_col10
				
				
	#=== 
				
				#----
				cur_col1 = '' if cur_col1==0 else cstr(cur_col1,deci_col1)
				cur_col2 = '' if cur_col2==0 else cstr(cur_col2,deci_col2)
				cur_col3 = '' if cur_col3==0 else cstr(cur_col3,deci_col3)
				cur_col4 = '' if cur_col4==0 else cstr(cur_col4,deci_col4)
	#--- 
				cur_col5 = '' if cur_col5==0 else cstr(cur_col5,deci_col5)
				cur_col6 = '' if cur_col6==0 else cstr(cur_col6,deci_col6)
				cur_col7 = '' if cur_col7==0 else cstr(cur_col7,deci_col7)
				cur_col8 = '' if cur_col8==0 else cstr(cur_col8,deci_col8)
				cur_col9 = '' if cur_col9==0 else cstr(cur_col9,deci_col9)
				cur_col10 = '' if cur_col10==0 else cstr(cur_col10,deci_col10)
	#=== 
				#----
				row.update({'small_col1':cur_col1,'small_col2':cur_col2,\
							'small_col3':cur_col3,'small_col4':cur_col4,'small_col5':cur_col5,'small_col6':cur_col6, \
							'small_col7':cur_col7,'small_col8':cur_col8,'small_col9':cur_col9,'small_col10':cur_col10,})
			#---------- 
			tot_col1 = '' if tot_col1==0 else '<b>'+cstr(tot_col1,deci_col1)+'</b>'
			tot_col2 = '' if tot_col2==0 else '<b>'+cstr(tot_col2,deci_col2)+'</b>'
			tot_col3 = '' if tot_col3==0 else '<b>'+cstr(tot_col3,deci_col3)+'</b>'
			tot_col4 = '' if tot_col4==0 else '<b>'+cstr(tot_col4,deci_col4)+'</b>'
	#---
			tot_col5 = '' if tot_col5==0 else '<b>'+cstr(tot_col5,deci_col5)+'</b>'
			tot_col6 = '' if tot_col6==0 else '<b>'+cstr(tot_col6,deci_col6)+'</b>'
			tot_col7 = '' if tot_col7==0 else '<b>'+cstr(tot_col7,deci_col7)+'</b>'
			tot_col8 = '' if tot_col8==0 else '<b>'+cstr(tot_col8,deci_col8)+'</b>'
			tot_col9 = '' if tot_col9==0 else '<b>'+cstr(tot_col9,deci_col9)+'</b>'
			tot_col10 = '' if tot_col10==0 else '<b>'+cstr(tot_col10,deci_col10)+'</b>'
	#=== 
			#----- 
			tot_data = []
			tot_data = tot_data+ [{'big_col1':'<b>Total : </b>','small_col1':tot_col1,'small_col2':tot_col2,'small_col3':tot_col3,'small_col4':tot_col4,'small_col5':tot_col5,'small_col6':tot_col6,'small_col7':tot_col7,'small_col8':tot_col8,'small_col9':tot_col9,'small_col10':tot_col10,'formatter':'blue~bold'}]
			#----------     
			
			#--------
			#report_col_headers = report_col_headers+[cur_col_labels]
			report_name_data = [{'big_col1':'<b>'+cur_sub_report_header+'</b> <br> ('+subreport_filter_descr+' )','formatter':'blue~bold'}]
			report_data = report_data+report_name_data+report_col_headers+tmp_report_data+tot_data+blank_data
		#----------------
		report_run_details = report_run_details()
		report_data = report_data +[{'big_col1': report_run_details}]

		



	#--- 27/03/2025
	#---Function on Grand Total % -----------------------------------------------------
	def mis_vert_percent(report_data,source_column,target_column) :
		n = 0
		m = 0
		x = report_data
		for row in x:
			row.update({'tot_val': 0})  # Initialize the 'tot_val' for each row
		z = [row.copy() for row in x]  # Create a true copy of 'x' to work with
		
		for row in x:
			n =n+1
			#if row.get('big_col1') == "Total : " : 
			if row.get('big_col1') == "<b>Total : </b>" or row.get('big_col1') == "Total : "  : 
				mtot_val = row.get(source_column).replace(',', '')  # Extract the value
				m = n
				for row1 in z:					
					
					if row1.get('tot_val') == 0 and row1.get(source_column) :
						row1.update({'tot_val': mtot_val})
					m = m - 1
					if m<1 :
						break  # Exit after processing the first matching row
		fig_a = 0
		fig_b = 0
		for row in z :
			if row.get(source_column) :
				fig_a = row.get(source_column).replace(',','')
				fig_a = fig_a.replace('-','')
				fig_a = fig_a.replace('<b>','')
				fig_a = fig_a.replace('</b>','')
			if row.get('tot_val') :
				fig_b = row.get('tot_val').replace(',','')
				fig_b = fig_b.replace('-','') 
				fig_b = fig_b.replace('<b>','')
				fig_b = fig_b.replace('</b>','')
			if fig_a and fig_b and row.get(source_column) and row.get('tot_val') and fig_a.isdigit() and fig_b.isdigit() :
				
				if int(fig_b) != 0  :
					mfig = int(fig_a)*100/int(fig_b)
					row.update({target_column: round(mfig,2) })
				else :
					row.update({target_column: round(0,2) })
	
			

		for row in z :
			if row.get('big_col1') == "<b>Total : </b>" or row.get('big_col1') == "Total : "  : 
				row.update({target_column:'<b>'+str(row.get(target_column))+'</b>'})
			if row.get('small_col1') and '-,' in row.get('small_col1') :
				row.update({'small_col1':row.get('small_col1').replace('-,','')})   
		
		return z
		
	#--- End of Function


	#---Function on Two Column Based % ----------------------------------------------------------------
	###def mis_vert_percent(report_data,source_column,target_column) :
	def mis_total_percent(report_data,report_name,dividend_col,divisor_col,val_post_col) :
		m_trig = 'n'
		m_per = 0
		for row in report_data :
			
			if report_name in row.get('big_col1')   :
				m_trig = 'y'
			if 'Total :' in row.get('big_col1') and m_trig == 'y' :
				m_per_dividend = row.get(dividend_col).replace(',', '')
				m_per_divisor = row.get(divisor_col).replace(',', '')
				m_per_dividend = m_per_dividend.replace('<b>','')
				m_per_dividend = float(m_per_dividend.replace('</b>',''))
				m_per_divisor = m_per_divisor.replace('<b>','')
				m_per_divisor = float(m_per_divisor.replace('</b>',''))
				m_per = m_per_dividend*100/m_per_divisor
				
				m_per = hns.cstr(abs(m_per),2,mode='in')
				row.update({val_post_col:'<b>'+str(m_per)+'</b>'})  
				m_trig = 'n'
				break
		return report_data
		
	#--- End of Function


	#report_data = mis_vert_percent(report_data,'small_col1','small_col2')
	report_data = mis_total_percent(report_data,'360 Monthly Sales Pending','small_col1','small_col2','small_col3')
	#=================================================================================





	data = report_columns,report_data,report_header,chart,report_card_summary


	return data
