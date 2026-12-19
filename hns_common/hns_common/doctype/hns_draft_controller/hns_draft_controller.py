# Copyright (c) 2026, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class HnsDraftController(Document):
    def validate(self):
        if not self.user_limit or self.user_limit <= 0:
            frappe.throw("User Limit must be greater than zero.")

        if not self.document_limit or self.document_limit <= 0:
            frappe.throw("Document Limit must be greater than zero.")


def draft_entry_check(self,method):
    user = frappe.session.user
    if not frappe.db.exists("Hns Draft Controller", self.doctype):
        return
    ops_limit = frappe.db.get_value(
        "Hns Draft Controller",
        {"name": self.doctype,"disabled":0},
        ["user_limit", "document_limit", "approve_limit"],
        as_dict=True
    )
    if not ops_limit:
        return
    # User-specific draft limit
    if ops_limit.user_limit and frappe.utils.cint(ops_limit.user_limit) > 0:
        count = frappe.db.sql(
            f"""SELECT COUNT(*) FROM `tab{self.doctype}` 
                WHERE owner=%s AND docstatus=0 and name !='{self.name}'""",
            (user,),
        )[0][0]

        if count >= frappe.utils.cint(ops_limit.user_limit):
            frappe.throw(
                f"Draft limit reached: Maximum {ops_limit.user_limit} {self.doctype}(s) allowed per user."
            )

    # Global draft limit
    if ops_limit.document_limit and frappe.utils.cint(ops_limit.document_limit) > 0:
        
        count = frappe.db.sql(
            f"""SELECT COUNT(*) FROM `tab{self.doctype}` 
                WHERE docstatus=0 and name !='{self.name}'"""
        )[0][0]

        if count >= frappe.utils.cint(ops_limit.document_limit):
            frappe.throw(
                f"Draft limit reached: Maximum {ops_limit.document_limit} {self.doctype}(s) allowed in total."
            )
    # Approval draft limit
    if ops_limit.approve_limit and frappe.utils.cint(ops_limit.approve_limit) > 0:
        count = frappe.db.sql(
            f"""SELECT COUNT(*) FROM `tab{self.doctype}` 
                WHERE docstatus=0 and name !='{self.name}'"""
        )[0][0]

        if count >= frappe.utils.cint(ops_limit.approve_limit):
            frappe.throw(
                f"Draft limit reached: Maximum {ops_limit.approve_limit} {self.doctype}(s) allowed in total."
            )