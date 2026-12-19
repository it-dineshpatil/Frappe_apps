# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
import json
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc
from hns_common.hns_common.overrides.custom_naming_series import docs_before_naming

class HnsLogisticsOrder(Document):
	def before_naming(doc,method="before_naming"):		
		docs_before_naming(doc, method)

	def before_validate(doc):
		if doc.plan_items:
			unique_plan = []
			unique_items = []
			doc.items = []
			total_qty = 0
			for item in doc.plan_items:
				if not item.plan_item_id:
					query = f"""SELECT dpi.item_code
								,dpi.qty
								,dpi.name
								FROM `tabHns Delivery Plan Details` as dpi
								WHERE dpi.item_code = '{item.item_id}'
								and dpi.uom = "{item.uom}"
								and dpi.parent = '{item.delivery_plan_id}'
								and dpi.delivery_date <= '{doc.dispatch_date}'
								and dpi.item_status = "Pending"
								ORDER BY dpi.delivery_date asc
								LIMIT 1
							"""
					delivery_plan_item = frappe.db.sql(query, as_dict=1)
					if delivery_plan_item:
						item.plan_item_id = delivery_plan_item[0].name
						item.qty = delivery_plan_item[0].qty
					else:
						frappe.throw(f"<b>Row {item.idx} :</b> Pending Item with given UOM and Delivery Date not available in<br>\
				   						Delivery Plan : <b>{item.delivery_plan_id}</b>")
				if item.plan_item_id not in unique_items:
					unique_items.append(item.plan_item_id)
				else:
					frappe.throw(f"<b>Row {item.idx} :</b> Duplicate Item Found for Delivery Plan : <b>{item.delivery_plan_id}</b><br>\
				  					Item Name : <b>{item.item_name}</b>")
					
				if {"dp_no" : item.delivery_plan_id} not in unique_plan:
					doc.append("items",{
						"dp_no" : item.delivery_plan_id,
						"qty" : item.qty
					})
					unique_plan.append({
						"dp_no" : item.delivery_plan_id
					})
					total_qty += item.qty
				else:
					for record in doc.items:
						if record.dp_no == item.delivery_plan_id:
							record.qty += item.qty
							total_qty += item.qty
							break
			doc.total_qty = total_qty
		else:
			frappe.throw("Select Delivery Plan Item for Futher Process", "Mandatory")

	def on_submit(doc):
		for item in doc.plan_items:
			frappe.db.set_value('Hns Delivery Plan Details', item.plan_item_id, 'item_status', 'Planned', update_modified=False)
			if not frappe.db.exists("Hns Delivery Plan Details", {
				'parent' : item.delivery_plan_id,
				'item_status' : "Pending"
			}):
				frappe.db.set_value('Hns Delivery Plan', item.delivery_plan_id, 'plan_status', 'T', update_modified=False)

	def on_cancel(doc):
		for item in doc.plan_items:
			frappe.db.set_value('Hns Delivery Plan Details', item.plan_item_id, 'item_status', 'Pending', update_modified=False)
			if not frappe.db.exists("Hns Delivery Plan", {
				'name' : item.delivery_plan_id,
				'plan_status' : "F"
			}):
				frappe.db.set_value('Hns Delivery Plan', item.delivery_plan_id, 'plan_status', 'F', update_modified=False)

@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_plan_items(doctype, txt, searchfield, start, page_len, filters):
	query = """SELECT item_code 
			FROM `tabHns Delivery Plan Details`
			WHERE name like {txt}""".format(txt=frappe.db.escape(f"%{txt}%"))
	
	if filters and filters.get("delivery_plans"):
		if len(filters.get("delivery_plans")) > 1:
			query += " and parent in {plan_list}".format(plan_list= tuple(filters.get("delivery_plans")))
		elif len(filters.get("delivery_plans")) == 1:
			query += " and parent = '{plan_list}'".format(plan_list=filters.get("delivery_plans")[0])

	query += " GROUP BY item_code"
	return frappe.db.sql(query, filters)

