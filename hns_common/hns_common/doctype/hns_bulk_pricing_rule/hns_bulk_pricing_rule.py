# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
import re
from frappe.model.document import Document
from frappe import _
from frappe.utils import flt

apply_on_dict = {"Item Code": "items", "Item Group": "item_groups", "Brand": "brands"}

other_fields = ["other_item_code", "other_item_group", "other_brand"]

class HnsBulkPricingRule(Document):
	pass

	def validate(self):
		self.validate_mandatory()
		self.validate_duplicate_apply_on()
		self.validate_applicable_for_selling_or_buying()
		self.validate_min_max_amt()
		self.validate_min_max_qty()
		self.validate_recursion()
		# self.cleanup_fields_value()
		self.validate_rate_or_discount()
		self.validate_price_list_with_currency()
		self.validate_dates()
		self.validate_condition()
		self.validate_mixed_with_recursion()

	def validate_mandatory(self):
		if self.has_priority and not self.priority:
			frappe.throw(_("Priority is mandatory"), frappe.MandatoryError, _("Please Set Priority"))

		if self.priority and not self.has_priority:
			self.has_priority = 1

		for apply_on, field in apply_on_dict.items():
			if self.apply_on == apply_on and len(self.get(field) or []) < 1:
				frappe.throw(_("{0} is not added in the table").format(apply_on), frappe.MandatoryError)

		tocheck = frappe.scrub(self.get("applicable_for", ""))
		if tocheck and not self.get(tocheck):
			frappe.throw(_("{0} is required").format(self.meta.get_label(tocheck)), frappe.MandatoryError)

		if self.apply_rule_on_other:
			o_field = "other_" + frappe.scrub(self.apply_rule_on_other)
			if not self.get(o_field) and o_field in other_fields:
				frappe.throw(
					_("For the 'Apply Rule On Other' condition the field {0} is mandatory").format(
						frappe.bold(self.apply_rule_on_other)
					)
				)

		# if self.price_or_product_discount == "Price" and not self.rate_or_discount:
		# 	frappe.throw(_("Rate or Discount is required for the price discount."), frappe.MandatoryError)

		# if self.apply_discount_on_rate:
		# 	if not self.priority:
		# 		frappe.throw(
		# 			_("As the field {0} is enabled, the field {1} is mandatory.").format(
		# 				frappe.bold(_("Apply Discount on Discounted Rate")),
		# 				frappe.bold(_("Priority")),
		# 			)
		# 		)

		# 	if self.priority and cint(self.priority) == 1:
		# 		frappe.throw(
		# 			_(
		# 				"As the field {0} is enabled, the value of the field {1} should be more than 1."
		# 			).format(frappe.bold(_("Apply Discount on Discounted Rate")), frappe.bold(_("Priority")))
		# 		)

	def validate_duplicate_apply_on(self):
		if self.apply_on != "Transaction":
			apply_on_table = apply_on_dict.get(self.apply_on)
			if not apply_on_table:
				return

			apply_on_field = frappe.scrub(self.apply_on)
			values = [d.get(apply_on_field) for d in self.get(apply_on_table) if d.get(apply_on_field)]
			if len(values) != len(set(values)):
				frappe.throw(_("Duplicate {0} found in the table").format(self.apply_on))

	def validate_applicable_for_selling_or_buying(self):
		if not self.selling and not self.buying:
			frappe.throw(_("Atleast one of the Selling or Buying must be selected"))

		if not self.selling and self.applicable_for in [
			"Customer",
			"Customer Group",
			"Territory",
			"Sales Partner",
			"Campaign",
		]:
			frappe.throw(
				_("Selling must be checked, if Applicable For is selected as {0}").format(self.applicable_for)
			)

		if not self.buying and self.applicable_for in ["Supplier", "Supplier Group"]:
			frappe.throw(
				_("Buying must be checked, if Applicable For is selected as {0}").format(self.applicable_for)
			)

	def validate_min_max_amt(self):
		if self.min_amt and self.max_amt and flt(self.min_amt) > flt(self.max_amt):
			frappe.throw(_("Min Amt can not be greater than Max Amt"))

	def validate_min_max_qty(self):
		if self.min_qty and self.max_qty and flt(self.min_qty) > flt(self.max_qty):
			frappe.throw(_("Min Qty can not be greater than Max Qty"))

	def validate_recursion(self):
		if self.price_or_product_discount != "Product":
			return
		if self.free_item or self.same_item:
			if flt(self.recurse_for) <= 0:
				self.recurse_for = 1
		if self.is_recursive:
			if flt(self.apply_recursion_over) > flt(self.min_qty):
				frappe.throw(_("Min Qty should be greater than Recurse Over Qty"))
			if flt(self.apply_recursion_over) < 0:
				frappe.throw(_("Recurse Over Qty cannot be less than 0"))

	# def cleanup_fields_value(self):
	# 	for logic_field in ["apply_on", "applicable_for"]:
	# 		fieldname = frappe.scrub(self.get(logic_field) or "")

	# 		# reset all values except for the logic field
	# 		options = (self.meta.get_options(logic_field) or "").split("\n")
	# 		for f in options:
	# 			if not f:
	# 				continue

	# 			scrubbed_f = frappe.scrub(f)

	# 			if logic_field == "apply_on":
	# 				apply_on_f = apply_on_dict.get(f, f)
	# 			else:
	# 				apply_on_f = scrubbed_f

	# 			if scrubbed_f != fieldname:
	# 				self.set(apply_on_f, None)

	# 	if self.mixed_conditions and self.get("same_item"):
	# 		self.same_item = 0

	# 	apply_rule_on_other = frappe.scrub(self.apply_rule_on_other or "")

	# 	cleanup_other_fields = (
	# 		other_fields
	# 		if not apply_rule_on_other
	# 		else [o_field for o_field in other_fields if o_field != "other_" + apply_rule_on_other]
	# 	)

	# 	for other_field in cleanup_other_fields:
	# 		self.set(other_field, None)

	def validate_rate_or_discount(self):
		# for field in ["Rate"]:
		# 	if flt(self.get(frappe.scrub(field))) < 0:
		# 		throw(_("{0} can not be negative").format(field))

		if self.price_or_product_discount == "Product" and not self.free_item:
			if self.mixed_conditions:
				frappe.throw(_("Free item code is not selected"))
			else:
				self.same_item = 1

	def validate_price_list_with_currency(self):
		if self.currency:
			for i in self.items:
				if i.for_price_list:
					price_list_currency = frappe.db.get_value("Price List", i.for_price_list, "currency", True)
					if not self.currency == price_list_currency:
						frappe.throw(_("Currency should be same as Price List Currency: {0}").format(price_list_currency))

	def validate_dates(self):
		if self.is_cumulative and not (self.valid_from and self.valid_upto):
			frappe.throw(_("Valid from and valid upto fields are mandatory for the cumulative"))

		self.validate_from_to_dates("valid_from", "valid_upto")

	def validate_condition(self):
		if (
			self.condition
			and ("=" in self.condition)
			and re.match(r'[\w\.:_]+\s*={1}\s*[\w\.@\'"]+', self.condition)
		):
			frappe.throw(_("Invalid condition expression"))

	def validate_mixed_with_recursion(self):
		if self.mixed_conditions and self.is_recursive:
			frappe.throw(_("Recursive Discounts with Mixed condition is not supported by the system"))

	def before_save(self):
		if self.applicable_for:
			if self.apply_on == "Item Code":
				fChild = "items"
				fChild_field = "item_code"
				fTable = "Pricing Rule Item Code"
			elif self.apply_on == "Item Group":
				fChild = "item_groups"
				fChild_field = "item_group"
				fTable = "Pricing Rule Item Group"
			elif self.apply_on == "Brand":
				fChild = "brands"
				fChild_field = "brand"
				fTable = "Pricing Rule Brand"
			elif self.apply_on == "Hns Item Group":
				fChild = "hns_item_group"
				fChild_field = "hns_item_group"
				fTable = "Pricing Rule Hns Item Group"
			elif  self.apply_on == "Hns Category":
				fChild = "hns_category"
				fChild_field = "hns_category"
				fTable = "Pricing Rule Hns Category"

			applicable = self.applicable_for.lower()
			if frappe.db.exists("Pricing Rule",{"custom_bulk_pricing_rule":self.name}):
				pr_doc = frappe.db.get_list("Pricing Rule",filters={"custom_bulk_pricing_rule": self.name},fields=["name",applicable])
				# print("Line no 201 : ", pr_doc)
				pr_applicable = ''
				fApplicable = [c.get(applicable) for c in self.get(applicable)]
				# print("Line no 203 : ", fApplicable)
				for pr in pr_doc:
					pr_applicable = pr.get(applicable)
					if pr_applicable in fApplicable:
						pr_item = frappe.db.get_all(fTable,filters={"parent":pr.name},fields=[fChild_field])
						# print("Line No 230 : ", pr_item)
						for row in self.get(applicable):
							fgAppli = row.get(applicable)
							if frappe.db.exists("Pricing Rule",{"custom_bulk_pricing_rule":self.name, applicable:fgAppli}):
								for i in pr_item:
									for row1 in self.items:
										# print("Line No 234 : ", row.get(applicable))
										if frappe.db.exists("Pricing Rule",{"custom_bulk_pricing_rule":self.name, "custom_bulk_pricing_rule_id":row1.name, applicable:pr_applicable}):
											# print("Line No 228 : ", i.get(fChild_field))
											if i.get(fChild_field) == row1.apply_on_item:
												ePr_doc = frappe.get_doc("Pricing Rule",{"name":pr.name})
												ePr_doc.title = self.title if self.title != ePr_doc.title else ePr_doc.title
												ePr_doc.disable = self.disable if self.disable != ePr_doc.disable else ePr_doc.disable
												ePr_doc.apply_on = self.apply_on if self.apply_on != ePr_doc.apply_on else ePr_doc.apply_on
												ePr_doc.price_or_product_discount = self.price_or_product_discount if self.price_or_product_discount != ePr_doc.price_or_product_discount else ePr_doc.price_or_product_discount
												ePr_doc.warehouse = self.warehouse if self.warehouse != ePr_doc.warehouse else ePr_doc.warehouse
												ePr_doc.apply_rule_on_other = self.apply_rule_on_other if self.apply_rule_on_other != ePr_doc.apply_rule_on_other else ePr_doc.apply_rule_on_other
												ePr_doc.other_item_code = self.item_code if self.item_code != ePr_doc.other_item_code else ePr_doc.other_item_code
												ePr_doc.other_item_group = self.item_group if self.item_group != ePr_doc.other_item_group else ePr_doc.other_item_group
												ePr_doc.other_brand = self.brand if self.brand != ePr_doc.other_brand else ePr_doc.other_brand
												ePr_doc.other_hns_item_group = self.hns_item_group if self.hns_item_group != ePr_doc.other_hns_item_group else ePr_doc.other_hns_item_group
												ePr_doc.other_hns_category = self.hns_category if self.hns_category != ePr_doc.other_hns_category else ePr_doc.other_hns_category
												ePr_doc.mixed_conditions = self.mixed_conditions if self.mixed_conditions != ePr_doc.mixed_conditions else ePr_doc.mixed_conditions
												ePr_doc.is_cumulative = self.is_cumulative if self.is_cumulative != ePr_doc.is_cumulative else ePr_doc.is_cumulative
												ePr_doc.coupon_code_based = self.coupon_code_based if self.coupon_code_based != ePr_doc.coupon_code_based else ePr_doc.coupon_code_based
												ePr_doc.selling = self.selling if self.selling != ePr_doc.selling else ePr_doc.selling
												ePr_doc.buying = self.buying if self.buying != ePr_doc.buying else ePr_doc.buying
												ePr_doc.applicable_for = self.applicable_for if self.applicable_for != ePr_doc.applicable_for else ePr_doc.applicable_for
												ePr_doc.min_qty = self.min_qty if self.min_qty != ePr_doc.min_qty else ePr_doc.min_qty
												ePr_doc.max_qty = self.max_qty if self.max_qty != ePr_doc.max_qty else ePr_doc.max_qty
												ePr_doc.min_amt = self.min_amt if self.min_amt != ePr_doc.min_amt else ePr_doc.min_amt
												ePr_doc.max_amt = self.max_amt if self.max_amt != ePr_doc.max_amt else ePr_doc.max_amt
												ePr_doc.same_item = self.same_item if self.same_item != ePr_doc.same_item else ePr_doc.same_item
												ePr_doc.free_item = self.free_item if self.free_item != ePr_doc.free_item else ePr_doc.free_item
												ePr_doc.free_qty = self.qty if self.qty != ePr_doc.free_qty else ePr_doc.free_qty
												ePr_doc.free_item_rate = self.free_item_rate if self.free_item_rate != ePr_doc.free_item_rate else ePr_doc.free_item_rate
												ePr_doc.free_item_uom = self.uom if self.uom != ePr_doc.free_item_uom else ePr_doc.free_item_uom
												ePr_doc.round_free_qty = self.round_free_qty if self.round_free_qty != ePr_doc.round_free_qty else ePr_doc.round_free_qty
												ePr_doc.is_recursive = self.is_recursive if self.is_recursive != ePr_doc.is_recursive else ePr_doc.is_recursive
												ePr_doc.recurse_for = self.recurse_for if self.recurse_for != ePr_doc.recurse_for else ePr_doc.recurse_for
												ePr_doc.apply_recursion_over = self.apply_recursion_over if self.apply_recursion_over != ePr_doc.apply_recursion_over else ePr_doc.apply_recursion_over
												ePr_doc.valid_from = self.valid_from if self.valid_from != ePr_doc.valid_from else ePr_doc.valid_from
												ePr_doc.valid_upto = self.valid_upto if self.valid_upto != ePr_doc.valid_upto else ePr_doc.valid_upto
												ePr_doc.company = self.company if self.company != ePr_doc.company else ePr_doc.company
												ePr_doc.currency = self.currency if self.currency != ePr_doc.currency else ePr_doc.currency
												ePr_doc.margin_type = self.margin_type if self.margin_type != ePr_doc.margin_type else ePr_doc.margin_type
												ePr_doc.margin_rate_or_amount = self.margin_rate_or_amount if self.margin_rate_or_amount != ePr_doc.margin_rate_or_amount else ePr_doc.margin_rate_or_amount
												ePr_doc.condition = self.condition if self.condition != ePr_doc.condition else ePr_doc.condition
												ePr_doc.apply_multiple_pricing_rules = self.apply_multiple_pricing_rules if self.apply_multiple_pricing_rules != ePr_doc.apply_multiple_pricing_rules else ePr_doc.apply_multiple_pricing_rules
												ePr_doc.threshold_percentage = self.threshold_for_suggestion_in_percentage if self.threshold_for_suggestion_in_percentage != ePr_doc.threshold_percentage else ePr_doc.threshold_percentage
												ePr_doc.validate_applied_rule = self.validate_applied_rule if self.validate_applied_rule != ePr_doc.validate_applied_rule else ePr_doc.validate_applied_rule
												ePr_doc.rule_description = self.rule_description if self.rule_description != ePr_doc.rule_description else ePr_doc.rule_description
												ePr_doc.has_priority = self.has_priority if self.has_priority != ePr_doc.has_priority else ePr_doc.has_priority
												ePr_doc.priority = self.priority if self.priority != ePr_doc.priority else ePr_doc.priority
												ePr_doc.set(applicable, pr_applicable)
												ePr_doc.rate_or_discount = row1.rate_or_discount if row1.rate_or_discount != ePr_doc.rate_or_discount else ePr_doc.rate_or_discount
												ePr_doc.for_price_list = row1.for_price_list if row1.for_price_list != ePr_doc.for_price_list else ePr_doc.for_price_list
												ePr_doc.rate = row1.rate if row1.rate != ePr_doc.rate else ePr_doc.rate
												ePr_doc.discount_amount = row1.discount_amount if row1.discount_amount != ePr_doc.discount_amount else ePr_doc.discount_amount
												ePr_doc.discount_percentage = row1.discount_percentage if row1.discount_percentage != ePr_doc.discount_percentage else ePr_doc.discount_percentage
												ePr_doc.apply_discount_on = row1.apply_discount_on if row1.apply_discount_on != ePr_doc.apply_discount_on else ePr_doc.apply_discount_on
												if row1.apply_on_item:
													for e in ePr_doc.get(fChild):
														if e.get(fChild_field) != row1.apply_on_item:
															ePr_doc.append(fChild, {
																fChild_field: row1.apply_on_item
															})
												ePr_doc.save(ignore_permissions=True)
										else:
											self.genrate_pricing_rule(fgAppli, row1)
							else:
								for row1 in self.items:
									self.genrate_pricing_rule(fgAppli, row1)
			else:
				# print("Line no 203 : ", self.get(applicable))
				for row in self.get(applicable):
					# print("Line No 206 : ", row.get(applicable))
					fgAppli = row.get(applicable)
					for row1 in self.items:
						self.genrate_pricing_rule(fgAppli, row1)
						

	def genrate_pricing_rule(self, fApplicable, row1):
		if self.apply_on == "Item Code":
			fChild = "items"
			fChild_field = "item_code"
		elif self.apply_on == "Item Group":
			fChild = "item_groups"
			fChild_field = "item_group"
		elif  self.apply_on == "Brand":
			fChild = "brands"
			fChild_field = "brand"
		elif  self.apply_on == "Hns Item Group":
			fChild = "hns_item_group"
			fChild_field = "hns_item_group"
		elif  self.apply_on == "Hns Category":
			fChild = "hns_category"
			fChild_field = "hns_category"

		applicable = self.applicable_for.lower()

		pdoc = frappe.new_doc('Pricing Rule')
		pdoc.title = self.title
		pdoc.disable = self.disable
		pdoc.apply_on = self.apply_on
		pdoc.price_or_product_discount = self.price_or_product_discount
		pdoc.warehouse = self.warehouse
		pdoc.apply_rule_on_other = self.apply_rule_on_other
		pdoc.other_item_code = self.item_code
		pdoc.other_item_group = self.item_group
		pdoc.other_brand = self.brand
		pdoc.other_hns_item_group =self.hns_item_group
		pdoc.other_hns_category = self.hns_category
		pdoc.mixed_conditions = self.mixed_conditions
		pdoc.is_cumulative = self.is_cumulative
		pdoc.coupon_code_based = self.coupon_code_based
		pdoc.selling = self.selling
		pdoc.buying = self.buying
		pdoc.applicable_for = self.applicable_for
		pdoc.min_qty = self.min_qty
		pdoc.max_qty = self.max_qty
		pdoc.min_amt = self.min_amt
		pdoc.max_amt = self.max_amt
		pdoc.same_item = self.same_item
		pdoc.free_item = self.free_item
		pdoc.free_qty = self.qty
		pdoc.free_item_rate = self.free_item_rate
		pdoc.free_item_uom = self.uom
		pdoc.round_free_qty = self.round_free_qty
		pdoc.is_recursive = self.is_recursive
		pdoc.recurse_for = self.recurse_for
		pdoc.apply_recursion_over = self.apply_recursion_over
		pdoc.valid_from = self.valid_from
		pdoc.valid_upto = self.valid_upto
		pdoc.company = self.company
		pdoc.currency = self.currency
		pdoc.margin_type = self.margin_type
		pdoc.margin_rate_or_amount = self.margin_rate_or_amount
		pdoc.condition = self.condition
		pdoc.apply_multiple_pricing_rules = self.apply_multiple_pricing_rules
		pdoc.threshold_percentage = self.threshold_for_suggestion_in_percentage
		pdoc.validate_applied_rule = self.validate_applied_rule
		pdoc.rule_description = self.rule_description
		pdoc.has_priority = self.has_priority
		pdoc.priority = self.priority
		pdoc.set(applicable, fApplicable)
		pdoc.custom_bulk_pricing_rule = self.name
		pdoc.custom_bulk_pricing_rule_id = row1.name
		pdoc.rate_or_discount = row1.rate_or_discount
		pdoc.for_price_list = row1.for_price_list
		pdoc.rate = row1.rate
		pdoc.discount_amount = row1.discount_amount
		pdoc.discount_percentage = row1.discount_percentage
		pdoc.apply_discount_on = row1.apply_discount_on

		if row1.apply_on_item:
			pdoc.append(fChild, {
				fChild_field: row1.apply_on_item 
			})
		pdoc.insert(ignore_permissions=True,ignore_links=True)