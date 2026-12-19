# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
#==========================================
# Company field is not STANDARD field for doctype Batch so disabled here.
# ver 15 Apr 26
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
	report_header = frappe.form_dict.report_name
	mreport_name = 'Batch Number Missing List - HnsTools'
	report_name = mreport_name
	chart = None
	report_card_summary = None

	#mfilt_company = '' if filters.filt_company == None else filters.filt_company
	#mfilt_company = ", ".join([f'"{code}"' for code in mfilt_company])
	#where_company = f" and a.company in ({mfilt_company}) "  if mfilt_company else ""
	where_company = ""

	mfdat = '' if filters.from_date == None else filters.from_date
	mtdat = '' if filters.to_date == None else filters.to_date

	mnumber_length = 5 if filters.number_length == None else filters.number_length

	###frappe.msgprint(msg=f" chk-000:  {mdoctype_1_fields+mdoctype_2_fields+mfrom+mdoctype_linkfield+ mwhere_condition}      ",title='Debug !!! ' )

	sql = f" SELECT \
					a.name AS main_batch, \
					b.name AS missing_batch, \
					nb.next_batch AS test, \
					lb.last_batch \
				FROM tabBatch a \
				\
				JOIN ( \
					SELECT  \
						name, \
						CONCAT( \
							LEFT(name, LENGTH(name) - {mnumber_length}), \
							LPAD(CAST(RIGHT(name, {mnumber_length}) AS UNSIGNED) + 1, {mnumber_length}, '0') \
						) AS next_batch \
					FROM tabBatch \
				) nb ON nb.name = a.name \
				\
				JOIN ( \
					SELECT \
						LEFT(name, length(name)-{mnumber_length}) AS prefix, \
						MAX(name) AS last_batch \
					FROM tabBatch \
					GROUP BY LEFT(name, length(name)-{mnumber_length}) \
				) lb ON lb.prefix = LEFT(a.name, length(a.name)-{mnumber_length}) \
				\
				LEFT JOIN tabBatch b ON b.name = nb.next_batch \
				WHERE \
					a.manufacturing_date BETWEEN '{mfdat}' AND '{mtdat}' \
					AND b.name IS NULL \
					AND lb.last_batch <> a.name " + where_company + f" \
				ORDER BY main_batch, missing_batch " 
	###    frappe.msgprint(msg=f" chk-000:  {sql}      ",title='Debug !!! ' )
	det_report_data = frappe.db.sql(sql, as_dict=True);
	###frappe.msgprint(msg=f" chk-000:  {det_report_data}      ",title='Debug !!! ' )

	hns.show_report_query(report_name,sql)

	report_data = det_report_data


	col_string = []
	col_string = col_string+hns.set_df_column("main_batch","Available Batch No.","Data",'left',150)
	col_string = col_string+hns.set_df_column("missing_batch","Missing Next Batch No.","Data",'left',150)
	col_string = col_string+hns.set_df_column("last_batch","Last Batch No.","Data",'left',150)

	#result = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)
	###data = result[0],result[1]


	data = col_string,report_data	
	return  data
