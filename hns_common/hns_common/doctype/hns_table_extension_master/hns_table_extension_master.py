# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class HnsTableExtensionMaster(Document):
	
	def on_trash(self):
		doc_type = ["Journal Entry", "GL Entry", "Purchase Invoice", "Sales Invoice"]
		if self.name in doc_type:
			frappe.throw(f"You can't delete this entry: <b>{self.name}</b>.")

  
def add_ext_field_value_onload(self,method):        
	if self.doctype in ["Hns Table Extension Master","GL Entry","DefaultValue","Activity Log"]: return
	ext_table = get_ext_table_list()
	# bootinfo = get_bootinfo()
	if "Hns Table Extension Master" in ext_table: #bootinfo["ext_table_list"]
		if self.doctype in ext_table: #bootinfo["ext_table_list"]
			ext_mst = frappe.get_doc("Hns Table Extension Master", self.doctype)
			if ext_mst and frappe.db.exists(f"Hns {self.doctype} Ext", f"{ext_mst.name}-{self.name}"):
				ext_doc = frappe.get_doc(f"Hns {self.doctype} Ext", f"{self.doctype}-{self.name}")
				if ext_mst.fields:
					ext_doc_upd = {}
					for e in ext_mst.fields:
						ext_doc_upd[e.field_name] = ext_doc.get(e.extend_field_name)
					if ext_doc_upd:
						self.update(ext_doc_upd)
      
def ext_field_value_save(self,method):  
	if self.doctype in ["Hns Table Extension Master","GL Entry","DefaultValue","Activity Log"]: return
	try:
		ext_table = get_ext_table_list() 
		# bootinfo = get_bootinfo()  
		if "Hns Table Extension Master" in ext_table: #bootinfo["ext_table_list"]
			if self.doctype in ext_table: #bootinfo["ext_table_list"]
				ext_field_save(self,self.doctype)
				if method == "before_submit":
					if self.doctype in ["Sales Invoice","Purchase Invoice","Journal Entry"]:
						ext_field_save(self,"GL Entry")
	except:
		pass
	

  
def ext_field_save(self,doctype):
	ext_table = get_ext_table_list()
	if doctype not in ext_table: return
	# bootinfo = get_bootinfo()
	ext_mst = frappe.get_doc("Hns Table Extension Master", doctype)
	if ext_mst:
		if ext_mst.fields:
			ext_doc_upd = {}
			for e in ext_mst.fields:
				ext_doc_upd[e.extend_field_name] = self.get(e.field_name)
			if ext_doc_upd:
				if frappe.db.exists(f"Hns {doctype} Ext", f"{doctype}-{self.name}"):
					ext_doc = frappe.get_doc(f"Hns {doctype} Ext", f"{doctype}-{self.name}")
					ext_doc.ref_voucher = self.name          
					if doctype == "GL Entry":
						ext_doc.ref_doctype = self.doctype     
					ext_doc.update(ext_doc_upd)
					ext_doc.save(ignore_permissions=True)
				else:
					ext_doc = frappe.new_doc(f"Hns {doctype} Ext")
					ext_doc.ref_voucher = self.name
					if doctype == "GL Entry":
						ext_doc.ref_doctype = self.doctype
					ext_doc.update(ext_doc_upd)
					ext_doc.insert(ignore_permissions=True, ignore_links=True, ignore_mandatory=True)
     
def ext_field_data_delete(self, method):
	if self.doctype in ["Hns Table Extension Master","GL Entry"]: return
	ext_field_delete(self,self.doctype)
	if self.doctype in ["Sales Invoice","Purchase Invoice","Journal Entry"]:
		ext_field_delete(self,"GL Entry")
  
def ext_field_delete(self,doctype):    	
	ext_table = get_ext_table_list()
	if doctype not in ext_table: return
	if frappe.db.exists(f"Hns {doctype} Ext", f"{doctype}-{self.name}"):
		frappe.delete_doc(f"Hns {doctype} Ext", f"{doctype}-{self.name}", ignore_permissions=True)         
  
def get_ext_table_list():
	ext_table = frappe.get_all("Hns Table Extension Master",filters={"disabled":0},pluck="name") 
	ext_table.append("Hns Table Extension Master")     
	return ext_table