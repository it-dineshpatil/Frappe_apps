# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt

import frappe
import frappe.boot
from frappe.model.document import Document
from hns_common_report.utils.report import hns_common_report as hns
import re
from frappe.utils import (
	add_to_date,
	cint,
	format_time,
	get_first_day,
	get_first_day_of_week,
	get_link_to_form,
	get_quarter_start,
	get_url_to_report,
	get_year_start,
	getdate,
	global_date_format,
	now,
	now_datetime,
	today,
	validate_email_address,
)

class HnsDashboardMaster(Document):
	pass

def gen_number_card_data(frequency=None, parent=None, name=None):
	conditions = ""
	if frequency:
		conditions += f" AND b.frequency = '{frequency}'"
	if parent:
		conditions += f" AND b.name = '{parent}'"
	if name:
		conditions += f" AND a.name = '{name}'"

	number_cards_sql = f"""
		SELECT 
			a.primary_parameter,
			a.secondary_parameters,
			a.third_factor,
			a.primary_date_fld,
			a.secondary_date_fld,
			a.name,
			a.card_id,
			a.primary_line,
			a.primary_data primary_data,
			a.secondary_line,
			a.secondary_data secondary_data,
			a.primary_period,
			a.secondary_period,
			a.third_data,
			a.primary_factor,
			a.secondary_factor,
			b.dashboard_name,
			a.primary_days,
			a.secondary_days,
			a.parent
		FROM `tabHns Dashboard Master Details` a
		LEFT JOIN `tabHns Dashboard Master` b on a.parent = b.name
		WHERE b.inactive=0 
		AND b.dashboard_type = 'Number Cards'
		AND a.primary_line is not null 
		AND a.secondary_line is not null
		{conditions}""".format(conditions = conditions)
	# print("Line no 68 : ", number_cards_sql)
	
	number_cards_template = frappe.db.sql(number_cards_sql,as_dict=True)
 
	if not number_cards_template: return False

	for row in number_cards_template :
		###Make old data clean
		row_id = row.get('name')
		frappe.db.set_value('Hns Dashboard Master Details', {'name':row_id },{'primary_data':'0.00','secondary_data':'0.00','third_data':' ','primary_days':'1','secondary_days':'1'})
		# frappe.db.set_value('Hns Dashboard Master Details', {'name':row_id },'secondary_data','0.00')
		# frappe.db.set_value('Hns Dashboard Master Details', {'name':row_id },'third_data',' ')
		# frappe.db.set_value('Hns Dashboard Master Details', {'name':row_id },'primary_days','1')
		# frappe.db.set_value('Hns Dashboard Master Details', {'name':row_id },'secondary_days','1')

		primery_data_with_factor = '0'
		secondery_data_with_factor = '0'
		### End of Clean script

		#02 
		p_parameters = row.get('primary_parameter')
		s_parameters = row.get('secondary_parameters')		
		mp_parameter1=2        
		mp_parameter2=''        
		ms_parameter1=2        
		ms_parameter2=''
		tmpp_parameters=[]
		if p_parameters:
			tmpp_parameters = p_parameters.split('~')
			n = len(tmpp_parameters)
			mp_parameter1=tmpp_parameters[0]
			mp_parameter2=tmpp_parameters[1]
			mp_parameter1=mp_parameter1.split('=')
			mp_parameter2=mp_parameter2.split('=')
			mp_parameter1=mp_parameter1[1]
			mp_parameter2=mp_parameter2[1]
			
		tmps_parameters=[]
		if s_parameters:
			tmps_parameters=s_parameters.split('~')
			n = len(tmps_parameters)
			ms_parameter1=tmps_parameters[0]
			ms_parameter2=tmps_parameters[1]
			ms_parameter1=ms_parameter1.split('=')
			ms_parameter2=ms_parameter2.split('=')
			ms_parameter1=ms_parameter1[1]
			ms_parameter2=ms_parameter2[1]
            
			#============================================================================================  

		t_factor= row.get('third_factor')
		p_line = row.get('primary_line').lower()
		p_period = row.get('primary_period')
		


		if p_period and p_period!='Today' and p_period !='Yesterday' :
			mtmp= hns.hns_period_dates(p_period ,'dates_days')
			p_fdat= mtmp[0]
			p_tdat= mtmp[1]
			p_days= mtmp[2]
		elif p_period == 'Today'  :
			p_fdat= frappe.utils.today()
			p_tdat= frappe.utils.today()
			p_days=1
		elif p_period == 'Yesterday'    :
			p_fdat= hns.hns_add_2_date(frappe.utils.today(),-1)
			p_tdat= hns.hns_add_2_date(frappe.utils.today(),-1)         
			p_days=1
		else :
			p_fdat= '1900-01-01'
			p_tdat= frappe.utils.today()
			p_days= 9999

		p_fld_id=row.get('name')
		p_para_analysis_base_doc = 'Hns Dashboard Master Details'
		p_para_analysis_filter = p_fld_id
		p_para_return_field = 'primary_query'
		
		mprimary_query = frappe.db.get_value(p_para_analysis_base_doc,p_para_analysis_filter,p_para_return_field)
		p_date_fld= row.get('primary_date_fld')

		if len(p_date_fld)>0 :
			where_date_primery =  f" and  {p_date_fld}>='{p_fdat}' and {p_date_fld}<='{p_tdat}'" if p_date_fld else ""
		else :
			where_date_primery =  " "

		if "{" in mprimary_query:
			mprimary_query = get_std_info(mprimary_query)

		# print("Line no 127 : ", mprimary_query)

		sql_report_data_p = mprimary_query + where_date_primery
		# print("Line no 159 : ", mprimary_query)
		if mprimary_query.strip():
			det_report_data_p = frappe.db.sql(sql_report_data_p, as_dict=True)
			# print("Line no 162 : ", det_report_data_p)
			primery_data_with_factor = ''
			if det_report_data_p and row.get('primary_factor') != 0 and det_report_data_p[0]['primary_sumary']:
				primery_data_with_factor = det_report_data_p[0]['primary_sumary']/int(row.get('primary_factor'))
				###conv_to_string=f"select concat(round({primery_data_with_factor},2),' ') "
				#03
				conv_to_string=f"select concat(round({primery_data_with_factor},{mp_parameter1}),' ') "
				#====================================================================================================================  
				
				
				conv_to_string1=frappe.db.sql(conv_to_string,as_list=True)
				primery_data_with_factor = conv_to_string1[0][0]

				#03-A
				###frappe.db.set_value('Hns Dashboard Master Details', {'primary_line':p_line },'primary_data',primery_data_with_factor)
				frappe.db.set_value('Hns Dashboard Master Details', {'name':row_id },'primary_data',primery_data_with_factor+' '+mp_parameter2)
				frappe.db.set_value('Hns Dashboard Master Details', {'name':row_id },'primary_days',p_days)

		
		if row.get('secondary_line'):
			s_line = row.get('secondary_line')
			
		s_period = row.get('secondary_period')
		if s_period:
			mtmp= hns.hns_period_dates(s_period ,'dates_days')
			s_fdat= mtmp[0]
			s_tdat= mtmp[1]
			#s_days= mtmp[2]
			if s_period == 'Today' :
				s_days=1
			else :
				s_days= mtmp[2]
		else :
			s_fdat= '1900-01-01'
			s_tdat= frappe.utils.today()
			s_days= 9999
				
		s_fld_id=row.get('name')
		s_para_analysis_base_doc = 'Hns Dashboard Master Details'
		s_para_analysis_filter = s_fld_id
		s_para_return_field = 'secondary_query'  
		msecondary_query = frappe.db.get_value(s_para_analysis_base_doc,s_para_analysis_filter,s_para_return_field)
		s_date_fld= row.get('secondary_date_fld')

		if len(p_date_fld)>0 :
			where_date_secondary =  f" and {s_date_fld}>='{s_fdat}' and {s_date_fld}<='{s_tdat}'" if s_date_fld else ""
		else :
			where_date_secondary =  " "

		if "{" in msecondary_query:
			msecondary_query = get_std_info(msecondary_query)

		sql_report_data_s = msecondary_query + where_date_secondary

		if msecondary_query.strip():
			det_report_data_s = frappe.db.sql(sql_report_data_s,{"day_div":s_days} ,as_dict=True)

			if det_report_data_s:
				if det_report_data_s[0]['secondery_sumary'] and det_report_data_s[0]['secondery_sumary'] != '0' and det_report_data_s[0]['secondery_sumary'] is not None:
					secondery_data_with_factor = det_report_data_s[0]['secondery_sumary']/int(row.get('secondary_factor'))
					frappe.db.set_value('Hns Dashboard Master Details', {'name':row_id },'secondary_data',secondery_data_with_factor)
					frappe.db.set_value('Hns Dashboard Master Details', {'name':row_id },'secondary_days',s_days)
				
				if det_report_data_s[0]['secondery_sumary']!=0 and det_report_data_p[0]['primary_sumary'] and det_report_data_s[0]['secondery_sumary'] is not None:
					if row.get('third_factor')==100 :
						frappe.db.set_value('Hns Dashboard Master Details', {'name':row_id },'third_data',str(hns.hns_str(det_report_data_p[0]['primary_sumary']*t_factor/det_report_data_s[0]['secondery_sumary'],2))+' % ')
					else :
						frappe.db.set_value('Hns Dashboard Master Details', {'name':row_id },'third_data',str(hns.hns_str(det_report_data_p[0]['primary_sumary']*t_factor/det_report_data_s[0]['secondery_sumary'],2))+' ')

		m_parent=row.get('name')

		#04
		if primery_data_with_factor:
			if primery_data_with_factor.isdigit():
				#frappe.db.set_value("Hns Dashboard Master Details",m_parent,"primary_data",hns.hns_str(primery_data_with_factor,2,'comma')+hns.factor_in_words(row.get('primary_factor')))    
				frappe.db.set_value("Hns Dashboard Master Details",m_parent,"primary_data",hns.hns_str(primery_data_with_factor,mp_parameter1,'comma')+hns.factor_in_words(row.get('primary_factor'))+' '+mp_parameter2)   
			else :    
				#frappe.db.set_value("Hns Dashboard Master Details",m_parent,"primary_data",primery_data_with_factor+hns.factor_in_words(row.get('primary_factor')))
				frappe.db.set_value("Hns Dashboard Master Details",m_parent,"primary_data",primery_data_with_factor+hns.factor_in_words(row.get('primary_factor'))+' '+mp_parameter2)

			#frappe.db.set_value("Hns Dashboard Master Details",m_parent,"secondary_data",hns.hns_str(secondery_data_with_factor,2,'comma')+hns.factor_in_words(row.get('secondary_factor')))		
			frappe.db.set_value("Hns Dashboard Master Details",m_parent,"secondary_data",hns.hns_str(secondery_data_with_factor,ms_parameter1,'comma')+' '+hns.factor_in_words(row.get('secondary_factor'))+' '+ms_parameter2)		
	return True

