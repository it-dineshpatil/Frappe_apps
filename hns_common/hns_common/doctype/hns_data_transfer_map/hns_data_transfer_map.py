# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt
import frappe
from frappe.model.document import Document
import json

####### 03-04-2026 - Nisha - Serial and Batch Bundle Common code start ######
VOUCHER_TRANSACTION_MAP = {
    'Purchase Invoice' : 'Inward',
    'Purchase Receipt' : 'Inward',
    'Material Request' : 'Inward',
    'Sales Invoice'    : 'Outward',
    'Sales Order'      : 'Outward',
    'Delivery Note'    : 'Outward'
}

STOCK_ENTRY_INWARD_TYPES = {
    'Material Receipt',
    'Material Transfer',
    'Manufacture',
    'Repack',
    'Send to Subcontractor',
}

def get_transaction_type(voucher_type, voucher_name=None):
    """
    Returns 'Inward' or 'Outward' for a given voucher.
    For Stock Entry, dynamically checks stock_entry_type from the document.
    """
    if voucher_type == 'Stock Entry' and voucher_name:
        stock_entry_type = frappe.db.get_value('Stock Entry', voucher_name, 'stock_entry_type')
        
        if not stock_entry_type:
            frappe.throw(f"Stock Entry '{voucher_name}' not found or has no stock_entry_type.")
        
        return 'Inward' if stock_entry_type in STOCK_ENTRY_INWARD_TYPES else 'Outward'

    transaction_type = VOUCHER_TRANSACTION_MAP.get(voucher_type)
    if not transaction_type:
        frappe.throw(f"Voucher type '{voucher_type}' is not supported.")
    
    return transaction_type

def create_serial_and_batch_bundle(serial_and_batch_bundle, voucher_type, warehouse, company, voucher_name=None):
    if not serial_and_batch_bundle:
        return None
    
    if not frappe.db.exists('Serial and Batch Bundle', serial_and_batch_bundle):
        return None

    sdoc = frappe.get_doc('Serial and Batch Bundle', serial_and_batch_bundle)
    if not sdoc.entries:
        return None

    transaction_type = get_transaction_type(voucher_type, voucher_name)

    new_bundle = frappe.new_doc('Serial and Batch Bundle')
    new_bundle.update({
        'item_code'           : sdoc.item_code,
        'warehouse'           : warehouse,
        'voucher_type'        : voucher_type,
        'type_of_transaction' : transaction_type,
        'company'             : company or sdoc.company,
    })

    for entry in sdoc.entries:
        new_bundle.append('entries', {
            'serial_no' : entry.serial_no,
            'batch_no'  : entry.batch_no,
            'qty'       : abs(entry.qty) if transaction_type == 'Inward' else -abs(entry.qty),
            'warehouse' : warehouse,
        })

    new_bundle.flags.ignore_permissions = True
    new_bundle.save()
    return new_bundle.name
####### 03-04-2026 - Nisha - Serial and Batch Bundle Common code end ######

