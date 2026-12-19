import frappe
from erpnext.accounts import party

##### 02-07-2025 Shipping Address condition change (If Shipping Address blank not set than blank in Invoice) #####
def hns_get_party_shipping_address(doctype: str, name: str) -> str | None:
	"""
	Returns an Address name (best guess) for the given doctype and name for which `address_type == 'Shipping'` is true.
	and/or `is_shipping_address = 1`.

	It returns an empty string if there is no matching record.

	:param doctype: Party Doctype
	:param name: Party name
	:return: String
	"""
	shipping_addresses = frappe.get_all(
		"Address",
		filters=[
			["Dynamic Link", "link_doctype", "=", doctype],
			["Dynamic Link", "link_name", "=", name],
			["disabled", "=", 0],
            ["is_shipping_address", "=", 1],
			["address_type", "=", "Shipping"],
		],
		fields=["name", "is_shipping_address"],
		order_by="is_shipping_address DESC",
	)
	# print("Line no 28 : ", shipping_addresses)
	#and shipping_addresses[0].is_shipping_address == 1
	if shipping_addresses:
		return shipping_addresses[0].name
	# if len(shipping_addresses) == 1:
	# 	return shipping_addresses[0].name
	else:
		# print("Line no 34 : ", shipping_addresses)
		return None

party.get_party_shipping_address = hns_get_party_shipping_address

