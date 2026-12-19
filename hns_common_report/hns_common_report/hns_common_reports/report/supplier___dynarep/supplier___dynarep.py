# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# 10 Jun 26
# View base implemented
# 09 Dec 25
# external doctype join function added
# ver 07 dec 24
# fields updated for null value bug
# ver 18 nov 24
# Filters finetuned for aapropriate relevent data 
# Filters tested for specimen data too
#-----------------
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

	mreport_name ='Supplier - DynaRep'
	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = mreport_name
	chart = None
	report_card_summary = None


	mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice
	mfilt_doc_status = "" if filters.filt_doc_status == None else filters.filt_doc_status
	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat

	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice

	mfilt_mode = '' if filters.filt_mode == None else filters.filt_mode
	mfilt_mode =  ", ".join([f"'{code}'" for code in mfilt_mode])
	where_supplier_group = f" and x.supplier_group in ({mfilt_mode}) "  if mfilt_mode else ""

	mfilt_suppl_type = '' if filters.filt_suppl_type == None else filters.filt_suppl_type
	where_suppl_type = f" and x.supplier_type = '{mfilt_suppl_type}' " if mfilt_suppl_type else ""

	if mfilt_doc_status == "Active" :
		where_doc_status = f" and  x.disabled = 0 "  if mfilt_doc_status else ""
	elif mfilt_doc_status == "Disabled" :
		where_doc_status = f" and x.disabled = 1 "  if mfilt_doc_status else ""
	else : 
		where_doc_status = ""

	mfilt_supplier_category = '' if filters.filt_supplier_category == None else filters.filt_supplier_category
	where_supplier_category = f" and x.custom_supplier_category = '{mfilt_supplier_category}' "  if mfilt_supplier_category else ""

	mfilt_hns_party_group = '' if filters.filt_hns_party_group == None else filters.filt_hns_party_group
	mfilt_hns_party_group =  ", ".join([f"'{code}'" for code in mfilt_hns_party_group])
	where_ingradient_item = f" and x.custom_hns_party_group in ({mfilt_hns_party_group}) "  if mfilt_hns_party_group else ""

	mfilt_hns_activity_level = '' if filters.filt_hns_activity_level == None else filters.filt_hns_activity_level
	mfilt_hns_activity_level =  ", ".join([f"'{code}'" for code in mfilt_hns_activity_level])
	where_activity_level = f" and x.custom_hns_activity_level in ({mfilt_hns_activity_level}) "  if mfilt_hns_activity_level else ""

	mfilt_hns_priority_rating = '' if filters.filt_hns_priority_rating == None else filters.filt_hns_priority_rating
	mfilt_hns_priority_rating =  ", ".join([f"'{code}'" for code in mfilt_hns_priority_rating])
	where_priority_rating = f" and x.custom_hns_priority_rating in ({mfilt_hns_priority_rating}) "  if mfilt_hns_priority_rating else ""

	mfilt_hns_party_size = '' if filters.filt_hns_party_size == None else filters.filt_hns_party_size
	mfilt_hns_party_size =  ", ".join([f"'{code}'" for code in mfilt_hns_party_size])
	where_party_size = f" and x.custom__hns_party_size in ({mfilt_hns_party_size}) "  if mfilt_hns_party_size else ""

	mfilt_hns_state = '' if filters.filt_hns_state == None else filters.filt_hns_state
	mfilt_hns_state =  ", ".join([f"'{code}'" for code in mfilt_hns_state])
	where_state = f" and x.custom_hns_state in ({mfilt_hns_state}) "  if mfilt_hns_state else ""

	mfilt_hns_city = '' if filters.filt_hns_city == None else filters.filt_hns_city
	mfilt_hns_city =  ", ".join([f"'{code}'" for code in mfilt_hns_city])
	where_city = f" and x.custom_hns_city in ({mfilt_hns_city}) "  if mfilt_hns_city else ""

	mfilt_hns_account_size = '' if filters.filt_hns_account_size == None else filters.filt_hns_account_size
	mfilt_hns_account_size =  ", ".join([f"'{code}'" for code in mfilt_hns_account_size])
	where_account_size = f" and x.custom_hns_account_size in ({mfilt_hns_account_size}) "  if mfilt_hns_account_size else ""

	mfilt_market_segment = '' if filters.filt_market_segment == None else filters.filt_market_segment
	mfilt_market_segment =  ", ".join([f"'{code}'" for code in mfilt_market_segment])
	where_market_segment = f" and x.custom_market_segment in ({mfilt_market_segment}) "  if mfilt_market_segment else ""

	mfilt_industry = '' if filters.filt_industry == None else filters.filt_industry
	mfilt_industry =  ", ".join([f"'{code}'" for code in mfilt_industry])
	where_industry = f" and x.custom__industry in ({mfilt_industry}) "  if mfilt_industry else ""

	mfilt_hns_dim_account = '' if filters.filt_hns_dim_account == None else filters.filt_hns_dim_account
	mfilt_hns_dim_account =  ", ".join([f"'{code}'" for code in mfilt_hns_dim_account])
	where_dim_account = f" and x.custom_hns_dim_account in ({mfilt_hns_dim_account}) "  if mfilt_hns_dim_account else ""

	mfilt_hns_dim_employee = '' if filters.filt_hns_dim_employee == None else filters.filt_hns_dim_employee
	mfilt_hns_dim_employee =  ", ".join([f"'{code}'" for code in mfilt_hns_dim_employee])
	where_dim_employee = f" and x.custom_hns_dim_employee in ({mfilt_hns_dim_employee}) "  if mfilt_hns_dim_employee else ""

	mfilt_hns_dim_department = '' if filters.filt_hns_dim_department == None else filters.filt_hns_dim_department
	mfilt_hns_dim_department =  ", ".join([f"'{code}'" for code in mfilt_hns_dim_department])
	where_dim_department = f" and x.custom_hns_dim_department in ({mfilt_hns_dim_department}) "  if mfilt_hns_dim_department else ""

	mfilt_hns_dim_vehicle = '' if filters.filt_hns_dim_vehicle == None else filters.filt_hns_dim_vehicle
	mfilt_hns_dim_vehicle =  ", ".join([f"'{code}'" for code in mfilt_hns_dim_vehicle])
	where_dim_vehicle = f" and x.custom_hns_dim_vehicle in ({mfilt_hns_dim_vehicle}) "  if mfilt_hns_dim_vehicle else ""

	mfilt_hns_dim_premise = '' if filters.filt_hns_dim_premise == None else filters.filt_hns_dim_premise
	mfilt_hns_dim_premise =  ", ".join([f"'{code}'" for code in mfilt_hns_dim_premise])
	where_dim_premise = f" and x.custom_hns_dim_premise in ({mfilt_hns_dim_premise}) "  if mfilt_hns_dim_premise else ""

	mfilt_hns_msme_type = '' if filters.filt_hns_msme_type == None else filters.filt_hns_msme_type
	mfilt_hns_msme_type =  ", ".join([f"'{code}'" for code in mfilt_hns_msme_type])
	where_msme_type = f" and x.custom_msme_type in ({mfilt_hns_msme_type}) "  if mfilt_hns_msme_type else ""

	mfilt_enterprise_type = '' if filters.filt_enterprise_type == None else filters.filt_enterprise_type
	where_enterprise_type = f" and x.custom_enterprise_type = '{mfilt_enterprise_type}' "  if mfilt_enterprise_type else ""

	mfilt_is_transporter = 0 if filters.filt_is_transporter == None else filters.filt_is_transporter
	mfilt_is_frozen = 0 if  filters.filt_is_frozen == None else filters.filt_is_frozen
	mfilt_on_hold = 0 if filters.filt_on_hold == None else filters.filt_on_hold

	if filters.filt_is_transporter : 
		where_is_transporter = f" and is_transporter = {filters.filt_is_transporter} "
	else :
		where_is_transporter = ""
	if filters.filt_is_frozen :
		where_is_frozen = f" and is_frozen = {filters.filt_is_frozen} "
	else:
		where_is_frozen =""
	if filters.filt_on_hold :
		where_on_hold = f" and on_hold = {filters.filt_on_hold} " 
	else :
		where_on_hold = ""
	###where_t_f_h = f"  and is_transporter = {mfilt_is_transporter} and is_frozen = {mfilt_is_frozen} and on_hold= {mfilt_on_hold} "

	mcompany = '' if filters.company == None else filters.company
	where_company = f" and x.company = '{mcompany}' "

	where_date =  f" and  x.creation >= '{mfilt_fdat}' and x.creation <='{mfilt_tdat}' " if mfilt_fdat else ""
	where_other = where_supplier_group+ where_suppl_type+ where_doc_status+ where_supplier_category+ where_ingradient_item+ \
				where_activity_level+ where_party_size+ where_state+ where_city+ where_account_size+ where_market_segment+ where_industry+ \
				where_dim_account+ where_dim_employee+ where_dim_department+ where_dim_vehicle+ where_dim_premise+ \
				where_msme_type+ where_enterprise_type+ where_is_transporter+ \
				where_is_frozen+ where_on_hold+ where_priority_rating + where_company 


	# ... (previous code remains unchanged) date_format(a.transaction_date,'%d-%b-%y')



	sql_report_data = None

	sql_report_data =f"select * "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
     						f" from HnsView_supplier_Supplier_DynaRep as x" \
						+hns.add_join_table(filters.filt_repo_choice)+ f" \
					where 1=1 "+ where_date+ where_other \
						+hns.set_preset_filters(filters.filt_repo_choice,report_name)+hns.add_custom_filters(report_name,filters)
							
	sql_report_data=sql_report_data
		

	sql_report_data = sql_report_data + f" order by x.company,x.supplier_group,x.supplier_name "

	sql_data = sql_report_data

	#frappe.msgprint(msg=f"data-000 = {sql_report_data}",title='debug' )
	det_report_data = frappe.db.sql(sql_data, as_dict=True);

	for row in det_report_data :
		if row.get('is_active')== 1:
			row.update({'is_active':'Yes'})
		else:
			row.update({'is_active':'No'})
		
		if row.get('is_default')== 1:
			row.update({'is_default':'Yes'})
		else:
			row.update({'is_default':'No'})        

			
			
	report_data = det_report_data
	col_string = []
	col_string = col_string+hns.set_df_column("company","Company","Data",'left',200,0,"",1)
	col_string = col_string+hns.set_df_column("supplier_group","Supplier Group","Data",'left',150,0,"",1)
	col_string = col_string+hns.set_df_column("supplier_type","Supplier Type","Link",'left',150,0,"Item",0)
	col_string = col_string+hns.set_df_column("is_transporter","Is Transporter","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("is_frozen","Is Frozen","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("disabled","Disabled","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("on_hold","On Hold","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("hold_type","Hold Type","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("release_date","Release Date","Data",'left',75,0,"",0)

	col_string = col_string+hns.set_df_column("supplier_name","Supplier Name","Data",'left',200,0,"",1)
	col_string = col_string+hns.set_df_column("gstin","GST No.","Data",'left',150,0,"",1)
	col_string = col_string+hns.set_df_column("address","Address","Data",'left',200,0,"",1)

	col_string = col_string+hns.set_df_column("contact_mobile_email","Comunication","Data",'left',200,0,"",1)

	col_string = col_string+hns.set_df_column("city","City","Data",'left',200,0,"",1)
	col_string = col_string+hns.set_df_column("state","State","Data",'left',200,0,"",1)
	col_string = col_string+hns.set_df_column("country","Country","Data",'left',200,0,"",1)


	col_string = col_string+hns.set_df_column("default_currency","Currency","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("default_bank_account","Bank A/c","Data",'left',200,0,"",0)
	col_string = col_string+hns.set_df_column("is_internal_supplier","Is Internal Supp.","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("payment_terms","Payment Term","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("payment_terms","Payment Term","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("supplier_details","Supplier Details","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("website","Website","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("tax_id","Tax Id","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("tax_category","Tax Category","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("tax_withholding_category","Tax TDS Category","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("pan","PAN No.","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("gst_category","GST Category","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("is_reverse_charge_applicable","Is RC applicable","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("allow_purchase_invoice_creation_without_purchase_order","PI Without PO","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("allow_purchase_invoice_creation_without_purchase_receipt","PI Without PR","Data",'left',75,0,"",0)
	col_string = col_string+hns.set_df_column("custom_short_name","Hns Short Name","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_long_name","Hns Long Name","Data",'left',250,0,"",0)
	col_string = col_string+hns.set_df_column("custom_supplier_category","Hns Supl.Category","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_standing_instruction","Hns Supl.Instruction","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_party_group","Hns Party Group","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_activity_level","Hns Activity Level","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_priority_rating","Hns Priority Rateing","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_priority_rating","Hns Priority Rateing","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_party_size","Hns Party Size","Data",'left',150,0,"",0)

	col_string = col_string+hns.set_df_column("custom_hns_state","Hns State","Data",'left',150,0,"",0)

	col_string = col_string+hns.set_df_column("custom_hns_city","Hns City","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_account_size","Hns Account Size","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_market_segment","Hns Market Segment","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom__industry","Hns Industry","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_address","Hns Address","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_locality","Hns Locality","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_whatsapp","Hns Whatsapp","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_email","Hns Email","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_short_address","Hns Short Address","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_dim_account","Hns Accoubnt Dimension","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_dim_employee","Hns Employee Dimension","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_dim_department","Hns Department Dimension","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_dim_vehicle","Hns Vehicle Dimension","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_hns_dim_premise","Hns Premise Dimension","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_msme_type","Hns MSME Type","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_aadhar_udyog_no","Hns Aadhar No.","Data",'left',150,0,"",0)
	col_string = col_string+hns.set_df_column("custom_enterprise_type","Hns Enterprise Type","Data",'left',150,0,"",0)

	#col_string = col_string+hns.set_df_column("quantity","To Produce Qty","Float",'right',110,2,"",0)

	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
	#fieldname,label,fieldtype,align,width,precision=2,options='',show_column=1,group="",total=1

	hns.show_report_query(report_name,sql_data) 

	result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
	return result