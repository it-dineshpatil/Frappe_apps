# Copyright (c) 2026, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import create_batch, getdate


class HnsDataTrimmingMaster(Document):

    def data_trimming(self, doctype, condition):
        if "System Manager" not in frappe.get_roles():
            frappe.throw("You are not authorized to delete records.")

        frappe.db.delete(doctype, condition)


@frappe.whitelist()
def all_trimming_data(date):
    frappe.only_for("System Manager")

    frappe.enqueue(
        run_trimming,
        queue="long",
        timeout=14400,
        job_id="hns_data_trimming",
        deduplicate=True,
        date=str(getdate(date)),
    )
    frappe.msgprint("Data trimming has started in the background.")


def run_trimming(date):
    masters = frappe.get_all(
        "Hns Data Trimming Master", filters={"disable": 0}, pluck="name"
    )

    for master in masters:
        try:
            trim_doctype(master, date)
        except Exception:
            frappe.db.rollback()
            frappe.log_error(title=f"Data trimming failed: {master}")


# def trim_doctype(master, date):
#     tdoc = frappe.get_doc("Hns Data Trimming Master", master)
#     doctype = tdoc.ref_doctype
#     date_field = tdoc.date_field
#     meta = frappe.get_meta(doctype)

#     if date_field not in ("creation", "modified") and not meta.has_field(date_field):
#         frappe.throw(f"Invalid date field {date_field} for {doctype}")

#     child_doctypes = {
#         d.options for d in meta.fields
#         if d.fieldtype in ("Table", "Table MultiSelect")
#     }

#     names = frappe.db.sql_list(f"""
#         SELECT name
#         FROM `tab{doctype}`
#         WHERE `{date_field}` <= %(date)s
#     """, {"date": date})

    
#     for batch in create_batch(names, 1000):
#         for child_dt in child_doctypes:
#             tdoc.data_trimming(
#                 child_dt,
#                 {"parent": ["in", list(batch)], "parenttype": doctype},
#             )

#         tdoc.data_trimming(doctype, {"name": ["in", list(batch)]})

#         frappe.db.commit()
def trim_doctype(master, date):
    tdoc = frappe.get_doc("Hns Data Trimming Master", master)
    doctype = tdoc.ref_doctype
    date_field = tdoc.date_field
    meta = frappe.get_meta(doctype)

    if date_field not in ("creation", "modified") and not meta.has_field(date_field):
        frappe.throw(f"Invalid date field {date_field} for {doctype}")

    child_doctypes = {
        d.options for d in meta.fields
        if d.fieldtype in ("Table", "Table MultiSelect")
    }

    # children first, then parent, all in one transaction
    for child_dt in child_doctypes:
        frappe.db.sql(
            f"""
            DELETE FROM `tab{child_dt}`
            WHERE parenttype = %(parenttype)s
              AND EXISTS (
                  SELECT 1
                  FROM `tab{doctype}` p
                  WHERE p.name = `tab{child_dt}`.parent
                    AND p.`{date_field}` <= %(date)s
              )
            """,
            {"parenttype": doctype, "date": date},
        )

    frappe.db.sql(
        f"DELETE FROM `tab{doctype}` WHERE `{date_field}` <= %(date)s",
        {"date": date},
    )

    frappe.db.commit()