# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from hns_common.hns_common.doctype.hns_data_transfer_map.hns_data_transfer_map import import_map_data

class HnsDataInterChangeTool(Document):

	@frappe.whitelist()
	def get_export_doctype(self):
		records = frappe.db.get_list('Hns Data Transfer Map', filters={'transfer_mode': 'Export', 'disabled':0}, fields=['source_doctype'], order_by='creation')
		final_data = []
		for record in records:
			if record.source_doctype not in final_data:
				final_data.append(record.source_doctype)
		return final_data
	
	@frappe.whitelist()
	def get_export_details(self):		
		if self.from_date and self.to_date:
			company = ""
			fromdate = self.from_date
			todate = self.to_date

			if self.export_doctype:
				# 'export_type': 'Manually',
				# request_id,conditions,company_field = frappe.db.get_value('Hns Data Transfer Map', {'transfer_mode': 'Export', 'disabled':0, 'company': self.company, 'export_type': 'Manually', 'source_doctype':self.export_doctype}, ["export_to","conditions","select_company_field"])
				m_Data_exp = frappe.db.get_list('Hns Data Transfer Map', {'transfer_mode': 'Export', 'disabled':0, 'company': self.company, 'source_doctype':self.export_doctype}, ["export_to","conditions","select_company_field"], order_by='creation')
				if m_Data_exp:
					final_items = []
					doctype = self.export_doctype
					if m_Data_exp[0].select_company_field:
						company = self.company
					result = get_export_data(doctype, m_Data_exp[0].conditions, company, fromdate, todate)
					if result:
						for i in result:
							final_items.append({
								"ref_doctype" : self.export_doctype,
								"ref_doctype_name" : i.name,
								"request_id" : m_Data_exp[0].export_to
							})
					if final_items:
						return final_items
					else:
						frappe.throw("Record Not Found")
				else:
					frappe.throw("Please set Export Type Manually in Hns Data Transfer Map")						
			else:
				records = frappe.db.get_list('Hns Data Transfer Map', filters={'transfer_mode': 'Export', 'disabled':0, 'company': self.company, 'export_type': 'Manually'}, fields=['*'], order_by='creation')
				if records:
					final_items = []
					for i in records:
						conditions = ""
						if i.conditions:
							conditions = "AND " + str(i.conditions)
						doctype = i.source_doctype
						if i.select_company_field:
							company = self.company
						result = get_export_data(doctype, conditions, company, fromdate, todate)
						if result:
							for j in result:
								final_items.append({
									"ref_doctype" : i.source_doctype,
									"ref_doctype_name" : j.name,
									"request_id" : i.export_to
								})
					if final_items:
						return final_items
					else:
						frappe.throw("Record Not Found")
				else:
					frappe.throw("Record Not Found")


	@frappe.whitelist()
	def set_integration_request(self):
		if self.details:
			final_data = []
			for i in self.details:
				req_id = i.request_id
				ref_doctype = i.ref_doctype
				ref_docname = i.ref_doctype_name
				company = self.company
				msg,error = genrate_integration_request(req_id, ref_doctype, ref_docname, company)
				final_data.append({
					"ref_doctype" : i.ref_doctype,
					"ref_doctype_name" : i.ref_doctype_name,
					"request_id" : i.request_id,
					"message" : msg,
					"error" : error
				})
			return final_data
		
def get_export_data(doctype, conditions=None, company=None, fromdate=None, todate=None, docname=None):
	fcondition = ""
	if docname:
		fcondition += f" AND name = '{docname}'"
	if fromdate and todate:
		fcondition += f" AND creation BETWEEN '{fromdate}' AND '{todate}'"
	if company:
		fcondition += f" AND company = '{company}'"
	if conditions:
		fcondition += " AND " + str(conditions)
	sql_query = f"""
					SELECT name FROM `tab{doctype}`
					WHERE custom_data_export = 0
					{fcondition}
				"""
	# print("Line No 99 : ", sql_query)
	result = frappe.db.sql(sql_query, as_dict=1)
	# print("Line no 112 : ", result)
	return result
	