@frappe.whitelist()
def get_delivery_plan_items(delivery_plans):
	if delivery_plans:
		conditions = " and 1=1"
		delivery_plan_list = json.loads(delivery_plans)
		if len(delivery_plan_list) > 1:
			conditions += f" and dp.name in {tuple(delivery_plan_list)}"
		elif len(delivery_plan_list) == 1:
			conditions += f" and dp.name = '{delivery_plan_list[0]}'"

		query = f"""SELECT dpi.item_code as item_id
					,dpi.item_name
					,dpi.qty
					,dpi.uom
					,dp.name as delivery_plan_id
					,dpi.name as plan_item_id
					FROM `tabHns Delivery Plan` as dp
					LEFT JOIN `tabHns Delivery Plan Details` as dpi ON dp.name=dpi.parent
					WHERE dpi.item_status = "Pending"
					{conditions}
				"""
		plan_item = frappe.db.sql(query, as_dict=1)
		if plan_item:
			return plan_item

@frappe.whitelist()
def map_delivery_plan_to_logistics_order(delivery_plan, target=None):
	source = frappe.get_doc("Hns Delivery Plan",delivery_plan)
	def update_item(source, target, source_parent):
		target.item_idx = source.idx
	
	def set_missing_values(source, target):
		target.run_method("set_missing_values")		
		if target.plan_items:
			dp_group = {}
			for item in target.plan_items:
				dp_group[item.delivery_plan_id] = dp_group.get(item.delivery_plan_id, 0) + item.qty

			delivery_plan_group = [{k: v} for k, v in dp_group.items()]
			print("Line 139:", delivery_plan_group)

	mapper = {
		"Hns Delivery Plan": {
			"doctype": "Hns Logistics Order",
			"validation": {
				"docstatus": ["=", 1],
				"plan_status": ["=", 'F']
			},
			"field_map": {
				"delivery_date": "dispatch_date"
			},
		},
		"Hns Delivery Plan Details": {
			"doctype": "Hns Logistics Plan Details",
			"field_map": {
				"item_code": "item_id",
				"parent": "delivery_plan_id",
				"qty": "qty",
				"name": "plan_item_id"
			}
		},
		"postprocess": update_item,
	}

	# mapper["Hns Delivery Plan Details"] = {
	# 	"doctype": "Hns Logistics Plan Details",
	# 	"field_map": {
	# 		"item_code": "item_id",
	# 		"parent": "delivery_plan_id",
	# 		"qty": "qty"
	# 	},
	# 	"postprocess": update_item,
	# }

	target_doc = get_mapped_doc("Hns Delivery Plan", source.name, mapper, target)
	set_missing_values(source, target_doc)
	target_doc.append("items", {"dp_no":source.name, "qty":source.total_qty})
	return target_doc

@frappe.whitelist()
def map_supplier_quotation_to_logistics_order(supplier_quotation, target_doc=None):
	source_name = frappe.get_doc("Supplier Quotation",supplier_quotation)
	def update_item(source, target, source_parent):
		target.item_idx = source.idx
	
	def set_missing_values(source, target):
		target.run_method("set_missing_values")

	mapper = {
		"Supplier Quotation": {
			"doctype": "Hns Logistics Order",
			"validation": {"docstatus": ["=", 1]},
			"field_map": {
				"supplier": "transporter"
			},
		},
		"Supplier Quotation Item": {
			"doctype": "Hns Logistics Quotation Details"
		}
	}

	mapper["Supplier Quotation Item"] = {
		"doctype": "Hns Logistics Quotation Details",
		"field_map": {
			"idx": "idx",
			"qty": "qty"
		},
		"postprocess": update_item,
	}	

	target_doc = get_mapped_doc("Supplier Quotation", source_name.name, mapper, target_doc)

	set_missing_values(source_name, target_doc)
	return target_doc

@frappe.whitelist()
def map_logistics_order_to_purchase_order(logistics_order, target_doc=None):
	source_name = frappe.get_doc("Hns Logistics Order",logistics_order)
	def update_item(source, target, source_parent):
		target.idx = source.idx
	
	def set_missing_values(source, target):
		target.run_method("set_missing_values")

	target_doc = get_mapped_doc("Hns Logistics Order", source_name.name, {
        "Hns Logistics Order": {
			"doctype": "Purchase Order",
			"field_map": {
				"transporter": "supplier",
			}
		},
		"Hns Logistics Quotation Details": {
			"doctype": "Purchase Order Item",
			"field_map": {
				"parent":"custom_hns_logistics_order",
				"item_code":"item_code",
				"qty":"qty",
			},
			"postprocess": update_item
		},
    }, target_doc,
	set_missing_values
	)
	return target_doc