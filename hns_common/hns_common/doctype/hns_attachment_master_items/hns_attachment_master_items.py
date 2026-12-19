# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class HnsAttachmentMasterItems(Document):

	def before_save(self):
		target_doctype = self.doc_type
		series = self.series
		if frappe.db.exists("Hns Attachment Master Items", {"doc_type": target_doctype,"name":['!=',self.name],"series":series}):
			frappe.throw(f"<b>{target_doctype}</b> Already Exists in Hns Attachment Master Items")
		else:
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
				
				doc = frappe.new_doc("Custom Field")
				doc.dt = target_doctype
				doc.label = "Attachment Details"
				doc.fieldname = "attachment_details"
				doc.fieldtype = "Table"
				doc.options = "Hns Attachment Master Details"  
				doc.insert_after = "custom_hns_attachment"
				doc.insert()
    
				client_script = frappe.new_doc("Client Script")
				client_script.name = f"{target_doctype} - Fetch Attachment Details"
				client_script.__newname = f"{target_doctype} - Fetch Attachment Details"
				client_script.dt = target_doctype 
				client_script.view = "Form" 
				client_script.enabled = 1
				client_script.script = f"""
					frappe.ui.form.on('{target_doctype}',  {{
						 naming_series: function(frm) 
						{{
							if(frm.doc.naming_series)
								hns.fetch_attachment_detail(frm);
						}},
						company:function(frm)
						{{
          					if(frm.doc.company)
								hns.fetch_attachment_detail(frm);
						}},
						onload_post_render:function(frm)
						{{
							hns.fetch_attachment_detail(frm);
						}}
         			}});
    			"""
       
				client_script.insert(ignore_permissions=True)
				client_script.save()
    
				frappe.msgprint(f"'HNS Attachment' tab and table added to {target_doctype}")
			# else:
			# 	frappe.msgprint(f"'HNS Attachment' already exists in {target_doctype}")
   

   
@frappe.whitelist()
def get_naming_series_and_company(doctype_name):
	meta = frappe.get_meta(doctype_name)
	series = meta.get_naming_series_options()
	company_value = None

	if any(df.fieldname == "company" for df in meta.fields):
		doc = frappe.get_list(doctype_name, fields=["company"], limit=1)
		if doc and doc[0].get("company"):
			company_value = doc[0].get("company")

	return {"series": series,"company": company_value}