def genrate_integration_request(req_id, ref_doctype, ref_docname, company=None, tdoctype=None, export=0, get_name=None):
	msg = None
	error = None
	try:
		# website = ""
		# print("Line No 121 : ", get_name)
		# print("Line No 122 : ", ref_doctype)
		# print("Line No 123 : ", tdoctype)
		# print("Line No 124 : ", req_id)
		if frappe.db.exists("Hns Data Transfer Setting", req_id):
			tdoc = frappe.get_doc("Hns Data Transfer Setting", req_id)
		# if req_id:
		# 	website,cmp = frappe.db.get_value("Hns Data Transfer Setting", req_id, ["website", "company"])
			output = frappe.as_json(frappe.get_doc(ref_doctype, ref_docname))
			if not frappe.db.exists("Integration Request", {"custom_export_document_type":ref_doctype, "custom_export_document_name":ref_docname, "request_id":req_id, "reference_doctype":tdoctype}):
				doc = frappe.new_doc("Integration Request")
				# print("Line no 129 : ",tdoc.is_intercompany_transfer)
				# print("Line no 130 : ",tdoc.to_company)
				if tdoctype:
					doc.custom_import_document_type = tdoctype
				if tdoc.is_intercompany_transfer == 1:
					doc.integration_request_service = "Hns Data Import"
					doc.custom_company = tdoc.to_company
					doc.reference_doctype = tdoctype
				else:
					doc.integration_request_service = "Hns Data Export"
					if company:
						doc.custom_company = company
					else:
						doc.custom_company = tdoc.company
						
				doc.status = "Queued"
				doc.data = output
				doc.custom_export_document_type = ref_doctype
				doc.custom_export_document_name = ref_docname
				
				doc.request_id = req_id

				if tdoc.website:
					doc.url = tdoc.website

				doc.save(ignore_permissions=True)
				
				if get_name == 0 and export == 1:
					frappe.db.set_value(ref_doctype, ref_docname, "custom_data_export", 1, update_modified=False)
					frappe.db.set_value(ref_doctype, ref_docname, "custom_export_status", "Queued", update_modified=False)
					frappe.db.commit()
				
				if get_name == 1:
					# print("Line no 159 : ", doc.name)
					return doc.name
				# style='color:#009f24'
				msg = "<p>Export Data Successfully.</p>"
	except Exception:
		error = Exception
	return msg,error

# def generate_auto_export_data(doc, conditions=None, company=None, fromdate=None, todate=None, docname=None):
# 	if doc:
# 		doctype = doc.doctype
# 		filter = {'transfer_mode': 'Export','disabled': 0,'export_type': 'Auto','source_doctype': doctype}
# 		if frappe.db.exists('Hns Data Transfer Map', filter):
# 			company_field = frappe.db.get_value('Hns Data Transfer Map', filter, ["select_company_field"])
# 			# print("Line no 136 : ", company_field)
# 			if company_field:
# 				company = doc.get(company_field)
# 				filter['company']= company
# 				if frappe.db.exists('Hns Data Transfer Map', filter):
# 					request_id,conditions = frappe.db.get_value('Hns Data Transfer Map', filter, ["export_to","conditions"])
# 					# print("Line no 166 : ", request_id)
# 					docname = doc.name
# 					result = get_export_data(doctype, conditions, company, fromdate, todate, docname)
# 					if result:
# 						req_id = request_id
# 						ref_doctype = doctype
# 						ref_docname = docname
# 						msg,error = genrate_integration_request(req_id, ref_doctype, ref_docname, company)
# 			else:
# 				request_id,conditions = frappe.db.get_value('Hns Data Transfer Map', filter, ["export_to","conditions"])
# 				# print("Line no 150 :", request_id, conditions)
# 				docname = doc.name
# 				result = get_export_data(doctype, conditions, company, fromdate, todate, docname)
# 				if result:
# 					req_id = request_id
# 					ref_doctype = doctype
# 					ref_docname = docname
# 					msg,error = genrate_integration_request(req_id, ref_doctype, ref_docname)

