# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document

class HnsBulkUpdate(Document):
	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		condition: DF.SmallText | None
		document_type: DF.Link
		field: DF.Literal[None]
		from_field: DF.Literal[None]
		limit: DF.Int

	# end: auto-generated types

	@frappe.whitelist()
	def bulk_update(self):
		self.check_permission("write")
		failed = []
		condition = ""
		if self.condition:
			if ";" in self.condition:
				frappe.throw(_("; not allowed in condition"))

			condition = f" where {self.condition}"
		query = f"""update `tab{self.document_type}` set {self.from_field} = {self.field} {condition} """
		try:
			frappe.db.sql(query)		

		except Exception:
			failed.append(self.document_type)
			frappe.db.rollback()
		finally:
			frappe.get_doc(
				dict(doctype="Console Log", script="Hns Bulk Update : "+query, type="SQL", committed=1)
			).insert()
			frappe.db.commit()
		return failed
	