def gen_list_card_data(frequency=None, parent=None, name=None):
	conditions = ""
	if frequency:
		conditions += f" AND b.frequency = '{frequency}'"
	if parent:
		conditions += f" AND b.name = '{parent}'"
	if name:
		conditions += f" AND a.name = '{name}'"

	number_cards_sql = f"""
		SELECT 
			a.primary_date_fld,
			a.name,
			a.card_id,
			a.primary_line,
			a.primary_data primary_data, 
			a.primary_period,
			a.primary_factor,
			a.group_by,
			a.order_by,
			a.primary_days 
		FROM `tabHns Dashboard Master Details` a 
		LEFT JOIN `tabHns Dashboard Master` b on a.parent = b.name 
		WHERE b.inactive=0
		AND b.dashboard_type = 'Table'
		{conditions}
		""".format(conditions = conditions)
		
	number_cards_template = frappe.db.sql(number_cards_sql,as_dict=True)
 
	if not number_cards_template: return False
 
	for row in number_cards_template :
		###Make old data clean
		row_id = row.get('name')
		frappe.db.set_value('Hns Dashboard Master Details', {'name':row_id },'primary_data','0.00')
		frappe.db.set_value('Hns Dashboard Master Details', {'name':row_id },'secondary_data','0.00')
		frappe.db.set_value('Hns Dashboard Master Details', {'name':row_id },'third_data',' ')			
		frappe.db.set_value('Hns Dashboard Master Details', {'name':row_id },'primary_days','0')
				
	
		p_line = row.get('primary_line').lower()
		p_period = row.get('primary_period')
		
		#frappe.msgprint(msg=f"data-104 = {p_line},{p_period}",title='debug' )  
  
		if p_period:
			mtmp = hns.hns_period_dates(p_period ,'dates_days')
			p_fdat= mtmp[0]
			p_tdat= mtmp[1]
			p_days= mtmp[2]
		else :
			p_fdat='1900-01-01'
			p_tdat=frappe.utils.today()
			p_days= 99999

		p_fld_id=row.get('name')
		p_para_analysis_base_doc = 'Hns Dashboard Master Details'
		p_para_analysis_filter = p_fld_id
		p_para_return_field = 'primary_query'

		mprimary_factor= row.get('primary_factor')

		mprimary_query = frappe.db.get_value(p_para_analysis_base_doc,p_para_analysis_filter,p_para_return_field)

		p_date_fld= row.get('primary_date_fld')

		where_date_primery =  f" and  {p_date_fld}>='{p_fdat}' and {p_date_fld}<='{p_tdat}'" if p_date_fld else ""
		mgrp_by ='' if  row.get('group_by') == None else row.get('group_by')
		mord_by ='' if  row.get('order_by') == None else row.get('order_by')

		if "{" in mprimary_query:
			mprimary_query = get_std_info(mprimary_query)
		
		sql_report_data_p = mprimary_query+ "   " +where_date_primery+"    " +mgrp_by+"    " +mord_by

		# print("Line no 247 : ", sql_report_data_p)

		if mprimary_query.strip():
			det_report_data_p = frappe.db.sql(sql_report_data_p,{"pri_div":mprimary_factor}, as_dict=True)
			# print("Line no 323 : ", det_report_data_p)			
			frappe.db.set_value('Hns Dashboard Master Details', {'name':row_id },'tabular_data',frappe.json.dumps(det_report_data_p))

		frappe.db.set_value('Hns Dashboard Master Details', {'name':row_id },'primary_days',p_days)
		#--- 17/04/2025
		
		#---
	return True