class HnsDataTransferMap(Document):

	def before_save(self):
		if self.source_doctype and self.transfer_mode == "Export":

			add_custom_field(self.source_doctype, "custom_data_export", "Data Export", "Check")
			soptions = frappe.get_meta("Integration Request").get_field("status").options
			add_custom_field(self.source_doctype, "custom_export_status", "Export Status", "Select", soptions,20)

			if self.export_to:
				if frappe.db.exists("Hns Data Transfer Setting", self.export_to):
					intercompany = frappe.db.get_value("Hns Data Transfer Setting", self.export_to, "is_intercompany_transfer")
					if intercompany == 1:

						add_custom_field(self.target_doctype, "custom_export_doctype", "Export Doctype", "Data")
						add_custom_field(self.target_doctype, "custom_export_docname", "Export Docname", "Data")

						subdoc = frappe.db.get_value("DocType", self.source_doctype, "is_submittable")
						fCondition = ""
						if self.manual_conditions:
							fCondition += " && "+self.manual_conditions
						
						if subdoc == 1:
							if_start_con = "if(frm.doc.docstatus == 1 && frm.doc.custom_data_export == 0"+fCondition+"){"
							if_end_con = "}"
						else:
							if_start_con = "if(!frm.is_new() && frm.doc.custom_data_export == 0"+fCondition+"){"
							if_end_con = "}"

						scriptname = "Export Intercompany "+ str(self.source_doctype) + " to " + str(self.target_doctype)
      
						if self.button_name:
							btn_name = f'Transfer {self.button_name} HNS'
						else:
							btn_name = f'InterCompany {self.target_doctype}'
       
						if self.color:
							btn_color = f'{self.color}'
						else:
							btn_color = f'#7ef0ff'
       
						if self.font_color:
							font_color = f'{self.font_color}'
						else:
							font_color = f'#000000'
       
						script = """frappe.ui.form.on('"""+self.source_doctype+"""', {
	refresh: function(frm) {
		"""+if_start_con+"""
			frappe.db.get_value('"""+self.target_doctype+"""', { custom_export_doctype: frm.doc.doctype, custom_export_docname : frm.doc.name, docstatus: """ + (str(1) if subdoc == 1 else str(0)) + """ }, 'name')
			.then(r => {
				let values = r.message;
				// console.log(values.name);
				if(!values.name)
				{
					frm.add_custom_button(__('"""+btn_name+"""'), function () {
						frappe.dom.freeze(__("Generate """+self.target_doctype+""" Please Wait..."));							
						frappe.call({
							"method":"hns_common.hns_common.doctype.hns_data_interchange_tool.hns_data_interchange_tool.import_manually_data",
							args:{
								"name": frm.doc.name,
								"sdoctype": frm.doc.doctype,
								"company": frm.doc.company,
								"tdoctype": '"""+self.target_doctype+"""'
							},
							callback:function(r){
								frappe.dom.unfreeze();
								//console.log(r.message);
								if(r.message)
									if(r.message.status == 'False')
									{
										frappe.msgprint(r.message.message);
									}
									else
									{
										var data = r.message;
										//console.log(data);
										frappe.model.sync(data);
										frappe.set_route("Form", data.doctype, data.name);
									}
							}
						});	
					},__("Create"));
     				$("a.dropdown-item:contains('"""+btn_name+"""')").css({'background-color':'"""+btn_color+"""','color':'"""+font_color+"""'});
				}
			});
		"""+if_end_con+"""
	}
});	
"""
						if not frappe.db.exists("Client Script", scriptname):
							cdoc = frappe.new_doc("Client Script")
							cdoc.name = scriptname
							cdoc.dt = self.source_doctype
							cdoc.view = "Form"
							cdoc.enabled = 1
							cdoc.script = script
							cdoc.insert()
						else:
							enabled = frappe.db.get_value("Client Script", scriptname, "enabled")
							if self.disabled == 1 and enabled == 1:
								frappe.db.set_value("Client Script", scriptname, "enabled", 0, update_modified=False)
							elif self.disabled == 0 and enabled == 0:
								frappe.db.set_value("Client Script", scriptname, "enabled", 1, update_modified=False)

								

	def on_trash(self):
		if self.source_doctype and self.transfer_mode == "Export" and self.target_doctype:
			scriptname = "Export Intercompany "+ str(self.source_doctype) + " to " + str(self.target_doctype)
			if frappe.db.exists("Client Script", scriptname):
				frappe.delete_doc("Client Script", scriptname)


@frappe.whitelist()
def import_map_data(name=None, re_import=False, get_name=0, etype=None, owner_user=None):
	filter = {
		"status":"Queued",
		"integration_request_service":"Hns Data Import"
	}

	if re_import:
		filter['status'] = ['in',['Queued','Failed']]
	
	if isinstance(name, str) and name:
		filter["name"] = name
	ret_msg = ""
	
	if frappe.db.exists("Integration Request", filter):
		import_list = frappe.db.get_all("Integration Request", filters=filter, fields=["*"], order_by='creation')
		
		for i in import_list:
			ret_msg = data_import(i, get_name, etype, owner_user)
			
	return ret_msg


