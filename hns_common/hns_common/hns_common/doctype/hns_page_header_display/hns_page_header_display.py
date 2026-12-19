	# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
	# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class HnsPageHeaderDisplay(Document):
	# pass
	def before_save(self):

		flg = False
		short_qr = """frappe.ui.form.on('"""+self.document_type+"""', {
						refresh:function(frm){		
								frappe.model.get_value("Hns Page Header Display",{"name":frm.doc.doctype},["message","timer","color"],function(a)
								{
									frm.dashboard.add_comment(__(a.message),    
									a.color,
									true,
									);
									
									if(a.timer){
										setTimeout(() => {
											frm.layout.show_message()
										}, a.timer*1000);    		    
									}

								})
							}
					});
					"""
		# timer = 0
		# if not self.timer == None:
		# 	timer = self.timer*1000

		# color = "blue"
		# if self.color:
		# 	color = self.color
	
		
		# short_qr += """frm.dashboard.add_comment(__('""" + self.message + """'),
		# '""" + color + """',
		# true,
		# );"""

		# if timer > 0:
		# 	short_qr += """setTimeout(() => {
		# 		frm.layout.show_message()
		# 	}, """ + str(timer) + """);"""

		# short_qr += """
		# 			}
		# 		});"""

		# print("Line 34",short_qr)

		if self.is_new():
			self.clientscript=""

		if not self.clientscript:
			doc1 = frappe.new_doc("Client Script")				
			doc1.script_type = "Client"
			doc1.name = " Page Header Display for "+self.document_type
			doc1.dt = self.document_type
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