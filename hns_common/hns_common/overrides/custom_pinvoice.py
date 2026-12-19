import frappe
from frappe import _
from frappe.utils import cint, flt
from erpnext.accounts.doctype.purchase_invoice.purchase_invoice import (
	PurchaseInvoice as _PurchaseInvoice,
)
from erpnext.accounts.doctype.tax_withholding_category.tax_withholding_category import (
	get_party_tax_withholding_details,
)
from frappe.boot import get_bootinfo

class PurchaseInvoice(_PurchaseInvoice):
	def validate_with_previous_doc(self):
		bootinfo = get_bootinfo()
		if bootinfo['Doctype~Purchase Order~Supplier_validation'] == 'True':
			ref = {
				"Purchase Order": {
					"ref_dn_field": "purchase_order",
					"compare_fields": [["custom_hns_party_group", "="], ["company", "="], ["currency", "="]],
				},
				"Purchase Order Item": {
					"ref_dn_field": "po_detail",
					"compare_fields": [["project", "="], ["item_code", "="], ["uom", "="]],
					"is_child_table": True,
					"allow_duplicate_prev_row_id": True,
				},
				"Purchase Receipt": {
					"ref_dn_field": "purchase_receipt",
					"compare_fields": [["custom_hns_party_group", "="], ["company", "="], ["currency", "="]],
				},
				"Purchase Receipt Item": {
					"ref_dn_field": "pr_detail",
					"compare_fields": [["project", "="], ["item_code", "="], ["uom", "="]],
					"is_child_table": True,
				},
			}
		else:
			ref = {
				"Purchase Order": {
					"ref_dn_field": "purchase_order",
					"compare_fields": [["supplier", "="], ["company", "="], ["currency", "="]],
				},
				"Purchase Order Item": {
					"ref_dn_field": "po_detail",
					"compare_fields": [["project", "="], ["item_code", "="], ["uom", "="]],
					"is_child_table": True,
					"allow_duplicate_prev_row_id": True,
				},
				"Purchase Receipt": {
					"ref_dn_field": "purchase_receipt",
					"compare_fields": [["supplier", "="], ["company", "="], ["currency", "="]],
				},
				"Purchase Receipt Item": {
					"ref_dn_field": "pr_detail",
					"compare_fields": [["project", "="], ["item_code", "="], ["uom", "="]],
					"is_child_table": True,
				},
			}
		self.exclude_fields = ["conversion_factor", "uom"] if self.get("is_return") else []

		for key, val in ref.items():
			is_child = val.get("is_child_table")
			ref_doc = {}
			item_ref_dn = []
			for d in self.get_all_children(self.doctype + " Item"):
				ref_dn = d.get(val["ref_dn_field"])
				if ref_dn:
					if is_child:
						self.compare_values({key: [ref_dn]}, val["compare_fields"], d)
						if ref_dn not in item_ref_dn:
							item_ref_dn.append(ref_dn)
						elif not val.get("allow_duplicate_prev_row_id"):
							frappe.throw(_("Duplicate row {0} with same {1}").format(d.idx, key))
					elif ref_dn:
						ref_doc.setdefault(key, [])
						if ref_dn not in ref_doc[key]:
							ref_doc[key].append(ref_dn)
			if ref_doc:
				self.compare_values(ref_doc, val["compare_fields"])
				
		if (
			cint(frappe.db.get_single_value("Buying Settings", "maintain_same_rate"))
			and not self.is_return
			and not self.is_internal_supplier
		):
			ref_details=[
				["Purchase Order", "purchase_order", "po_detail"],
				["Purchase Receipt", "purchase_receipt", "pr_detail"],
				]
			if self.get("is_internal_supplier"):
				return
			
			buying_doctypes = ["Purchase Order", "Purchase Invoice", "Purchase Receipt"]

			if self.doctype in buying_doctypes:
				action, role_allowed_to_override = frappe.get_cached_value(
					"Buying Settings", "None", ["maintain_same_rate_action", "role_to_override_stop_action"]
				)
			else:
				action, role_allowed_to_override = frappe.get_cached_value(
					"Selling Settings", "None", ["maintain_same_rate_action", "role_to_override_stop_action"]
				)

			stop_actions = []
			for ref_dt, ref_dn_field, ref_link_field in ref_details:
				reference_names = [d.get(ref_link_field) for d in self.get("items") if d.get(ref_link_field)]
				reference_details = self.get_reference_details(reference_names, ref_dt + " Item")
				for d in self.get("items"):
					if d.get(ref_link_field):
						ref_rate = reference_details.get(d.get(ref_link_field))

						if abs(flt(d.rate - ref_rate, d.precision("rate"))) >= 0.01:
							if action == "Stop":
								if role_allowed_to_override not in frappe.get_roles():
									stop_actions.append(
										_("Row #{0}: Rate must be same as {1}: {2} ({3} / {4})").format(
											d.idx, ref_dt, d.get(ref_dn_field), d.rate, ref_rate
										)
									)
							else:
								frappe.msgprint(
									_("Row #{0}: Rate must be same as {1}: {2} ({3} / {4})").format(
										d.idx, ref_dt, d.get(ref_dn_field), d.rate, ref_rate
									),
									title=_("Warning"),
									indicator="orange",
								)
			if stop_actions:
				frappe.throw(stop_actions, as_list=True)

	def set_tax_withholding(self):
		# pass
		self.set("advance_tax", [])
		self.set("tax_withheld_vouchers", [])

		if not self.apply_tds:
			return

		if self.apply_tds and not self.get("tax_withholding_category"):
			self.tax_withholding_category = frappe.db.get_value(
				"Supplier", self.supplier, "tax_withholding_category"
			)

		if not self.tax_withholding_category:
			return

		tax_withholding_details, advance_taxes, voucher_wise_amount = get_party_tax_withholding_details(
			self, self.tax_withholding_category
		)

		# Adjust TDS paid on advances
		self.allocate_advance_tds(tax_withholding_details, advance_taxes)

		if not tax_withholding_details:
			return
		accounts = []
		for d in self.taxes:
			if d.account_head == tax_withholding_details.get("account_head"):
				d.update(tax_withholding_details)

			accounts.append(d.account_head)

		if not accounts or tax_withholding_details.get("account_head") not in accounts:
			####### Nisha  #########
			if tax_withholding_details.get("charge_type") == "On Previous Row Amount" or tax_withholding_details.get("charge_type") == "On Previous Row Total":				
				if tax_withholding_details not in self.taxes:
					tax_withholding_details['row_id'] = len(self.taxes)
			#######Nisha#########
			self.append("taxes", tax_withholding_details)
   
		to_remove = [
			d
			for d in self.taxes
			if not d.tax_amount and d.account_head == tax_withholding_details.get("account_head")
		]

		for d in to_remove:
			self.remove(d)

		## Add pending vouchers on which tax was withheld
		for row in voucher_wise_amount:
			self.append(
				"tax_withheld_vouchers",
				{
					"voucher_name": row.voucher_name,
					"voucher_type": row.voucher_type,
					"taxable_amount": row.taxable_amount,
				},
			)

		# calculate totals again after applying TDS
		self.calculate_taxes_and_totals()
			