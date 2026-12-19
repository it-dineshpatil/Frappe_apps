import frappe
from frappe.utils import getdate, nowdate
from frappe import _
from frappe.model.mapper import get_mapped_doc
from frappe.contacts.doctype.address.address import get_address_display
from frappe.contacts.doctype.contact.contact import get_contact_details

##### 26-05-2025 : Get Items from Template Group #####
@frappe.whitelist()
def get_items_of_quotation(source_name, target_doc):
	tdoc = frappe.parse_json(target_doc)
   
	quotation = frappe.db.get_value(
		"Quotation", source_name, ["transaction_date", "valid_till"], as_dict=1
	)
	if quotation.valid_till and (
		quotation.valid_till < quotation.transaction_date or quotation.valid_till < getdate(nowdate())
	):
		frappe.throw(_("Validity period of this quotation has ended."))
		
	quot_items = frappe._dict(
		frappe.db.get_all(
			"Quotation Item",
			{"custom_against_quotation": source_name, "docstatus": 1},
			["item_code", "sum(qty)"],
			group_by="item_code",
			as_list=1,
		)
	)
 
	def update_item(obj, target, source_parent):
		balance_qty = obj.qty - quot_items.get(obj.item_code, 0.0)
		target.qty = balance_qty if balance_qty > 0 else 0

	# print("Line No 26 : ", quot_items)

	doclist = get_mapped_doc(
		"Quotation",
		source_name,
		{
			"Quotation": {
				"doctype": "Quotation",
				"validation": { 
					"docstatus": ["=", 1],
				},
			},
			"Quotation Item": {
				"doctype": "Quotation Item",
				"field_map": {"parent": "custom_against_quotation"},
				"postprocess": update_item,
				"condition": lambda doc: doc.qty > 0,
			},
			"Sales Taxes and Charges": {"doctype": "Sales Taxes and Charges", "reset_value": True},
		},
		target_doc
	)

	if tdoc.party_name:
		doclist.party_name = tdoc.party_name
 
		customer_name = frappe.get_cached_value("Customer", tdoc.party_name, "customer_name")

		doclist.customer_name = customer_name

		customer_address = frappe.db.get_value("Dynamic Link", {
			"link_doctype": "Customer",
			"link_name": tdoc.party_name,
			"parenttype": "Address"
		}, "parent")

		contact_person = frappe.db.get_value("Dynamic Link", {
			"link_doctype": "Customer",
			"link_name": tdoc.party_name,
			"parenttype": "Contact"
		}, "parent")

		if customer_address:
			doclist.customer_address = customer_address

		if contact_person:
			doclist.contact_person = contact_person
   
		if customer_address:
			doclist.address_display = get_address_display(customer_address)

		if contact_person:
			contact = get_contact_details(contact_person)
			# print("Line no 91 : ", contact)
			doclist.contact_display = contact.get('contact_display') or ""
			doclist.contact_email = contact.get('contact_email')
			doclist.contact_mobile = contact.get('contact_mobile')
		
	doclist.items = [d for d in doclist.items if d.qty > 0]

	return doclist


@frappe.whitelist()
def get_quotation_items(company, name=None, template_group=None):
	# print("Line no 100 : ", template_group)
	condition = ""

	if name:
		condition += f" AND q.name = '{name}'"
  
	if template_group:
		condition += f" AND q.custom_template_group = '{template_group}'"

	qitems = frappe.db.sql(f"""SELECT q.name, q.total_qty, q.party_name, q.custom_template_group
									FROM `tabQuotation` q
									LEFT JOIN (
										SELECT b.custom_against_quotation, SUM(b.qty) AS used_qty
										FROM `tabQuotation Item` b
										WHERE b.docstatus = 1
										AND b.custom_against_quotation IS NOT NULL
										AND b.custom_against_quotation != ''
										GROUP BY b.custom_against_quotation
									) AS ref ON q.name = ref.custom_against_quotation
									WHERE IFNULL(ref.used_qty, 0) != q.total_qty
									AND q.company = '{company}'
									AND q.status != 'Lost'
									{condition}
							""", as_dict=1)

	return qitems

##### 26-05-2025 : Get Items from Template Group #####

##### 08-04-2026 : Nisha : Total Qty Add Less Wise Update #####
def on_submit(doc, method):
	if doc.items:
		total_qty = 0

		item_codes = [i.item_code for i in doc.items if i.item_code]
		freight_map = {
			d.name: d.custom_is_freight
			for d in frappe.get_all(
				"Item",
				filters={"name": ["in", item_codes]},
				fields=["name", "custom_is_freight"]
			)
		}
  
		for i in doc.items:
			if i.item_code:
				is_freight = freight_map.get(i.item_code, 0)
				if is_freight == 0:
					total_qty += i.qty
				elif is_freight == 1 and i.qty != 0:
					frappe.db.set_value(i.doctype, i.name, "qty", 0, update_modified=False)
		if doc.total_qty != total_qty:
			frappe.db.set_value(doc.doctype, doc.name, "total_qty", total_qty, update_modified=False)
##### 08-04-2026 : Nisha : Total Qty Add Less Wise Update #####
