# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt
#===================================================
# Ver. 25/07/2024 1731 hrs
# generated password list will be gnerated as popup 
# email will only go if outgoing emial is enabled
# any user who is not in pre-defined list will have username as newjoinee
# no email to new joinee to avoide un-wanted user to be joined
# e.g. user left hns or user not having valied emial id etc.  
#----------------------------
# Ver. 13 jul 24
# For Hns users email will go only if default email outgoing account setting defined,
# otherwise password will changed but no email generated to respective user.
# Created on  : 11/07/2024 by akb
#===================================================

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

	# frappe.db.set_value("Report","User Login Password Management - HnsTool","prepared_report",0)
	doc = frappe.get_doc("Report","User Login Password Management - HnsTool")
	doc.prepared_report = 0	
	doc.db_update()
	# print("Line 218 ",doc.prepared_report)
	frappe.db.commit() 


	report_name = "User Login Password Management - HnsTool"
	report_columns = None
	report_data = None
	report_header = 'User Login Password Management - HnsTool'
	report_graph = None
	report_card_summary= None

	###=== <<< START New Functions Set >>> ===================================================================
	#---- 
	mbold_on='<b>'
	mbold_off='</b>'
	#--------  xxx


	###repo_choices = 'Purchase Base,Sale Base,Valuation'
	#-------                     
	###mreport_choice_details = hns_update_report_choice('Tool to update Item Rates - HnsTools',repo_choices)    
		
	#-------------    
	global data,sql_report_data_cmp,mfilt_fdat_cmp,mfilt_tdat_cmp,mfilt_repo_type,mcolor1,mfilt_graph_type,\
			mgrand_tot,cgrand_tot,mfilt_summary_amt,chart_sql,mhns_dim_account,custom_hns_dim_account,sort_field
	#------------
	sql_report_data_cmp=''
	mcolor1 =  '<h4><b><span style="color: red; background-color :white;">' 
	mtop_n = 10 if filters.top_n == None else filters.top_n
	#-------
	mfilt_company = '' if filters.filt_company == None else filters.filt_company

	mchart_group_by = '' if filters.filt_chart_group_by == None else filters.filt_chart_group_by
	mchart_group_by_a=filters.filt_chart_group_by
	#----

	mfilt_graph_type = filters.filt_graph_type



	###=== <<< Filter Completion Check >>> ===================================================================
	incom_flt=0
	if filters.filt_company == None :
		incom_flt=incom_flt+1
		frappe.msgprint(msg=f"  Error!!! : Please provide Company  ",title='<b style="color:red;"> WARNING </b>' )
	if filters.filt_chart_group_by == None :
		incom_flt=incom_flt+1    
		frappe.msgprint(msg=f"  Error!!! : Please check dropdown and select an option... \n \
							If no dropdown opens... please consult your ERP Admin \n \
							for Authorisation in Hns Report Choice (DocType)...  ",title='<b style="color:red;"> WARNING </b>' )	

	#========================== START PERFORMANCE LOG 
	# log_report_header = report_name
	# mfilt_user = '' if filters.filt_user == None else filters.filt_user
	# msession_id = frappe.utils.nowtime()[0:5]
	# muser_name = frappe.session.user
	# #where_cond = user_cond+except_cond
	# mstart_time = frappe.utils.now()
	# log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": mchart_group_by,\
	# 										"session_milestone":"00-Start","remark":"period dates thru api","filter_condition":"",\
	# 										"session_id":msession_id,"user_name":muser_name})
	# log_data.insert()
	# frappe.db.commit() 
	#========================== END  PERFORMANCE LOG 
	#if  incom_flt <1 and frappe.db.exists("Email Account", {"default_outgoing":1}):
	if  incom_flt <1 :
		where_company = " and ifnull(company,'') like '%" + mfilt_company +"%' "
		mreport_header_prefix = '<h2><span style="color:green;">' 
		mreport_header_suffix =   f'</h2>   <h4>Period : </span> </h4>'
		report_header=mchart_group_by_a   
		report_header = mreport_header_prefix + report_header+mreport_header_suffix

		#============================================================= 
		

		
		#======= 
		if mchart_group_by == 'Company Users' :
			report_sql=  f" select name,username,full_name,first_name,new_password,date_format(now(),'%b') mnth \
								from `tabUser` where 1=1 and enabled=1 and name not like 'hns.%' and \
								name != 'Administrator' and name != 'Guest' and name != 'sailesh.khawani@gmail.com' and name not like '%hardnsoft%' order by first_name "

		if mchart_group_by == 'Hns Users' :
			report_sql=  f" select name,username,full_name,first_name,new_password \
								from `tabUser` where 1=1  and (name like 'hns.%' or name like '%hardnsoft%' or name = 'sailesh.khawani@gmail.com' ) and \
								name != 'Administrator' and name != 'Guest' order by first_name and enabled=1 "
		

		#=============================================

		report_data  = frappe.db.sql(report_sql,as_dict=True)
		
		###frappe.msgprint(msg=f"  report_data : {report_data}   ",title='debug ' )

		chart=None
		#---
		column_dict=[]
		column_dict=column_dict+hns.create_cols("name","User ID","Data","left",150)
		column_dict=column_dict+hns.create_cols("username","Name","Data","left",150)
		column_dict=column_dict+hns.create_cols("full_name","Full Name","Data","left",200)
		column_dict=column_dict+hns.create_cols("first_name","First Name","Data","left",200)
		column_dict=column_dict+hns.create_cols("mnth","Month","Data","left",100)
		#column_dict=column_dict+hns.create_cols("new_password","New Password","Data","left",150)


		#---
		report_columns = column_dict
		data = report_columns,report_data,report_header,chart,report_card_summary

		###===========================<<< Start of Data Saving Part >>>======================================================================================================
		site_url= frappe.utils.get_url()
		msave_data = 0 if  filters.save_data == None else filters.save_data
		if msave_data == 1 :
			mdoctype = "User"
			for row in report_data :
				mname=row.get('name')
				mmonth = row.get('mnth')
				mf_name='' if row.get('first_name')==None else row.get('first_name').lower()
				mspecial_charector='@'
				# mrecepiant_name=mname+',hns.dhavald@gmail.com'
				mrecepiant_name='banerjee@gmail.com,hns.dhavald@gmail.com'
				###===<<< START of Script for Company Users >>>===================================================        
				usr_dict=''
				if mchart_group_by == 'Company Users' and mname != 'Administrator'  and mname != 'administrator' and mname != 'guest'  and mname != 'sailesh.khawani@gmail.com' :
					random_no = hns.hns_random()
					mn_password=mf_name+mmonth+'@'+hns.hns_random()
					mn_password1=mmonth+'@'+hns.hns_random()
					if 'hns.' not in row.get('name'):
						user = frappe.get_doc('User', mname)
						user.new_password = mn_password
						user.interest = mn_password
						user.save()
						
						frappe.db.set_value("User",mname,"interest",mn_password)
				###===<<< END of Script for Company Users >>>===================================================                
				###===<<< START Script for HNS Users >>>========================================================
				mrandom_no='0'
				if (mchart_group_by == 'Hns Users' or 'hardnsoft' in mname or mname == 'sailesh.khawani@gmail.com') and mname != 'Administrator'  and mname != 'administrator' and mname != 'guest'   :
					
					if mname == 'sailesh.khawani@gmail.com' :
						random_no='1964'
						mf_name = 'sailesh'
					elif mname == 'hns.banerjee@gmail.com' :
						random_no='965'						
					elif mname == 'hns.alpa@gmail.com' :
						random_no = '064'
						mf_name = 'sailesh'
					elif mname == 'hns.alpesh@gmail.com' :
						random_no = '073'
					elif mname == 'hns.pranav@gmail.com' :
						random_no = '303'            
					elif mname == 'hns.dhavald@gmail.com' :
						random_no = '746'
					elif mname == 'hns.akhil@gmail.com' :
						random_no = '009'                
           
					elif mname == 'hns.ankit@gmail.com' :
						random_no = '017'
					elif mname == 'hns.ashishr@gmail.com' :
						random_no = '528'
					elif mname == 'hns.chandrashekar@gmail.com' :
						random_no = '758'
					elif mname == 'hns.dipak.patil@gmail.com' :
						random_no = '467'
					elif mname == 'hns.ranjeet@gmail.com' :
						random_no = '618'
					elif mname == 'hns.saiteja@gmail.com' :
						random_no = '067'                
					elif mname == 'hns.darshit@gmail.com' :
						random_no = '277'                
					elif mname == 'hns.sabiha@gmail.com' :
						random_no = '048'

					elif mname == 'hns.aayushi@gmail.com' :
						random_no = '142'                
					elif mname == 'hardnsoft.bhautik@gmail.com' :
						random_no = '633'                
					elif mname == 'hns.bhomik@gmail.com' :
						random_no = '206'                

					elif mname == 'hardnsoft.mohit@gmail.com' :
						random_no = '159'                
					elif mname == 'erp.nileshkhawani@gmail.com' :
						random_no = '477'                
					elif mname == 'hns.pinal@gmail.com' :
						random_no = '526'                
					elif mname == 'hns.riyapatel@gmail.com' :
						random_no = '480'                
             
					elif mname == 'hns.kajal@gmail.com' :
						random_no = '389'                
					elif mname == 'hns.vatsal@gmail.com' :
						random_no = '619'
					elif mname == 'hns.jigarpatel@gmail.com' :
						random_no = '673'
					elif mname == 'hns.rajesh@gmail.com' :
						random_no = '411'
					elif mname == 'hns.nishapatel@gmail.com' :
						random_no = '378'
					elif mname == 'hns.nakibgarana@gmail.com' :
						random_no = '697'
					elif mname == 'hns.mrityunjay@gmail.com' :
						random_no = '698'
					elif mname == 'hns.rinkalpatel@gmail.com' :
						random_no = '548'                
					elif mname == 'hns.rupeshmishra@gmail.com' :
						random_no = '114'                
 
					elif mname == 'hns.vikrampatel@gmail.com' :
						random_no = '701'
					elif mname == 'hns.priyankagajjar@gmail.com' :
						random_no = '202'                
					elif mname == 'hns.dainik@gmail.com' :
						random_no = '429'               
					elif mname == 'hns.nirajpatel@gmail.com' :
						random_no = '194'                
					elif mname == 'hns.yogitadodliwal@gmail.com' :
						random_no = '725'                            
					elif mname == 'hns.mohit@gmail.com' :
						random_no = '739'
					else :
						random_no = '4202'	 #reverse of year
						mf_name = 'newjoinee'      
					
					mf_name=mf_name.replace(' ','')
					mn_password = mf_name+mspecial_charector+random_no

					###frappe.msgprint(msg=f"  mn_password = {mname}|{mf_name} || {mn_password}   ",title='debug ' )  
		
					user = frappe.get_doc('User', mname)
					user.new_password = mn_password
					user.save()
					frappe.db.commit() 
					
					if  frappe.db.exists("Email Account", {"default_outgoing":1}) and filters.hns_user_email == 1 and mf_name != 'newjoinee' :
						frappe.sendmail(
								recipients=mrecepiant_name.split(','),
								sender="hns.noreply@gmail.com",
								subject='Alert ...!!!',
								message="Your New Password is <b>"+ mn_password + "</b> at Company: <b>" + mfilt_company+"   " +site_url + " </b>",
								attachments=None,
								reference_doctype=None,
								reference_name=None,
								)                
						
			###===<<< END Script for HNS Users >>>========================================================
					
			###---End of Data Export Part ==============================================================================================


			#------------START PERFORMANCE LOG : at Bottom 03/01/2024
			# mfilt_period = mfilt_fdat + ' to ' + mfilt_tdat
			# mend_time = frappe.utils.now()
			# mtime_in_seconds = frappe.utils.time_diff_in_seconds(mend_time,mstart_time)
			# log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": mchart_group_by,\
			# 														"session_milestone":"99-End","remark":"period dates thru api","filter_condition":mfilt_period,\
			# 														"session_id":msession_id,"user_name":muser_name,"time_secs":mtime_in_seconds})
			# log_data.insert()
			# frappe.db.commit()
			#------------ 
		### <<< Update prepared_report field >>> ===================================================
		# frappe.db.set_value("Report","User Login Password Management - HnsTool",0)
		doc = frappe.get_doc("Report","User Login Password Management - HnsTool")
		doc.prepared_report = 0	
		doc.db_update()
		# print("Line 1364 ",doc.prepared_report)
		frappe.db.commit() 	


		return data     
	# else :
	# 	frappe.msgprint(msg=f"  ALERT!!! : Please make sure email account is properly defined...!!!...??? ",title='<b style="color:red;"> WARNING </b>' )
		




