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

	mreport_name = 'Opportunity - DynaRep'
	report_name = mreport_name

	report_columns = None
	report_data  = None
	report_header = 'Opportunity - DynaRep'
	chart = None
	report_card_summary = None

	mfilt_repo_type ='' if filters.filt_repo_type == None else filters.filt_repo_type
	mfilt_fdat ='' if filters.filt_fdat == None else filters.filt_fdat
	mfilt_tdat ='' if filters.filt_tdat == None else filters.filt_tdat

	mcompany = '' if filters.company == None else filters.company
	where_company = f" and company = '{mcompany}' " if mcompany else ""

	mrep_choi = frappe.db.get_value("Hns Report Choice Details",{"report_name":mreport_name},"variant")
	if mrep_choi :
		mfilt_repo_choice = mrep_choi.strip() if filters.filt_repo_choice == None else filters.filt_repo_choice.strip()
	else :
		mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice


	mfilt_city = '' if filters.filt_city == None else filters.filt_city
	where_city = f" and x.city = '{mfilt_city}' " if mfilt_city else ''
	mfilt_state = '' if filters.filt_state == None else filters.filt_state
	where_state = f" and x.state = '{mfilt_state}' " if mfilt_state else ''

	mfilt_status = '' if filters.filt_status == None else filters.filt_status
	where_status =  f" and  x.status ='{mfilt_status}' " if mfilt_status else ""
	mfilt_no_of_employees = '' if filters.filt_no_of_employees == None else filters.filt_no_of_employees
	where_no_of_employees =  f" and  x.no_of_employees = '{mfilt_no_of_employees}' " if mfilt_no_of_employees else ""

	mfilt_opportunity_from = '' if filters.filt_opportunity_from == None else filters.filt_opportunity_from
	mfilt_opportunity_from = ", ".join([f"'{code}'" for code in mfilt_opportunity_from])
	where_opportunity_from =  f" and  x.opportunity_from IN ({mfilt_opportunity_from})" if mfilt_opportunity_from else ""
	mfilt_opportunity_type = '' if filters.filt_opportunity_type == None else filters.filt_opportunity_type
	mfilt_opportunity_type = ", ".join([f"'{code}'" for code in mfilt_opportunity_type])
	where_opportunity_type =  f" and  x.opportunity_type IN ({mfilt_opportunity_type})" if mfilt_opportunity_type else ""
	mfilt_source = '' if filters.filt_source == None else filters.filt_source
	mfilt_source = ", ".join([f"'{code}'" for code in mfilt_source])
	where_source =  f" and  x.source IN ({mfilt_source})" if mfilt_source else ""
	mfilt_opportunity_owner = '' if filters.filt_opportunity_owner == None else filters.filt_opportunity_owner
	mfilt_opportunity_owner = ", ".join([f"'{code}'" for code in mfilt_opportunity_owner])
	where_opportunity_owner =  f" and  x.opportunity_owner IN ({mfilt_opportunity_owner})" if mfilt_opportunity_owner else ""
	mfilt_sales_stage = '' if filters.filt_sales_stage == None else filters.filt_sales_stage
	mfilt_sales_stage = ", ".join([f"'{code}'" for code in mfilt_sales_stage])
	where_sales_stage =  f" and  x.sales_stage IN ({mfilt_sales_stage})" if mfilt_sales_stage else ""
	mfilt_industry = '' if filters.filt_industry == None else filters.filt_industry
	mfilt_industry = ", ".join([f"'{code}'" for code in mfilt_industry])
	where_industry =  f" and  x.industry IN ({mfilt_industry})" if mfilt_industry else ""

	mfilt_country = '' if filters.filt_country == None else filters.filt_country
	mfilt_country = ", ".join([f"'{code}'" for code in mfilt_country])
	where_country =  f" and  x.country IN ({mfilt_country})" if mfilt_country else ""

	mfilt_territory = '' if filters.filt_territory == None else filters.filt_territory
	mfilt_territory = ", ".join([f"'{code}'" for code in mfilt_territory])
	where_territory =  f" and  x.territory IN ({mfilt_territory})" if mfilt_territory else ""

	mfilt_market_segment = '' if filters.filt_market_segment == None else filters.filt_market_segment
	mfilt_market_segment = ", ".join([f"'{code}'" for code in mfilt_market_segment])
	where_market_segment =  f" and  x.market_segment IN ({mfilt_market_segment})" if mfilt_market_segment else ""


	where_other = where_company + where_city+ where_state+ where_status+ where_no_of_employees+ where_opportunity_from+ where_opportunity_type+ where_territory+  \
				where_source+ where_opportunity_owner+ where_source+ where_sales_stage+ where_sales_stage+ where_industry+ where_country+ where_market_segment
	where_date =  f" and  transaction_date >= '{mfilt_fdat}' and transaction_date <='{mfilt_tdat}' " if mfilt_fdat else ""






	# ... (previous code remains unchanged)


	sql_report_data = None

	sql_report_data = f" select * "+hns.set_additional_fields(filters.filt_repo_choice,report_name)+ \
     						f" from HnsView_opportunity_Opportunity_DynaRep " \
						+hns.add_join_table(filters.filt_repo_choice)+ f" \
						where 1=1 "+ where_date+ where_other + hns.set_preset_filters(filters.filt_repo_choice,report_name)+ \
							hns.add_custom_filters(report_name,filters)		
						
	sql_report_data=sql_report_data


	if mfilt_repo_type ==  "Date Wise" :        
		sql_data = sql_report_data +' order by transaction_date'

	#frappe.msgprint(msg=f" {sql_report_data} ",title='debug ' )
	det_report_data = frappe.db.sql(sql_data, as_dict=True);





	report_data = det_report_data
	col_string = []
	col_string = hns.set_df_column("opportunity_from","Opp. Source","Data",'left',150)
	col_string = col_string+hns.set_df_column("opportunity_type","Opp. Type","Data",'left',150)
	col_string = col_string+hns.set_df_column("party_name","Opp Id","Data",'left',150)
	col_string = col_string+hns.set_df_column("sales_stage","Sales Stage","Data",'left',150)
	col_string = col_string+hns.set_df_column("expected_closing","Expected Closing","Data",'left',150)
	col_string = col_string+hns.set_df_column("status","Status","Data",'left',100)
	col_string = col_string+hns.set_df_column("opportunity_owner","Opportunity Owner","Data",'left',100)
	col_string = col_string+hns.set_df_column("probability","Probability","Data",'left',100)
	col_string = col_string+hns.set_df_column("no_of_employees","Employees No.","Data",'left',150)
	col_string = col_string+hns.set_df_column("industry","Industry","Data",'left',150)
	col_string = col_string+hns.set_df_column("city","City","Data",'left',150)
	col_string = col_string+hns.set_df_column("annual_revenue","Revenue","Data",'right',100)
	col_string = col_string+hns.set_df_column("market_segment","Market Segment","Data",'left',150)
	col_string = col_string+hns.set_df_column("state","State","Data",'left',150)
	col_string = col_string+hns.set_df_column("website","website","Data",'left',150)
	col_string = col_string+hns.set_df_column("country","Country","Data",'left',150)
	col_string = col_string+hns.set_df_column("territory","territory","Data",'left',150)
	col_string = col_string+hns.set_df_column("currency","Currency","Data",'left',150)
	col_string = col_string+hns.set_df_column("opportunity_amount","Opp.Amount","Data",'left',150)
	col_string = col_string+hns.set_df_column("company","Company","Data",'left',150)
	col_string = col_string+hns.set_df_column("transaction_date","Tran.Date","Data",'left',150)
	col_string = col_string+hns.set_df_column("contact_person","Contact Person","Data",'left',150)
	col_string = col_string+hns.set_df_column("contact_email","Contact Email","Data",'left',150)
	col_string = col_string+hns.set_df_column("whatsapp","Whatsapp","Data",'left',150)
	col_string = col_string+hns.set_df_column("contact_mobile","Contact Mobile","Data",'left',150)
	col_string = col_string+hns.set_df_column("phone","phone","Data",'left',150)
	col_string = col_string+hns.set_df_column("phone_ext","Phone Ext","Data",'left',150)
	col_string = col_string+hns.set_df_column("item_code","Item Code","Data",'left',150)
	col_string = col_string+hns.set_df_column("item_name","Item Name","Data",'left',150)
	col_string = col_string+hns.set_df_column("uom","UOM","Data",'left',150)
	col_string = col_string+hns.set_df_column("qty","Qty","Data",'left',150)
	col_string = col_string+hns.set_df_column("rate","Rate","Data",'left',150)
	col_string = col_string+hns.set_df_column("amount","Amount","Data",'left',150)
	col_string = col_string+hns.set_df_column("total","Total","Data",'left',150)

	###col_string = col_string+hns.set_df_column("notes_html","Remark","Data",'left',150)

	#col_string =col_string+hns.set_df_column("is_stock_item","Is Stock","Data",'left',150,0,'',1,'1','1')
		
	hns.show_report_query(report_name,sql_data) 

	result  = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
	return result
