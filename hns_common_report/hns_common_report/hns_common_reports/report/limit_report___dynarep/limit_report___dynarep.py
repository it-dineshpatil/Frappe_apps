# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 09 Dec 25
# external doctype join function added
# ver 11 apr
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
	report_header = 'Limit Report - DynaRep'
	mreport_name ='Limit Report - DynaRep'
	report_name = mreport_name
	chart = None
	report_card_summary = None





	mfilt_grt_les = 'Greater' if filters.filt_grt_les == None  else filters.filt_grt_les
	mfilt_frmdate ='' if filters.from_date == None else filters.from_date
	mfilt_todate = '' if filters.to_date == None else filters.to_date
	mfilt_limit = 1 if filters.filt_limit == None else filters.filt_limit
	mfilt_company = '' if filters.company == None else filters.company

	mfilt_account = '' if filters.filt_account == None else filters.filt_account
	mfilt_account = ", ".join([f"'{i}'" for i in mfilt_account])
	where_account = f" and b.parent_account in ({mfilt_account})  " if mfilt_account else ""

	if mfilt_frmdate and mfilt_todate and mfilt_todate >= mfilt_frmdate :
		mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
		if mrep_choi :
			mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
		else :
			mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice
		
		where_fdat =  f" and posting_date >= '{mfilt_frmdate}'" if mfilt_frmdate else ""
		where_tdat =  f" and posting_date  <= '{mfilt_todate}'" if mfilt_todate else ""
		where_company = f" and a.company = '{mfilt_company}' "
		
		m_ie = ''
		m_gl = ''
		m_gl_o = ''
		if mfilt_grt_les == 'Greater' :
			m_gl = '>='
			m_gl_o = '<'
		elif mfilt_grt_les == 'Less' :
			m_gl = '<='
			m_gl_o = '>'
		else :
			m_gl = '=' 

		if mfilt_repo_choice == 'Income' :
			m_ie = 'credit'
		elif mfilt_repo_choice == 'Expense' :
			m_ie = 'debit'
		else :
			m_ie = 'credit-debit'
		
  
		
		having_limit = f" having amount {m_gl} {mfilt_limit} "
		having_limit_others = f" having amount {m_gl_o} {mfilt_limit} "
		where_cond = where_company + where_fdat + where_tdat + where_account
		
	
		
		sql = None 
		
		sql = f" select ifnull(b.parent_account,'') p_account,ifnull(a.account,'') account,ifnull(a.party_type,'') party_type, ifnull(a.party,'') party,\
				(case when party_type = 'Supplier' then dd.pan else cc.pan end) pan, \
				ifnull(a.against,'') against, sum({m_ie}) amount " \
				+hns.set_additional_fields(filters.filt_repo_choice)+ f"\
				from `tabGL Entry` a \
				left join `tabAccount` b on a.account=b.name \
				left join `tabCustomer` c on a.party=c.name \
				left join `tabSupplier` d on a.party=d.name \
				\
				left join `tabCustomer` cc on a.against=cc.name \
				left join `tabSupplier` dd on a.against=dd.name "\
                +hns.add_join_table(filters.filt_repo_choice)+ f" \
				WHERE 1=1 and b.root_type = '{mfilt_repo_choice}' "+ where_cond  \
				+ hns.set_preset_filters(filters.filt_repo_choice)+ \
				f" group by ifnull(b.parent_account,'') ,ifnull(a.account,'') ,ifnull(a.party_type,''),ifnull(a.party,''),ifnull(a.against,'')  "+having_limit \
				\
			+f" union all \
				select '' p_account,'Others' account,'Others' party_type,'Others' party, 'Others' pan, 'Others' against,sum(amount) \
				from \
				(select ifnull(b.parent_account,'') p_account,ifnull(a.account,'') account,ifnull(a.party_type,'') party_type, ifnull(a.party,'') party,\
				(case when party_type = 'Supplier' then dd.pan else cc.pan end) pan, \
				ifnull(a.against,'') against, sum({m_ie}) amount " \
				+ hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
					hns.add_custom_filters(report_name,filters)		+ f"\
				from `tabGL Entry` a \
				left join `tabAccount` b on a.account=b.name \
				left join `tabCustomer` c on a.party=c.name \
				left join `tabSupplier` d on a.party=d.name \
				\
				left join `tabCustomer` cc on a.against=cc.name \
				left join `tabSupplier` dd on a.against=dd.name "\
                + hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
					hns.add_custom_filters(report_name,filters) + f" \
				WHERE 1=1 and b.root_type = '{mfilt_repo_choice}' "+ where_cond  \
				+ hns.set_preset_filters(filters.filt_repo_choice)+ \
				f" group by ifnull(b.parent_account,'') ,ifnull(a.account,'') ,ifnull(a.party_type,''),ifnull(a.party,''),ifnull(a.against,'')  "\
				+having_limit_others+" ) zzz group by p_account"
				
		
		
		
		
		#frappe.msgprint(msg=f" sql:  {having_limit}||{sql}      ",title='Debug !!! ' )
		det_report_data = frappe.db.sql(sql, as_dict=True);
		#frappe.msgprint(msg=f" sql: {having_limit}|| {det_report_data}      ",title='Debug !!! ' )
		

		report_data = det_report_data
		col_string = []
		col_string =col_string+ hns.set_df_column("account","Account","Data",'left',250)
		#col_string = col_string+hns.set_df_column("party_type","Party Type","Data",'left',150)
		col_string = col_string+hns.set_df_column("party","Party","Data",'left',250)
		col_string = col_string+hns.set_df_column("against","Against","Data",'left',250)
		col_string = col_string+hns.set_df_column("pan","PAN","Data",'left',150)
		col_string = col_string+hns.set_df_column("amount","Amount","Float",'right',120,2,'',1,'','1')

		
		#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
		#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1
		
		hns.gen_default_report_choice(col_string,mreport_name,"Expense")
		hns.gen_default_report_choice(col_string,mreport_name,"Income")
		
		#para = hns.get_report_col_list(report_data,mreport_name,filters.filt_repo_choice)
		para = hns.get_report_col_list(report_data,mreport_name,mfilt_repo_choice)
		
		###frappe.msgprint(msg=f" {para[0]}||{para[1]}||{para[2]} ",title='debug ' ) 
           
		#**************************
		#Report Choice Flow control
		#**************************
		if mfilt_repo_choice :
			report_data = hns.hns_report_grp_subgrp(para[0],para[1],"","",True)
			data = para[2],report_data  
		else :
			frappe.msgprint(msg=f" <b>****</b> = Default Report Choice Generation...<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...",title='Alert...!!! ' ) 
				
		
		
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





