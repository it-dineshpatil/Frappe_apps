import frappe
from frappe import _, qb
from frappe.utils import cint
from frappe.query_builder import Criterion
from frappe.query_builder.functions import Abs, Sum
from erpnext.accounts.doctype.tax_withholding_category import tax_withholding_category
from erpnext.accounts.doctype.tax_withholding_category.tax_withholding_category import (
    is_valid_certificate, 
    get_lower_deduction_amount, 
    get_advance_adjusted_in_invoice, 
    get_invoice_total_without_tcs
)

def hns_get_tax_row_for_tds(tax_details, tax_amount):
	tax_doc = frappe.db.get_value("Tax Withholding Category",{"name":tax_details.tax_withholding_category},["custom_add_deduct_tax", "custom_calculation_type"], as_dict=1)
	if tax_doc.custom_add_deduct_tax == "Add":
		add_deduct_tax = "Add"
	else:
		add_deduct_tax = "Deduct"

	final_data = {
		"category": "Total",
		"tax_amount": tax_amount,
		"add_deduct_tax": add_deduct_tax,
		"description": tax_details.description,
		"account_head": tax_details.account_head,
	}

	if not tax_doc.custom_calculation_type or tax_doc.custom_calculation_type == "Actual":
		final_data["charge_type"] = "Actual"
	else:
		final_data["charge_type"] = tax_doc.custom_calculation_type
		final_data['rate'] = tax_details.rate if tax_details.rate else 0

	return final_data

tax_withholding_category.get_tax_row_for_tds = hns_get_tax_row_for_tds

def hns_get_tds_amount(ldc, parties, inv, tax_details, voucher_wise_amount):
	filters = {
		"company": inv.company,
		"supplier": ["in", parties],
		"posting_date": ["between", (tax_details.from_date, tax_details.to_date)],
		"is_opening": "No",
		"docstatus": 1,
		"custom_tds_amount": [">", 0]
	}
	tds_pay_dict = dict(frappe.db.get_all("Purchase Invoice",filters=filters,fields=["name","custom_tds_amount"],as_list=1))
	tds_amount = 0
	tax_withholding_net_total = 0
	vouchers = []
	if voucher_wise_amount:
		for record in voucher_wise_amount:
			if not tds_pay_dict.get(record.voucher_name):
				vouchers.append(record.voucher_name)
			vouchers.append(record.voucher_name)
	invoice_filters = {"name": ("in", vouchers), "docstatus": 1, "apply_tds": 1,"company": inv.company}

	## for TDS to be deducted on advances
	payment_entry_filters = {
		"party_type": "Supplier",
		"party": ("in", parties),
		"docstatus": 1,
		"apply_tax_withholding_amount": 1,
		"unallocated_amount": (">", 0),
		"posting_date": ["between", (tax_details.from_date, tax_details.to_date)],
		"tax_withholding_category": tax_details.get("tax_withholding_category"),
		"company": inv.company,
	}

	field = "sum(tax_withholding_net_total)"

	if cint(tax_details.consider_party_ledger_amount):
		invoice_filters.pop("apply_tds", None)
		field = "sum(grand_total)"

		payment_entry_filters.pop("apply_tax_withholding_amount", None)
		payment_entry_filters.pop("tax_withholding_category", None)

	# Modified Code 07-09-2024 : This code is for Not Including Previous Invoice Amount while TCS in Purchase Invoice
	supp_credit_amt = 0
	if "tcs" not in tax_details.get("tax_withholding_category").replace('.', '').lower():
		supp_credit_amt = frappe.db.get_value("Purchase Invoice", invoice_filters, field) or 0.0
	# Code End

	supp_jv_credit_amt = (
		frappe.db.get_value(
			"Journal Entry Account",
			{
				"parent": ("in", vouchers),
				"docstatus": 1,
				"party": ("in", parties),
				"reference_type": ("!=", "Purchase Invoice"),
			},
			"sum(credit_in_account_currency - debit_in_account_currency)",
		)
		or 0.0
	)

	# Get Amount via payment entry
	payment_entry_amounts = frappe.db.get_all(
		"Payment Entry",
		filters=payment_entry_filters,
		fields=["sum(unallocated_amount) as amount", "payment_type"],
		group_by="payment_type",
	)
	print("Line no 106 : ", inv.tax_withholding_net_total)
	supp_credit_amt += supp_jv_credit_amt
	if inv.tax_withholding_net_total:
		supp_credit_amt += inv.tax_withholding_net_total

	for type in payment_entry_amounts:
		if type.payment_type == "Pay":
			supp_credit_amt += type.amount
		else:
			supp_credit_amt -= type.amount

	threshold = tax_details.get("threshold", 0)
	print("line 110",threshold)
	cumulative_threshold = tax_details.get("cumulative_threshold", 0)
	print("line 112",cumulative_threshold)
	if inv.tax_withholding_net_total:
		if inv.doctype != "Payment Entry":
				tax_withholding_net_total = inv.base_tax_withholding_net_total
				print("line 115",tax_withholding_net_total)
		else:
			tax_withholding_net_total = inv.tax_withholding_net_total

	if (threshold and tax_withholding_net_total >= threshold) or (
		cumulative_threshold and supp_credit_amt >= cumulative_threshold
	):
		if (cumulative_threshold and supp_credit_amt >= cumulative_threshold) and cint(
			tax_details.tax_on_excess_amount
		):
			# Get net total again as TDS is calculated on net total
			# Grand is used to just check for threshold breach
			net_total = (
				frappe.db.get_value("Purchase Invoice", invoice_filters, "sum(tax_withholding_net_total)")
				or 0.0
			)
			print("line 132",net_total)
			# net_total += inv.tax_withholding_net_total
			print("line 134",net_total)
			print("line 135",tax_withholding_net_total)
			print("line 136",cumulative_threshold)
			supp_credit_amt = net_total + tax_withholding_net_total - cumulative_threshold
			print("line 137",supp_credit_amt)

		if ldc and is_valid_certificate(ldc, inv.get("posting_date") or inv.get("transaction_date"), 0):
			tds_amount = get_lower_deduction_amount(
				supp_credit_amt, 0, ldc.certificate_limit, ldc.rate, tax_details
			)
		else:
			tds_amount = supp_credit_amt * tax_details.rate / 100 if supp_credit_amt > 0 else 0
	# frappe.log_error("155",f"{tds_amount}")
	return tds_amount

