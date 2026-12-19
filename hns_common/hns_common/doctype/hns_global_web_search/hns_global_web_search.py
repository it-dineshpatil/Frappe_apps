# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
# from frappe.core.doctype.navbar_settings.navbar_settings import get_app_logo

class HnsGlobalWebSearch(Document):
	def before_save(doc):
		if len(doc.details) < 1:
			frappe.throw("Add Details such as <b>Shortname</b> and <b>URI</b> in the Details Table")

		header_client_script_name = f"Global Web Seach For {doc.base_doctype} - {doc.base_field}"
		def_header_script = """frappe.ui.form.on('"""+doc.base_doctype+"""',{
before_load:function (frm, cdt,cdn){
	var insert_after_field = frappe.meta.get_docfield('"""+doc.base_doctype+"""','"""+doc.base_field+"""', cur_frm.doc.name);
	insert_after_field.description = `<button style='
		border-color: transparent;
		margin-left: 1px;border-radius: 6px;
		font-size: 11px;font-weight: 600;
		'>Global Web Search</button><br>
		<b style="font-size:9px">&nbsp &nbsp Press Ctrl + Shift + Click</b>`
},
refresh: function(frm, cdt, cdn) {
	let key_field = '"""+doc.base_field+"""'
	const trigger_field = "[data-fieldname="+key_field+"]"
	$(document).on('click', trigger_field, function(e) {	
		if(e.shiftKey){	
			e.preventDefault();
			let key_value = cur_frm.doc[key_field]
			hns.custom_global_web_search(frm,cdt,cdn,'"""+doc.base_doctype+"""','"""+doc.base_field+"""',key_value)		
		}
	});
}
});"""
		if not frappe.db.exists("Client Script",{"name":header_client_script_name}):
			client_script = frappe.new_doc("Client Script")
			client_script.name = header_client_script_name
			client_script.dt = doc.base_doctype
			client_script.view = "Form"
			client_script.script = def_header_script
			client_script.enabled = 1
			client_script.save()
		else:
			client_script_code = frappe.db.get_value("Client Script",{'name':header_client_script_name},"script")
			if client_script_code != def_header_script:
				client_script = frappe.get_doc("Client Script",{"name":header_client_script_name})
				client_script.script = def_header_script
				client_script.save()
				
		if len(doc.doctypes) >= 1:
			for d in doc.doctypes:
				is_child = frappe.db.get_value("DocType",{"name":d.apply_doctype},"istable")
				script_trigger_code = ""
				condition = " and 1=1"

				if is_child == 1:
					condition = f" and t1.options = '{d.apply_doctype}' and t1.fieldtype in ('Table') "
				else:
					condition = f" and t1.fieldname = '{d.insert_after_field}' and t2.name = '{d.apply_doctype}'  and t1.fieldtype in ('Link') "

				query = f"""SELECT doctype, fieldname FROM (
								SELECT t1.dt as doctype, t1.fieldname
								FROM `tabCustom Field` as t1
								LEFT JOIN `tabDocType` as t2 ON t1.dt = t2.name
								WHERE t2.istable != 1 
								{condition}

								UNION

								SELECT t1.parent as doctype, t1.fieldname
								FROM `tabDocField` as t1
								LEFT JOIN `tabDocType` as t2 On t1.parent=t2.name
								WHERE t2.istable != 1
								{condition}
							) as doctypes
						"""
				# print("Line 40:",query)
				doctype_list = frappe.db.sql(query, as_dict=1)
				if doctype_list:
					for data in doctype_list:
						if is_child == 1:
							script_trigger_code = """
				let $field = $(this);
				let grid = cur_frm.fields_dict['"""+data.fieldname+"""'].grid;
				let idxValue = $field.closest('[data-idx]').data('idx');
				let currentRow = grid.grid_rows.find(row => row.doc.idx === idxValue);
				let key_value = currentRow.doc[key_field]
				hns.custom_global_web_search(frm,cdt,cdn,'"""+d.apply_doctype+"""','"""+d.insert_after_field+"""',key_value)
			"""
						else:
							script_trigger_code = """let key_value = cur_frm.doc[key_field]
				hns.custom_global_web_search(frm,cdt,cdn,'"""+d.apply_doctype+"""','"""+d.insert_after_field+"""',key_value)"""
						client_script_name = f"Global Web Seach For {data.doctype} - {d.insert_after_field}"
						
						def_script = """frappe.ui.form.on('"""+data.doctype+"""',{
	before_load:function (frm, cdt,cdn){
		var insert_after_field = frappe.meta.get_docfield('"""+d.apply_doctype+"""','"""+d.insert_after_field+"""', cur_frm.doc.name);
		insert_after_field.description = `<button style='
			border-color: transparent;
			margin-left: 1px;border-radius: 6px;
			font-size: 11px;font-weight: 600;
		'>Global Web Search</button><br>
		<b style="font-size:9px">&nbsp &nbsp Press Ctrl + Shift + Click</b>`
		
	},
	refresh: function(frm, cdt, cdn) {
		let key_field = '"""+d.insert_after_field+"""'
		const trigger_field = "[data-fieldname="+key_field+"]"
		$(document).on('click', trigger_field, function(e) {			
			if(e.shiftKey){
				e.preventDefault();
				"""+script_trigger_code+"""			
			}
		});
	}
});"""
						if not frappe.db.exists("Client Script",{"name":client_script_name}):
							client_script = frappe.new_doc("Client Script")
							client_script.name = client_script_name
							client_script.dt = data.doctype
							client_script.view = "Form"
							client_script.script = def_script
							client_script.enabled = 1
							client_script.save()
						else:
							client_script_code = frappe.db.get_value("Client Script",{'name':client_script_name},"script")
							if client_script_code != def_script:
								client_script = frappe.get_doc("Client Script",{"name":client_script_name})
								client_script.script = def_script
								client_script.save()

