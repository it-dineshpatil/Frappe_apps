# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class MyTheme(Document):
	pass


@frappe.whitelist()
def get_user_theme(user):
	"""
	Fetch the user's My Theme document if it exists, else return None.
	This avoids throwing Not Found errors.
	"""
	if frappe.db.exists("My Theme", user):
		return frappe.get_doc("My Theme", user).as_dict()
	return None