def get_std_info(mQuery):
	if "{" in mQuery:
		matches = re.findall(r'\{(.*?)\}', mQuery)
		# print("Line no 267 : ", matches)
		boot = frappe.boot.get_bootinfo()
		# print("Line no 269 : ", boot.get("df_fiscal_year"))
		for match in matches:
			# print("Line no 271 : ", match)
			mData = eval(match)
			# print("Line no 118 : ", mData)
			mQuery = mQuery.replace(f'{{{match}}}', str(mData))
		return mQuery
	
# @frappe.whitelist()
def gen_dashboard_at_1min():
	gen_number_card_data("1 Minute")
	gen_list_card_data("1 Minute")

def gen_dashboard_at_5min():	
	gen_number_card_data("5 Minute")
	gen_list_card_data("5 Minute")	

def gen_dashboard_at_10min():	
	gen_number_card_data("10 Minute")
	gen_list_card_data("10 Minute")	

def gen_dashboard_at_30min():	
	gen_number_card_data("30 Minute")
	gen_list_card_data("30 Minute")	

def gen_dashboard_at_1hrs():	
	gen_number_card_data("1 Hour")
	gen_list_card_data("1 Hour")

def gen_dashboard_at_1day():	
	gen_number_card_data("1 Day")
	gen_list_card_data("1 Day")


@frappe.whitelist()
def refresh_dashboard(parent,name):
	# print("Line No 370 : Test")
	gen_number_card_data(frequency=None,parent=parent,name=name)
	gen_list_card_data(frequency=None,parent=parent,name=name)
	return True