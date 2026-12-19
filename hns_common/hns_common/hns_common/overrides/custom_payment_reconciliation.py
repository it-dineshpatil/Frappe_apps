import frappe
import erpnext
from frappe import _, msgprint
from frappe.utils import flt, fmt_money, getdate,get_link_to_form
from erpnext.accounts.doctype.payment_reconciliation.payment_reconciliation import (
	PaymentReconciliation as _PaymentReconciliation
)
from erpnext.accounts.doctype.process_payment_reconciliation.process_payment_reconciliation import (
	is_any_doc_running,
)
class PaymentReconciliation(_PaymentReconciliation):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from erpnext.accounts.doctype.payment_reconciliation_allocation.payment_reconciliation_allocation import PaymentReconciliationAllocation
		from erpnext.accounts.doctype.payment_reconciliation_invoice.payment_reconciliation_invoice import PaymentReconciliationInvoice
		from erpnext.accounts.doctype.payment_reconciliation_payment.payment_reconciliation_payment import PaymentReconciliationPayment
		from frappe.types import DF

		allocation: DF.Table[PaymentReconciliationAllocation]
		bank_cash_account: DF.Link | None
		company: DF.Link
		cost_center: DF.Link | None
		default_advance_account: DF.Link | None
		from_invoice_date: DF.Date | None
		from_payment_date: DF.Date | None
		invoice_limit: DF.Int
		invoice_name: DF.Data | None
		invoices: DF.Table[PaymentReconciliationInvoice]
		maximum_invoice_amount: DF.Currency
		maximum_payment_amount: DF.Currency
		minimum_invoice_amount: DF.Currency
		minimum_payment_amount: DF.Currency
		party: DF.DynamicLink
		party_type: DF.Link
		payment_limit: DF.Int
		payment_name: DF.Data | None
		payments: DF.Table[PaymentReconciliationPayment]
		posting_date: DF.Date | None
		project: DF.Link | None
		receivable_payable_account: DF.Link
		to_invoice_date: DF.Date | None
		to_payment_date: DF.Date | None
	# end: auto-generated types
 
	@frappe.whitelist()
	def reconcile(self):

		if frappe.db.get_single_value("Accounts Settings", "auto_reconcile_payments"):
			running_doc = is_any_doc_running(
				dict(
					company=self.company,
					party_type=self.party_type,
					party=self.party,
					receivable_payable_account=self.receivable_payable_account,
				)
			)

			if running_doc:
				frappe.throw(
					_(
						"A Reconciliation Job {0} is running for the same filters. Cannot reconcile now"
					).format(get_link_to_form("Auto Reconcile", running_doc))
				)
				return

		self.validate_allocation()		
		self.reconcile_allocations()		
		# msgprint(_("Successfully Reconciled"))

		self.get_unreconciled_entries()

	def add_invoice_entries(self, non_reconciled_invoices):

		# Populate 'invoices' with JVs and Invoices to reconcile against
		self.set("invoices", [])
		for entry in non_reconciled_invoices:			
			inv = self.append("invoices", {})
			inv.invoice_type = entry.get("voucher_type")
			inv.invoice_number = entry.get("voucher_no")
			inv.invoice_date = entry.get("posting_date")
			inv.amount = flt(entry.get("invoice_amount"))
			inv.currency = entry.get("currency")
			inv.outstanding_amount = flt(entry.get("outstanding_amount"))
			if "fnf" in frappe.get_installed_apps():
				online_order_no = frappe.get_cached_value("Sales Invoice", entry.get("voucher_no"), "online_orderno")
				if online_order_no:
					inv.online_orderno = online_order_no

			voucher_type=entry.get("voucher_type")
			reference_no=""
			match voucher_type:
				case "Purchase Invoice":
					reference_no=frappe.db.get_value("Purchase Invoice",entry.get("voucher_no"),"bill_no")					
				case "Journal Entry":
					reference_no=frappe.db.get_value("Journal Entry",entry.get("voucher_no"),"cheque_no")	
			
			if reference_no:				
				inv.custom_reference_no=reference_no
				
	def add_payment_entries(self, non_reconciled_payments):
		self.set("payments", [])

		for payment in non_reconciled_payments:
			row = self.append("payments", {})
			row.update(payment)

		for i in self.payments:			
			reference_no=""
			match i.reference_type:
				case "Payment Entry":
					reference_no=frappe.db.get_value("Payment Entry",i.reference_name,"reference_no")
				case "Purchase Invoice":
					reference_no=frappe.db.get_value("Purchase Invoice",i.reference_name,"bill_no")
				case "Journal Entry":
					reference_no=frappe.db.get_value("Journal Entry",i.reference_name,"cheque_no")
					
			if reference_no:
				i.db_set("custom_reference_no",reference_no)