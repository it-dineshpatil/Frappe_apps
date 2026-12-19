import frappe
from frappe.utils.pdf import get_pdf
from io import BytesIO
from pypdf import PdfReader, PdfWriter
from typing import Literal

def multi_copy_pdf(doctype, name, print_format=None, **kwargs):

    # copies = int(frappe.form_dict.get("copies") or 1)
    copies = frappe.form_dict.get("print_copy") or ""
    labels = [c.strip() for c in copies.split(",") if c.strip()]
    
    options = kwargs.get("options") if kwargs.get("options") else {}
        
    # frappe.log_error("15",f"{kwargs.get('options')}\n{type(kwargs.get('options'))}")

    meta = frappe.get_meta("Print Format")
    if meta.has_field("pdf_page_size"):

        pdf_page_size = (
                options.get("page-size") or frappe.db.get_value("Print Format",print_format, "pdf_page_size") or "A4"
            )            
        
        if pdf_page_size == "Custom":
            options["page-height"] = options.get("page-height") or frappe.get_cached_value(
                "Print Format", print_format, "pdf_page_height"
            )
            options["page-width"] = options.get("page-width") or frappe.get_cached_value(
                "Print Format", print_format, "pdf_page_width"
            )
            
                
        else:
            options["page-size"] = pdf_page_size
        
        if not options.get("margin-right"):
            options["margin-right"] = "2mm"

        if not options.get("margin-left"):
            options["margin-left"] = "2mm"
            
        if not options.get("margin-top"):
            options["margin-top"] = "2mm"
            
        if not options.get("margin-bottom"):
            options["margin-bottom"] = "2mm"
        
    
    # frappe.log_error(f"Copies: {copies}, Labels: {labels}", f"{kwargs.get('as_pdf')}\n{kwargs.get('html')}\n{kwargs.get('options')}\n{kwargs.get('output')}")
    if not copies and kwargs.get("html"):
        html = kwargs.get("html").replace("{{ print_copy }}", "")
        # frappe.log_error("Line 41",html)
        return get_pdf(html, options=options, output=kwargs.get("output"))

    # generate original html
    doc = frappe.get_doc(doctype, name)
    if kwargs.get("html"):
        html = kwargs.get("html")
    else:       
        if not (kwargs.get("as_pdf") or copies) :
            html = frappe.get_print(
                doctype,
                name,
                print_format=print_format,
                doc=doc,
                no_letterhead=0
            )
    
    if kwargs.get("as_pdf") or copies:
        multi_html = ""
        for i, label in enumerate(labels):
            doc.hns_print_copy = label
            rendered = frappe.get_print(
                doctype,
                name,
                print_format=print_format,
                doc=doc,
                no_letterhead=0
            )            
            multi_html += rendered

            if i < len(labels) - 1:
                multi_html += '<div style="page-break-after:always;"></div>'
        multi_html = multi_html.replace("{{ print_copy }}", "")
        pdf = get_pdf(multi_html, options=options, output=kwargs.get("output"))
        return pdf
    
    html = html.replace("{{ print_copy }}", "")
    # convert to pdf
    pdf = get_pdf(html, options=options, output=kwargs.get("output"))
    # frappe.log_error(f"Generated PDF for {doctype} {name} with print format {print_format}", f"{html}")
    if not copies:
        return pdf
    
    reader = PdfReader(BytesIO(pdf))
    writer = PdfWriter()

    for i in range(copies):
        for page in reader.pages:
            writer.add_page(page)

    output = BytesIO()
    writer.write(output)

    # return modified pdf
    return output.getvalue()
