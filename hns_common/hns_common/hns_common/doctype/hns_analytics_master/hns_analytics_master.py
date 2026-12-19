# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class HnsAnalyticsMaster(Document):

	@frappe.whitelist()
	def get_insert_after(self):
		if self.doc_type:
			if frappe.db.exists(self.doctype,{"doc_type":self.doc_type}):
				insert_after = frappe.get_last_doc(self.doctype,{"doc_type":self.doc_type}).insert_after
				if insert_after:
					return insert_after

	def before_save(self):
		if self.doc_type and self.display_mode=="Field" and self.fields :
			set_function = ""
			if frappe.db.exists("Hns Analytics Master", {"doc_type":self.doc_type, "display_mode":"Field"}):
				filtr = {"doc_type":self.doc_type, "fields":self.fields, "display_mode":"Field"}
				if self.is_child == 1:
					filtr['is_child'] = 1
				else:
					filtr['is_child'] = 0
				# print("Line No 28 : ", filtr)
				if not frappe.db.exists("Hns Analytics Master", filtr):
					child_field = ""
					child_filter = ""
					child_fieldname = ""
					if self.is_child == 1:
						if self.child_doctype and self.child_fieldname:
							child_fieldname += f"""child_fieldname: '{self.child_fieldname}'"""
							child_field += "'"+self.child_fieldname+"',"
							child_filter += f"""is_child: 1,
				child_doctype: '{self.child_doctype}',
										"""
					set_function += add_field_script(self.fields, child_field, child_filter, child_fieldname)
				
					# adoc = frappe.db.get_list("Hns Analytics Master", filters={"doc_type":self.doc_type}, fields=['fields','is_child','child_doctype','child_fieldname'], limit_page_length=0)
					# # print("Line no 35 : ", adoc)
					# unique_adoc = {}
					# for record in adoc:
					# 	field_value = record['fields']
					# 	if field_value not in unique_adoc:
					# 		unique_adoc[field_value] = record
					# unique_adoc = list(unique_adoc.values())
					# # print("Line no 42 : ", unique_adoc)
					# for i in unique_adoc:
					# 	child_field = ""
					# 	child_filter = ""
					# 	child_fieldname = ""
					# 	if i.is_child == 1:
					# 		if i.child_doctype and i.child_fieldname:
					# 			child_fieldname += f"""child_fieldname: '{i.child_fieldname}'"""
					# 			child_field += "'"+i.child_fieldname+"',"
					# 			child_filter += f"""is_child: 1,
					# child_doctype: '{i.child_doctype}',
					# 						"""
					# 	set_function += add_field_script(i.fields, child_field, child_filter, child_fieldname)
				# else:
				adoc = frappe.db.get_list("Hns Analytics Master", filters={"doc_type":self.doc_type, "display_mode":"Field"}, fields=['fields','is_child','child_doctype','child_fieldname'], limit_page_length=0)
				# print("Line no 65 : ", adoc)
				if adoc:
					unique_records = []
					seen = set()
					for record in adoc:
						unique_key = (record['fields'], record['is_child'])
						if unique_key not in seen:
							seen.add(unique_key)
							unique_records.append(record)
					# print("Line no 42 : ", unique_adoc)
					ano = 0
					for i in unique_records:
						ano = ano + 1
						child_field = ""
						child_filter = ""
						child_fieldname = ""
						if i.is_child == 1:
							if i.child_doctype and i.child_fieldname:
								child_fieldname += f"""child_fieldname: '{i.child_fieldname}'"""
								child_field += "'"+i.child_fieldname+"',"
								child_filter += f"""is_child: 1,
					child_doctype: '{i.child_doctype}',
											"""
						set_function += add_field_script(i.fields, child_field, child_filter, child_fieldname, ano)
			else:
				child_field = ""
				child_filter = ""
				child_fieldname = ""
				if self.is_child == 1:
					if self.child_doctype and self.child_fieldname:
						child_fieldname += f"""child_fieldname: '{self.child_fieldname}'"""
						child_field += "'"+self.child_fieldname+"',"
						child_filter += f"""is_child: 1,
			child_doctype: '{self.child_doctype}',
									"""
				set_function = add_field_script(self.fields, child_field, child_filter, child_fieldname)
			# print("Line No 56 : ", set_function)
			script = """frappe.ui.form.on('"""+self.doc_type+"""', {
	refresh: function(frm) {
		"""+set_function+"""
	}
});
"""

			script_name = "Quick Entry~" + str(self.doc_type)
			if not frappe.db.exists("Client Script", script_name):
				doc = frappe.new_doc("Client Script")
				doc.name = script_name
				doc.dt = self.doc_type
				doc.view = "Form"
				doc.enabled = 1
				doc.script = script
				doc.insert()
			else:
				frappe.db.set_value("Client Script", script_name, "script", script, update_modified=False)

		if self.doc_type and self.display_mode == "Popup":
			if not frappe.get_meta(self.doc_type).has_field("custom_cancel_reason"):
				doctype = frappe.get_doc('DocType', self.doc_type)
				if doctype.custom:
					doctype.append("fields", 
					 	{
							"label":"Cancel Reason",
							"fieldname":"custom_cancel_reason",
							"fieldtype":"Small Text",
							"allow_on_submit":1,
							"insert_after": self.insert_after,
							"no_copy":1,
							"read_only":1
						}
					)
					doctype.save()
				else:
					if not frappe.db.exists("Custom Field",{"dt":self.doc_type,"label":"Cancel Reason"}):
						doc = frappe.new_doc("Custom Field")
						doc.dt = self.doc_type
						doc.label = "Cancel Reason"
						doc.fieldname = "custom_cancel_reason"
						doc.fieldtype = "Small Text"
						doc.allow_on_submit = 1
						doc.insert_after = self.insert_after
						# doc.mandatory_depends_on = 'eval:["Material Issue", "Material Receipt", "Repack"].includes(doc.purpose)' if self.doc_type == "Stock Entry" else ''
						doc.no_copy = 1
						doc.read_only = 1
						doc.insert()
					else:
						cdoc = frappe.db.get_value("Custom Field",{"dt":self.doc_type,"label":"Cancel Reason"},["insert_after","name"],as_dict=1)
						if cdoc.insert_after != self.insert_after:
							frappe.db.set_value("Custom Field", cdoc.name, "insert_after", self.insert_after, update_modified=False)

		if self.doc_type and self.display_mode == "Popup" and self.event_field == "Cancel":
			clientscript = self.doc_type + "~" + self.display_mode + "~" + self.event_field
			final_script = """frappe.ui.form.on('"""+self.doc_type+"""', {
    before_cancel: function(frm) {
        return new Promise((resolve, reject) => {
            frappe.db.get_list('Hns Analytics Master', {
                fields: ['short_name'],
                filters: {
                    doc_type: frm.doc.doctype,
					display_mode: "Popup",
					disable: 0,
					event_field: "Cancel"
                }
            }).then(records => {
                var options = records.map(record => record.short_name);
                
                if (!options.some(option => option.toLowerCase().startsWith('other') || option.toLowerCase().includes('other'))) {
                    options.push('Other');
                }
                
                cancel_dialog(frm, options, resolve, reject);
            }).catch(error => {
                frappe.msgprint(__('Error fetching options: ' + error.message));
                reject();
            });
        });
    }
});

function cancel_dialog(frm, options, resolve, reject)
{
    var d = new frappe.ui.Dialog({
        title: 'Cancel Reason',
        fields: [
            {
                fieldtype: 'Select',
                fieldname: 'reason',
                label: 'Reason',
                reqd: 1,
                options: options.join("\\n")
            },
            {
                fieldtype: 'Small Text',
                fieldname: 'description',
                label: 'Description'
            }
        ],
        size: 'small', // small, large, extra-large   
        primary_action: function() {
            let reason = d.get_value('reason');
            let desc = d.get_value('description') || '';
            
            frappe.call({
                method: 'hns_common.utils.utils.store_cancel_reason',
                args: {
                    doctype: frm.doctype,
                    name: frm.doc.name,
                    reason: desc ? `${reason} - ${desc}` : reason
                },
                callback() {
                    d.hide();
                    resolve(); // allow cancel
                }
            });
        },
        primary_action_label: 'Submit',
    });
    d.show();
}
"""
			if not frappe.db.exists("Client Script", clientscript):
				doc = frappe.new_doc("Client Script")
				doc.name = clientscript
				doc.dt = self.doc_type
				doc.view = "Form"
				doc.enabled = 1
				doc.script = final_script
				doc.insert()

	def on_trash(self):
		if frappe.db.exists("Hns Analytics Master", {"doc_type":self.doc_type, "display_mode":"Popup", "event_field":"Cancel"}):
			adoc = frappe.db.get_all("Hns Analytics Master", {"doc_type":self.doc_type, "display_mode":"Popup", "event_field":"Cancel"})
			if len(adoc) == 1:
				if self.doc_type and self.display_mode == "Popup" and self.event_field == "Cancel":
					clientscript = self.doc_type + "~" + self.display_mode + "~" + self.event_field
					if frappe.db.exists("Client Script", clientscript):
						frappe.get_doc("Client Script", clientscript).delete()

def add_field_script(field_name, child_field, child_filter, child_fieldname, ano=None):
	# print("Line No 235 : ", field_name)
	final_no = ""
	fchild = ""
	if ano:
		final_no = "_"+str(ano)
	if not child_filter:
		fchild = "is_child: 0,"
	return f"""//{field_name.upper()}
        frm.set_query('{field_name}', {child_field} function () {{
            return {{
                filters: {{
                    display_mode: "Field",
                    doc_type: frm.doc.doctype,
                    disable: 0,
                    fields: '{field_name}',
					{fchild}
					{child_filter}
                }},
            }};
        }});
        
        let {field_name}_field{final_no} = frm.get_docfield({child_field}'{field_name}');
        {field_name}_field{final_no}.get_route_options_for_new_doc = () => {{
            return {{
                display_mode: "Field",
                quick_fields: '{field_name}',
                doc_type: frm.doc.doctype,
				{child_filter}
				{child_fieldname}
            }};
        }};\n\n\t\t"""