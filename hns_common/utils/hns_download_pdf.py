import html
import re
import frappe
import json
import io
from typing import Literal
from frappe.www.printview import validate_print_permission
from frappe.translate import print_language
from frappe.utils.pdf import get_pdf
from pypdf import PdfWriter, PdfReader
from frappe.utils.file_manager import cint, save_file


@frappe.whitelist()
def hns_download_pdf(
    doctype: str,
    name: str,
    formats: str,
    doc=None,
    no_letterhead=0,
    language=None,
    letterhead=None,
    pdf_generator: Literal["wkhtmltopdf", "chrome"] | None = None,
):
    
    formats = json.loads(formats)  

    writer = PdfWriter()

    doc = doc or frappe.get_doc(doctype, name)
    validate_print_permission(doc)

    with print_language(language):
        for fmt in formats:
           
            html = frappe.get_print(
                doctype,
                name,
                print_format=fmt,
                doc=doc,
                as_pdf=False,       
                letterhead=letterhead,
                no_letterhead=no_letterhead,
                pdf_generator=pdf_generator,
            )

            pdf_bytes = get_pdf(html)

            reader = PdfReader(io.BytesIO(pdf_bytes))
            for page in reader.pages:
                writer.add_page(page)

    
    output = io.BytesIO()
    writer.write(output)

    frappe.response.filename = f"{name.replace(' ', '-').replace('/', '-')}.pdf"
    frappe.response.filecontent = output.getvalue()
    frappe.response.type = "pdf"
    
@frappe.whitelist()
def bulk_mail_sales_invoice(
    doctype,
    docs,
    doc_field,
    parent_field=None,
    recipients=None,
    is_single=1,
    print_format=None,
    multi_print_format=None,
    subject=None,
    content=None,
    sender=None,
    email_template=None,
    party_wise_mail=0,
    party_field =None,
    status_field = None,
    status_field_value = 1,
):
    docs = frappe.parse_json(docs)
    multi_print_format = frappe.parse_json(multi_print_format or [])

    template_body = None

    if not docs:
        frappe.throw("No Records Selected For Bulk Mail")

    if email_template:
        template = frappe.get_doc("Email Template", email_template)
        template_body = template.response

    if cint(party_wise_mail):

        party_docs = {}

        for docname in docs:

            recipient_email = get_recipient_email(
                doctype,
                docname,
                doc_field,
                parent_field,
            )

            if not recipient_email:
                continue
            
            # party_docs.setdefault(recipient_email, []).append(docname)
            if party_field:
                party = frappe.db.get_value(
                    doctype,
                    docname,
                    party_field
                )

                key = (party, recipient_email)

            else:
               
                key = recipient_email
            party_docs.setdefault(key, []).append(docname)
            
        # for recipient_email, docnames in party_docs.items():
        for key, docnames in party_docs.items():
            if isinstance(key, tuple):
                party, recipient_email = key
            else:
                recipient_email = key
                party = None

            first_docname = docnames[0]
            first_doc = frappe.get_doc(doctype, first_docname)

            ctx = first_doc.as_dict()
            ctx["name"] = first_docname

            if template_body:
                email_content = frappe.render_template(
                    template_body,
                    ctx
                )
            else:
                email_content = content or ""

            email_content = html.unescape(email_content)

            email_subject = f"{doctype} Documents"

            if subject:
                fields = get_doc_fields_from_subject(subject)

                fields = get_doc_fields_from_subject(subject)

                doc_data = frappe.db.get_value(
                    doctype,
                    first_docname,
                    fields,
                    as_dict=True
                ) or {}

                doc_ctx = frappe._dict(doc_data)

                doc_ctx.name = ", ".join(docnames)

                doc_ctx.invoice_count = len(docnames)

                email_subject = frappe.render_template(
                    subject,
                    doc_ctx
                )

            attachments = get_party_attachments(
                doctype=doctype,
                docnames=docnames,
                is_single=is_single,
                print_format=print_format,
                multi_print_format=multi_print_format,
            )

            # frappe.sendmail(
            #     # recipients=[recipient_email],
            #     recipients=[e.strip() for e in recipient_email.split(",") if e.strip()],
            #     sender=sender,
            #     subject=email_subject,
            #     message=email_content,
            #     attachments=attachments,
            #     reference_doctype=doctype,
            #     reference_name=first_docname,
            # )
            try:
                frappe.sendmail(
                    recipients=[e.strip() for e in recipient_email.split(",") if e.strip()],
                    sender=sender,
                    subject=email_subject,
                    message=email_content,
                    attachments=attachments,
                    reference_doctype=doctype,
                    reference_name=first_docname,
                )

                # Update status only after successful send
                if status_field:
                    for dn in docnames:
                        frappe.db.set_value(
                            doctype,
                            dn,
                            status_field,
                            status_field_value
                        )

                    frappe.db.commit()

            except Exception:
                frappe.log_error(
                    frappe.get_traceback(),
                    f"Bulk Mail Failed for {doctype}: {', '.join(docnames)}"
                )


        return

    for docname in docs:

        recipient_email = get_recipient_email(
            doctype,
            docname,
            doc_field,
            parent_field
        )

        if not recipient_email:
            continue

        doc = frappe.get_doc(doctype, docname)

        ctx = doc.as_dict()
        ctx["name"] = docname

        if template_body:
            email_content = frappe.render_template(
                template_body,
                ctx
            )
        else:
            email_content = content or ""

        email_content = html.unescape(email_content)

        email_subject = f"{doctype} : {docname}"

        if subject:
            fields = get_doc_fields_from_subject(subject)

            doc_data = frappe.db.get_value(
                doctype,
                docname,
                fields,
                as_dict=True
            ) or {}

            doc_ctx = frappe._dict(doc_data)
            doc_ctx.name = docname

            email_subject = frappe.render_template(
                subject,
                doc_ctx
            )

        attachments = get_single_doc_attachments(
            doctype,
            docname,
            is_single,
            print_format,
            multi_print_format
        )

        # frappe.sendmail(
        #     # recipients=[recipient_email],
        #     recipients=[e.strip() for e in recipient_email.split(",") if e.strip()],
        #     sender=sender,
        #     subject=email_subject,
        #     message=email_content,
        #     attachments=attachments,
        #     reference_doctype=doctype,
        #     reference_name=docname,
        # )
        try:
            frappe.sendmail(
                recipients=[e.strip() for e in recipient_email.split(",") if e.strip()],
                sender=sender,
                subject=email_subject,
                message=email_content,
                attachments=attachments,
                reference_doctype=doctype,
                reference_name=docname,
            )
            # print("line 297",status_field)
            # print("line 298",status_field_value)
            # Update status only after successful send
            if status_field:
                frappe.db.set_value(
                    doctype,
                    docname,
                    status_field,
                    status_field_value
                )
                frappe.db.commit()

        except Exception:
            frappe.log_error(
                frappe.get_traceback(),
                f"Bulk Mail Failed for {doctype}: {docname}"
            )

