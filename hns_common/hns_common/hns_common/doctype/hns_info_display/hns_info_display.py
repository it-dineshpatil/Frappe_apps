# Copyright (c) 2023, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class HNSInfoDisplay(Document):
	# pass

	def before_save(self):
		if self.mode == "Information Display" and (self.apply_to == "Form" or self.apply_to == "List"):
			if not frappe.get_meta(self.document_type).has_field(self.display_field):
				doc_type = frappe.get_doc('DocType', self.document_type)

				if doc_type.custom:
					doc_type.append("fields", {
						"label":"HTML Display",
						"fieldname":self.display_field,
						"fieldtype":"HTML",
						"allow_in_quick_entry": 1 if self.apply_to == "List" else 0		
					})
					doc_type.save()
				else:
					if frappe.get_meta(self.document_type).has_field(self.insert_after):
					# if frappe.db.exists("Custom Field",{"dt":self.document_type,"fieldname":self.insert_after}):
						doc = frappe.new_doc("Custom Field")
						doc.dt = self.document_type
						doc.label = "HTML Display"
						doc.fieldname = self.display_field	
						doc.fieldtype="HTML"
						doc.insert_after = self.insert_after
						if self.apply_to == "List":
							doc.allow_in_quick_entry = 1
						doc.insert()
					else:
						fields = doc_type.fields
						for row in fields:
							if row.fieldname == self.insert_after:
								doc = frappe.new_doc("Custom Field")
								doc.dt = self.document_type
								doc.label = "HTML Display"
								doc.fieldname = self.display_field	
								doc.fieldtype="HTML"
								doc.insert_after = row.fieldname
								if self.apply_to == "List":
									doc.allow_in_quick_entry = 1
								doc.insert()
								break
			else:			
				doc_type = frappe.get_doc('DocType', self.document_type)

				if not doc_type.custom and doc_type.issingle == 0:
					doc = frappe.get_doc("Custom Field", {"dt":self.document_type,"fieldname":self.display_field,"fieldtype":"HTML"})			

					fields = doc_type.fields
					for row in doc_type.fields:
						if not doc_type.custom:									
							if row.fieldname != doc.insert_after:
								# print("line no 30 : ",doc.insert_after)
								insertdata = row.fieldname
								if self.insert_after == insertdata:
									inst_aftr = row.fieldname
									# print("line no 34 : ",inst_aftr)
									doc.db_set("insert_after", inst_aftr)
			client_script(self)
			# if not self.clientscript:
			# 	client_script(self)
			# else:
			# 	if self.clientscript:
			# 		if frappe.db.exists("Client Script", {"name":self.clientscript}):
			# 			client_script(self)

	def on_trash(self):
		if frappe.db.exists("Custom Field", {"dt":self.document_type,"fieldname":self.display_field,"fieldtype":"HTML"}):
			doc1 = frappe.get_doc("Custom Field", {"dt":self.document_type,"fieldname":self.display_field,"fieldtype":"HTML"})
			doc1.delete()
			frappe.msgprint("Custom Field {0} Delete !!!".format(doc1))
		if frappe.db.exists("Client Script", self.clientscript):
			doc = frappe.get_doc('Client Script', self.clientscript)
			doc.delete()
			frappe.msgprint("Client Script {0} Delete !!!".format(doc))

