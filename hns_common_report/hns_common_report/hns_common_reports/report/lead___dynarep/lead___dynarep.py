# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 09 Dec 25
# external doctype join function added    
# ver 07 dec 24
# fields updated for null value bug
# ver 15 nov 24 akb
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

	mreport_name ='Lead - DynaRep'
	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = 'Grey Inward Detail iDashBoard -HnsRep'
	chart = None
	report_card_summary = None

	mfilt_repo_type ='' if filters.filt_repo_type == None else filters.filt_repo_type
	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat

	mfilt_company = '' if  filters.company== None else filters.company
	where_company = f" and company = '{mfilt_company}' " if mfilt_company else ""

	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice


	mfilt_status='' if filters.filt_status == None else filters.filt_status
	where_status = '' if mfilt_status == '' else f" and status = '{mfilt_status}' "
	mfilt_request_type = '' if filters.filt_request_type == None else filters.filt_request_type
	where_request_type = '' if mfilt_request_type == '' else f" and request_type = '{mfilt_request_type}'  "
	mfilt_no_of_employees = '' if filters.filt_no_of_employees == None else filters.filt_no_of_employees
	where_no_of_employees = '' if mfilt_no_of_employees == '' else f" and no_of_employees='{mfilt_no_of_employees}'  "

	mfilt_territory = '' if filters.filt_territory == None else filters.filt_territory
	mfilt_territory = ", ".join([f"'{code}'" for code in mfilt_territory])
	where_territory = f" and  territory IN ({mfilt_territory})" if mfilt_territory else ""
	mfilt_country = '' if filters.filt_country == None else filters.filt_country
	mfilt_country = ", ".join([f"'{code}'" for code in mfilt_country])
	where_country =  f" and  country IN ({mfilt_country})" if mfilt_country else ""
	mfilt_campaign_name = '' if filters.filt_campaign_name == None else filters.filt_campaign_name
	mfilt_campaign_name = ", ".join([f"'{code}'" for code in mfilt_campaign_name])
	where_campaign_name =  f" and  campaign_name IN ({mfilt_campaign_name})" if mfilt_campaign_name else ""

	mfilt_industry = '' if filters.filt_industry == None else filters.filt_industry
	mfilt_industry = ", ".join([f"'{code}'" for code in mfilt_industry])
	where_industry =  f" and  industry IN ({mfilt_industry})" if mfilt_industry else ""
	mfilt_source = '' if filters.filt_source == None else filters.filt_source
	mfilt_source = ", ".join([f"'{code}'" for code in mfilt_source])
	where_source = f" and  source IN ({mfilt_source})" if mfilt_source else ""

	mfilt_job_title = '' if filters.filt_job_title == None else filters.filt_job_title
	where_job_title = '' if mfilt_job_title == '' else f" and job_title like '%{mfilt_job_title}%' "
	mfilt_city = '' if filters.filt_city == None else filters.filt_city
	where_city = '' if mfilt_city == '' else f" and city like '%{mfilt_city}%' "
	mfilt_state = '' if filters.filt_state == None else filters.filt_state
	where_state = '' if mfilt_state == '' else f" and state like '%{mfilt_state}%' "

	where_others = where_status+ where_request_type+ where_no_of_employees+ where_territory+ \
     			where_country+ where_campaign_name+ where_industry+ where_source+ where_job_title+ \
            	where_city+ where_state + where_company
	where_date =  f" and  custom_lead_date >= '{mfilt_fdat}' and custom_lead_date <='{mfilt_tdat}' " if mfilt_fdat else ""



	# ... (previous code remains unchanged)



	sql_report_data = None

	sql_report_data =f" Select ifnull(salutation,'') salutation, ifnull(lead_name,'') lead_name, ifnull(lead_owner,'') lead_owner, ifnull(first_name,'') first_name, ifnull(job_title,'') job_title, ifnull(status,'') status, ifnull(gender,'') gender, ifnull(type,'') type, ifnull(source,'') source, ifnull(request_type,'') request_type, \
					ifnull(custom_lead_date,'') custom_lead_date, ifnull(email_id,'') email_id, ifnull(mobile_no,'') mobile_no, ifnull(phone,'') phone, ifnull(website,'') website, ifnull(whatsapp_no,'') whatsapp_no, ifnull(phone_ext,'') phone_ext, ifnull(company_name,'') company_name, ifnull(annual_revenue,'') annual_revenue, ifnull(territory,'') territory, \
					ifnull(no_of_employees,'') no_of_employees, ifnull(industry,'') industry, ifnull(fax,'') fax, ifnull(city,'') city, ifnull(state,'') state, ifnull(country,'') country, ifnull(qualification_status,'') qualification_status, ifnull(campaign_name,'') campaign_name, ifnull(company,'') company "+hns.set_additional_fields(filters.filt_repo_choice)+"    \
                from `tabLead` a "\
                +hns.add_join_table(filters.filt_repo_choice)+ f" \
                where 1=1 "+ where_date + where_others + hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
						hns.add_custom_filters(report_name,filters)		
                    
	sql_report_data=sql_report_data

	# frappe.msgprint(msg=f"data-39 = {sql_report_data}",title='debug' )

	if mfilt_repo_type ==  "Date Wise" :        
		sql_data = sql_report_data +' order by custom_lead_date'

	det_report_data = frappe.db.sql(sql_data, as_dict=True);





	report_data = det_report_data
	col_string = []
	col_string = hns.set_df_column("lead_name","Lead Name","Data",'left',150)
	col_string = col_string+hns.set_df_column("lead_owner","Lead Owner","Data",'left',150)
	col_string = col_string+hns.set_df_column("job_title","Job Title","Data",'left',150)
	col_string = col_string+hns.set_df_column("status","Status","Data",'left',150)
	col_string = col_string+hns.set_df_column("type","Type","Data",'left',150)
	col_string = col_string+hns.set_df_column("source","Source","Data",'left',100)
	col_string = col_string+hns.set_df_column("request_type","Request Type","Data",'left',100)
	col_string = col_string+hns.set_df_column("custom_lead_date","Lead Date","Data",'left',100)
	col_string = col_string+hns.set_df_column("email_id","email","Data",'left',150)
	col_string = col_string+hns.set_df_column("mobile_no","Mobile No","Data",'left',150)
	col_string = col_string+hns.set_df_column("phone","Phone","Data",'left',150)
	col_string = col_string+hns.set_df_column("website","Website","Data",'right',100)
	col_string = col_string+hns.set_df_column("whatsapp_no","Whatsapp No","Data",'left',150)
	col_string = col_string+hns.set_df_column("company_name","Party Company","Data",'left',150)
	col_string = col_string+hns.set_df_column("annual_revenue","Annual Revenue","Data",'left',150)
	col_string = col_string+hns.set_df_column("territory","Territory","Data",'left',150)
	col_string = col_string+hns.set_df_column("no_of_employees","No.of Employee","Data",'left',150)
	col_string = col_string+hns.set_df_column("industry","Industry","Data",'left',150)
	col_string = col_string+hns.set_df_column("city","City","Data",'left',150)
	col_string = col_string+hns.set_df_column("state","State","Data",'left',150)
	col_string = col_string+hns.set_df_column("country","Country","Data",'left',150)
	col_string = col_string+hns.set_df_column("campaign_name","Campaign Name","Data",'left',150)
	col_string = col_string+hns.set_df_column("company","Company","Data",'left',150)
	###col_string = col_string+hns.set_df_column("notes_html","Remark","Data",'left',150)

	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')



	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1

	hns.gen_default_report_choice(col_string,mreport_name,"Date Wise")

	#para = hns.get_report_col_list(report_data,mreport_name,filters.filt_repo_choice)
	para = hns.get_report_col_list(report_data,mreport_name,mfilt_repo_choice)

             
	#**************************
	#Report Choice Flow control
	#**************************
	if mfilt_repo_choice :
	#---
		if frappe.db.exists("Hns Report Choice Details",{"report_name": mreport_name,"variant": filters.filt_repo_choice,"report_mode":"Pivot"}):
			report_data = hns.gen_pivot_report(report_data,pivot_args = para[3],display_col_list=para[2])			
			data = report_data[0],report_data[1]
		else:

			report_data = hns.hns_report_grp_subgrp(para[0],para[1],"","",True)
			data = para[2],report_data  
	#---


		return data
	else :
		frappe.msgprint(msg=f" <b>****</b> = Default Report Choice Generation...<br>Please try agin after<br> Ctrl+F5 (refresh the screen) <br> and select Report Choice...",title='Alert...!!! ' ) 
			



