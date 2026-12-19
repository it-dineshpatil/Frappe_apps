# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 09 Dec 25
# external doctype join function added
# ver 30 jun 25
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

	mreport_name= 'Account Monthly Breakup Summary - DynaRep'
	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None


	if filters.filt_period :
		mperiod = frappe.db.get_value('Hns Period Master',filters.filt_period,['keyword','from_date','upto_date'])
		###frappe.msgprint(msg=f"data-17 = {mperiod[0]}|{mperiod[1]}|{mperiod[2]}",title='debug' )
		if mperiod[0] == 'Last 365 days' :
			mfilt_fdat = str(mperiod[1])
			mfilt_tdat = str(mperiod[2])
		else :        
			x = hns.spl_period(filters.filt_period)
		
			mfilt_fdat = x[0]
			mfilt_tdat = x[1]        
	else :
		mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
		mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat
	mob_date = frappe.utils.add_to_date(frappe.utils.getdate(mfilt_fdat), months=-1)






	mfilt_comp = '' if filters.filt_company == None else filters.filt_company
	mfilt_gltype = '' if filters.filt_doctype == None else filters.filt_doctype
	mfilt_ac_party = '' if filters.filt_value == None else filters.filt_value

	where_ob_ac =f" and account = '{mfilt_ac_party}' " if mfilt_ac_party else ""
	where_ac = f" and a.account = '{mfilt_ac_party}'  " if mfilt_ac_party and mfilt_gltype == 'Account' else ""
	where_ob_customer =f" and a.party = '{mfilt_ac_party}' " if mfilt_ac_party else ""
	where_customer = f" and a.party_type = 'Customer' and a.party = '{mfilt_ac_party}'  " if mfilt_ac_party and mfilt_gltype == 'Customer' else ""
	where_ob_supplier =f" and a.party = '{mfilt_ac_party}' " if mfilt_ac_party else ""
	where_supplier = f" and a.party_type = 'Supplier' and a.party = '{mfilt_ac_party}'  " if mfilt_ac_party and mfilt_gltype == 'Supplier' else ""
	#---
	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice
	#---

	#---

	

	where_date =  f" and a.posting_date >= '{mfilt_fdat}' and a.posting_date <='{mfilt_tdat}' and a.company = '{mfilt_comp}' " if mfilt_fdat else ""
	where_other = where_date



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
	if mfilt_gltype == 'Account' :
		sql_report_data =f" with accsum as \
						( \
							select date('{mob_date}') posting_date,'1-Opening' account , b.account_name , '1-Opening' against_name , \
							sum(debit-credit) balance \
						"+hns.set_additional_fields(filters.filt_repo_choice)+f" \
						from `tabGL Entry` a \
						left join `tabAccount` b on a.account=b.name "\
                        +hns.add_join_table(filters.filt_repo_choice)+ f" \
						where  a.docstatus=1 \
						and is_cancelled=0 and a.posting_date < '{mfilt_fdat}' and a.company = '{mfilt_comp}' \
						"+ where_ob_ac + hns.set_preset_filters(filters.filt_repo_choice) +f" \
						group by b.account_name,account \
						union all \
						select a.posting_date,a.account,e.account_name, \
						(case when c.customer_name is not null then c.customer_name when d.supplier_name is not null \
						then d.supplier_name when b.account_name is not null then b.account_name else '' end) against_name , \
						sum(debit-credit) balance \
						from `tabGL Entry` a \
						left join `tabAccount` b on a.against=b.name \
						left join `tabCustomer` c on a.against=c.name \
						left join `tabSupplier` d on a.against=d.name \
						left join `tabAccount` e on a.account=e.name \
						where a.docstatus=1 \
						and is_cancelled=0 \
						"+ where_other+ where_ac + f" \
						group by against_name,account,a.posting_date \
						order by account_name,account,against_name \
						) \
						select * from accsum "
	#---

	if mfilt_gltype == 'Customer' :
		sql_report_data =f" with accsum as \
						( \
							select date('{mob_date}') posting_date,'1-Opening' account , b.customer_name account_name, '1-Opening' against_name , \
							sum(debit-credit) balance \
						"+hns.set_additional_fields(filters.filt_repo_choice)+f" \
						from `tabGL Entry` a \
						left join `tabCustomer` b on a.party=b.name "\
                        +hns.add_join_table(filters.filt_repo_choice)+ f" \
						where  a.docstatus=1 \
						and is_cancelled=0 and a.posting_date < '{mfilt_fdat}' and a.company = '{mfilt_comp}' \
						"+ where_ob_customer + hns.set_preset_filters(filters.filt_repo_choice) +f" \
						group by b.customer_name,party \
						union all \
						select a.posting_date,a.party account,e.customer_name account_name, \
						(case when c.customer_name is not null then c.customer_name when d.supplier_name is not null \
						then d.supplier_name when b.account_name is not null then b.account_name else '' end) against_name , \
						sum(debit-credit) balance \
						from `tabGL Entry` a \
						left join `tabAccount` b on a.against=b.name \
						left join `tabCustomer` c on a.against=c.name \
						left join `tabSupplier` d on a.against=d.name \
						left join `tabCustomer` e on a.party=e.name \
						where a.docstatus=1 \
						and is_cancelled=0 and a.party is not null and a.party != ''\
						"+ where_other+ where_customer + f" \
						group by against_name,a.party,e.customer_name,a.posting_date  \
						order by account_name,account,against_name \
						) \
						select * from accsum "

	#---

	if mfilt_gltype == 'Supplier' :
		sql_report_data =f" with accsum as \
						( \
							select date('{mob_date}') posting_date,'1-Opening' account , b.supplier_name account_name, '1-Opening' against_name , \
							sum(debit-credit) balance \
						"+hns.set_additional_fields(filters.filt_repo_choice)+f" \
						from `tabGL Entry` a \
						left join `tabSupplier` b on a.party=b.name "\
                        +hns.add_join_table(filters.filt_repo_choice)+ f" \
						where  a.docstatus=1 \
						and is_cancelled=0 and a.posting_date < '{mfilt_fdat}' and a.company = '{mfilt_comp}' \
						"+ where_ob_supplier + hns.set_preset_filters(filters.filt_repo_choice) +f" \
						group by b.supplier_name,party \
						union all \
						select a.posting_date,a.party account,e.supplier_name account_name, \
						(case when c.customer_name is not null then c.customer_name when d.supplier_name is not null \
						then d.supplier_name when b.account_name is not null then b.account_name else '' end) against_name , \
						sum(debit-credit) balance\
						from `tabGL Entry` a \
						left join `tabAccount` b on a.against=b.name \
						left join `tabCustomer` c on a.against=c.name \
						left join `tabSupplier` d on a.against=d.name \
						left join `tabSupplier` e on a.party=e.name \
						where a.docstatus=1 \
						and is_cancelled=0 and a.party is not null and a.party != ''\
						"+ where_other+ where_supplier + f" \
						group by against_name,a.party,e.supplier_name,a.posting_date  \
						order by account_name,account,against_name \
						) \
						select * from accsum order by account_name,account,against_name"
	#---
	sql_data=sql_report_data


	###frappe.msgprint(msg=f"data-125 = {sql_data}",title='debug' )
	det_report_data = frappe.db.sql(sql_data, as_dict=True);
	###	frappe.msgprint(msg=f"data-199 = {det_report_data}",title='debug' )

	if not det_report_data :
		frappe.throw(msg=f"No data found...!!!",title='<b>Alert</b>' )


	report_data = det_report_data
	col_string = []
	if mfilt_gltype == 'Account' :
		col_string = col_string+hns.set_df_column("account","Account/Party","Data",'left',200,0,'',0,'','')
		col_string = col_string+hns.set_df_column("account_name","Account/Party Name","Data",'left',200,0,'',1,'','')
		col_string = col_string+hns.set_df_column("against_name","Against","Data",'left',200,0,'',1,'','')
		col_string = col_string+hns.set_df_column("posting_date","Date","Data",'right',120,0,'',0,'','1')
		col_string = col_string+hns.set_df_column("balance","Balance","Float",'left',100,0,'',0,'','1')
		
		#col_string = col_string+hns.set_df_column("debit","Debit Amt","Float",'right',120,0)
		#col_string = col_string+hns.set_df_column("credit","Credit Amt","Float",'right',120,0)

		
	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1

	hns.gen_default_report_choice(col_string,mreport_name,"Account-Party Monthly")
	#---

	frappe.db.set_value('Hns Report Choice Details',{'report_name':mreport_name,'report_choice':'Account-Party Monthly','variant':'Account-Party Monthly'},'report_mode','Pivot')

	mreport_choice_id = frappe.db.get_value('Hns Report Choice Details',{'report_name':'Account Monthly Breakup Summary - DynaRep','report_choice':'Account-Party Monthly','variant':'Account-Party Monthly'},'name')
	mreport_mode = frappe.db.get_value('Hns Report Choice Details',{'report_name':'Account Monthly Breakup Summary - DynaRep','report_choice':'Account-Party Monthly','variant':'Account-Party Monthly'},'report_mode')

	if mreport_choice_id and mreport_mode == 'Pivot' :
		frappe.db.set_value('Hns Report Choice Details Items',{'parent':mreport_choice_id,'fieldname':'account_name'},'pivot_area','Row')
		frappe.db.set_value('Hns Report Choice Details Items',{'parent':mreport_choice_id,'fieldname':'against_name'},'pivot_area','Row')
		frappe.db.set_value('Hns Report Choice Details Items',{'parent':mreport_choice_id,'fieldname':'posting_date'},'pivot_area','Column')
		frappe.db.set_value('Hns Report Choice Details Items',{'parent':mreport_choice_id,'fieldname':'posting_date'},'date_format',"Month(Short Name) of Year")
		frappe.db.set_value('Hns Report Choice Details Items',{'parent':mreport_choice_id,'fieldname':'posting_date'},'total',1)
		
		frappe.db.set_value('Hns Report Choice Details Items',{'parent':mreport_choice_id,'fieldname':'balance'},'pivot_area','Value')
		
	frappe.db.commit() 
	###log(mreport_choice_id)
	# frappe.msgprint(msg=f" chk-000 {report_data} ",title='debug ' )
	#---
	hns.show_report_query(report_name,sql_data) 

	result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
	return result


	# #para = hns.get_report_col_list(report_data,mreport_name,filters.filt_repo_choice)
	# para = hns.get_report_col_list(report_data,mreport_name,mfilt_repo_choice)

	###frappe.msgprint(msg=f" {para[0]}||{para[1]}||{para[2]} ",title='debug ' ) 

	#frappe.msgprint(para[1])
	#log(para[2])
	#frappe.msgprint(msg=f" {para[0]} ",title='debug ' )              
	#**************************
	#Report Choice Flow control
	#**************************
	
	

	# if mfilt_repo_choice :
	# #---
	# 	if frappe.db.exists("Hns Report Choice Details",{"report_name": mreport_name,"variant": filters.filt_repo_choice,"report_mode":"Pivot"}):
	# 		#report_data = hns.gen_pivot_report(report_data,"balgmts",["customername","date"],"mastername",{"balgmts":"sum"},display_col_list=para[2])
	# 		report_data = hns.gen_pivot_report(report_data,pivot_args = para[3],display_col_list=para[2])			

	# 		mcolumns = list(report_data[1][0].keys())
	# 		mcolumns = (", ".join(mcolumns))

	# 		report_data_a = hns.hns_report_grp_subgrp(report_data[1],f'separate~no_sub_totals,account_name,{mcolumns}') 

			
	# 		# frappe.msgprint(msg=f" {report_data_a} ",title='debug ' )
					
			
					
	# 		#data = report_data[0],report_data[1]
	# 		data = report_data[0],report_data_a
	# 	else:
	# #---
	# 		report_data = hns.hns_report_grp_subgrp(para[0],para[1],"","",True)
			
	# 		###frappe.msgprint(msg=f"data-104 = {report_data}",title='debug' )
			
	# 		data = para[2],report_data  
	# else :
	# 	frappe.msgprint(msg=f" <b>****</b> = Default Report Choice Generation...<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...",title='Alert...!!! ' ) 
			
	

	#------------ START PERFORMANCE LOG : at Bottom

	# mfilt_period = mfilt_fdat + ' to ' + mfilt_tdat
	# mend_time = frappe.utils.now()
	# mtime_in_seconds = frappe.utils.time_diff_in_seconds(mend_time,mstart_time)
	# log_data = frappe.get_doc({"doctype":"Hns System Performance Log", "report_name":log_report_header ,"report_selected": mfilt_repo_choice,\
	# 														"session_milestone":"99-End","remark":"period dates thru api","filter_condition":mfilt_period,\
	# 														"session_id":msession_id,"user_name":muser_name,"time_secs":mtime_in_seconds})
	# log_data.insert()
	# frappe.db.commit() 
	#------------ 
	
	
	# return  result
