import frappe
from frappe.utils import cint, create_batch
from erpnext.setup.doctype.transaction_deletion_record.transaction_deletion_record import (
	TransactionDeletionRecord as _TransactionDeletionRecord,
)

class TransactionDeletionRecord(_TransactionDeletionRecord):	

	def delete_child_tables(self, doctype, reference_doc_names):
	
		child_tables = frappe.get_all(
			"DocField", filters={"fieldtype": "Table", "parent": doctype,"is_virtual":0}, pluck="options"
		)

		custom_tables = frappe.get_all(
			"Custom Field", filters={"fieldtype": "Table", "dt": doctype,"is_virtual":0}, pluck="options"
		)

		if custom_tables:
			for table in custom_tables:
				child_tables.append(table)
		
		for table in child_tables:
			frappe.db.delete(table, {"parent": ["in", reference_doc_names]})
