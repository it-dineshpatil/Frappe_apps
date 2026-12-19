# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.core.doctype.document_naming_settings.document_naming_settings import DocumentNamingSettings

class HnsRoleParameter(Document):
	def validate(doc):
		if not doc.role and not doc.user:
			frappe.throw("Select Atleast One Mandatory Field : <b>User or Role</b>")
		else:
			if doc.role:
				if frappe.db.exists(doc.doctype, {
					'doc_type' : doc.doc_type,
					'field_name' : doc.field_name,
					'role' : doc.role,
					'name' : ['!=', doc.name]
				}):
					frappe.throw(f"Duplicate Entry Exists for <b>{doc.doc_type} - {doc.field_name}</b> having Role : <b>{doc.role}</b>")
			elif doc.user:
				if frappe.db.exists(doc.doctype, {
					'doc_type' : doc.doc_type,
					'field_name' : doc.field_name,
					'user' : doc.user,
					'name' : ['!=', doc.name]
				}):
					frappe.throw(f"Duplicate Entry Exists for <b>{doc.doc_type} - {doc.field_name}</b> having User : <b>{doc.user}</b>")
			
			if "naming_series" in doc.field_name and doc.set_value and doc.disabled == 0:
				valid_series_string = DocumentNamingSettings.get_options(doc, doc.doc_type)
				valid_series = valid_series_string.split('\n')
				para_series = doc.set_value.split('\n')

				check_existing_series = all(series in valid_series for series in para_series if series)

				if not check_existing_series:
					frappe.throw(f"Actual Document Naming Settings Series for {doc.doc_type} Does Not Match With Given Set Value Series")
					
		if not doc.apply_on_child:
			columns = frappe.get_meta(doc.doc_type).fields
			field_flag = any(field.fieldname == doc.field_name for field in columns)
			if not field_flag:
				frappe.throw(f"Selected Field : <b>{doc.field_name}</b> Does Not Exists in <b>{doc.doc_type}</b>")
		elif doc.apply_on_child:
			columns = frappe.get_meta(doc.doc_type).fields
			for field in columns:
				if field.fieldname == doc.child_doc_type:
					child_columns = frappe.get_meta(field.options).fields
					child_field_flag = any(child_field.fieldname == doc.field_name for child_field in child_columns)
					if not child_field_flag:
						frappe.throw(f"Selected Field : <b>{doc.field_name}</b> Does Not Exists in <b>{field.options}</b>")					

	def on_update(doc):
		client_script_name = "Role Parameter for "+ doc.doc_type
		def_script = ""		
		apply_on_doctype = doc.doc_type
		apply_on_child = ""
		role_parameter_fields = [
			"doc_type", "field_name", "field_type", "apply_on_child", "child_doc_type","set_value", "default_value", "role", "user"
		]

		parameter_list = frappe.get_all("Hns Role Parameter",{
			'doc_type' : doc.doc_type,
			'disabled' : 0
		}, order_by = "creation asc")

		unique_fields = []

		if parameter_list:
			def_script = """frappe.ui.form.on('"""+apply_on_doctype+"""',{
	refresh: function(frm, cdt, cdn) {"""

			for existing_record in parameter_list:
				add_code = ""
				parameter_doc = frappe.db.get_value("Hns Role Parameter", {'name': existing_record.name}, role_parameter_fields, as_dict=1)
				if parameter_doc.field_name not in unique_fields:
					unique_fields.append(parameter_doc.field_name)

					if parameter_doc.apply_on_child:
						columns = frappe.get_meta(parameter_doc.doc_type).fields
						for field in columns:
							if field.fieldname == parameter_doc.child_doc_type:
								apply_on_child = field.options
								break

					if parameter_doc.default_value and not parameter_doc.apply_on_child:
						add_code += """
					if(frm.is_new() && r.message.default_value){
						frm.set_value('"""+parameter_doc.field_name+"""', r.message.default_value)
						frm.refresh_field('"""+ parameter_doc.field_name+"""')
					}"""

					if parameter_doc.field_type == "Select":
						if not parameter_doc.apply_on_child:
							add_code += """
					if(r.message.set_value){
						frm.set_df_property('"""+ parameter_doc.field_name +"""', 'options', r.message.set_value);
					}"""
						elif parameter_doc.apply_on_child:
							add_code += """
					if(r.message.set_value){
						var para_child_field = frappe.meta.get_docfield('"""+ apply_on_child +"""', '"""+ parameter_doc.field_name +"""', cur_frm.doc.name);
						para_child_field.options = r.message.set_value;
						frm.fields_dict['"""+ parameter_doc.child_doc_type +"""'].grid.reset_grid();
					}"""
					
					elif parameter_doc.field_type == "Link":
						if not parameter_doc.apply_on_child:
							add_code += """
					if(r.message.set_value){
						frm.set_query('"""+parameter_doc.field_name+"""', function () {
							return {
								filters : {
									name : ['IN', r.message.set_value]
								}
							}
						});
					}"""
						elif parameter_doc.apply_on_child:
							add_code += """
					if(r.message.set_value){
						frm.set_query('"""+ parameter_doc.field_name +"""', '"""+ parameter_doc.child_doc_type +"""' , function () {
							return {
								filters : {
									name : ['IN', r.message.set_value]
								}
							}
						});
					}"""
					
					def_script += """
		frappe.call({
			method:"hns_common.hns_common.doctype.hns_role_parameter.hns_role_parameter.Get_Role_Parameter_Details",
			args:{
				para_doctype : '"""+ apply_on_doctype +"""',
				para_field : '"""+ parameter_doc.field_name +"""',
				para_user : frappe.session.user
			},
			callback: function(r){
				if(r.message){"""+ add_code +"""
				}
			}
		});"""
			def_script += """
	}
});"""
	
			if not frappe.db.exists("Client Script",{"name":client_script_name}):
				client_script = frappe.new_doc("Client Script")
				client_script.name = client_script_name
				client_script.dt = doc.doc_type
				client_script.view = "Form"
				client_script.script = def_script
				client_script.enabled = 1
				client_script.save()
			else:
				client_script_details = frappe.db.get_value("Client Script",{'name':client_script_name},["script", "enabled"], as_dict=1)
				if client_script_details.get('script') != def_script:
					client_script = frappe.get_doc("Client Script",{"name":client_script_name})
					client_script.script = def_script
					client_script.enabled = 1
					client_script.save()

		else:
			if frappe.db.exists("Client Script",{"name":client_script_name}):
				frappe.db.delete("Client Script",{"name":client_script_name})

	def after_delete(doc):
		doc.on_update()

