import frappe
from frappe.desk.doctype.workspace.workspace import last_sequence_id
from json import loads

@frappe.whitelist()
def clone_workspace(page_name, new_page):
    if not loads(new_page):
        return

    new_page = loads(new_page)

    if page_name and new_page:
        old_doc = frappe.get_doc("Workspace", page_name)
        doc = frappe.copy_doc(old_doc)
        doc.title = new_page.get("title")
        doc.icon = new_page.get("icon")
        doc.indicator_color = new_page.get("indicator_color")
        doc.parent_page = new_page.get("parent") or ""
        doc.public = new_page.get("is_public")
        doc.for_user = ""
        doc.label = doc.title
        doc.module = ""
        if not doc.public:
            doc.for_user = new_page.get("for_user") or doc.for_user or frappe.session.user
            doc.label = f"{doc.title}-{doc.for_user}"
        doc.name = doc.label
        if old_doc.public == doc.public:
            doc.sequence_id += 0.1
        else:
            doc.sequence_id = last_sequence_id(doc) + 1
        doc.insert(ignore_permissions=True)    

        return doc.name             
