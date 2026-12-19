import frappe

def execute():
    attachment_entry = frappe.db.sql("""
        select name from `tabHns Attachment Master Items`
        where disable = 0 
    """,as_dict=1)

    if attachment_entry:
        for i in attachment_entry:
            attach_detail = frappe.get_doc("Hns Attachment Master Items",i.name)
        
            if frappe.db.exists("Client Script", {"dt": attach_detail.doc_type, "name": f"{attach_detail.doc_type} - Fetch Attachment Details"}):
                cs_id = frappe.db.get_value("Client Script",{"dt": attach_detail.doc_type, "name": f"{attach_detail.doc_type} - Fetch Attachment Details"},"name")
                frappe.delete_doc("Client Script", cs_id, force=1)
        
            template = frappe.new_doc("Hns Attachment Template")
            template.doc_type = attach_detail.doc_type
        
            if attach_detail.attachment_details:
                for row in attach_detail.attachment_details:
                    template.append("items",{
                        "docname":row.docname,
                        "doc_type":row.doc_type,
                        "document":row.document,
                        "description":row.description,
                        "mandatory":row.mandatory
                    })
            
            template.insert(ignore_permissions=True,ignore_mandatory=True)
            template.save()
            
    frappe.db.commit()