@frappe.whitelist()
def get_html_block(search_doctype, search_docfield, field_value):
	# bootinfo = frappe._dict()
	if search_doctype and search_docfield and field_value:
		header_entry = False
		if not frappe.db.exists("Hns Global Web Search",{
			'base_doctype' : search_doctype,
			'base_field' : search_docfield
		}):
			query = f"""SELECT t2.name
						,t2.base_doctype
						,t2.base_field
						,t3.shortname
						,t3.url
						,t3.favicon
						,t3.description
						FROM `tabHns Global Web Search DocType` as t1
						LEFT JOIN `tabHns Global Web Search` as t2 ON t1.parent=t2.name
						LEFT JOIN `tabHns Global Web Search Item` as t3 ON t2.name=t3.parent
						WHERE t1.apply_doctype = '{search_doctype}'
						and t1.insert_after_field = '{search_docfield}'
					"""
		else:
			header_entry = True
			query = f"""SELECT t1.name
						,t1.base_doctype
						,t1.base_field
						,t3.shortname
						,t3.url
						,t3.favicon
						,t3.description
						FROM `tabHns Global Web Search` as t1
						LEFT JOIN `tabHns Global Web Search Item` as t3 ON t1.name=t3.parent
						WHERE t1.base_doctype = '{search_doctype}'
						and t1.base_field = '{search_docfield}'
					"""

		global_details = frappe.db.sql(query,as_dict=1)
		html_data = ""
		if global_details:
			search_field = field_value
			for detail in global_details:
				if not header_entry:
					search_field = frappe.db.get_value(detail.get('base_doctype'), {
						"name": field_value
					}, detail.get('base_field'))
					
				html_data += "<div class='row'>"

				html_data += "<div class='col-sm-1'>"
				html_data += "<div class='avatar' style='text-align:center; height: 30px; width: 30px'>"
				html_data += "<span class='avatar-frame'>"
				get_default_logos = frappe.get_hooks("hns_web_search")
				get_logo = str(detail.get("favicon"))
				logo_image = get_default_logos.get(get_logo)[-1]
				html_data += "<a href='"+detail.get('url')+search_field+"' target='_blank'><img src="+logo_image+"></img></a>"
				html_data += "</span>"
				html_data += "</div>"
				html_data += "</div>"

				if detail.get('description'):
					html_data +="<div class='col-sm-11' style='margin-top: -7px; text-align:left'>"
					html_data +="<span>"
					html_data +="<a href='"+detail.get('url')+search_field+"' target='_blank'><b>"+detail.get('shortname')+"</b></a>"
					html_data +="</span>"
					html_data +="<a href='"+detail.get('url')+search_field+"' target='_blank'><div>"+detail.get('description')+"</div></a>"
				else:
					html_data +="<div class='col-sm-11' style='margin-top: 4px; text-align:left'>"
					html_data +="<span>"
					html_data +="<a href='"+detail.get('url')+search_field+"' target='_blank'><b>"+detail.get('shortname')+"</b></a>"
					html_data +="</span>"
				html_data +="</div>"

				html_data +="</div><hr>"
		return html_data

@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_link_doctypes(doctype, txt, searchfield, start, page_len, filters):
	if filters.get('base_doctype'):
		base_doctype = filters.get('base_doctype')
		return frappe.db.sql(
			f"""SELECT * FROM (
					SELECT dt as name FROM `tabCustom Field`
					WHERE options = '{base_doctype}'

					UNION 

					SELECT parent as name FROM `tabDocField`
					WHERE options = '{base_doctype}'
				) as doctypes
				where `{searchfield}` LIKE %(txt)s
				order by name limit %(page_len)s offset %(start)s""",
			{"txt": "%" + txt + "%", "start": start, "page_len": page_len},
		)