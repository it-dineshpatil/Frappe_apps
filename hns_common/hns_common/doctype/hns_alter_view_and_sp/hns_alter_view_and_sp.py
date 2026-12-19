# Copyright (c) 2025, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
import re

class HnsAlterViewandSP(Document):
	def before_insert(self):
		self.view_sp_name = self.view_sp_name.replace(" ","_") if " " in self.view_sp_name else self.view_sp_name
		if self.mode == "View":     
			self.name = f"HnsView_{frappe.scrub(self.doctypes)}_{self.view_sp_name}" if not re.findall(f"HnsView_{frappe.scrub(self.doctypes)}",self.view_sp_name) else self.view_sp_name
		elif self.mode == "Browse":
			self.name = f"HnsBrowse_{frappe.scrub(self.doctypes)}_{self.view_sp_name}" if not re.findall(f"HnsBrowse_{frappe.scrub(self.doctypes)}",self.view_sp_name) else self.view_sp_name
		else:
			self.name = f"HnsSp_{frappe.scrub(self.doctypes)}_{self.view_sp_name}" if not re.findall(f"HnsSp_{frappe.scrub(self.doctypes)}",self.view_sp_name) else self.view_sp_name
		self.flags.name_set = True
	    
	def before_save(self):
		self.view_sp_name = self.view_sp_name.replace(" ","_") if " " in self.view_sp_name else self.view_sp_name
		if self.mode == "View":
			view_name = f"HnsView_{frappe.scrub(self.doctypes)}_{self.view_sp_name}" if not re.findall(f"HnsView_{frappe.scrub(self.doctypes)}",self.view_sp_name) else self.view_sp_name
			# print("line 27",view_name)
			view_query = f"""
				CREATE OR REPLACE VIEW {view_name} AS
				{self.query}
			"""	
			# print("line 27",view_query)
			frappe.db.sql_ddl(view_query)
		elif self.mode == "Browse":
			view_name = f"HnsBrowse_{frappe.scrub(self.doctypes)}_{self.view_sp_name}" if not re.findall(f"HnsBrowse_{frappe.scrub(self.doctypes)}",self.view_sp_name) else self.view_sp_name
			view_query = f"""
				CREATE OR REPLACE VIEW {view_name} AS
				{self.query}
			"""
			frappe.db.sql_ddl(view_query)
		else:
			sp_name = f"HnsSp_{frappe.scrub(self.doctypes)}_{self.view_sp_name}" if not re.findall(f"HnsSp_{frappe.scrub(self.doctypes)}",self.view_sp_name) else self.view_sp_name
			sp_name_find = re.findall(self.view_sp_name,self.query)
			if not sp_name_find:
				frappe.throw(f"SP Name:{self.view_sp_name} not match with Query SP Name")
			else:				
				self.query = self.query.replace(self.view_sp_name, f"HnsSp_{frappe.scrub(self.doctypes)}_{self.view_sp_name}") if not re.findall(f"HnsSp_{frappe.scrub(self.doctypes)}",self.view_sp_name) else self.query
				frappe.db.sql_ddl(f"""
					DROP PROCEDURE IF EXISTS {sp_name}
				""")
				frappe.db.sql_ddl(self.query)
    
	def on_trash(self):
		if (self.mode == "View" or self.mode == "Browse"):
			frappe.db.sql_ddl(f"""
				drop view if exists {self.name}
    		""")
		else:
			frappe.db.sql_ddl(f"""
				drop procedure if exists {self.name}
			""")
   
	@frappe.whitelist()
	def run_sp(self):
		query = f"CALL `{self.name}`()"
		frappe.db.sql(query)
		# frappe.db.commit()
		return "Stored Procedure executed successfully"
  

	@frappe.whitelist()
	def run_view(self,docname):
		query = f"SELECT * FROM `{docname}` LIMIT 1"
		result = frappe.db.sql(query, as_dict=True)
		if len(result) > 0:
			msg ="Your View Query is Run Correct"
		else :
			msg ="Your View Query is Run  not Correct"
		return  msg