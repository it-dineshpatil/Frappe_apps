import json
import base64
import os
from io import BytesIO
from pypdf import PdfReader, PdfWriter
from frappe.boot import get_bootinfo
import frappe
from frappe.utils import now
from frappe.utils.pdf import get_pdf
from frappe.utils.file_manager import get_file_path, save_file
from frappe.modules import get_module_path, scrub
from frappe.utils import  get_html_format
from frappe.utils.jinja_globals import is_rtl
from frappe.utils.jinja_globals import bundled_asset
from frappe.utils.data import add_months, today


@frappe.whitelist()
def generate_pdf_report(file_name, data, columns, filters_html, filters_json, report_name):
    data = json.loads(data)
    columns = json.loads(columns)
    filters = json.loads(filters_json)

    html = frappe.render_template("templates/includes/print_table.html", {
        "data": data,
        "columns": columns,
        "filters_html": filters_html,
        "report_name": report_name,
        "generated_on": now()
    })
    
    pdf_content = get_pdf(html)

    base64_content = base64.b64encode(pdf_content).decode("utf-8")

    return {
        "base64_content": base64_content
    }
            
@frappe.whitelist()
def merge_pdf_base64(pdfs):

    pdfs = json.loads(pdfs or "[]")
    writer = PdfWriter()

    for b64_pdf in pdfs:
        pdf_bytes = base64.b64decode(b64_pdf)
        reader = PdfReader(BytesIO(pdf_bytes))
        for page in reader.pages:
            writer.add_page(page)

    output = BytesIO()
    writer.write(output)
    merged_content = output.getvalue()

    return base64.b64encode(merged_content).decode("utf-8")

@frappe.whitelist()
def delete_merged_files(file_names):
    if not isinstance(file_names, list):
        file_names = json.loads(file_names)
    for name in file_names:
        frappe.delete_doc("File", name, ignore_permissions=True)		
        
