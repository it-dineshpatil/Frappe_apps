# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class AdvancedJasperReport(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		jrxml_filename: DF.Data | None
		last_generated_report: DF.Data | None
		output_filename: DF.Data | None
		sql_query: DF.Code | None
	# end: auto-generated types
	pass