def data_import(i, get_name, etype, owner_user):
	sdoctype = i.reference_doctype
	doctype = i.custom_export_document_type
	company = i.custom_company
	
	filters = {"transfer_mode":"Import", "target_doctype":doctype, "company":company, "disabled":0}
	json_doc = ""
	if etype == "Manual":
		filters["source_doctype"] = sdoctype
	else:
		if i.custom_import_document_type:
			sdoctype = i.custom_import_document_type
			filters["source_doctype"] = sdoctype
	
	if frappe.db.exists("Hns Data Transfer Map", filters):
		try:
			mdoc = frappe.get_doc("Hns Data Transfer Map", filters)
			data  = json.loads(i.data)
			
			jsonM = {}
			pstr = {}
			final_value = ""
			document_name = ""
			for j in mdoc.header:
				if j.default_value == 1:
					jsonM[j.field] = j.value
					final_value = j.value
				else:                            
					for key, value in data.items():
						if key == "name":
							document_name = value

						if key == j.value:
							final_value = value
							if j.is_link == 1:
								if frappe.db.exists("Hns Data Transfer Value Map", {"doc_type":j.link_doctype, "source_field":j.link_field, "target_value":final_value, "target_company":company}):
									valu_map = frappe.db.get_value("Hns Data Transfer Value Map", {"doc_type":j.link_doctype, "source_field":j.link_field, "target_value":final_value, "target_company":company}, ["source_value", "name"],as_dict=1)
									source_value = valu_map.get("source_value") if valu_map and valu_map.get("source_value") else ""
									vname = valu_map.get("name") if valu_map and valu_map.get("name") else ""         
									if source_value:
										jsonM[j.field] = source_value
									else:
										if frappe.db.exists(j.link_doctype, {j.link_field : final_value}):
											lname = frappe.db.get_value(j.link_doctype, {j.link_field : final_value}, "name")
											frappe.db.set_value("Hns Data Transfer Value Map", vname, "source_value", lname, update_modified=False)
											jsonM[j.field] = lname
										else:
											msg = f"Value not found in field {j.link_field} of {j.link_doctype}"
											frappe.db.set_value("Integration Request", i.name, "status", "Failed", update_modified=False)
											frappe.db.set_value("Integration Request", i.name, "error", msg, update_modified=False)	
											
											return {"status": "False","message":msg}
								else:
									if j.link_doctype == "Account" and mdoc.source_doctype == mdoc.target_doctype:
											account_name = frappe.db.get_value("Account",final_value,"account_name")
											abbr = frappe.db.get_value("Company",mdoc.company,"abbr")
											if account_name and abbr:
												final_account = str(account_name) + " - " + str(abbr)
												if frappe.db.exists("Account", final_account):
													jsonM[j.field] = final_account
									else: 
										if frappe.db.exists(j.link_doctype, {j.link_field : final_value}):
										
											lname = frappe.db.get_value(j.link_doctype, {j.link_field : final_value}, "name")
											jsonM[j.field] = lname

											vdoc = frappe.new_doc("Hns Data Transfer Value Map")
											vdoc.doc_type = j.link_doctype
											vdoc.source_field = j.link_field
											vdoc.source_value = lname
											vdoc.target_field = j.value
											vdoc.target_value = final_value
											vdoc.target_company = company
											json_doc = frappe.as_json(vdoc)
											vdoc.insert(ignore_permissions=True)
										else:
											msg = f"Value not found in field {j.link_field} of {j.link_doctype}"
											frappe.db.set_value("Integration Request", i.name, "status", "Failed", update_modified=False)
											frappe.db.set_value("Integration Request", i.name, "error", msg, update_modified=False)	
											return {"status": "False","message":msg}
							else:
								jsonM[j.field] = final_value
							break
						
				if j.primary_field == 1:
					pstr[j.field] = final_value
			
			if mdoc.child:
				# Ashish Dt 03-02-2025
				data_setting = frappe.db.get_value("Hns Data Transfer Setting", i.request_id, ["is_intercompany_transfer","to_company"],as_dict=1)
				if data_setting and data_setting.is_intercompany_transfer == 1:
					company = data_setting.to_company
				mchild_table = [d.target_child_fieldname for d in mdoc.child]
				mchild_table = list(set(mchild_table))
				
				for f in mchild_table:
					mchild_map = [d for d in mdoc.child if d.target_child_fieldname == f]
					child_name = mchild_map[0].child_fieldname
					child = []
					child_data = data.get(f)
					
					if child_data:
						if isinstance(child_data, list):
							for item in child_data:
								def_warehouse = ""					
								dchild = {}
								for v in mchild_map:
									if v.default_value == 1:
										dchild[v.field] = v.value
										if v.field in ["warehouse", "t_warehouse", "s_warehouse"]:
											def_warehouse = v.value
									else:
										dchildvalue = item.get(v.value)
										if dchildvalue:
											
											if v.is_link == 1:
												# print("Line no 332 : ", v.field)
												if item.get('serial_and_batch_bundle') and v.field == 'serial_and_batch_bundle':
													if v.field in ["warehouse", "t_warehouse", "s_warehouse"]:
														def_warehouse = v.value
												
													dchild[v.field] = create_serial_and_batch_bundle(
														serial_and_batch_bundle = item.get('serial_and_batch_bundle'),
														voucher_type            = mdoc.source_doctype,
														warehouse               = def_warehouse,
														company                 = company,
														voucher_name            = item.get('parent')
													)
												else:
													if frappe.db.exists("Hns Data Transfer Value Map", {"doc_type":v.link_doctype, "source_field":v.link_field, "target_value":dchildvalue, "target_company":company}):
														valu_map = frappe.db.get_value("Hns Data Transfer Value Map", {"doc_type":v.link_doctype, "source_field":v.link_field, "target_value":dchildvalue, "target_company":company}, ["source_value", "name"],as_dict=1)             
														source_value = valu_map.get("source_value") if valu_map and valu_map.get("source_value") else ""
														vname = valu_map.get("name") if valu_map and valu_map.get("name") else ""
														
														if source_value:
															dchild[v.field] = source_value
														else:
															if frappe.db.exists(v.link_doctype, {v.link_field : dchildvalue}):
																lname = frappe.db.get_value(v.link_doctype, {v.link_field : dchildvalue}, "name")
																frappe.db.set_value("Hns Data Transfer Value Map", vname, "source_value", lname, update_modified=False)
																dchild[v.field] = lname
															else:
																msg = f"Value {dchildvalue} not found in field {v.link_field} of {v.link_doctype}"
																frappe.db.set_value("Integration Request", i.name, "status", "Failed", update_modified=False)
																frappe.db.set_value("Integration Request", i.name, "error", msg, update_modified=False)	
																
																return {"status": "False","message":msg}
													else:	
														if v.link_doctype == "Account" and mdoc.source_doctype == mdoc.target_doctype:
																account_name = frappe.db.get_value("Account",dchildvalue,"account_name")
																abbr = frappe.db.get_value("Company",mdoc.company,"abbr")
																if account_name and abbr:
																	final_account = str(account_name) + " - " + str(abbr)
																	if frappe.db.exists("Account", final_account):
																		dchild[v.field] = final_account
														else:
															if frappe.db.exists(v.link_doctype, {v.link_field : dchildvalue}):
																lname = frappe.db.get_value(v.link_doctype, {v.link_field : dchildvalue}, "name")
																dchild[v.field] = lname

																if v.field in ["warehouse", "t_warehouse", "s_warehouse"]:
																	def_warehouse = v.value

																vdoc = frappe.new_doc("Hns Data Transfer Value Map")
																vdoc.doc_type = v.link_doctype
																vdoc.source_field = v.link_field
																vdoc.source_value = lname
																vdoc.target_field = v.value
																vdoc.target_value = dchildvalue
																vdoc.target_company = company
																json_doc = frappe.as_json(vdoc)
																vdoc.insert(ignore_permissions=True)
															else:
																msg = f"Value not found in field {v.link_field} of {v.link_doctype}"
																frappe.db.set_value("Integration Request", i.name, "status", "Failed", update_modified=False)
																frappe.db.set_value("Integration Request", i.name, "error", msg, update_modified=False)	
																return {"status": "False","message":msg}											
											else:
												dchild[v.field] = dchildvalue
												
								
								if dchild:
									child.append(dchild)
							jsonM[child_name] = child
				# Ashish Dt 03-02-2025
			# print("Line no 350 : ", jsonM)

			if jsonM:
				try:
					if pstr:
						if frappe.db.exists(mdoc.source_doctype, pstr):
							gdoc = frappe.db.get_value(mdoc.source_doctype, pstr, "name")
							msg = f"{gdoc} Record Already Exists."
							frappe.db.set_value("Integration Request", i.name, {"status": "Failed","error":msg}, update_modified=False)
							return {"status": "False","message":msg}
						else:
							if etype == "Manual":
								doc = frappe.new_doc(mdoc.source_doctype)
								doc.update(jsonM)
								# if doc.doctype in ["Sales Order","Delivery Note","Sales Invoice","Purchase Order","Purchase Receipt","Purchase Invoice"]:
								# 	generate_taxes(doc)

								# doc.owner = frappe.session.user
								doc.custom_export_doctype = i.custom_export_document_type
								doc.custom_export_docname = i.custom_export_document_name

								return doc
							else:
								doc = frappe.new_doc(mdoc.source_doctype)
								doc.update(jsonM)
								if doc.doctype in ["Sales Order","Delivery Note","Sales Invoice","Purchase Order","Purchase Receipt","Purchase Invoice"]:
									doc.calculate_taxes_and_totals()
									doc.set_missing_values()
								doc.custom_export_doctype = i.custom_export_document_type
								doc.custom_export_docname = i.custom_export_document_name
								if owner_user:
									doc.owner = owner_user
									frappe.set_user(owner_user)
								
								json_doc = frappe.as_json(doc)
								doc.insert(ignore_permissions=True,set_name=document_name if mdoc.document_name_auto_generated == 0 else None,ignore_mandatory=True if mdoc.ignore_mandatory_fields == 1 else None)
								doc.add_comment('Comment', text=frappe.session.user)
								doc.run_method("before_save")
								frappe.db.set_value("Integration Request", i.name, {"status":"Completed","output":"Successfully Imported","reference_doctype":mdoc.source_doctype,"reference_docname":doc.name}, update_modified=False)
								if get_name == 1:
									# frappe.db.set_value(i.custom_export_document_type, i.custom_export_document_name, "custom_data_export", 1, update_modified=False)
									# frappe.db.set_value(i.custom_export_document_type, i.custom_export_document_name, "custom_export_status", "Completed", update_modified=False)
									formatted_doctype = mdoc.source_doctype.lower().replace(" ", "-")
									link = f"<a href='/app/{formatted_doctype}/{doc.name}'>{frappe.bold(doc.name)}</a>"
									# print("Line no 447 : ", link)
									return link
								else:
									return True
					else:
						if etype == "Manual":
							doc = frappe.new_doc(mdoc.source_doctype)
							doc.update(jsonM)
							# if doc.doctype in ["Sales Order","Delivery Note","Sales Invoice","Purchase Order","Purchase Receipt","Purchase Invoice"]:
							# 	generate_taxes(doc, jsonM)
							
							# doc.owner = frappe.session.user
							doc.custom_export_doctype = i.custom_export_document_type
							doc.custom_export_docname = i.custom_export_document_name

							# print("Line No 346 : ", doc)
							return doc
						else:
							doc = frappe.new_doc(mdoc.source_doctype)
							doc.update(jsonM)
							if doc.doctype in ["Sales Order","Delivery Note","Sales Invoice","Purchase Order","Purchase Receipt","Purchase Invoice"]:
								# generate_taxes(doc, jsonM)
								doc.calculate_taxes_and_totals()
								doc.set_missing_values()
							doc.custom_export_doctype = i.custom_export_document_type
							doc.custom_export_docname = i.custom_export_document_name
							# print("Line no 468 : ", owner_user)
							if owner_user:
								doc.owner = owner_user
								frappe.set_user(owner_user)
							json_doc = frappe.as_json(doc)
							# set_name=document_name if mdoc.document_name_auto_generated == 0 else None,
							doc.insert(ignore_permissions=True,ignore_mandatory=True if mdoc.ignore_mandatory_fields == 1 else None)
							doc.add_comment('Comment', text=frappe.session.user)
							doc.run_method("before_save")
							frappe.db.set_value("Integration Request", i.name, {"status":"Completed","output":"Successfully Imported","reference_doctype":mdoc.source_doctype,"reference_docname":doc.name}, update_modified=False)
							if get_name == 1:
								# frappe.db.set_value(i.custom_export_document_type, i.custom_export_document_name, "custom_data_export", 1, update_modified=False)
								# frappe.db.set_value(i.custom_export_document_type, i.custom_export_document_name, "custom_export_status", "Completed", update_modified=False)
								formatted_doctype = mdoc.source_doctype.lower().replace(" ", "-")
								link = f"{mdoc.source_doctype} - <a href='/app/{formatted_doctype}/{doc.name}'>{frappe.bold(doc.name)}</a>"
								return link
							else:
								return True
				except Exception as e:
					error_message = str(frappe.get_traceback())
					frappe.db.set_value("Integration Request", i.name, {"status": "Failed","error":error_message,"output":json_doc}, update_modified=False)
					return {"status": "False","message":e}
		except Exception as e:
			error_message = str(frappe.get_traceback())
			frappe.db.set_value("Integration Request", i.name, {"status": "Failed","error":error_message,"output":json_doc}, update_modified=False)
			return {"status": "False","message":e}
		finally:
			frappe.db.commit()
	else:
		return {"status": "False","message":"Doctype not found in Data Transfer Map"}	
	

