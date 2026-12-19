# Copyright (c) 2026, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import json

import frappe
from frappe.model.document import Document


class HnsQRLabelPrintingTool(Document):
	def validate(self):
		frappe.log_error("line 12")
		if self.items and self.mode != "Containers [Bags]":
			for row in self.items:
				if not row.print_copy:
					frappe.throw("Please enter Print Copy First.")

	# def before_save(self):
	# 	if self.mode == "Containers [Bags]" and self.items:
	# 		doc = frappe.new_doc("Hns Container")

	# 		for row in self.items:
	# 			doc.append("items", {
	# 				"item": row.item,
	# 				"batch": row.batch_serial,
	# 				"qty": row.qty
	# 			})

	# 		doc.save(ignore_permissions=True)
   
	def before_save(self):
		if self.mode == "Containers [Bags]" and self.items:
			category = self.category

			if not category:
				frappe.throw("Please select Printing Category")

			# Find the latest container for this printing category
			last_container = frappe.db.sql("""
				SELECT name
				FROM `tabHns Container`
				WHERE name LIKE %s
				ORDER BY name DESC
				LIMIT 1
			""", (f"{category}%",), as_dict=True)

			if last_container:
				last_number = last_container[0].name[len(category):]
				next_number = int(last_number) + 1
			else:
				next_number = 1

			container_name = f"{category}{next_number:03d}"
			frappe.log_error("line 54",container_name)
			if self.label_string:
				container = self.label_string.split("^^")
				if frappe.db.exists("Hns Container", container):
					doc = frappe.get_doc("Hns Container", container)

					doc.reference_docname = self.name

					doc.set("items", [])

			else:
				doc = frappe.new_doc("Hns Container")
				doc.docname = container_name
				doc.reference_docname = self.name

			for row in self.items:
				doc.append("items", {
					"item": row.item,
					"batch": row.batch_serial,
					"qty": row.qty
				})

			doc.save(ignore_permissions=True)
                    
@frappe.whitelist()
def get_batch_detail(doc):
	if isinstance(doc, str):
		doc = json.loads(doc)
	
	item = doc.get("item")
	warehouse = doc.get("warehouse")
	company = doc.get("company")
 
	if item and warehouse:
		idoc = frappe.get_cached_value("Item", item, ["has_batch_no", "has_serial_no"], as_dict=1)
		if idoc.has_batch_no == 1 or idoc.has_serial_no == 1:
			res = frappe.db.sql("""SELECT
					batch_package.batch_no,
					batch_package.serial_no,
					SUM(batch_package.qty) AS balance_qty
				FROM
					`tabSerial and Batch Bundle` AS sb
				INNER JOIN
					`tabSerial and Batch Entry` AS batch_package
					ON batch_package.parent = sb.name
				WHERE
					batch_package.docstatus = 1
					AND sb.is_cancelled = 0
					AND (sb.has_batch_no = 1 OR sb.has_serial_no = 1)
					AND sb.item_code = %s
					AND sb.company = %s
					AND sb.warehouse = %s
				GROUP BY
					batch_package.batch_no,
					batch_package.serial_no
				HAVING
					SUM(batch_package.qty) > 0
				ORDER BY
					batch_package.batch_no,
					batch_package.serial_no""", (item, company, warehouse,), as_dict=1)
			if res:
				items = []
				for i in res:
					items.append({
						"item": doc.get("item"),
						"batch_serial": i.batch_no if i.batch_no else i.serial_no,
						"stock_qty": i.balance_qty
					})
				return items
		else:
			res = frappe.db.sql("""SELECT actual_qty FROM `tabBin`
				WHERE item_code = %s
				AND warehouse = %s
				AND actual_qty > 0""", (item, warehouse,), as_dict=1)
			if res:
				return res[0].actual_qty
 
 
@frappe.whitelist()
def generate_qr_printing_log(doc):
	if isinstance(doc, str):
		doc = json.loads(doc)
  
	qdoc = frappe.get_doc(doc.get("doctype"), doc.get("name"))
	log_doc = frappe.new_doc("Hns QR Label Printing Log")
	log_doc.update(qdoc.as_dict())
	log_doc.reference_doc = doc.get("name")
	for field in ["name", "owner", "creation", "modified", "modified_by", "docstatus", "doctype", "naming_series"]:
		log_doc.set(field, None)
	log_doc.insert(ignore_permissions=True)


@frappe.whitelist()
def get_items_data(doc_type, docname):
	if not docname or not doc_type:
		return []

	# child_table = frappe.get_meta(doc_type).get_table_fields()[0].options
	meta = frappe.get_meta(doc_type)
	
	table_field = next(
		(df for df in meta.get_table_fields() if df.fieldname == "items"),
		None
	)

	if not table_field:
		return []

	child_table = table_field.options

	child_meta = frappe.get_meta(child_table)
	has_batch_no = child_meta.has_field("batch_no")
	has_size = child_meta.has_field("size")

	batch_field = ", t2.batch_no" if has_batch_no else ""
 
	size = ", t2.size" if has_size else ""
    
	result = frappe.db.sql(f"""
		SELECT
			t2.item_code,
			t2.qty
			{batch_field}
   			{size}
		FROM `tab{doc_type}` t1
		LEFT JOIN `tab{child_table}` t2
			ON t2.parent = t1.name
		WHERE t1.name = %s
	""", (docname,), as_dict=True)

	return result