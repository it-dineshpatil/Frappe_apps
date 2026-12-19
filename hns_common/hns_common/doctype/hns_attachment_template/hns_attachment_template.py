# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import json
import frappe
from frappe.model.document import Document


class HnsAttachmentTemplate(Document):
	
	def before_save(self):
		target_doctype = self.doc_type
		
		if not frappe.db.exists("Custom Field", {"dt": target_doctype, "fieldname": "custom_hns_attachment"}):
			meta = frappe.get_meta(target_doctype)
			last_field = meta.fields[-1].fieldname if meta.fields else ""

			doc = frappe.new_doc("Custom Field")
			doc.dt = target_doctype
			doc.label = "Hns Attachment"
			doc.fieldname = "custom_hns_attachment"
			doc.fieldtype = "Tab Break"
			doc.insert_after = last_field
			doc.insert()
			
				
		if not frappe.db.exists("Custom Field", {"dt": target_doctype, "fieldname": "custom_attachment_template"})	:
			doc = frappe.new_doc("Custom Field")
			doc.dt = target_doctype
			doc.label = "Attachment Template"
			doc.fieldname = "custom_attachment_template"
			doc.fieldtype = "Link"
			doc.options = "Hns Attachment Template"
			doc.link_filters = json.dumps([["Hns Attachment Template", "disable", "=", 0],
                                ['Hns Attachment Template', 'doc_type', '=', target_doctype]])
			doc.insert_after = "custom_hns_attachment"
			doc.insert()
   
		if not frappe.db.exists("Custom Field", {"dt": target_doctype, "fieldname": "attachment_details"}):
			doc = frappe.new_doc("Custom Field")
			doc.dt = target_doctype
			doc.label = "Hns Doc Attachment"
			doc.fieldname = "attachment_details"
			doc.fieldtype = "Table"
			doc.options = "Hns Doc Attachment"  
			doc.insert_after = "custom_attachment_template"
			doc.insert()
		else :
			attachment_details = frappe.get_doc("Custom Field", {"dt": target_doctype, "fieldname": "attachment_details"})
			attachment_details.label = "Hns Doc Attachment"
			attachment_details.options = "Hns Doc Attachment"
			attachment_details.insert_after = "custom_attachment_template"
			attachment_details.save()
   
		if not frappe.db.exists("Client Script", {"dt": target_doctype, "name":f"{target_doctype} - Fetch Attachment Template"}):
			client_script = frappe.new_doc("Client Script")
			client_script.name = f"{target_doctype} - Fetch Attachment Template"
			client_script.__newname = f"{target_doctype} - Fetch Attachment Template"
			client_script.dt = target_doctype 
			client_script.view = "Form" 
			client_script.enabled = 1
			client_script.script = f"""
frappe.ui.form.on('{target_doctype}',  {{
	custom_attachment_template: function(frm) 
	{{
		if(frm.doc.custom_attachment_template)
			hns.fetch_template_detail(frm);
	}}
}});
"""
			client_script.insert(ignore_permissions=True)
			client_script.save()
  
		frappe.msgprint(f"'HNS Attachment' tab and table added to {target_doctype}")
		
