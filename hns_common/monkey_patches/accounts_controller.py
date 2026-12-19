import frappe
import json
from frappe import _
from frappe.utils import flt
from erpnext.accounts.doctype.pricing_rule.utils import apply_pricing_rule_for_free_items,get_applied_pricing_rules
from erpnext.controllers.accounts_controller import AccountsController


class InvalidQtyError(frappe.ValidationError):
	pass
	
def apply_pricing_rule_on_items(self, item, pricing_rule_args):
		if not pricing_rule_args.get("validate_applied_rule", 0):
			# if user changed the discount percentage then set user's discount percentage ?
			if pricing_rule_args.get("price_or_product_discount") == "Price":
				item.set("pricing_rules", pricing_rule_args.get("pricing_rules"))
				if pricing_rule_args.get("apply_rule_on_other_items"):
					other_items = json.loads(pricing_rule_args.get("apply_rule_on_other_items"))
					# print("Line 15",other_items,pricing_rule_args.get("apply_rule_on"))
					if pricing_rule_args.get("apply_rule_on") == "item_code":
						if other_items and item.item_code not in other_items:
							return
					else:
						mitem_det = frappe.db.get_value("Item",item.item_code,["custom_hns_group as hns_item_group","custom_hns_category as hns_category","brand","item_group as item_groups"],as_dict=1)
						# print("Line 853",mitem_det)
						if other_items and mitem_det.get(pricing_rule_args.get("apply_rule_on")) not in other_items:
							return

				item.set("discount_percentage", pricing_rule_args.get("discount_percentage"))
				item.set("discount_amount", pricing_rule_args.get("discount_amount"))
				if pricing_rule_args.get("pricing_rule_for") == "Rate":
					item.set("price_list_rate", pricing_rule_args.get("price_list_rate"))

				if item.get("price_list_rate"):
					item.rate = flt(
						item.price_list_rate * (1.0 - (flt(item.discount_percentage) / 100.0)),
						item.precision("rate"),
					)

					if item.get("discount_amount"):
						item.rate = item.price_list_rate - item.discount_amount

				if item.get("apply_discount_on_discounted_rate") and pricing_rule_args.get("rate"):
					item.rate = pricing_rule_args.get("rate")

			elif pricing_rule_args.get("free_item_data"):
				apply_pricing_rule_for_free_items(self, pricing_rule_args.get("free_item_data"))
		elif pricing_rule_args.get("validate_applied_rule"):
					for pricing_rule in get_applied_pricing_rules(item.get("pricing_rules")):
						pricing_rule_doc = frappe.get_cached_doc("Pricing Rule", pricing_rule)
						for field in ["discount_percentage", "discount_amount", "rate"]:
							if item.get(field) < pricing_rule_doc.get(field):
								title = frappe.utils.get_link_to_form("Pricing Rule", pricing_rule)

								frappe.msgprint(
									_("Row {0}: user has not applied the rule {1} on the item {2}").format(
										item.idx, frappe.bold(title), frappe.bold(item.item_code)
									)
								)

def validate_qty_is_not_zero(self):
	if self.doctype == "Purchase Receipt":
		return

	for item in self.items:
		if not flt(item.qty):
			is_freight = frappe.get_cached_value("Item", item.item_code, "custom_is_freight")
			if is_freight:
				return
			frappe.throw(
				msg=_("Row #{0}: Item quantity cannot be zero").format(item.idx),
				title=_("Invalid Quantity"),
				exc=InvalidQtyError,
			)

def validate_zero_qty_for_return_invoices_with_stock(self):
	rows = []
	for item in self.items:
		# ##Nisha : Fright Item Qty Bypass in Return##
		is_fright = frappe.get_cached_value("Item", item.item_code, "custom_is_freight")
		if is_fright:
			continue
		# ##Nisha##
		if not flt(item.qty):
			rows.append(item)
	if rows:
		frappe.throw(
			_(
				"For Return Invoices with Stock effect, '0' qty Items are not allowed. Following rows are affected: {0}"
			).format(frappe.bold(frappe.utils.comma_and(["#" + str(x.idx) for x in rows])))
		)


AccountsController.apply_pricing_rule_on_items = apply_pricing_rule_on_items
AccountsController.validate_qty_is_not_zero = validate_qty_is_not_zero
AccountsController.validate_zero_qty_for_return_invoices_with_stock = validate_zero_qty_for_return_invoices_with_stock