@frappe.whitelist()
def import_manually_data(name, sdoctype, company, tdoctype):
	# print("Line No 198 : ", tdoctype)
	if frappe.db.exists("Hns Data Transfer Map", {"source_doctype":sdoctype, "transfer_mode":"Export", "export_type":"Manually", "company":company, "target_doctype":tdoctype}):
		export_to = frappe.db.get_value("Hns Data Transfer Map", {"source_doctype":sdoctype, "transfer_mode":"Export", "export_type":"Manually", "company":company, "target_doctype":tdoctype}, "export_to")
		if frappe.db.exists("Hns Data Transfer Setting", export_to):
			inter_company = frappe.db.get_value("Hns Data Transfer Setting", export_to, "is_intercompany_transfer")
			if inter_company == 1:
				if frappe.db.exists("Integration Request", {"custom_export_document_type":sdoctype, "custom_export_document_name":name, "request_id":export_to, "reference_doctype":tdoctype}):
					ir_name = frappe.db.get_value("Integration Request", {"custom_export_document_type":sdoctype, "custom_export_document_name":name, "request_id":export_to, "reference_doctype":tdoctype}, "name")
					# print("Line no 206 : ", ir_name)
					re_import = True
				else:
					ir_name = genrate_integration_request(export_to, sdoctype, name, company, tdoctype, get_name=1)
					# print("Line no 210 : ", ir_name)
					re_import = False
				# print("Line no 212 : ", ir_name)
				if ir_name:
					idata = import_map_data(ir_name,re_import=re_import,get_name=0,etype="Manual")
					return idata

def handle_export(doc, tdoc, method, fromdate, todate, export):
	# print("Line No 222 : ", tdoc)
	docname = doc.get('name')
	company = doc.get('company') #doc.get(tdoc.select_company_field) if tdoc.select_company_field else ""
	# print("Line No 225 : ", tdoc.export_to)
	if tdoc.company == company or not tdoc.select_company_field:
		result = get_export_data(doc.get('doctype'), tdoc.conditions, company, fromdate, todate, docname)
		if result:
			# print("Line No 230 : ", result)
			req_id = tdoc.export_to
			ref_doctype = doc.get('doctype')
			ref_docname = docname
			is_intercompany = frappe.db.get_value("Hns Data Transfer Setting", tdoc.export_to, "is_intercompany_transfer")
			
			# if tdoc.export_type == "Auto":
			if is_intercompany == 1:
				ir_name = genrate_integration_request(req_id, ref_doctype, ref_docname, company, tdoc.target_doctype, export, get_name=1)
				# print("Line no 239 : ", ir_name)
				if ir_name:
					new_gen_doc = import_map_data(ir_name, re_import=False, get_name=1, etype=None, owner_user=tdoc.owner_user if tdoc.owner_user else None)
					# print("Line no 239 : ", new_gen_doc)
					if isinstance(new_gen_doc, str):
						frappe.msgprint(new_gen_doc)
					else:
						message = new_gen_doc.get("message")
						if message:
							frappe.msgprint(str(message))
						else:
							frappe.msgprint("No message returned.")
			else:
				msg, error = genrate_integration_request(req_id, ref_doctype, ref_docname, company, tdoc.target_doctype, export, get_name=0)
				if msg:
					frappe.msgprint(msg, alert=True, indicator='green')
				elif error:
					frappe.throw(error)

