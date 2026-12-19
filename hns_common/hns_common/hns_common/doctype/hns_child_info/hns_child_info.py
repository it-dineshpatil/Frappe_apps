# Copyright (c) 2026, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt
import json
import frappe
from frappe.model.document import Document


class HnsChildInfo(Document):
	pass

@frappe.whitelist()
def save_items_columns(doctype,columns):
    doctype = frappe.form_dict.doctype
    columns = json.loads(frappe.form_dict.columns or "[]")

    parent = frappe.get_all(
        "Hns Child Info",
        filters={"doctype_name": doctype},
        pluck="name"
    )

    if parent:
        parent = parent[0]
    else:
        parent = frappe.get_doc({
            "doctype": "Hns Child Info",
            "doctype_name": doctype
        }).insert(ignore_permissions=True).name

    existing_items = frappe.get_all(
        "Hns Child Info Items",
        filters={"parent": parent},
        fields=["name", "column"]
    )

    existing_map = {i.column: i.name for i in existing_items}
    incoming_fields = []

    for idx, col in enumerate(columns, start=1):
        fieldname = col.get("fieldname")
        c_group = col.get("group") or ""
        incoming_fields.append(fieldname)

        if fieldname in existing_map:
            frappe.db.set_value(
                "Hns Child Info Items",
                existing_map[fieldname],
                {
                    "width": col.get("width", 1),
                    "column_group":c_group,
                    "sticky": 1 if col.get("sticky") else 0,
                    "apply_total": 1 if col.get("apply_total") else 0,
                    "idx": idx
                }
            )
        else:
            frappe.get_doc({
                "doctype": "Hns Child Info Items",
                "parent": parent,
                "parenttype": "Hns Child Info",
                "parentfield": "items",
                "column": fieldname,
                "column_group":c_group,
                "width": col.get("width", 1),
                "sticky": 1 if col.get("sticky") else 0,
                "apply_total": 1 if col.get("apply_total") else 0,
                "idx": idx
            }).insert(ignore_permissions=True)

    for col, name in existing_map.items():
        if col not in incoming_fields:
            frappe.delete_doc("Hns Child Info Items", name, ignore_permissions=True)

    frappe.db.commit()
    return "updated"

@frappe.whitelist()
def get_items_columns(doctype):
    doctype =  frappe.form_dict.doctype
    sql = f"""
            select t1.doctype_name ,t2.column,t2.width,t2.sticky,t2.column_group,t2.apply_total from `tabHns Child Info` as t1
            left join `tabHns Child Info Items` as t2 on t1.name = t2.parent
            where t1.doctype_name = '{doctype}'
            order by t2.idx
        """
    res = frappe.db.sql(sql, as_dict=True)
    # print("line 8",res)
    if len(res) > 1:
        frappe.response["message"] = {
            "fields": res
        }
    else:
        return {
            "fields": []
        }