def get_recipient_email(
    doctype,
    docname,
    doc_field,
    parent_field=None
):
    if parent_field:

        linked_doc = frappe.db.get_value(
            doctype,
            docname,
            doc_field
        )

        if not linked_doc:
            return None

        meta = frappe.get_meta(doctype)
        link_df = meta.get_field(doc_field)

        parent_doctype = link_df.options

        return frappe.db.get_value(
            parent_doctype,
            linked_doc,
            parent_field
        )

    return frappe.db.get_value(
        doctype,
        docname,
        doc_field
    )


def get_single_doc_attachments(
    doctype,
    docname,
    is_single,
    print_format,
    multi_print_format
):
    writer = PdfWriter()

    formats = (
        [print_format]
        if cint(is_single)
        else multi_print_format
    )

    doc = frappe.get_doc(doctype, docname)

    for fmt in formats:

        if not fmt:
            continue

        html_content = frappe.get_print(
            doctype,
            docname,
            print_format=fmt,
            doc=doc,
            as_pdf=False
        )

        pdf_bytes = get_pdf(html_content)

        reader = PdfReader(io.BytesIO(pdf_bytes))

        for page in reader.pages:
            writer.add_page(page)

    output = io.BytesIO()
    writer.write(output)

    return [{
        "fname": f"{docname}.pdf",
        "fcontent": output.getvalue()
    }]


def get_party_attachments(
    doctype,
    docnames,
    is_single,
    print_format,
    multi_print_format
):
    writer = PdfWriter()

    formats = (
        [print_format]
        if cint(is_single)
        else multi_print_format
    )

    for docname in docnames:

        doc = frappe.get_doc(doctype, docname)

        for fmt in formats:

            if not fmt:
                continue

            html_content = frappe.get_print(
                doctype,
                docname,
                print_format=fmt,
                doc=doc,
                as_pdf=False
            )

            pdf_bytes = get_pdf(html_content)

            reader = PdfReader(io.BytesIO(pdf_bytes))

            for page in reader.pages:
                writer.add_page(page)

    output = io.BytesIO()
    writer.write(output)

    return [{
        "fname": f"{doctype}_bulk.pdf",
        "fcontent": output.getvalue()
    }]


def get_doc_fields_from_subject(subject):
    if not subject:
        return []

    fields = re.findall(
        r"\{\{\s*([a-zA-Z0-9_]+)\s*\}\}",
        subject
    )

    blacklist = {
        "if",
        "else",
        "for",
        "endfor",
        "endif",
        "True",
        "False",
        "none",
        "None",
    }

    return list(
        set(f for f in fields if f not in blacklist)
    )