def generate_export_data(doc, method, company=None, fromdate=None, todate=None, docname=None):
	# print("Line no 201 : ", method)
	if (
		frappe.flags.in_patch
		or frappe.flags.in_install
		or frappe.flags.in_migrate
		or frappe.flags.in_import
		or frappe.flags.in_setup_wizard
	):
		return

	if doc:
		tdoc = frappe.db.get_all("Hns Data Transfer Map", {
			'transfer_mode': 'Export', 
			'disabled': 0, 
			'source_doctype': doc.doctype
		}, ["*"], order_by='creation')
		# print("Line no 257 : ", tdoc)
		if tdoc:			
			is_submittable = frappe.db.get_value("DocType", doc.doctype, "is_submittable")
			tdoc_len = len(tdoc)
			tdoc_idx = 0
			for i in tdoc:
				tdoc_idx += 1
				if i.export_type == "Auto" and (is_submittable == 1 and method == "on_submit") or (not is_submittable and method == "after_insert"):
					adoc = {}
					adoc["doctype"] = doc.doctype
					adoc["name"] = doc.name
					adoc["company"] = doc.get(i.select_company_field) if i.select_company_field else ""
					if tdoc_len == tdoc_idx:
						handle_export(adoc, i, method, fromdate, todate, export=1)
					else:
						handle_export(adoc, i, method, fromdate, todate, export=0)
	# if doc:
	# 	if frappe.db.exists("Hns Data Transfer Map", {'transfer_mode': 'Export','disabled': 0,'source_doctype': doc.doctype}):
	# 		tdoc = frappe.db.get_value("Hns Data Transfer Map", {'transfer_mode': 'Export','disabled': 0,'source_doctype': doc.doctype}, ["*"], as_dict=1)
	# 		print("Line No 162 : ", tdoc.export_to)
	# 		if frappe.db.exists("Hns Data Transfer Setting", tdoc.export_to):
	# 			intercompany = frappe.db.get_value("Hns Data Transfer Setting", tdoc.export_to, "is_intercompany_transfer")
	# 			print("Line no 166 : ", intercompany)
	# 			if intercompany == 1:
	# 				print("line 210 : ", tdoc.export_type)
	# 				if tdoc.export_type == "Auto":
	# 					subdoc = frappe.db.get_value("DocType", doc.doctype, "is_submittable")
	# 					if subdoc == 1:
	# 						if method == "on_submit":
	# 							if tdoc.select_company_field:
	# 								company = doc.get(tdoc.select_company_field)
	# 								if tdoc.company == company:
	# 									docname = doc.name
	# 									result = get_export_data(doc.doctype, tdoc.conditions, company, fromdate, todate, docname)
	# 									if result:
	# 										req_id = tdoc.export_to
	# 										ref_doctype = doc.doctype
	# 										ref_docname = docname
	# 										ir_name = genrate_integration_request(req_id, ref_doctype, ref_docname, company, get_name=1)
	# 										if ir_name:
	# 											new_gen_doc = import_map_data(ir_name,re_import=False,get_name=1)
	# 											frappe.msgprint(new_gen_doc)
	# 							else:
	# 								docname = doc.name
	# 								result = get_export_data(doc.doctype, tdoc.conditions, company, fromdate, todate, docname)
	# 								if result:
	# 									req_id = tdoc.export_to
	# 									ref_doctype = doc.doctype
	# 									ref_docname = docname
	# 									company = ""
	# 									ir_name = genrate_integration_request(req_id, ref_doctype, ref_docname, company, get_name=1)
	# 									if ir_name:
	# 										new_gen_doc = import_map_data(ir_name,re_import=False,get_name=1)
	# 										frappe.msgprint(new_gen_doc)
	# 					else:
	# 						if method == "after_insert":
	# 							if tdoc.select_company_field:
	# 								company = doc.get(tdoc.select_company_field)
	# 								if tdoc.company == company:
	# 									docname = doc.name
	# 									result = get_export_data(doc.doctype, tdoc.conditions, company, fromdate, todate, docname)
	# 									if result:
	# 										req_id = tdoc.export_to
	# 										ref_doctype = doc.doctype
	# 										ref_docname = docname
	# 										ir_name = genrate_integration_request(req_id, ref_doctype, ref_docname, company, get_name=1)
	# 										if ir_name:
	# 											new_gen_doc = import_map_data(ir_name,re_import=False,get_name=1)
	# 											frappe.msgprint(new_gen_doc)
	# 							else:
	# 								docname = doc.name
	# 								result = get_export_data(doc.doctype, tdoc.conditions, company, fromdate, todate, docname)
	# 								if result:
	# 									req_id = tdoc.export_to
	# 									ref_doctype = doc.doctype
	# 									ref_docname = docname
	# 									ir_name = genrate_integration_request(req_id, ref_doctype, ref_docname, company, get_name=1)
	# 									if ir_name:
	# 										new_gen_doc = import_map_data(ir_name,re_import=False,get_name=1)
	# 										frappe.msgprint(new_gen_doc)
	# 			else:
	# 				if tdoc.export_type == "Auto":
	# 					if tdoc.select_company_field:
	# 						company = doc.get(tdoc.select_company_field)
	# 						if tdoc.company == company:
	# 							docname = doc.name
	# 							result = get_export_data(doc.doctype, tdoc.conditions, company, fromdate, todate, docname)
	# 							if result:
	# 								req_id = tdoc.export_to
	# 								ref_doctype = doc.doctype
	# 								ref_docname = docname
	# 								msg,error = genrate_integration_request(req_id, ref_doctype, ref_docname, company, get_name=0)
	# 								if msg:
	# 									frappe.msgprint(msg)
	# 								elif error:
	# 									frappe.throw(error)
	# 					else:
	# 						docname = doc.name
	# 						result = get_export_data(doc.doctype, tdoc.conditions, company, fromdate, todate, docname)
	# 						if result:
	# 							req_id = tdoc.export_to
	# 							ref_doctype = doc.doctype
	# 							ref_docname = docname
	# 							company = ""
	# 							msg,error = genrate_integration_request(req_id, ref_doctype, ref_docname, company, get_name=0)
	# 							if msg:
	# 								frappe.msgprint(msg)
	# 							elif error:
	# 								frappe.throw(error)