@frappe.whitelist()
def Get_Role_Parameter_Details(para_doctype, para_field, para_user=None):
	role_parameter_filters = {
		'doc_type' : para_doctype,
		'field_name' : para_field,
		'disabled' : 0
	}
	role_parameter_fields = ["set_value", "default_value", "role"]

	if para_doctype and para_field and para_user:
		role_parameter_filters['user'] = para_user
		if frappe.db.exists("Hns Role Parameter",role_parameter_filters):
			role_parameter_details = frappe.db.get_value("Hns Role Parameter",role_parameter_filters, role_parameter_fields, as_dict=1)
			if role_parameter_details.set_value:
				role_parameter_details.set_value = role_parameter_details.set_value.split('\n')
			return role_parameter_details
		
	if para_doctype and para_field:		
		del role_parameter_filters['user']
		role_parameter_filters['role'] = ['is', "set"]

		if frappe.db.exists("Hns Role Parameter",role_parameter_filters):
			parameter_list = frappe.get_all("Hns Role Parameter", role_parameter_filters, order_by="creation asc")
			for record in parameter_list:
				role_parameter_details = frappe.db.get_value("Hns Role Parameter", record.name , role_parameter_fields, as_dict=1)
				if frappe.db.exists("Has Role", {
					"parent": para_user,
					"role": role_parameter_details.get('role')
				}):
					if role_parameter_details.set_value:
						role_parameter_details.set_value = role_parameter_details.set_value.split('\n')

					return role_parameter_details
