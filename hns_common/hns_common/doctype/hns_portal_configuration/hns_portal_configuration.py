# Copyright (c) 2026, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document



class HnsPortalConfiguration(Document):
    pass

import frappe
from frappe.model.document import Document


class HnsPortalConfiguration(Document):
    pass


def get_portal_configuration_master(user, doctype):
    user = user or frappe.session.user

    if user == "Administrator":
        return None
    
    if doctype.startswith("Hns Portal Configuration"):
        return None
   
    if not frappe.db.table_exists("Hns Portal Configuration"):
        return None
    
    user_roles = set(frappe.get_roles(user))
    conditions = []

    configs = frappe.get_all("Hns Portal Configuration", fields=["name", "mode"])

    for config in configs:
        mode = config.mode  
        if doctype == mode:
            field = "name"
        else:
            link_fields = [
                df.fieldname
                for df in frappe.get_meta(doctype).get_link_fields()
                if df.options == mode
            ]
            if not link_fields:
                continue
            field = link_fields[0]  # e.g. "customer"

        entries = frappe.get_all(
            "Hns Portal Configuration Details",
            filters={"parent": config.name},
            fields=["document_name", "user", "role"],
        )

        user_is_mentioned = False
        allowed = set()

        for row in entries:
            if not row.get("document_name"):
                continue

            assigned_users = [u.strip() for u in (row.get("user") or "").split(",") if u.strip()]
            assigned_roles = [r.strip() for r in (row.get("role") or "").split(",") if r.strip()]

            if user in assigned_users or user_roles.intersection(assigned_roles):
                user_is_mentioned = True
                allowed.add(row.document_name)

        if not user_is_mentioned:
            continue

        names = ", ".join(frappe.db.escape(n) for n in allowed)
        conditions.append(f"`tab{doctype}`.`{field}` IN ({names})")

    return " AND ".join(conditions) if conditions else None