@frappe.whitelist()
def get_party_email_details(doctype, docs, doc_field, parent_field=None, party_field=None):
    docs = frappe.parse_json(docs)
    
    result = []
    for docname in docs:
        email = get_recipient_email(doctype, docname, doc_field, parent_field)
        
        party = None
        if party_field:
            party = frappe.db.get_value(doctype, docname, party_field)
        
        result.append({
            "docname": docname,
            "customer": party or frappe.db.get_value(doctype, docname, doc_field),
            "email": email or ""
        })
    
    return result
# @frappe.whitelist()
# def bulk_mail_sales_invoice(
#     doctype,
#     docs,
#     doc_field,
#     parent_field=None,
#     recipients=None,
#     is_single=1,
#     print_format=None,
#     multi_print_format=None,
#     subject=None,
#     content=None,
#     sender=None,
#     email_template=None,
#     party_wise_mail=0,
# ):
#     docs = frappe.parse_json(docs)
#     multi_print_format = frappe.parse_json(multi_print_format or [])
#     template_subject = None
#     template_body = None
#     if not docs:
#         frappe.throw("No Records Selected For Bulk Mail")
#     if email_template:
#         template = frappe.get_doc("Email Template", email_template)
#         template_body = template.response
#     for docname in docs:
#         print("line 86",doctype)
#         print("line 87",docname)
#         print("line 88",doc_field)
#         print("line 89",parent_field)
#         if parent_field:
#             linked_doc = frappe.db.get_value(doctype, docname, doc_field)
#             if not linked_doc:
#                 continue

#             meta = frappe.get_meta(doctype)
#             link_df = meta.get_field(doc_field)
#             parent_doctype = link_df.options

#             recipient_email = frappe.db.get_value(
#                 parent_doctype,
#                 linked_doc,
#                 parent_field
#             )
#         else:
#             recipient_email = frappe.db.get_value(
#                 doctype,
#                 docname,
#                 doc_field
#             )

#         if not recipient_email:
#             continue
        
#         doc = frappe.get_doc(doctype, docname)
#         ctx = doc.as_dict()
#         ctx["name"] = docname

      
#         email_content = content or ""

#         if template_body:
#             email_content = frappe.render_template(template_body, ctx)
#         else :
#             email_content = content
#         email_content = html.unescape(email_content)
#         email_subject = f"{doctype} : {docname}"

#         if subject:
#             fields = get_doc_fields_from_subject(subject)
#             doc_data = frappe.db.get_value(
#                 doctype,
#                 docname,
#                 fields,
#                 as_dict=True
#             ) or {}

#             doc_ctx = frappe._dict(doc_data)
#             doc_ctx.name = docname   # allow {{name}}

#             email_subject = frappe.render_template(
#                 subject,
#                 doc_ctx   # direct context
#             )

#         attachments = _get_attachments(
#             doctype,
#             docname,
#             is_single,
#             print_format,
#             multi_print_format
#         )

#         frappe.sendmail(
#             recipients=[recipient_email],
#             sender=sender,
#             subject=email_subject,
#             message=email_content,
#             # content=content,
#             attachments=attachments,
#             reference_doctype=doctype,
#             reference_name=docname
#         )
        
# def _get_attachments(doctype, docname, is_single, print_format, multi_print_format):
#     attachments = []

#     writer = PdfWriter()

#     formats = (
#         [print_format]
#         if int(is_single)
#         else multi_print_format
#     )

#     doc = frappe.get_doc(doctype, docname)

#     for fmt in formats:
#         if not fmt:
#             continue

#         # same logic as your hns_download_pdf
#         html = frappe.get_print(
#             doctype,
#             docname,
#             print_format=fmt,
#             doc=doc,
#             as_pdf=False
#         )

#         pdf_bytes = get_pdf(html)

#         reader = PdfReader(io.BytesIO(pdf_bytes))
#         for page in reader.pages:
#             writer.add_page(page)

#     output = io.BytesIO()
#     writer.write(output)

#     attachments.append({
#         "fname": f"{docname}.pdf",
#         "fcontent": output.getvalue()
#     })

#     return attachments
# def get_doc_fields_from_subject(subject):
#     if not subject:
#         return []

#     # match {{customer}} {{name}} {{posting_date}}
#     fields = re.findall(r"\{\{\s*([a-zA-Z0-9_]+)\s*\}\}", subject)

#     # remove jinja reserved words
#     blacklist = {
#         "if","else","for","endfor","endif",
#         "True","False","none","None"
#     }

#     return list(set(f for f in fields if f not in blacklist))

