# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
import os
from frappe.modules import get_module_path, scrub

class HnsReportSetting(Document):
	
	@frappe.whitelist()
	def gen_html_text(self):		
		module_path = get_module_path("hns_common_reports")
		print_path = os.path.join(module_path, "html", scrub("custom_hns_report.html"))			

		with open(print_path, "r") as f:
			content = f.read()
		return content

@frappe.whitelist()
def get_custom_filters(report_name):    
	return frappe.get_all("Hns Report Custom Filters",filters={"parent":report_name,"disabled":0},fields=["label","fieldname","fieldtype","options","default","reqd","hidden","width","get_data","on_change"])


# <!-- <tr>		
# 	{% for col in columns %}
# 		{% if col.name && col._id !== "_check" %}			
# 		<th style="padding: 4px !important;text-align: {{ col.align }};"
# 			{% if col.minWidth %}
# 				style="min-width: {{ col.minWidth }}"
# 			{% endif %}
# 			{% if col.docfield && frappe.model.is_numeric_field(col.docfield) %}
# 				class="text-right"					
# 			{% endif %}
# 		>
		
# 		<b style="font-weight: bold;color:black;margin-bottom: 0px;">{{ __(col.name) }}</b>			
# 	</th>
		
# 		{% endif %}				
# 	{% endfor %}
		
# 	</tr> -->