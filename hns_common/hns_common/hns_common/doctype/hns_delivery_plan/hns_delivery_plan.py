# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import flt
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc
from hns_common.hns_common.overrides.custom_naming_series import docs_before_naming

class HnsDeliveryPlan(Document):
	def before_naming(self,method="before_naming"):
		docs_before_naming(self,method)
	def validate(doc):
		error_title = ""
		if len(doc.items):
			item_details = {}
			for item in doc.items:
				sales_order_items = get_item_quantites(item.sales_order_item, doc.sales_order, item.item_code, item.uom)
				duplicate_flag = any(
					row.item_code == item.item_code and row.uom == item.uom and
					row.delivery_date == item.delivery_date and row.idx != item.idx and row.sales_order_item == item.sales_order_item
					for row in doc.items
				)
				if duplicate_flag:
					error_title = "Duplicate Validation"
					frappe.throw(f"Duplicate record found for <b>{item.item_name}</b> with same Delivery Date and UOM", title=error_title)
					break
				else:
					def_precision = item.precision("qty")
					dict_item = item.item_code + "-" + item.uom + "-" + item.sales_order_item
					if dict_item not in item_details:
						item_details[dict_item] = flt(item.qty, def_precision)
					else:
						item_details[dict_item] = flt(item_details.get(dict_item), def_precision) + flt(item.qty, def_precision)
					# print("Line no 35 : ", item_details)
					matching_item = next((row for row in sales_order_items if row['item_code'] == item.item_code and row['uom'] == item.uom and row['sales_order_item'] == item.sales_order_item), None)
					# print("Line no 37 : ", matching_item)
					if matching_item:
						total_remaining_qty = flt(matching_item['total_remaining_qty'], def_precision)
						validate_qty = flt(item_details[dict_item], def_precision)
						if validate_qty > total_remaining_qty:
							error_title = "Quantity Validation"
							error_msg = f"<b>Row {item.idx} :</b> Delivery Plan Qty cannot be greater than Sales Order Qty since<br>\
											Order Qty is <b>{flt(matching_item['total_qty'], def_precision)}</b>"
							
							if flt(matching_item['total_delivered_qty'], def_precision) > 0:
								error_msg += f" and Delivered Qty is <b>{flt(matching_item['total_delivered_qty'], def_precision)}</b>"

							if flt(matching_item['total_planned_qty'], def_precision) > 0:
								error_msg += f" and Already Planned Qty is <b>{flt(matching_item['total_planned_qty'], def_precision)}</b>"
							
							frappe.throw(error_msg,title=error_title)
					else:
						error_title = "Non Existing"
						frappe.throw(f"Row {item.idx} : Item Does Not Exists in Sales Order", title=error_title)
		else:
			error_title = "Mandatory"
			frappe.throw("Add Item Details", title=error_title)

def get_item_quantites(sales_order_item,sales_order,item_code,item_uom,current_doc=None):
	# print("Line no 60 : ", sales_order)
	if sales_order and item_code:
		add_condition = " and 1=1"
		if current_doc:
			add_condition += f" and d1.name != '{current_doc}'"
		#=======18-02-2026:Nisha:Remaining Qty Calculation Changes discuss with Dainik bhai and Deepak sir
		# (
		# 	CASE WHEN sum(dpd.planned_qty) != 0 
		# 	THEN (sum(soi.qty) - sum(soi.delivered_qty) - sum(dpd.planned_qty)) 
		# 	ELSE (sum(soi.qty) - sum(soi.delivered_qty)) END
		# ) as total_remaining_qty		
  
		#15-06-2026:Nisha:Remaining Qty changes 
		# (
		# 	CASE WHEN dpd.planned_qty > 0
		# 	THEN (sum(soi.qty) - sum(soi.delivered_qty) - dpd.planned_qty) 
		# 	ELSE (sum(soi.qty) - sum(soi.delivered_qty)) END
		# ) as total_remaining_qty
  
		sql = f"""
				SELECT soi.item_code
				,soi.item_name
				,soi.uom
				,soi.name as sales_order_item
				,sum(soi.qty) as total_qty
				,sum(soi.delivered_qty) as total_delivered_qty
				,(
					CASE WHEN dpd.planned_qty > 0 
					THEN dpd.planned_qty
					ELSE 0 END
				) as total_planned_qty
				,(
					CASE WHEN dpd.planned_qty > 0
					THEN (sum(soi.qty) - IF(
						COALESCE(sum(soi.delivered_qty), 0) > 0,
						sum(soi.delivered_qty),   
						dpd.planned_qty       
					)) 
					ELSE (sum(soi.qty) - sum(soi.delivered_qty)) END
				) as total_remaining_qty
				,(
					CASE WHEN (soi.qty - soi.delivered_qty) > 0 
					THEN (soi.qty - soi.delivered_qty) 
					ELSE 0 END
				) as total_dispatch_pending_qty
				FROM `tabSales Order Item` as soi
				LEFT JOIN (
					SELECT d1.name
					,d2.item_code
					,sum(d2.qty) as planned_qty
					,d1.sales_order
					,d2.uom
					,d1.plan_status
					,d2.sales_order_item
					FROM `tabHns Delivery Plan` as d1
					INNER JOIN `tabHns Delivery Plan Details` as d2 ON d1.name = d2.parent
					WHERE d1.docstatus = 1
					# and d1.plan_status='F'
					and d1.sales_order = '{sales_order}'
					and d2.item_code='{item_code}'
					and d2.sales_order_item='{sales_order_item}'
					{add_condition}
					GROUP BY d1.sales_order,d2.item_code,d2.uom,d2.sales_order_item
				) as dpd ON soi.parent = dpd.sales_order and soi.item_code = dpd.item_code and soi.uom = dpd.uom and soi.name = dpd.sales_order_item
				WHERE soi.name='{sales_order_item}'
				and soi.item_code='{item_code}'
				and soi.uom='{item_uom}'
				GROUP BY soi.item_code, soi.uom, soi.name, soi.name
			"""
		print("Line no 106 : ", sql)
		results = frappe.db.sql(sql, as_dict=True)
		print("Linre no 107 : ", results)
		if results:
			return results

