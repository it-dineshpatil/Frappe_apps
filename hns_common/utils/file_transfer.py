from datetime import time
import frappe
from hns_common.custom_file import process_file
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter
from frappe.utils.background_jobs import get_jobs

@frappe.whitelist()
def transfer_local_files_to_drive():
    time_range = read_parameter(
        "Global",
        "Set Time Range For File Transfer from Local to Google Drive"
    )

    if not time_range:
        return

    start_str, end_str = time_range.split("-")
    start_hour = time(int(start_str.strip()), 0)
    end_hour = time(int(end_str.strip()), 0)

    now = frappe.utils.now_datetime().time()

    if start_hour <= end_hour:
        allowed = start_hour <= now <= end_hour
    else:
        allowed = now >= start_hour or now <= end_hour

    if not allowed:
        return

    job_name="Transfer Local Files to Google Drive"
    
    jobs = get_jobs()
    if not jobs or job_name not in jobs[frappe.local.site]:
        frappe.enqueue(job_name=job_name,job_id=job_name, method=upload_single_file_to_drive, queue="long")


def upload_single_file_to_drive():
    
    bypass_doctype = read_parameter(
        "Global",
        "By Pass Doctype for File Transfer from Local to Google Drive"
    )
    
    bypass_doctype = bypass_doctype.split(",") if bypass_doctype else ['Prepared Report', 'Repost Item Valuation', 'Website Settings', 'Data Import', 'Navbar Settings', 'GST Return Log']
     
    image_files = frappe.db.sql(f"""
        select f.name, f.attached_to_doctype from `tabFile` f
        inner join
        (
            select name,image_field from `tabDocType` where image_field is not null
        ) a on f.attached_to_field = a.image_field and f.attached_to_doctype = a.name
        union all
        select f.name, f.attached_to_doctype from `tabFile` f
        inner join
        (
            select name,image_field from `tabDocType` where issingle=1
        ) a on f.attached_to_doctype=a.name
        """,as_dict=1)

    image_file_names = [f["name"] for f in image_files]

    files = frappe.db.sql("""
        select name, attached_to_doctype
        from `tabFile`
        where uploaded_to_google_drive = 0
        and attached_to_doctype NOT IN %(bypass_doctype)s
        and (
            file_url LIKE '/private%%'
            OR file_url LIKE '/files%%'
        )
        and name NOT IN %(image_file_names)s
        LIMIT 30
        """, {"image_file_names": tuple(image_file_names), "bypass_doctype": tuple(bypass_doctype)}, as_dict=1)
    
    if not files:
        frappe.db.set_value(
            "Hns Parameters Item",
            {"parameter_name": "Set Time Range For File Transfer from Local to Google Drive"},
            "parameter_value",
            ""
        )
        frappe.db.commit()
        return

    for f in files:
        try:
            doc = frappe.get_doc("File", f.name)
            process_file(doc)
        except Exception:
            frappe.log_error(
                frappe.get_traceback(),
                f"Drive Upload Failed: {f.name}"
            )