# Copyright (c) 2025, hns.alpesh@gmail.com
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class HnsLayoutChoice(Document):
    def before_save(self):
        output_name = self.output_name
        output_type = (self.output_type or "pdf").lower()
        self.output_filename = f"{output_name}.{output_type}"
        