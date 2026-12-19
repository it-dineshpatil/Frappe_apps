# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# ver 06 Apr 26
# Ready to use STANDARD
# Start on 04 Apr 26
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

global mreport_name,report_name,name

def execute(filters=None):
	name = ''
	###frappe.msgprint(msg=f"data-0000000000 = {filters.filt_customer_group,filters.filt_hns_customer_group}",title='debug' )

	mreport_name = 'GL Entry - DynaRep'
	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None

	#mfilt_doc_status = '' if filters.filt_doc_status == None else filters.filt_doc_status
	#mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	#mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat

	#mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	#if mrep_choi :
	#    mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	#else :
	#mfilt_mode = 'GL Account' if filters.filt_mode == None else filters.filt_mode

	#mfilt_account = '' if  filters.filt_account == None else filters.filt_account
	#mfilt_account = ", ".join([f"'{code}'" for code in mfilt_account])
	#where_account = f" and ifnull(a.account,'') in ({mfilt_account}) "  if mfilt_account else ""

	mfilt_mode = 'Customer' if filters.filt_mode == None else filters.filt_mode
	mfilt_repo_choice = mfilt_mode if filters.filt_repo_choice == None else filters.filt_repo_choice

	if filters.company == None and filters.filt_repo_choice == "GL Account":
		frappe.throw(msg=f"<b style='color:red;'>Please provide Company...!!! </b>",title='debug' )
	else : 
		mcompany = filters.company

	mmatch_percentage = 100 if filters.match_percentage == None or filters.match_percentage == '' else filters.match_percentage

		
	sql_data = None
	if mfilt_repo_choice == 'Customer' :
		sql_data =f" select \
						SOUNDEX(customer_name) AS sx, \
						GROUP_CONCAT(CONCAT('<b>',name, '</b> : ', customer_name) SEPARATOR ' <br> ') AS matches, \
						COUNT(*) AS cnt \
						"+hns.set_additional_fields(filters.filt_repo_choice,report_name)+f"    \
						from `tabCustomer` " \
							+hns.add_join_table(filters.filt_repo_choice,report_name)+ f" \
						where 1=1 " \
							+ hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
							hns.add_custom_filters(report_name,filters) +f" GROUP BY sx \
							HAVING cnt > 1 \
							AND MIN(LEFT(customer_name, length(customer_name)*{mmatch_percentage}/100)) = MAX(LEFT(customer_name, length(customer_name)*{mmatch_percentage}/100)); "

	if mfilt_repo_choice == 'GL Account' :
		sql_data =f" select company,\
						SOUNDEX(account_name) AS sx, \
						GROUP_CONCAT(CONCAT('<b>',name, ' : </b>', account_name) SEPARATOR ' <br> ') AS matches, \
						COUNT(*) AS cnt \
						"+hns.set_additional_fields(filters.filt_repo_choice,report_name)+f"    \
						from `tabAccount` " \
							+hns.add_join_table(filters.filt_repo_choice,report_name)+ f" \
						where 1=1 and company = '{mcompany}' " \
							+ hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
							hns.add_custom_filters(report_name,filters) +f" GROUP BY company,sx \
							HAVING cnt > 1 \
							AND MIN(LEFT(account_name, length(account_name)*{mmatch_percentage}/100)) = MAX(LEFT(account_name, length(account_name)*{mmatch_percentage}/100)); "   

	if mfilt_repo_choice == 'Supplier' :
		sql_data =f" select \
						SOUNDEX(supplier_name) AS sx, \
						GROUP_CONCAT(CONCAT('<b>',name, '</b> : ', supplier_name) SEPARATOR ' <br> ') AS matches, \
						COUNT(*) AS cnt \
						"+hns.set_additional_fields(filters.filt_repo_choice,report_name)+f"    \
						from `tabSupplier` " \
							+hns.add_join_table(filters.filt_repo_choice,report_name)+ f" \
						where 1=1 " \
							+ hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
							hns.add_custom_filters(report_name,filters) +f" GROUP BY sx \
							HAVING cnt > 1 \
							AND MIN(LEFT(supplier_name, length(supplier_name)*{mmatch_percentage}/100)) = MAX(LEFT(supplier_name, length(supplier_name)*{mmatch_percentage}/100)); "

	if mfilt_repo_choice == 'Employee' :
		sql_data =f" select \
						SOUNDEX(employee_name) AS sx, \
						GROUP_CONCAT(CONCAT('<b>',name, '</b> : ', employee_name) SEPARATOR ' <br> ') AS matches, \
						COUNT(*) AS cnt \
						"+hns.set_additional_fields(filters.filt_repo_choice,report_name)+f"    \
						from `tabEmployee` " \
							+hns.add_join_table(filters.filt_repo_choice,report_name)+ f" \
						where 1=1 " \
							+ hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
							hns.add_custom_filters(report_name,filters) +f" GROUP BY sx \
							HAVING cnt > 1 \
							AND MIN(LEFT(employee_name, length(employee_name)*{mmatch_percentage}/100)) = MAX(LEFT(employee_name, length(employee_name)*{mmatch_percentage}/100)); "

	if mfilt_repo_choice == 'Item' :
		sql_data =f" select \
						SOUNDEX(item_name) AS sx, \
						GROUP_CONCAT(CONCAT('<b>',name, '</b> : ', item_name) SEPARATOR ' <br> ') AS matches, \
						COUNT(*) AS cnt \
						"+hns.set_additional_fields(filters.filt_repo_choice,report_name)+f"    \
						from `tabItem` " \
							+hns.add_join_table(filters.filt_repo_choice,report_name)+ f" \
						where 1=1 " \
							+ hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
							hns.add_custom_filters(report_name,filters) +f" GROUP BY sx \
							HAVING cnt > 1 \
							AND MIN(LEFT(item_name, length(item_name)*{mmatch_percentage}/100)) = MAX(LEFT(item_name, length(item_name)*{mmatch_percentage}/100)); "


	if mfilt_repo_choice == 'GSTIN No.' :
		sql_data =f" select group_concat('<b>',ifnull(party_code,''),'</b> : ',ifnull(party_name,''),\
			'<br>     <b style=color:blue;>',type,' : ',parenttype,'</b> : ',\
							ifnull(address_type,''),',',ifnull(address_line1,'') \
							,',',ifnull(address_line2,''),',', \
							ifnull(town,''),',',ifnull(city,''),',',ifnull(state,''),',',ifnull(country,''),',', \
							pincode separator ' <br> ' ) matches,sx,count(sx) sx_ctn \
						from \
							( \
							SELECT 'Customer' type,ifnull(parenttype,'') parenttype, ifnull(address_type,'') address_type,  ifnull(a.name,'') party_code,  ifnull(a.customer_name,'') as party_name, \
							ifnull(c.address_line1,'') address_line1,ifnull(c.address_line2,'') address_line2,ifnull(c.town,'') town,ifnull(c.city,'') city, \
							ifnull(c.state,'') state, ifnull(c.country,'') country, ifnull(c.pincode,'') pincode, \
							(case when c.gstin is not null then c.gstin else a.gstin end)sx \
							"+hns.set_additional_fields(filters.filt_repo_choice,report_name)+f"    \
							from `tabCustomer` a \
							left join `tabDynamic Link` b on b.link_name = a.name and  link_doctype = 'Customer' \
							left join tabAddress c on b.parent=c.name " \
							+hns.add_join_table(filters.filt_repo_choice,report_name)+ f" \
							where 1=1 and ifnull(parenttype,'')  != 'Contact' " \
							+ hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
							hns.add_custom_filters(report_name,filters) +f"  \
							union all \
							SELECT 'Supplier' type,ifnull(parenttype,'') parenttype, ifnull(address_type,'') address_type, ifnull(a.name,'') party_code, \
							ifnull(a.supplier_name,'') as party_name, \
							ifnull(c.address_line1,'') address_line1,ifnull(c.address_line2,'') address_line2,ifnull(c.town,'') town, \
							ifnull(c.city,'') city, ifnull(c.state,'') state,ifnull(c.country,'') country,ifnull(c.pincode,'') pincode , \
							(case when c.gstin is not null then c.gstin else a.gstin end)sx \
							"+hns.set_additional_fields(filters.filt_repo_choice,report_name)+f"    \
							from `tabSupplier` a \
							left join `tabDynamic Link` b on b.link_name = a.name and  link_doctype = 'Supplier' \
							left join tabAddress c on b.parent=c.name " \
							+hns.add_join_table(filters.filt_repo_choice,report_name)+ f" \
							where 1=1 and ifnull(parenttype,'')  != 'Contact'  " \
							+ hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
							hns.add_custom_filters(report_name,filters) +f"  \
							) xyz \
						group by sx \
						having count(sx)>1 \
						order by count(sx) desc"


	### frappe.msgprint(msg=f"data-236 = {sql_data}",title='debug' )
	det_report_data = frappe.db.sql(sql_data, as_dict=True);
	### frappe.msgprint(msg=f"data-171 = {det_report_data}",title='debug' )



	#ab=['sort_order', 'posting_date']
	#report_data_akb = hns.hns_sort_data(det_report_data,ab)    
	#det_report_data = report_data_akb

	#==========================================================================================





	report_data = det_report_data
	col_string = []

	if mfilt_repo_choice == 'GL Account' :
		#col_string = col_string+hns.set_df_column("company","Company","Data",'left',200)
		col_string = col_string+hns.set_df_column("sx","GSTIN No.","Data",'left',200,0,"",0,"")
		col_string = col_string+hns.set_df_column("matches","ID : Account Name (Duplicates)","Data",'left',500)

	if mfilt_repo_choice != 'GSTIN No.' and mfilt_repo_choice != 'GL Account':
		col_string = col_string+hns.set_df_column("sx","GSTIN No.","Data",'left',200,0,"",0,"")
		col_string = col_string+hns.set_df_column("matches","ID : Party Name (Duplicates)","Data",'left',500)

	if mfilt_repo_choice == 'GSTIN No.' :
		col_string = col_string+hns.set_df_column("sx","GSTIN No.","Data",'left',200,0,"",1,"")
		col_string = col_string+hns.set_df_column("matches","ID : Party Name (Duplicates) <br> Party Type : Address Type","Data",'left',500)
		

	#col_string = col_string+hns.set_df_column("against","Against","Data",'left',150)
	#col_string = col_string+hns.set_df_column("ob_bal","Opening","Float",'right',100,2,"",1)





	#**************************
	#Report Choice Flow control
	#**************************
	if mfilt_repo_choice :
	#---
		result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)

		
		###frappe.msgprint(msg=f"data-354 = {result}",title='debug' )

	data = result 
 
	return data