######### Nisha : 13-05-2025 : Calculate Hns TDS Amount with Standard Code ###############
def hns_get_deducted_tax(taxable_vouchers, tax_details):
	# check if TDS / TCS account is already charged on taxable vouchers
	filters = {
		"is_cancelled": 0,
		"credit": [">", 0],
		"posting_date": ["between", (tax_details.from_date, tax_details.to_date)],
		"account": tax_details.account_head,
		"voucher_no": ["in", taxable_vouchers],
	}
	field = "credit"

	entries = frappe.db.get_all("GL Entry", filters, pluck=field)
	# print("Line no 154 : ", entries)
	tds_filters = {
		"docstatus": 1,
		"custom_tds_amount": [">", 0],
		"posting_date": ["between", (tax_details.from_date, tax_details.to_date)],
		"name": ["in", taxable_vouchers],
		"is_opening": "No",
	}
	tds_field = "custom_tds_amount"
	tds_entries = frappe.db.get_all("Purchase Invoice", tds_filters, pluck=tds_field)
	entries += tds_entries
	# print("Line no 165 : ", tds_entries)
	# print("Line No 166 : ", entries)
	return sum(entries)
######### Nisha : 13-05-2025 : Calculate Hns TDS Amount with Standard Code ###############


##### Nisha : 28-07-2025 : Return Time avoid TDS Calculation #####
def hns_get_tcs_amount(parties, inv, tax_details, vouchers, adv_vouchers):
	tcs_amount = 0
	
	##### Nisha #####
	if inv.is_return == 1:
		return tcs_amount
	##### Nisha #####
 
	ple = qb.DocType("Payment Ledger Entry")

	# sum of debit entries made from sales invoices
	invoiced_amt = (
		frappe.db.get_value(
			"GL Entry",
			{
				"is_cancelled": 0,
				"party_type": "Customer",
				"party": ["in", parties],
				"company": inv.company,
				"voucher_no": ["in", vouchers],
			},
			"sum(debit)",
		)
		or 0.0
	)

	# sum of credit entries made from PE / JV with unset 'against voucher'

	conditions = []
	conditions.append(ple.amount.lt(0))
	conditions.append(ple.delinked == 0)
	conditions.append(ple.party_type == "Customer")
	conditions.append(ple.party.isin(parties))
	conditions.append(ple.voucher_no == ple.against_voucher_no)
	conditions.append(ple.company == inv.company)
	conditions.append(ple.posting_date[tax_details.from_date : tax_details.to_date])

	advance_amt = (
		qb.from_(ple).select(Abs(Sum(ple.amount))).where(Criterion.all(conditions)).run()[0][0] or 0.0
	)

	# sum of credit entries made from sales invoice
	credit_note_amt = sum(
		frappe.db.get_all(
			"GL Entry",
			{
				"is_cancelled": 0,
				"credit": [">", 0],
				"party_type": "Customer",
				"party": ["in", parties],
				"posting_date": ["between", (tax_details.from_date, tax_details.to_date)],
				"company": inv.company,
				"voucher_type": "Sales Invoice",
			},
			pluck="credit",
		)
	)

	cumulative_threshold = tax_details.get("cumulative_threshold", 0)
	advance_adjusted = get_advance_adjusted_in_invoice(inv)

	current_invoice_total = get_invoice_total_without_tcs(inv, tax_details)
	total_invoiced_amt = (
		current_invoice_total + invoiced_amt + advance_amt - credit_note_amt - advance_adjusted
	)

	if cumulative_threshold and total_invoiced_amt >= cumulative_threshold:
		chargeable_amt = total_invoiced_amt - cumulative_threshold
		tcs_amount = chargeable_amt * tax_details.rate / 100 if chargeable_amt > 0 else 0

	return tcs_amount
##### Nisha : 28-07-2025 : Return Time avoid TDS Calculation End #####

tax_withholding_category.get_tds_amount = hns_get_tds_amount
tax_withholding_category.get_deducted_tax = hns_get_deducted_tax
tax_withholding_category.get_tcs_amount = hns_get_tcs_amount