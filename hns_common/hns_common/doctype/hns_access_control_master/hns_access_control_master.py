# Copyright (c) 2026, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.permissions import get_roles

class HnsAccessControlMaster(Document):
	# pass
	def before_save(self):
		if not frappe.get_meta(self.doc_type).has_field("custom_is_confidential"):
			doc_type = frappe.get_doc('DocType', self.doc_type)

			if doc_type.custom:
				doc_type.append("fields", {
					"label":"Is Confidential",
					"fieldname":"custom_is_confidential",
					"fieldtype":"Check"	
				})
				doc_type.save()
			else:
				if frappe.get_meta(self.doc_type).has_field(self.insert_after):
					doc = frappe.new_doc("Custom Field")
					doc.dt = self.doc_type
					doc.label = "Is Confidential"
					doc.fieldname = "custom_is_confidential"	
					doc.fieldtype="Check"
					doc.insert_after = self.insert_after
					doc.insert()
				else:
					fields = doc_type.fields
					for row in fields:
						if row.fieldname == self.insert_after:
							doc = frappe.new_doc("Custom Field")
							doc.dt = self.doc_type
							doc.label = "Is Confidential"
							doc.fieldname = "custom_is_confidential"
							doc.fieldtype="Check"
							doc.insert_after = row.fieldname
							doc.insert()
							break
		else:			
			doc_type = frappe.get_doc('DocType', self.doc_type)

			if not doc_type.custom and doc_type.issingle == 0:
				doc = frappe.get_doc("Custom Field", {"dt":self.doc_type,"fieldname":"custom_is_confidential","fieldtype":"Check"})			

				fields = doc_type.fields
				for row in doc_type.fields:
					if not doc_type.custom:									
						if row.fieldname != doc.insert_after:
							# print("line no 30 : ",doc.insert_after)
							insertdata = row.fieldname
							if self.insert_after == insertdata:
								inst_aftr = row.fieldname
								# print("line no 34 : ",inst_aftr)
								doc.db_set("insert_after", inst_aftr)
        
	def on_trash(self):
		if frappe.db.exists("Custom Field", {"dt":self.doc_type,"fieldname":"custom_is_confidential","fieldtype":"Check"}):
			doc1 = frappe.get_doc("Custom Field", {"dt":self.doc_type,"fieldname":"custom_is_confidential","fieldtype":"Check"})
			doc1.delete()
			frappe.msgprint("Custom Field {0} Delete !!!".format(doc1))


def get_access_control_master(user,doctype):
	
	user = get_user(user)
	user_roles = get_user_roles(user)
 
	access_control = frappe.db.get_value("Hns Access Control Master",{"doc_type":doctype},["name"],as_dict=1)
	if access_control:
		allow_role = frappe.get_all("User Role",{"parent":access_control.name},pluck="role")
		allow_user = frappe.get_all("Multi User",{"parent":access_control.name},pluck="user")

		if allow_role or allow_user:
			if allow_role:
				if any(u in allow_role for u in user_roles):
					return

			if allow_user:

				if user in allow_user:
					return

			if frappe.db.exists("Custom Field",{"dt":doctype,"fieldname":"custom_is_confidential"}):

				return f"`tab{doctype}`.custom_is_confidential = 0"
		return
	else:
		return

def get_user_roles(user: Document | None) -> list[str]:
	return get_roles(get_user(user))


def get_user(user: Document | None) -> Document:
	return user or frappe.session.user
