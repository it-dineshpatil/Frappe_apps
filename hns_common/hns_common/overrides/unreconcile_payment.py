import frappe
import json

@frappe.whitelist()
def create_unreconcile_doc_for_selection(selections=None):
	if selections:
		selections = json.loads(selections)
		# assuming each row is a unique voucher
		for row in selections:
			unrecon = frappe.new_doc("Unreconcile Payment")
			unrecon.company = row.get("company")
			unrecon.voucher_type = row.get("voucher_type")
			unrecon.voucher_no = row.get("voucher_no")
			unrecon.add_references()

			# remove unselected references
			unrecon.allocations = [
				x
				for x in unrecon.allocations
				if x.reference_doctype == row.get("against_voucher_type")
				and x.reference_name == row.get("against_voucher_no")
			]
			unrecon.save().submit()
   
			if row.get("voucher_type") == "Journal Entry" and frappe.db.exists(row.get("voucher_type"), row.get("voucher_no")):
				doc = frappe.get_doc(row.get("voucher_type"), row.get("voucher_no"))
				if doc.docstatus == 1 and doc.voucher_type == "Credit Note":
					has_return = any(
						acc.reference_type in ("Sales Invoice", "Purchase Invoice")
						and acc.reference_name
						and frappe.db.get_value(acc.reference_type, acc.reference_name, "is_return")
						for acc in doc.accounts
					)
					if has_return:
						doc.cancel()
