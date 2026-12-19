import frappe
import erpnext
from frappe import _, msgprint
from frappe.utils import flt, fmt_money, getdate, get_link_to_form
from erpnext.accounts.doctype.bank_clearance.bank_clearance import (
	BankClearance as _BankClearance,
)

class BankClearance(_BankClearance):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from erpnext.accounts.doctype.bank_clearance_detail.bank_clearance_detail import BankClearanceDetail
		from frappe.types import DF

		account: DF.Link
		account_currency: DF.Link | None
		bank_account: DF.Link | None
		from_date: DF.Date
		hns_balance: DF.Currency
		hns_credit: DF.Currency
		hns_debit: DF.Currency
		hns_opening: DF.Currency
		include_pos_transactions: DF.Check
		include_reconciled_entries: DF.Check
		ledger_bal: DF.Currency
		payment_entries: DF.Table[BankClearanceDetail]
		to_date: DF.Date
	# end: auto-generated types 

	@frappe.whitelist()
	def get_payment_entries(self):
		if not (self.from_date and self.to_date):
			frappe.throw(_("From Date and To Date are Mandatory"))

		if not self.account:
			frappe.throw(_("Account is mandatory to get payment entries"))

		entries = []

		# get entries from all the apps
		for method_name in frappe.get_hooks("get_payment_entries_for_bank_clearance"):
			entries += (
				frappe.get_attr(method_name)(
					self.from_date,
					self.to_date,
					self.account,
					self.bank_account,
					self.include_reconciled_entries,
					self.include_pos_transactions,
				)
				or []
			)

		entries = sorted(
			entries,
			key=lambda k: getdate(k["posting_date"]),
		)

		self.set("payment_entries", [])
		default_currency = erpnext.get_default_currency()

		for d in entries:
			party_name = ''
			if d.payment_document == 'Payment Entry':
				party_name = frappe.db.get_value("Payment Entry",d.payment_entry,"party_name")
				d["custom_against_account_name"] = party_name
			elif d.payment_document == 'Journal Entry':
				if frappe.db.exists("Supplier",d.against_account):
					party_name = frappe.db.get_value("Supplier",d.against_account,"supplier_name")
				elif frappe.db.exists("Customer",d.against_account):
					party_name = frappe.db.get_value("Customer",d.against_account,"customer_name")
				elif frappe.db.exists("Employee",d.against_account):
					party_name = frappe.db.get_value("Employee",d.against_account,"employee_name")
				d["custom_against_account_name"] = party_name

			row = self.append("payment_entries", {})

			amount = flt(d.get("debit", 0)) - flt(d.get("credit", 0))
			

			if not d.get("account_currency"):
				d.account_currency = default_currency

			formatted_amount = fmt_money(abs(amount), 2, d.account_currency)
			if amount>0	:
				d.custom_debit=abs(amount)
			else:
				d.custom_credit=abs(amount)
			d.amount = formatted_amount + " " + (_("Dr") if amount > 0 else _("Cr"))
			d.posting_date = getdate(d.posting_date)			
			d.pop("credit")
			d.pop("debit")
			d.pop("account_currency")
			row.update(d)

	@frappe.whitelist()
	def update_clearance_date(self):
		clearance_date_updated = False
		for d in self.get("payment_entries"):
			if d.clearance_date:
				if not d.payment_document:
					frappe.throw(_("Row #{0}: Payment document is required to complete the transaction"))

				if d.cheque_date and getdate(d.clearance_date) < getdate(d.cheque_date):
					frappe.throw(
						_("Row #{0}: For {1} Clearance date {2} cannot be before Cheque Date {3}").format(
							d.idx,
							get_link_to_form(d.payment_document, d.payment_entry),
							d.clearance_date,
							d.cheque_date,
						)
					)

			if d.clearance_date or self.include_reconciled_entries:
				if not d.clearance_date:
					d.clearance_date = None

				if d.payment_document == "Sales Invoice":
					frappe.db.set_value(
						"Sales Invoice Payment",
						{"parent": d.payment_entry, "account": self.get("account"), "amount": [">", 0]},
						"clearance_date",
						d.clearance_date,
					)

				else:
					# using db_set to trigger notification
					frappe.db.set_value(
						d.payment_document, d.payment_entry, "clearance_date", d.clearance_date
					)

				gl_entries = frappe.get_all(
					"GL Entry",
					filters={
						"voucher_type": d.payment_document,
						"voucher_no": d.payment_entry,
						# No account filter — update both bank and party legs
					},
					pluck="name",
				)

				if "textile_process" in frappe.get_installed_apps():
					for gl_entry in gl_entries:
						frappe.db.set_value("GL Entry", gl_entry, "custom_clearance_date", d.clearance_date)

				clearance_date_updated = True

		if clearance_date_updated:
			self.get_payment_entries()
			msgprint(_("Clearance Date updated."))
		else:
			msgprint(_("Clearance Date not mentioned."))