# def generate_taxes(doc, data):
# 	if doc.doctype in ["Sales Order","Delivery Note","Sales Invoice"]:
# 		doc.calculate_taxes_and_totals()
# 		vtax_category=frappe.db.get_value("Customer",doc.customer,"tax_category")
# 		# vtax_category = doc.tax_category
# 		print("Line no 441 : ", vtax_category)
# 		company_gstin = frappe.get_value("Company",doc.company,"gstin")
# 		party_gstin = frappe.get_value("Customer",doc.customer,"gstin")

# 		gst_calc_flag = True
# 		if company_gstin == party_gstin:
# 			gst_calc_flag = False
# 		print("Line no 367 : ", gst_calc_flag)
# 		if vtax_category and gst_calc_flag:
# 			vtemplate=frappe.db.get_value("Sales Taxes and Charges Template",{"tax_category":vtax_category,"company":doc.company},"name")
# 			tb_taxes = frappe.get_doc("Sales Taxes and Charges Template", vtemplate)

# 			for charge in tb_taxes.get("taxes"):
# 				doc.append("taxes", {
# 					"charge_type": charge.charge_type,
# 					"account_head": charge.account_head,
# 					"rate": charge.rate if charge.rate else 0,
# 					"description": charge.description,
# 					"tax_amount": 0,
# 				})
# 		# print("Line no 387 : ", doc.taxes)
# 	elif doc.doctype in ["Purchase Order","Purchase Receipt","Purchase Invoice"]:
# 		# doc.taxes_and_charges = "Input GST In-state - t"
# 		doc.calculate_taxes_and_totals()
		
