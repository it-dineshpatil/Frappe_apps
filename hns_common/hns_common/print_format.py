import frappe
from frappe.model.document import Document
import os
from frappe.modules import get_module_path, scrub
	
@frappe.whitelist()
def gen_html_text():		
    module_path = get_module_path("hns_common_reports")
    print_path = os.path.join(module_path, "html", scrub("custom_hns_report.html"))			

    with open(print_path, "r") as f:
        content = f.read()
    return content