def client_script(self):
	dNumber = 0
	if self.display_field:
		str_input = self.display_field
		parts = str_input.split('_')
		dNumber = int(parts[-1])

	if self.apply_to == "List":
		mScrip = self.document_type + " List with suggestion of "+self.event_field + " display after " +  self.display_field
	elif self.apply_to == "Form":
		mScrip = self.document_type + " with suggestion of "+self.event_field + " display after " +  self.display_field

	para = ""
	if self.json_base_parameter:
		para = "margs:"+self.json_base_parameter

	nCss = ""
	# print("Line no 94 : ", self.css)
	if self.css:
		nCss = """set_info_css_"""+str(dNumber)+"""(frm);"""

	if self.is_child == 1:
		if str(self.event_field).isnumeric():
			nFieldvalue = "row['"+str(self.event_field)+"']"
		else:
			nFieldvalue = "row."+self.event_field
		mDocType = self.child_doctype
		mFrm = "frm,cdt,cdn"
		mC_Row = """var doc = frm.doc;
		var row = locals[cdt][cdn];
		var itemCode = """+nFieldvalue+""";
		var cust = itemCode;
		"""
	else:					
		mDocType = self.document_type
		if self.apply_to == "List":
			mFrm = "listview"
		else:
			mFrm = "frm"
			mC_Row = """var doc = frm.doc;
			var cust = frm.doc."""+self.event_field+""";"""

	child_onload = ""
	mOnload = ""
	mOnloadData = ""
	defOnload = ""
	if self.apply_onload == 1:
		# getdetail("""+mFrm+""");
		if self.is_child == 0:
			mOnload = """onload:function("""+mFrm+""")
			{
				frm.fields_dict['"""+self.display_field+"""'].html("");
				getdetail_"""+self.display_field+"""("""+mFrm+""");
			},"""

			mOnloadData = """var data = r.message;
								$.each(data,  function(i,  d) {
									var targetValue = d.target;
									var final_data = d.data;
									frm.fields_dict[targetValue].html(final_data);
									"""+nCss+"""
								});
							"""
		else:
			mOnloadData = """var data = r.message;
						$.each(data,  function(i,  d) {
							var targetValue = d.target;
							var final_data = d.data;
							frm.fields_dict[targetValue].html(final_data);
							"""+nCss+"""
						});
						"""

			final_childfield = ""
			cmDoctype = self.document_type
			child_field = frappe.get_meta(self.document_type)
			for field in child_field.fields:
				if field.fieldtype == "Table" and field.options == self.child_doctype:
					final_childfield = field.fieldname
					break
			
			fChild = "frm.doc."+str(final_childfield)
			child_onload = """frappe.ui.form.on('"""+cmDoctype+"""', {
	onload:function(frm)
	{
		frm.fields_dict['"""+self.display_field+"""'].html("");
		if(!frm.is_new())
	    {
			var final_data = "";
			if(frm.doc.items.length > 0)
			{
				$.each("""+fChild+""",  function(i,  d) {
					frappe.call({
						method:"hns_common.custom_html_info.get_all_detail",
						args:{
							doctype : '"""+self.document_type+"""',
							fieldname : '"""+self.event_field+"""',
							customer : d."""+self.event_field+""",
							"""+para.replace("row.","d.")+"""
						},
						callback:function(r)
						{
							if(r.message)
							{
								var data = r.message;
								$.each(data,  function(i,  n) {
									var targetValue = n.target;
									final_data += n.data;
									frm.fields_dict[targetValue].html(final_data);
									"""+nCss+"""
								});
							}
						}
					});
				});
			}
		}
	}
});
			"""
	else:
		if self.is_child == 1:
			defOnload = """frappe.ui.form.on('"""+self.document_type+"""', {
	onload:function(frm)
	{
		frm.fields_dict['"""+self.display_field+"""'].html("");
	}
});"""

		if self.apply_onload == 0 and self.is_child == 0:
			mOnload = """onload:function("""+mFrm+""")
	{
		frm.fields_dict['"""+self.display_field+"""'].html("");
	},"""

		mOnloadData = """var data = r.message;
					const splitResult = data.split("|||");
					var targetValue = splitResult[1];
					var final_data = splitResult[0];
					frm.fields_dict[targetValue].html(final_data);
					"""+nCss+"""
					"""

	if self.disable_save == 1:
		disable_save = """
											primaryBtn.addClass('hide');
											primaryBtn.addClass('btn-info');
											primaryBtn.removeClass('btn-primary');


											// Set up close event handler
											$(node).on('hidden.bs.modal', function() {
												// console.log('Quick entry dialog closed');
												const primaryBtn = $(node).find('.btn-modal-primary');
												if (primaryBtn.length) {
													primaryBtn.removeClass('hide');
													primaryBtn.addClass('btn-primary');
													primaryBtn.removeClass('btn-info');
													primaryBtn.prop("disabled", false);
													// console.log(primaryBtn);
												} else {
													console.log('Primary button not found on close.');
												}
											});
						"""
	else:
		disable_save = ""

	if self.apply_to == "List":
		final_script = """frappe.listview_settings['"""+mDocType+"""'] = {
	refresh: function("""+mFrm+""") {
		// Save original make_quick_entry function
		const original_make_quick_entry = frappe.ui.form.make_quick_entry;

		frappe.ui.form.make_quick_entry = function(doctype, after_insert) {
			const quick_entry = original_make_quick_entry(doctype, after_insert);

			// Use a MutationObserver to watch for the dialog's appearance
			const observer = new MutationObserver(function(mutations) {
				mutations.forEach(function(mutation) {
					if (mutation.type === 'childList' && mutation.addedNodes.length > 0) {
						mutation.addedNodes.forEach(function(node) {
							if ($(node).hasClass('modal')) {
								const dialogElement = $(node).find('.modal-dialog');
								
								if (dialogElement.length) {
									const checkElements = setInterval(function() {
										const primaryBtn = dialogElement.find('.btn-modal-primary');
										const customerNameField = dialogElement.find("[data-fieldname='"""+self.event_field+"""']");

										if (primaryBtn.length && customerNameField.length) {
											clearInterval(checkElements); // Stop checking once elements are found

											"""+disable_save+"""

											// Attach event handler to customer name field
											customerNameField.off('input.customEvent').on('input.customEvent', function() {
												const value = $(this).val();
												if (value) {
													show_detail(value, dialogElement);
												}
											});

										} else {
											if (!primaryBtn.length) {
												console.log('Primary button not found.');
											}
										}
									}, 50);
								}
							}
						});
					}
				});
			});

			observer.observe(document.body, { childList: true, subtree: true });

			return quick_entry;
		};
	}
};

function show_detail(value, dialogElement)
{
	frappe.call({
		method:"hns_common.custom_html_info.get_all_detail",
		args:{
			doctype : '"""+self.document_type+"""',
			fieldname : '"""+self.event_field+"""',
			customer : value,
			
		},
		callback:function(r)
		{
			if(r.message)
			{
				var data = r.message;
				const splitResult = data.split("|||");
				var targetValue = splitResult[1];
				var final_data = splitResult[0];
				$(dialogElement).find('[data-fieldname="' + targetValue + '"]').html(final_data);
				"""+nCss+"""
			}
		}
	});
}
		"""
	else:
		final_script = defOnload+child_onload+"""
frappe.ui.form.on('"""+mDocType+"""', {
	"""+mOnload+""" 
	"""+self.event_field+""":function("""+mFrm+""")
	{
		getdetail_"""+self.display_field+"""("""+mFrm+""");
	}
});

function getdetail_"""+self.display_field+"""("""+mFrm+""")
{
	"""+mC_Row+"""
	if(cust)
	{
		frappe.call({
			method:"hns_common.custom_html_info.get_all_detail",
			args:{
				doctype : '"""+self.document_type+"""',
				fieldname : '"""+self.event_field+"""',
				customer : cust,
				"""+para+"""
			},
			callback:function(r)
			{
				if(r.message)
				{
					"""+mOnloadData+"""
				}
			}
		});
	}
}

function set_info_css_"""+str(dNumber)+"""(frm)
{
	let wrapper = frm.fields_dict['"""+self.display_field+"""'].wrapper;
	wrapper.classList.add("hns-info-"""+str(dNumber)+"""");
	var css_"""+str(dNumber)+""" = `"""+self.css+"""`;
	let style_"""+str(dNumber)+""" = document.createElement("style");
	style_"""+str(dNumber)+""".textContent = css_"""+str(dNumber)+""";
	wrapper.appendChild(style_"""+str(dNumber)+""");
}"""


	if not self.clientscript:
		if not frappe.db.exists("Client Script", {"name":mScrip}):
			doc1 = frappe.new_doc("Client Script")
			doc1.name = mScrip
			doc1.dt = self.document_type
			doc1.view = self.apply_to
			doc1.enabled = self.enabled
			doc1.script = final_script
			doc1.insert()
		
			if frappe.db.exists("Client Script", {"name":doc1.name}):
				self.clientscript = doc1.name
	else:
		if frappe.db.exists("Client Script",self.clientscript):
			# if not frappe.db.exists("Client Script", {"name":mScrip}):
			# 	frappe.db.set_value("Client Script",self.clientscript,"name",mScrip,update_modified=False)
			frappe.db.set_value("Client Script",self.clientscript,"dt",self.document_type,update_modified=False)
			frappe.db.set_value("Client Script",self.clientscript,"view",self.apply_to,update_modified=False)
			frappe.db.set_value("Client Script",self.clientscript,"enabled",self.enabled,update_modified=False)
			frappe.db.set_value("Client Script",self.clientscript,"script",final_script,update_modified=False)