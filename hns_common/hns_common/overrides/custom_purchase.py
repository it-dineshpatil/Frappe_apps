import frappe
from frappe import _, bold
from frappe.utils import cint, flt
from frappe.boot import get_bootinfo

from erpnext.stock.doctype.purchase_receipt.purchase_receipt import (
	PurchaseReceipt as _PurchaseReceipt,
)

from erpnext.stock.doctype.serial_and_batch_bundle.serial_and_batch_bundle import (
	SerialandBatchBundle as _SerialandBatchBundle,
)

from erpnext.stock.doctype.serial_and_batch_bundle.serial_and_batch_bundle import BatchNegativeStockError
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import add_parameter,read_parameter

class SerialandBatchBundle(_SerialandBatchBundle):
	def validate_negative_batch(self, batch_no, available_qty):
		if self.voucher_type == 'Purchase Receipt' and self.type_of_transaction == "Outward" and available_qty < 0 and self.is_new():
			pass
			# msg = f"""Batch No {bold(batch_no)} of an Item {bold(self.item_code)}
			# 	has negative stock
			# 	of quantity {bold(available_qty)} in the
			# 	warehouse {self.warehouse}"""

			# frappe.msgprint(_(msg))

		elif available_qty < 0:
			msg = f"""Batch No {bold(batch_no)} of an Item {bold(self.item_code)}
				has negative stock
				of quantity {bold(available_qty)} in the
				warehouse {self.warehouse}"""

			frappe.throw(_(msg), BatchNegativeStockError)

class PurchaseReceipt(_PurchaseReceipt):
	
	def validate_with_previous_doc(self):
		mOrder_Item_ByPass = read_parameter("Purchase Receipt","order_item_validation_bypass").lower()
		mOrder_Supp_Validation = read_parameter("Purchase Order","Supplier_validation").lower()
		# bootinfo = get_bootinfo()
		# if bootinfo['Doctype~Purchase Order~Supplier_validation'] == 'True':
		if mOrder_Supp_Validation == 'true':
			ref = {
				"Purchase Order": {
					"ref_dn_field": "purchase_order",
					"compare_fields": [["custom_hns_party_group","="],["company", "="], ["currency", "="]],
					},
					"Purchase Order Item": {
						"ref_dn_field": "purchase_order_item",
						"compare_fields": [["project", "="], ["uom", "="], ["item_code", "="]],
						"is_child_table": True,
						"allow_duplicate_prev_row_id": True,
					},
				}
		else:
			ref = {
				"Purchase Order": {
					"ref_dn_field": "purchase_order",
					"compare_fields": [["supplier", "="],["company", "="], ["currency", "="]],
					},
					"Purchase Order Item": {
						"ref_dn_field": "purchase_order_item",
						"compare_fields": [["project", "="], ["uom", "="], ["item_code", "="]],
						"is_child_table": True,
						"allow_duplicate_prev_row_id": True,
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
						if mOrder_Item_ByPass == "false":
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
			ref_details = [["Purchase Order", "purchase_order", "purchase_order_item"]]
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