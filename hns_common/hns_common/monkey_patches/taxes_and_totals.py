import frappe
from frappe.utils import flt
from frappe import _

from erpnext.controllers.taxes_and_totals import calculate_taxes_and_totals

def apply_discount_amount(self):
		if self.doc.discount_amount:
			if not self.doc.apply_discount_on:
				frappe.throw(_("Please select Apply Discount On"))

			self.doc.base_discount_amount = flt(
				self.doc.discount_amount * self.doc.conversion_rate,
				self.doc.precision("base_discount_amount"),
			)

			if self.doc.apply_discount_on == "Grand Total" and self.doc.get("is_cash_or_non_trade_discount"):
				self.discount_amount_applied = True
				return

			total_for_discount_amount = self.get_total_for_discount_amount()
			taxes = self.doc.get("taxes")
			net_total = 0
			print("Line 24 ",self.doc.discount_amount,self.doc.net_total,total_for_discount_amount)
			if total_for_discount_amount:
				# calculate item amount after Discount Amount
				for i, item in enumerate(self._items):
					print("Line 28 ",item.rate,item.net_amount)
					# if self.doc.get("doctype") == "Sales Invoice":
					# 	if item.custom_bypass_additional_discount:							
					# 		continue

					distributed_amount = (
						flt(self.doc.discount_amount) * item.net_amount / total_for_discount_amount
					)

					item.net_amount = flt(item.net_amount - distributed_amount, item.precision("net_amount"))
					print("Line Net Amt 38 ",item.net_amount)

					net_total += item.net_amount

					# discount amount rounding loss adjustment if no taxes
					if (
						self.doc.apply_discount_on == "Net Total"
						or not taxes
						or total_for_discount_amount == self.doc.net_total
					) and i == len(self._items) - 1:
						discount_amount_loss = flt(
							self.doc.net_total - net_total - self.doc.discount_amount,
							self.doc.precision("net_total"),
						)

						item.net_amount = flt(
							item.net_amount + discount_amount_loss, item.precision("net_amount")
						)
						# print("Line 56 ",item.net_amount)

					item.net_rate = (
						flt(item.net_amount / item.qty, item.precision("net_rate")) if item.qty else 0
					)
					print("Line Net Rate 61 ",item.net_rate)

					self._set_in_company_currency(item, ["net_rate", "net_amount"])

				self.discount_amount_applied = True
				self._calculate()
		else:
			self.doc.base_discount_amount = 0

def set_discount_amount(self):
	if self.doc.additional_discount_percentage:
		net_total = 0
		for i, item in enumerate(self._items):
			if self.doc.doctype == "Sales Invoice" and not item.custom_bypass_additional_discount:
				net_total += item.net_amount
		
		self.doc.discount_amount = flt(
			(net_total * self.doc.additional_discount_percentage)/ 100,				
			self.doc.precision("discount_amount"),
		)

def calculate_net_total(self):
		self.doc.total_qty = (
			self.doc.total
		) = self.doc.base_total = self.doc.net_total = self.doc.base_net_total = 0.0

		mReCalculate = False
		mNetAmt = 0
		mBaseNetAmt = 0
		if self.doc.doctype == "Sales Invoice":
			for item in self._items:
				if item.custom_bypass_additional_discount:
					mReCalculate = True
					break

		for item in self._items:
			self.doc.total += item.amount
			self.doc.total_qty += item.qty
			self.doc.base_total += item.base_amount 
			if mReCalculate:
				mNetAmt = flt(item.qty * item.net_rate,item.precision("net_amount"))
				mBaseNetAmt = flt(item.qty * item.base_net_rate,item.precision("base_net_amount"))
				item.net_amount = mNetAmt
				item.base_net_amount = mBaseNetAmt
				self.doc.net_total += mNetAmt
				self.doc.base_net_total += mBaseNetAmt
				print("Line 107 ",item.net_amount,item.net_rate,mNetAmt)
			else:
				self.doc.net_total += item.net_amount
				self.doc.base_net_total += item.base_net_amount			

		self.doc.round_floats_in(self.doc, ["total", "base_total", "net_total", "base_net_total"])

def calculate_item_values(self):
	if self.doc.get("is_consolidated"):
		return

	if not self.discount_amount_applied:
		for item in self.doc.items:
			self.doc.round_floats_in(item)

			if item.discount_percentage == 100:
				item.rate = 0.0
			elif item.price_list_rate:
				if not item.rate or (item.pricing_rules and item.discount_percentage > 0):
					item.rate = flt(
						item.price_list_rate * (1.0 - (item.discount_percentage / 100.0)),
						item.precision("rate"),
					)

					item.discount_amount = item.price_list_rate * (item.discount_percentage / 100.0)

				elif item.discount_amount and item.pricing_rules:
					item.rate = item.price_list_rate - item.discount_amount

			if item.doctype in [
				"Quotation Item",
				"Sales Order Item",
				"Delivery Note Item",
				"Sales Invoice Item",
				"POS Invoice Item",
				"Purchase Invoice Item",
				"Purchase Order Item",
				"Purchase Receipt Item",
			]:
				item.rate_with_margin, item.base_rate_with_margin = self.calculate_margin(item)
				if flt(item.rate_with_margin) > 0:
					item.rate = flt(
						item.rate_with_margin * (1.0 - (item.discount_percentage / 100.0)),
						item.precision("rate"),
					)

					if item.discount_amount and not item.discount_percentage:
						item.rate = item.rate_with_margin - item.discount_amount
					else:
						item.discount_amount = item.rate_with_margin - item.rate

				elif flt(item.price_list_rate) > 0:
					item.discount_amount = item.price_list_rate - item.rate
			elif flt(item.price_list_rate) > 0 and not item.discount_amount:
				item.discount_amount = item.price_list_rate - item.rate

			item.net_rate = item.rate

			if (
				not item.qty
				and self.doc.get("is_return")
				and self.doc.get("doctype") != "Purchase Receipt"
			):
				item.amount = flt(-1 * item.rate, item.precision("amount"))
			elif not item.qty and self.doc.get("is_debit_note"):
				item.amount = flt(item.rate, item.precision("amount"))
			else:
				is_freight = frappe.get_cached_value("Item", item.item_code, "custom_is_freight")
				# is_freight = frappe.db.get_value("Item", item.item_code, "custom_is_freight")
				if is_freight == 1:
					item.amount = flt(item.rate * item.qty if item.qty else item.rate, item.precision("amount"))
				else:
					item.amount = flt(item.rate * item.qty, item.precision("amount"))

			item.net_amount = item.amount

			self._set_in_company_currency(
				item, ["price_list_rate", "rate", "net_rate", "amount", "net_amount"]
			)

			item.item_tax_amount = 0.0	
			
# calculate_taxes_and_totals.apply_discount_amount = apply_discount_amount
# calculate_taxes_and_totals.set_discount_amount = set_discount_amount
# calculate_taxes_and_totals.calculate_net_total = calculate_net_total
# calculate_taxes_and_totals.calculate_item_values = calculate_item_values