@frappe.whitelist()
def get_item_data_html(sales_order_item,sales_order,item_code, item_uom,current_doc):
	if sales_order and item_code:
		item_data = get_item_quantites(sales_order_item,sales_order,item_code,item_uom,current_doc)
		if item_data:
			html_data = """
						<table class='table table-bordered'>
						<thead>
						<tr style='color:black'>
							<th>Item Name</th>
							<th>Order Qty</th>
							<th>Delivered Qty</th>
							<th>Pending to Dispatch Qty</th>
							<th>Already Planned Qty</th>
						<tr>
						</thead>
						<tbody>
						<tr style='color:black'>"""
			for i in item_data:
				html_data += "<td>" + str(i.item_name) + "</td>\
					<td>" + str(i.total_qty) + "</td>\
					<td>" + str(i.total_delivered_qty) + "</td>\
					<td>" + str(i.total_dispatch_pending_qty) + "</td>\
					<td>" + str(i.total_planned_qty) + "</td></tr>"
			
			html_data += "</tbody></table>"
			return html_data
		else:
			html_data = "<pre><b style='font-size:16px; padding-left:10px; color:black'> No Data Found </b></pre>"
			return html_data
	else:
		html_data = "<pre><b style='font-size:16px; padding-left:10px; color:black'> Select Item to Get Data </b></pre>"
		return html_data	

@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_order_item(doctype, txt, searchfield, start, page_len, filters):
	query = """SELECT item_code 
			FROM `tabSales Order Item`
			WHERE name like {txt}""".format(txt=frappe.db.escape(f"%{txt}%"))
	
	if filters and filters.get("sales_order"):
		query += " and parent = {sales_order}".format(sales_order=frappe.db.escape(filters.get("sales_order")))

	query += "GROUP BY item_code"

	return frappe.db.sql(query, filters)

@frappe.whitelist()
def map_sales_order_to_delivery_plan(sales_order, target_doc=None):
	source_doc = frappe.get_doc("Sales Order",sales_order)
	def condition(doc):
		sql = get_item_quantites(doc.name, source_doc.name, doc.item_code, doc.uom)
		print("line 189",sql[0].total_remaining_qty)
		if sql and sql[0].total_remaining_qty > 0:
			remaining_qty = sql[0].total_remaining_qty
			if remaining_qty:
				return abs(remaining_qty) > 0
		else:
			# frappe.throw("Item Not Found.")
			frappe.msgprint(f"In {source_doc.name}, Sales Order Row #{doc.idx} - {doc.item_code} - {sql[0].item_name}: No remaining quantity.")
	
	def update_item(source, target, source_parent):
		# print("Line no 178 : ", source_parent.name)
		if target.idx == source.idx:
			sql = get_item_quantites(source.name, source_parent.name, target.item_code, target.uom)
			if sql:
				plan_qty = sql[0].total_remaining_qty
				target.qty = plan_qty
	
	def set_missing_values(source, target):
		target.run_method("set_missing_values")

	target_doc = get_mapped_doc(source_doc.doctype, source_doc.name, {
        source_doc.doctype: {
			"doctype": "Hns Delivery Plan",
			"field_map": {
				"customer": "customer",
				"name": "sales_order",
				"delivery_date": "delivery_date",
			}
		},
		source_doc.doctype+" Item": {
			"doctype": "Hns Delivery Plan Details",
			"field_map": {
				"item_code":"item_code",
				"qty":"qty",
				"uom":"uom",
				"delivery_date":"delivery_date",
				"name":"sales_order_item"
			},
			"condition": condition,
			"postprocess": update_item
		},
    }, target_doc,
	set_missing_values
	)
	total_qty = 0
	if len(target_doc.items) > 0:
		for item in target_doc.items:
			total_qty += item.qty
			
	target_doc.total_qty = total_qty
	return target_doc