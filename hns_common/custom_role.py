import frappe

@frappe.whitelist()
def genrate_role_permission(old_role, new_role, doctype, name):
    if new_role:
        if not frappe.db.exists("Role",new_role):
            if name:
                existing_doc = frappe.get_doc(doctype, name)
                new_doc = frappe.copy_doc(existing_doc)
                new_doc.set('role_name', new_role)
                new_doc.save()

                pdoc = frappe.get_all("DocPerm", fields="*", filters={"role":old_role}, order_by="permlevel")
                # print("Line 13 : ",pdoc)
                for i in pdoc:
                    r_doc = frappe.get_doc("DocPerm", i.name)
                    role_doc = frappe.copy_doc(r_doc)
                    role_doc.set('role', new_role)
                    role_doc.save()
                custom_perms = frappe.get_all("Custom DocPerm", fields="*", filters=dict(role=old_role))
                for j in custom_perms:
                    r_doc = frappe.get_doc("Custom DocPerm", j.name)
                    role_doc = frappe.copy_doc(r_doc)
                    role_doc.set('role', new_role)
                    role_doc.save()
            return new_doc.name
        else:
            frappe.throw("Role Already Exists.")