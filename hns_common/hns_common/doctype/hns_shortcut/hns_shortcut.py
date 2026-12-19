# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class HnsShortcut(Document):
	pass

	# frappe.ui.keys.add_shortcut({
	# 	shortcut: '"""+i.shortcut_key+"""',
	# 	action: function() {
	# 		frm.scroll_to_field('"""+i.document_field+"""');
	# 		frm.scroll_set = true;
	# 		frm.fields_dict['"""+i.document_field+"""'].$input.focus();
	# 	},
	# 	ignore_inputs: true,
	# 	page: cur_page.page.page	
	# });
	
	def before_save(self):

		flg = False
		short_qr = """frappe.ui.form.on('"""+self.ref_doctype+"""', {
					onload:function(frm){					
					"""
		for i in self.field_item:			
			if i.enabled:
				flg = True
				short_qr += """			
						document.addEventListener('keydown', function(a) {
							if ("""+ i.shortcut_key +""") {
								frm.scroll_to_field('"""+i.document_field+"""');
								frm.scroll_set = true;
								frm.fields_dict['"""+i.document_field+"""'].$input.focus();
							}
						});"""
		short_qr += """
					}
				});"""		
		# print("Line 25",short_qr)		
		if not flg:
			short_qr = ""

		if self.is_new():
			self.clientscript=""

		if not self.clientscript:
			doc1 = frappe.new_doc("Client Script")				
			doc1.script_type = "Client"
			doc1.name = " Shortcut for "+self.ref_doctype
			doc1.dt = self.ref_doctype
			doc1.enabled = self.enabled
			doc1.script = short_qr
			doc1.enabled=self.enabled				
			doc1.insert()
			self.clientscript = doc1.name
		else:
			if self.clientscript:
				doc2 = frappe.get_doc("Client Script", {"name":self.clientscript})
				if doc2:						
					doc2.db_set("enabled", self.enabled)
					doc2.db_set("script", short_qr)
					doc2.save(ignore_permissions=True)
	def on_trash(self):
		doc = frappe.get_doc('Client Script', self.clientscript)				
		if doc:
			doc.delete()
			frappe.msgprint("Client Script {0} Delete !!!".format(doc))