# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 09 Dec 25
# external doctype join function added
# ver 28 mar 25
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

	report_columns = None
	report_data  = None
	report_header = 'Monthly Trial Balance - DynaRep'
	mreport_name ='Monthly Trial Balance - DynaRep'
	report_name = mreport_name
	chart = None
	report_card_summary = None

	mfilt_repo_type = filters.filt_repo_type
	mfilt_period = filters.filt_period
	mfilt_fyfilter = filters.fiscal_year
	mfilt_rptfilter = filters.report_filter
	mfilt_frmdate = filters.from_date
	mfilt_todate = filters.to_date

	mfilt_company = '' if  filters.company== None else filters.company
	where_company = f" and t1.company = '{mfilt_company}' " if mfilt_company else ""
 	
	if mfilt_frmdate and mfilt_todate and mfilt_todate >= mfilt_frmdate :

		mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
		if mrep_choi :
			mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
		else :
			mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice
		
		
		fromdatefil =  f" '{mfilt_frmdate}'"
		
		where7 =  f" and posting_date >= '{mfilt_frmdate}'" if mfilt_frmdate else ""
		where8 =  f" and posting_date  <= '{mfilt_todate}'" if mfilt_todate else ""
		
		
		where16 =  f" and  report_type = '{mfilt_rptfilter}'" if mfilt_rptfilter else ""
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
  		
  
		sql = None 
		sql = "with trbalopn as \
					( \
						select  t1.company,\
							root_type,parent_account,report_type,account_name \
							,round(sum(debit-credit),2) 00Opening \
							,0 01Apr \
							,0 02May \
							,0 03Jun \
							,0 04Jul \
							,0 05Aug \
							,0 06Sep \
							,0 07Oct \
							,0 08Nov \
							,0 09Dec \
							,0 10Jan \
							,0 11Feb \
							,0 12Mar \
							,0 13Balance " \
							+hns.set_additional_fields(filters.filt_repo_choice)+ f"\
						from `tabGL Entry` t1 \
						left join `tabAccount` t2 on t2.name=t1.account "\
                        +hns.add_join_table(filters.filt_repo_choice)+ f" \
						where is_cancelled=0 and posting_date < "+ fromdatefil + where16 + where_company \
						+ hns.set_preset_filters(filters.filt_repo_choice)+ f" \
      					group by root_type,parent_account,report_type,account_name \
					) \
					,trlbal as \
					( \
						select t1.company, \
							root_type,parent_account,report_type,account_name \
							,0 00opening \
							,round(sum(case when month(posting_date)=4 then debit-credit else 0 end),2) 01Apr \
							,round(sum(case when month(posting_date)=5 then debit-credit else 0 end),2) 02May \
							,round(sum(case when month(posting_date)=6 then debit-credit else 0 end),2) 03Jun \
							,round(sum(case when month(posting_date)=7 then debit-credit else 0 end),2) 04Jul \
							,round(sum(case when month(posting_date)=8 then debit-credit else 0 end),2) 05Aug \
							,round(sum(case when month(posting_date)=9 then debit-credit else 0 end),2) 06Sep \
							,round(sum(case when month(posting_date)=10 then debit-credit else 0 end),2) 07Oct \
							,round(sum(case when month(posting_date)=11 then debit-credit else 0 end),2) 08Nov \
							,round(sum(case when month(posting_date)=12 then debit-credit else 0 end),2) 09Dec \
							,round(sum(case when month(posting_date)=1 then debit-credit else 0 end),2) 10Jan \
							,round(sum(case when month(posting_date)=2 then debit-credit else 0 end),2) 11Feb \
							,round(sum(case when month(posting_date)=3 then debit-credit else 0 end),2) 12Mar \
							,round(sum(debit-credit),2) 13Balance  " \
							+hns.set_additional_fields(filters.filt_repo_choice)+ f" \
						from `tabGL Entry` t1 \
						left join `tabAccount` t2 on t2.name=t1.account " \
                        +hns.add_join_table(filters.filt_repo_choice)+ f" \
						where is_cancelled=0 "+ where7 + where8 + where16 + where_company  \
						+ hns.set_preset_filters(filters.filt_repo_choice)+ f" \
						group by root_type,parent_account,report_type,account_name \
					) \
						select  company,\
							root_type,parent_account,report_type,account_name \
							,round(sum(00Opening),2) 00Opening \
							,round(sum(01Apr),2) 01Apr \
							,round(sum(02May),2) 02May \
							,round(sum(03Jun),2) 03Jun \
							,round(sum(04Jul),2) 04Jul \
							,round(sum(05Aug),2) 05Aug \
							,round(sum(06Sep),2) 06Sep \
							,round(sum(07Oct),2) 07Oct \
							,round(sum(08Nov),2) 08Nov \
							,round(sum(09Dec),2) 09Dec \
							,round(sum(10Jan),2) 10Jan \
							,round(sum(11Feb),2) 11Feb \
							,round(sum(12Mar),2) 12Mar \
							,round(sum(00Opening+13Balance),2) 13Balance \
						from \
					( \
						select  \
							*  \
						from trlbal \
						union all \
						select  \
							*  \
						from trbalopn \
					) as x \
				group by root_type,parent_account,report_type,account_name "
		  
		# frappe.msgprint(msg=f" Chk:000  {sql}      ",title='Debug !!! ' )
		det_report_data = frappe.db.sql(sql, as_dict=True);
		# frappe.msgprint(msg=f" Chk:111  {det_report_data}      ",title='Debug !!! ' )

		hns.show_report_query(report_name,sql) 
				
  
		report_data = det_report_data
		col_string = []
		col_string = col_string+hns.set_df_column("report_type","Report Type","Data",'left',170)

		#"""	 
		col_string = col_string+hns.set_df_column("root_type","Root Type","Data",'left',170,0,'',0,'1','1') 
		col_string = col_string+hns.set_df_column("parent_account","Parent Type","Data",'left',170,0,'',0,'2','1')
		#"""	
		col_string = col_string+hns.set_df_column("account_name","Account Name","Link",'left',170,0,'Account')
		col_string = col_string+hns.set_df_column("00Opening","Opening","Float",'left',120)
		col_string = col_string+hns.set_df_column("01Apr","April","Float",'left',170)
		col_string = col_string+hns.set_df_column("02May","May","Float",'left',200)
		col_string = col_string+hns.set_df_column("03Jun","June","Float",'left',200)
		col_string = col_string+hns.set_df_column("04Jul","July","Float",'left',170)
		col_string = col_string+hns.set_df_column("05Aug","Aug","Float",'left',170)
		col_string = col_string+hns.set_df_column("06Sep","Sep","Float",'left',170)
		col_string = col_string+hns.set_df_column("07Oct","Oct","Float",'left',170)
		col_string = col_string+hns.set_df_column("08Nov","Nov","Float",'left',170)
		col_string = col_string+hns.set_df_column("09Dec","Dec","Float",'left',70)
		col_string = col_string+hns.set_df_column("10Jan","Jan","Float",'right',100)
		col_string = col_string+hns.set_df_column("11Feb","Feb","Float",'right',50)
		col_string = col_string+hns.set_df_column("12Mar","March","Float",'right',100)
		col_string = col_string+hns.set_df_column("13Balance","Balance","Float",'right',100)

		#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
		#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1
		
		###frappe.msgprint(msg=f" Chk:1111  {col_string}      ",title='Debug !!! ' )
  
		hns.gen_default_report_choice(col_string,"Monthly Trial Balance - DynaRep","Register Report")
		
		para = hns.get_report_col_list(report_data,"Monthly Trial Balance - DynaRep",filters.filt_repo_choice)
		report_data = hns.hns_report_grp_subgrp(para[0],para[1],"","",True)
  
		
  
		if not det_report_data :
			report_data = []
		data = para[2],report_data
		
		
		#------------ START PERFORMANCE LOG : at Bottom
		
		# mfilt_period = mfilt_frmdate + ' to ' + mfilt_todate
		# mend_time = frappe.utils.now()
		# mtime_in_seconds = frappe.utils.time_diff_in_seconds(mend_time,mstart_time)
		# log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": mfilt_repo_choice,\
		# 														"session_milestone":"99-End","remark":"period dates thru api","filter_condition":mfilt_period,\
		# 														"session_id":msession_id,"user_name":muser_name,"time_secs":mtime_in_seconds})
		# log_data.insert()
		# frappe.db.commit() 
		#------------ 
	return data
