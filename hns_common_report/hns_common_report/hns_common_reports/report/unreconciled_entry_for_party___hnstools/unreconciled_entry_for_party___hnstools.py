# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt

# import frappe
#----------------------------
# ver 09 may 26
# implemented
#============================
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

	mreport_name = 'Unreconciled Entry For Party - HnsTools'
	report_name = mreport_name
	report_columns = None
	report_data = None
	report_header = 'Unreconciled Entry For Party - HnsTools'
	chart = None
	report_card_summary = None


	mfilt_company = '' if filters.company == None else filters.company

	where_company_si = f" and si.company = '{mfilt_company}' " if mfilt_company else ""
	where_company_pi = f" and pi.company = '{mfilt_company}' " if mfilt_company else ""
	where_company_pe = f" and pe.company = '{mfilt_company}' " if mfilt_company else ""
	where_company_t2 = f" and t2.company = '{mfilt_company}' " if mfilt_company else ""
	where_company_je = f" and je.company = '{mfilt_company}' " if mfilt_company else ""


	mfilt_fdat = '' if filters.filt_from_date == None else filters.filt_from_date
	mfilt_tdat = '' if filters.filt_to_date == None else filters.filt_to_date

	where_date_si = f" and si.posting_date between '{mfilt_fdat}' and '{mfilt_tdat}' " if mfilt_fdat and mfilt_tdat else ""
	where_date_pi = f" and pi.posting_date between '{mfilt_fdat}' and '{mfilt_tdat}' " if mfilt_fdat and mfilt_tdat else ""
	where_date_pe = f" and pe.posting_date between '{mfilt_fdat}' and '{mfilt_tdat}' " if mfilt_fdat and mfilt_tdat else ""
	where_date_t2 = f" and je.posting_date between '{mfilt_fdat}' and '{mfilt_tdat}' " if mfilt_fdat and mfilt_tdat else ""
	where_date_je = f" and t2.posting_date between '{mfilt_fdat}' and '{mfilt_tdat}' " if mfilt_fdat and mfilt_tdat else ""

	mfilt_customer = '' if filters.filt_customer == None else filters.filt_customer
	mfilt_customer = ", ".join([f"'{code}'" for code in mfilt_customer])
	where_customer_si = f" and si.customer IN ({mfilt_customer}) " if mfilt_customer else ""
	where_customer_pe = f" and pe.party IN ({mfilt_customer}) " if mfilt_customer else ""
	where_customer_je = f" and t1.party IN ({mfilt_customer}) " if mfilt_customer else ""


	mfilt_supplier = '' if filters.filt_supplier == None else filters.filt_supplier
	mfilt_supplier = ", ".join([f"'{code}'" for code in mfilt_supplier])
	where_supplier_pi = f" and pi.supplier IN ({mfilt_supplier}) " if mfilt_supplier else ""
	where_supplier_pe = f" and pe.party IN ({mfilt_supplier}) " if mfilt_supplier else ""
	where_supplier_je = f" and jea.party IN ({mfilt_supplier}) " if mfilt_supplier else ""


	mfilt_repo_choice = '' if filters.filt_repo_choice == None else filters.filt_repo_choice

	if filters.filt_repo_choice == None or filters.filt_repo_choice == '' :
		frappe.throw(
			msg=f" Somthing Missing... : Please select Report Choice...!!! ",
			title='<b>Warning...???</b>'
		)



	if mfilt_repo_choice == "Customer Report":

		sql = f"""
		SELECT
			ENTRY_NO,
			PARTY_CODE,
			PARTY_NAME,
			UNRECONCILE_AMOUNT,
			COMPANY,
			voucher_type
		FROM (
			SELECT
				si.name AS ENTRY_NO,
				si.customer AS PARTY_CODE,
				si.customer_name AS PARTY_NAME,
				si.outstanding_amount AS UNRECONCILE_AMOUNT,
				si.company AS COMPANY,
				'Sales Invoice' AS voucher_type
				{hns.set_additional_fields(filters.filt_repo_choice,report_name)}
			FROM `tabSales Invoice` AS si
				{hns.add_join_table(filters.filt_repo_choice,report_name)}
			WHERE si.custom_hns_sub_transaction_mode IN ('Credit Note','Return')
			AND si.outstanding_amount < 0
			AND si.docstatus = 1
			{where_company_si}
			{where_date_si}
			{where_customer_si}
			UNION ALL
			SELECT
				pe.name AS ENTRY_NO,
				pe.party AS PARTY_CODE,
				pe.party_name AS PARTY_NAME,
				pe.unallocated_amount AS UNRECONCILE_AMOUNT,
				pe.company AS COMPANY,
				'Payment Entry' AS voucher_type
				{hns.set_additional_fields(filters.filt_repo_choice,report_name)}
			FROM `tabPayment Entry` AS pe
				{hns.add_join_table(filters.filt_repo_choice,report_name)}
			WHERE pe.unallocated_amount > 0
			AND pe.docstatus = 1
			AND pe.payment_type = 'Receive'
			AND pe.party_type = 'Customer'
			{where_company_pe}
			{where_date_pe}
			{where_customer_pe}
			UNION ALL
			SELECT
				t1.parent AS ENTRY_NO,
				t1.party AS PARTY_CODE,
				t4.customer_name AS PARTY_NAME,
				t1.credit_in_account_currency AS UNRECONCILE_AMOUNT,
				t2.company AS COMPANY,
				'Journal Entry' AS voucher_type
				{hns.set_additional_fields(filters.filt_repo_choice,report_name)}
			FROM `tabJournal Entry Account` AS t1
			LEFT JOIN `tabJournal Entry` AS t2
				ON t2.name = t1.parent
			LEFT JOIN `tabPayment Ledger Entry` AS t3
				ON t3.voucher_no = t1.parent AND t3.against_voucher_no=t1.parent
			LEFT JOIN `tabCustomer` AS t4
				ON t4.name = t1.party
				{hns.add_join_table(filters.filt_repo_choice,report_name)}
			WHERE t1.reference_name IS NULL
			AND t1.reference_type IS NULL
			AND t1.party_type = 'Customer'
			AND t1.credit_in_account_currency > 0
			AND t1.docstatus = 1
			AND t2.is_system_generated = 0
			AND t3.amount < 0
			{where_company_t2}
			{where_date_je}
			{where_customer_je}
		) a
		ORDER BY COMPANY, PARTY_CODE
		"""


	if mfilt_repo_choice == "Supplier Report":

		sql = f"""
		SELECT
			ENTRY_NO,
			PARTY_CODE,
			PARTY_NAME,
			UNRECONCILE_AMOUNT,
			COMPANY,
			voucher_type
		FROM (
			SELECT
				pi.name AS ENTRY_NO,
				pi.supplier AS PARTY_CODE,
				pi.supplier_name AS PARTY_NAME,
				pi.outstanding_amount AS UNRECONCILE_AMOUNT,
				pi.company AS COMPANY,
				'Purchase Invoice' AS voucher_type
				{hns.set_additional_fields(filters.filt_repo_choice,report_name)}
			FROM `tabPurchase Invoice` AS pi
				{hns.add_join_table(filters.filt_repo_choice,report_name)}
			WHERE pi.custom_hns_sub_transaction_mode IN ('Return','Debit Note')
			AND pi.outstanding_amount < 0
			AND pi.docstatus = 1
			{where_company_pi}
			{where_date_pi}
			{where_supplier_pi}
			UNION ALL
			SELECT
				pe.name AS ENTRY_NO,
				pe.party AS PARTY_CODE,
				pe.party_name AS PARTY_NAME,
				pe.unallocated_amount AS UNRECONCILE_AMOUNT,
				pe.company AS COMPANY,
				'Payment Entry' AS voucher_type
				{hns.set_additional_fields(filters.filt_repo_choice,report_name)}
			FROM `tabPayment Entry` AS pe
				{hns.add_join_table(filters.filt_repo_choice,report_name)}
			WHERE pe.unallocated_amount > 0
			AND pe.docstatus = 1
			AND pe.payment_type = 'Pay'
			AND pe.party_type = 'Supplier'
			{where_company_pe}
			{where_date_pe}
			{where_supplier_pe}
			UNION ALL
			SELECT
				jea.parent AS ENTRY_NO,
				jea.party AS PARTY_CODE,
				sp.supplier_name AS PARTY_NAME,
				jea.debit_in_account_currency AS UNRECONCILE_AMOUNT,
				je.company AS COMPANY,
				'Journal Entry' AS voucher_type
				{hns.set_additional_fields(filters.filt_repo_choice,report_name)}
			FROM `tabJournal Entry Account` AS jea
			LEFT JOIN `tabJournal Entry` AS je
				ON je.name = jea.parent
			LEFT JOIN `tabPayment Ledger Entry` AS ple
				ON ple.voucher_no = jea.parent
			LEFT JOIN `tabSupplier` AS sp
				ON sp.name = jea.party
				{hns.add_join_table(filters.filt_repo_choice,report_name)}
			WHERE jea.reference_name IS NULL
			AND jea.reference_type IS NULL
			AND jea.party_type = 'Supplier'
			AND jea.debit_in_account_currency > 0
			AND je.docstatus = 1
			AND je.is_system_generated = 0
			AND ple.amount < 0
			{where_company_je}
			{where_date_t2}
			{where_supplier_je}
		) a
		ORDER BY COMPANY, PARTY_CODE
		"""




	report_data = frappe.db.sql(sql, as_dict=True)


	col_string = []

	col_string = hns.set_df_column("ENTRY_NO","Entry No","Dynamic Link",'left',180,0,"voucher_type")
	col_string = col_string + hns.set_df_column("voucher_type","Voucher Type","Data",'left',140)
	col_string = col_string + hns.set_df_column("PARTY_CODE","Party Code","Data",'left',180)
	col_string = col_string + hns.set_df_column("PARTY_NAME","Party Name","Data",'left',220)
	col_string = col_string + hns.set_df_column("UNRECONCILE_AMOUNT","Unreconcile Amount","Currency",'right',180,2)
	col_string = col_string + hns.set_df_column("COMPANY","Company","Link",'left',180,0,"Company")



	result = hns.gen_report(report_data,report_name,filters.filt_repo_choice,col_string)

	data = result    
	
	return  data
