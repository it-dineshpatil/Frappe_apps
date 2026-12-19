# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils.pdf import get_pdf
from frappe.query_builder import Interval
from frappe.query_builder.functions import Now
import requests
from urllib.parse import quote,urlparse, parse_qs


class HnsPrinterJob(Document):
	@staticmethod
	def clear_old_logs(days=30):
		table = frappe.qb.DocType("Hns Printer Job")
		frappe.db.delete(table, filters=(table.modified < (Now() - Interval(days=days))))

@frappe.whitelist(allow_guest=True)
def get_pending_print_job(device_name=""):
    if device_name:
        return frappe.db.get_all("Hns Printer Job",filters={"status":"Queued","device_name":device_name},fields=["*"],order_by="creation")
    else:
        return frappe.db.get_all("Hns Printer Job",filters={"status":"Queued"},fields=["*"],order_by="creation")

@frappe.whitelist(allow_guest=True)
def marked_printed(job_id):
    # doc = frappe.get_doc("File",file_docname)
    # doc.delete()
    return frappe.db.set_value("Hns Printer Job",job_id,"status","Printed")

@frappe.whitelist()
def queued_job(doctype,docname,print_format,printer_name="",device_name="",copies=1,orientation=""):
    # pdf_url = generate_pdf_url(doctype,docname)
    if printer_name:
        print_doc = frappe.get_doc("Hns Network Printer Settings",printer_name)

    html_content = frappe.get_print(doctype, docname, print_format, True)

    # Generate PDF content using frappe's get_pdf function
    pdf_content = get_pdf(html_content)
    file_name = f'{docname.replace(" ", "_").replace("/", "_")}.pdf'
    file_url = frappe.utils.get_site_path("public", "files", file_name)

    with open(file_url, "wb") as f:
        f.write(pdf_content)

    file_doc = frappe.get_doc({
        'doctype': 'File',
        'file_name': file_name,
        'file_url': "/files/" + file_name,
        'is_private': 0
    })
    file_doc.insert(ignore_permissions=True)
        
    job = frappe.get_doc({
        "doctype":"Hns Printer Job",
        "ref_doctype":doctype,
        "ref_docname":docname,
        "print_format":print_format,
        "printer_name": print_doc.printer_name if printer_name else "",
        "server_ip":print_doc.server_ip if printer_name else "",
        "port":print_doc.port if printer_name else "",
        "pdf_url":file_doc.file_url,
        "file_docname":file_doc.name,
        "status":"Queued",
        "print_copys":copies,
        "orientation":orientation,
        "device_name": device_name if device_name else ""
    })
    job.insert(ignore_permissions=True)


@frappe.whitelist()
def print_direct(print_url,pdf_url,printer_name="",device_name="",copies=1,orientation=""):
    doctype, name = [parse_qs(urlparse(pdf_url).query)[k][0] for k in ("doctype", "name")]
    # doc = frappe.get_doc(doctype, name)
    try:
        # base_url = frappe.utils.get_url()

        # pdf_url = (
        #     f"{base_url}/api/method/frappe.utils.print_format.download_pdf"
        #     f"?doctype={quote(doctype)}"
        #     f"&name={quote(name)}"
        #     f"&format={quote(print_format)}"
        #     f"&no_letterhead=0"
        #     f"&letterhead={quote(letter_head)}"
        #     f"&settings={{}}"
        #     f"&_lang=en"
        # )
        
        # job = frappe.get_doc({
        #     "doctype":"Hns Printer Job",
        #     "ref_doctype":doctype,
        #     "ref_docname":name,
        #     "print_format":print_format,
        #     "printer_name": printer_name,
        #     "server_ip":"",
        #     "port":"",
        #     "pdf_url":pdf_url,
        #     "file_docname":"",
        #     "status":"Queued",
        #     "device_name": device_name,
        #     "local_api":print_url,
        #     "print_copys":copies,
        #     "orientation":orientation
        # })
        # job.insert(ignore_permissions=True)        
        # if printer_name:
        #     print_doc = frappe.get_doc("Hns Network Printer Settings",printer_name)
                
        # http://127.0.0.1:5090/print
        response = requests.post(print_url, json={
            "url": pdf_url,
            "printer_name": printer_name,
            "device_name": device_name,
            "copies": copies,
            "orientation": orientation
        })
        if response.status_code != 200:
            frappe.log_error(
                title=f"Local Print API Error : {doctype}-{name}",
                message=f"Status: {response.status_code}\nResponse: {response.text}"
            )
            # job.error = f"Status: {response.status_code}\nResponse: {response.text}"
            # job.status = "Error"
            # job.save()            
            return {"status":"Error"}
        else:
            data = response.json()
            if data.get("status") == "success":
                frappe.logger().info(f"Print sent successfully: {response.text}")
                # job.status = "Printed"
                # job.save()
            else:
                # frappe.logger().info(f"Print failed: {data}")
                frappe.log_error(
                    title=f"Local Print API Error : {doctype}-{name}",
                    message=f"Status: {response.status_code}\nResponse: {response.text}"
                )
                # job.error = f"Status: {response.status_code}\nResponse: {response.text}"
                # job.status = "Error"
                # job.save()
                return {"status":"Error"}
        return {"status":"success"}        
    except Exception as e:
        frappe.log_error(
            title=f"Local Print JOb API Exception: {doctype}-{name}",
            message=str(e)
        )    
        return {"status":"error"}

    

@frappe.whitelist()
def clear_printer_job_logs():
	"""Flush all Hns Printer Job Logs"""
	frappe.only_for("System Manager")
	frappe.db.truncate("Hns Printer Job")    