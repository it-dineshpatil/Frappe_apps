# Copyright (c) 2024, HNS and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from datetime import datetime, timedelta

from frappe.permissions import get_doctypes_with_read
class HnsSeriesController(Document):	
	
	def validate(self):
		self.validate_fields_in_conditions()

	def validate_fields_in_conditions(self):
		if self.has_value_changed("doctype_name"):
			docfields = [x.fieldname for x in frappe.get_meta(self.doctype_name).fields]
			for condition in self.conditions:
				if condition.field not in docfields:
					frappe.throw(
						_("{0} is not a field of doctype {1}").format(
							frappe.bold(condition.field), frappe.bold(self.doctype_name)
						)
					)		
	@frappe.whitelist()
	def get_naming_series(self):
			return frappe.get_meta(self.doctype_name).get_naming_series_options()
	
	@frappe.whitelist()
	def get_transactions(self):
		readable_doctypes = set(get_doctypes_with_read())

		standard = frappe.get_all("DocField", {"fieldname": "naming_series"}, "parent", pluck="parent")
		custom = frappe.get_all("Custom Field", {"fieldname": "naming_series"}, "dt", pluck="dt")		

		return sorted(readable_doctypes.intersection(standard + custom))

	@frappe.whitelist()
	def get_warehouse_field(self):
		if self.doctype_name:
			standard = frappe.get_all("DocField", filters = {"parent":self.doctype_name,"options": "Warehouse"}, fields = ["label","fieldname"])
			custom = frappe.get_all("Custom Field", filters = {"dt":self.doctype_name,"options": "Warehouse"}, fields = ["label","fieldname"])		
			warehouse_field = standard + custom
			return warehouse_field

	def before_save(self):
		if not frappe.db.exists("Custom Field",{"dt":self.doctype_name, "label":"Hns Print Format"}):
			doc = frappe.new_doc("Custom Field")
			doc.dt = self.doctype_name
			doc.label = "Hns Print Format"
			doc.fieldtype="Link"
			doc.options="Print Format"
			doc.insert_after = "group_same_items"
			doc.insert()

		for i in self.user:
			if i.default_series ==1:
				sql = f"""
					SELECT count(*) FROM `tabHns Series Lock User` AS a
					LEFT JOIN `tabHns Series Controller` AS b ON b.name = a.parent
					WHERE b.doctype_name = '{self.doctype_name}' AND a.user = '{i.user}' AND a.default_series = 1 and b.name !='{self.name}'
				"""
				count = frappe.db.sql(sql, pluck=True)
				# count = data[0]['count(*)']
				if count and len(count) >0:
					if self.conditions:
						acon = []
						ms_doc = frappe.get_all("Hns Series Controller Conditions",{"parent":count[0]},['field'])
						for ms_i in ms_doc:
							acon.append(ms_i.field)
						mMatch = 0
						mrow = 0
						for a in self.conditions:
							mrow += 1
							if a.field in acon:
								mMatch += 1
						if mMatch == mrow:
							frappe.throw("Default Series Already Fixed")							
					else:
						frappe.throw("Default Series Already Fixed")
		
		if self.user:
			client_script_name = self.doctype + " for " + self.doctype_name ##+ "-" + self.series
			old_client_script_name = self.doctype + " for " + self.doctype_name + "-" + self.series

			doctype = self.doctype_name
# 			final_script = """
# frappe.ui.form.on('"""+doctype+"""', {
# 	onload(frm) {
# 		if (frappe.meta.has_field('"""+doctype+ """', "naming_series")) {
# 			hns.get_series(frm);
# 		}
# 	}
# });
# 			"""
			# final_script = new_scrip if new_scrip else final_script
			final_script = a_scrip(self.doctype_name)			

			if not frappe.db.exists("Client Script",client_script_name):

				if frappe.db.exists("Client Script",old_client_script_name):
					frappe.db.set_value("Client Script",old_client_script_name,"enabled",0)


				new_doc = frappe.new_doc("Client Script")
				new_doc.script_type = "Client"
				new_doc.name = client_script_name
				new_doc.dt = self.doctype_name
				new_doc.enabled = 1
				new_doc.script = final_script
				new_doc.insert()
			else:
				doc = frappe.get_doc("Client Script",client_script_name)
				if final_script != doc.script:
					doc.script = final_script
					doc.enabled = 1
					doc.save()
			
@frappe.whitelist()
# def series_lock(transaction_date,naming_series,doctype):
def series_lock(self,method):
	if  frappe.db.exists("Hns Series Controller", {'doctype_name':self.doctype}):
		if self.get("naming_series"):
			naming_series="" if not self.get("naming_series") else self.get("naming_series")
			date = self.get("transaction_date") or self.get("posting_date") or self.get("receive_date") 
			if date:
				series_str = self.doctype+"-"+self.get("naming_series")
				if  frappe.db.exists("Hns Series Controller", series_str):
					# frappe.throw(f"The series {series_str} does not exist.")
						add_days = frappe.db.get_value("Hns Series Controller",series_str,['add_days'])
						back_days = frappe.db.get_value("Hns Series Controller",series_str,['back_days'])
						today = datetime.now()
						future_date = today + timedelta(days=add_days)
						past_date = today - timedelta(days=back_days)
						if str(date) < str(past_date.strftime("%Y-%m-%d")) or str(date) > str(future_date.strftime("%Y-%m-%d")):					
							frappe.throw(f"Invalid Date for this series <b>{naming_series}</b><br/>Please Enter date between <b>{past_date.strftime('%d-%m-%Y')}</b> and <b>{future_date.strftime('%d-%m-%Y')}</b>")

	
def a_scrip(doctype):
	final_script = ""
	
	sql = f"""select distinct b.field from `tabHns Series Controller` a
		left join `tabHns Series Controller Conditions` b on a.name=b.parent
		where a.doctype_name ='{doctype}' and b.field <> ''
	"""		
	dt = frappe.db.sql(sql,pluck=True)
	a_str = ""

	if frappe.get_meta(doctype).has_field("custom_hns_domain"):
		if dt not in ["custom_hns_domain"]:
			dt.append("custom_hns_domain")

	if frappe.get_meta(doctype).has_field("hns_domain"):
		if dt not in ["hns_domain"]:
			dt.append("hns_domain")

	for i in dt:
		a_str += i +"""(frm) {
			if (frappe.meta.has_field('"""+doctype+"""', "naming_series")) {
				hns.get_series(frm,true);
			}
		},
		"""
	final_script = f"""frappe.ui.form.on('"""+doctype+"""', {
		onload(frm) {
			if (frappe.meta.has_field('"""+doctype+ """', "naming_series")) {
				hns.get_series(frm);
			}
		},
		"""+a_str+"""
	});"""
	# print("Line 143 ",final_script)
	return final_script
