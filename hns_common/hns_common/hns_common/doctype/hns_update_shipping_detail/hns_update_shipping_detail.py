# Copyright (c) 2023, hns and contributors
# For license information, please see license.txt

# import frappe
import frappe
from frappe import get_list
from frappe.model.document import Document

class HNSUpdateShippingDetail(Document):
	pass

	@frappe.whitelist()
	def Set_Ship_Item(self):
		filters = {
			"posting_date": ["between", [self.from_date, self.to_date]],
			"is_export_with_gst": 1,
			"shipping_bill_number": "",
			"docstatus":1
		}

		fields = ['name', 'posting_date', 'customer', 'customer_name', 'port_address',"port_code","shipping_bill_number","shipping_bill_date"]

		invoices = get_list("Sales Invoice", filters=filters, fields=fields)
		shipping_item = []
		for i in invoices:
			# print("line no 25:", i)
			shipping_item.append({
				"sales_invoice":i.name,
				"date":i.posting_date,
				"party":i.customer,
				"party_name":i.customer_name,
				"port_address":i.port_address,
				"upd_port_code":i.port_code,
				"upd_ship_bill_no":i.shipping_bill_number,
				"upd_ship_bill_date":i.shipping_bill_date
			})
		return shipping_item
	
	def before_submit(self):
		if self.update_shipping_item:
			to_remove = []

			for i in self.update_shipping_item:
				if i.upd_ship_bill_no:
					doc = frappe.get_doc("Sales Invoice", {"name": i.sales_invoice})
					doc.db_set("port_address", i.port_address)
					doc.db_set("port_code", i.upd_port_code)
					doc.db_set("shipping_bill_number", i.upd_ship_bill_no)
					doc.db_set("shipping_bill_date", i.upd_ship_bill_date)
				else:
					to_remove.append(i)

			for i in to_remove:
				self.update_shipping_item.remove(i)