def update_export_detail(doc, method):
	if method == "before_save":
		if frappe.get_meta(doc.doctype).has_field("custom_export_doctype") and frappe.get_meta(doc.doctype).has_field("custom_export_docname"):
			# print("Line no 367 : ", doc.custom_export_doctype)
			if doc.custom_export_doctype and doc.custom_export_docname:
				filter = {"custom_export_document_type" : doc.custom_export_doctype, "custom_export_document_name" : doc.custom_export_docname, "integration_request_service":"Hns Data Import"}
				if frappe.db.exists("Integration Request",filter):
					iq_doc = frappe.db.get_value("Integration Request", filter, ["name", "request_id"], as_dict=1)
					if frappe.db.exists("Hns Data Transfer Setting", iq_doc.request_id):
						frappe.db.set_value(doc.custom_export_doctype, doc.custom_export_docname, {"custom_data_export":1,"custom_export_status":"Completed"}, update_modified=False)
					frappe.db.set_value("Integration Request", iq_doc.name, {"status":"Completed","output":"Successfully Imported","reference_doctype":doc.doctype,"reference_docname":doc.name}, update_modified=False)
	elif method == "before_cancel" or method == "on_trash":
		if frappe.get_meta(doc.doctype).has_field("custom_export_doctype") and frappe.get_meta(doc.doctype).has_field("custom_export_docname"):
			if doc.custom_export_doctype and doc.custom_export_docname:
				filter = {"custom_export_document_type" : doc.custom_export_doctype, "custom_export_document_name" : doc.custom_export_docname, "integration_request_service":"Hns Data Import"}
				if frappe.db.exists("Integration Request",filter):
					iq_doc = frappe.db.get_value("Integration Request", filter, ["name", "request_id"], as_dict=1)
					if frappe.db.exists("Hns Data Transfer Setting", iq_doc.request_id):
						frappe.db.set_value(doc.custom_export_doctype, doc.custom_export_docname, {"custom_data_export":0,"custom_export_status":""}, update_modified=False)
					frappe.get_doc("Integration Request",filter).delete()
					
		doc_filter = {"custom_export_document_type" : doc.doctype, "custom_export_document_name" : doc.name, "integration_request_service":"Hns Data Import"}
		if frappe.db.exists("Integration Request",doc_filter):
			iq_doc = frappe.db.get_value("Integration Request",doc_filter,["reference_doctype","reference_docname"],as_dict=1)
			if iq_doc.reference_doctype and iq_doc.reference_docname:
				if frappe.db.exists(iq_doc.reference_doctype, iq_doc.reference_docname):
					ref_doc = frappe.get_doc(iq_doc.reference_doctype, iq_doc.reference_docname)
					if ref_doc.docstatus == 1:
						ref_doc.cancel()
					elif ref_doc.docstatus == 0:
						ref_doc.delete()