# 		# print("Line no 391 : ", data['supplier'])
# 		vtax_category=frappe.db.get_value("Supplier",data['supplier'],"tax_category")
# 		# print("Line no 393 : ", vtax_category)
# 		company_gstin = frappe.get_value("Company",data['company'],"gstin")
# 		party_gstin = frappe.get_value("Supplier",data['supplier'],"gstin")
# 		# print("Line no 394 : ", company_gstin)
# 		# print("Line no 395 : ", party_gstin)
# 		gst_calc_flag = True
# 		if company_gstin == party_gstin:
# 			gst_calc_flag = False
# 		# print("Line no 399 : ", gst_calc_flag)
# 		if vtax_category and gst_calc_flag:
# 			vtemplate = frappe.db.get_value("Purchase Taxes and Charges Template",{"tax_category":vtax_category,"company":data['company']},"name")
# 			tb_taxes = frappe.get_doc("Purchase Taxes and Charges Template", vtemplate)
# 			# print("Line no 405 : ", vtemplate)
# 			# print("Line no 406 : ", tb_taxes)
# 			for charge in tb_taxes.get("taxes"):
# 				doc.append("taxes", {
# 					"charge_type": charge.charge_type,
# 					"account_head": charge.account_head,
# 					"description": charge.description,
# 					"tax_amount": 0,
# 				})
# 		# print("Line no 408 : ", doc.taxes)
# 	return doc

def add_custom_field(source_doctype, fieldname, label, fieldtype, options=None,length=0):
	if not frappe.get_meta(source_doctype).has_field(fieldname):
		doc_type = frappe.get_doc('DocType', source_doctype)

		field_data = {
			"label": label,
			"fieldname": fieldname,
			"fieldtype": fieldtype,
			"no_copy": 1,
			"hidden": 1
		}
		if options:
			field_data["options"] = options
		if fieldtype == "Data":
			field_data["length"] = 20   
		if length>0:
			field_data["length"] = length
   
		if doc_type.custom:
			doc_type.append("fields", field_data)
			doc_type.save()
		else:
			if not frappe.db.exists("Custom Field", {"dt": source_doctype, "label": label}):
				custom_field = frappe.new_doc("Custom Field")
				custom_field.dt = source_doctype
				custom_field.label = label
				custom_field.fieldname = fieldname
				custom_field.fieldtype = fieldtype
				custom_field.no_copy = 1
				custom_field.hidden = 1
				if options:
					custom_field.options = options
				if fieldtype == "Data":
					custom_field.length = 20
				custom_field.insert()