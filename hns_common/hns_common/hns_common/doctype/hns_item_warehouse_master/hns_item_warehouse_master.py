# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter

class HnsItemWarehouseMaster(Document):
	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		self.mitem = ""
		self.mIs_Batch = False
		self.force_queue = True
    
	def validate(doc):
		if doc.based_on == "Item Group":
			if not doc.warehouse and not doc.warehouse_group:
				frappe.throw("Warehouse Is Mandatory.")
		if doc.is_new():
			if doc.doc_id:
				existing = frappe.db.exists(doc.doctype, doc.doc_id)
				# print("line 19", existing)
				if existing and len(existing) > 1:
					# print("line 21")
					frappe.throw(f"<b>{doc.doctype}</b> with ID <b>{doc.doc_id}</b> already exists. Please use a unique Doc ID.")

		if doc.based_on != "Item" and not doc.warehouse_details:
			# print("Lien no 28 : ", doc.hns_item_group)
			doc.get_item_detail()

		elif len(doc.warehouse_details) < 1 and doc.based_on == "Item":
			frappe.throw("Warehouse Details are Mandatory")
   
		elif doc.based_on == "Item Group" and doc.warehouse_group and doc.warehouse_details :
			doc.get_item_detail()

		elif doc.warehouse_details:
			for record in doc.warehouse_details:
				item_code = record.item_code if hasattr(record, "item_code") else doc.name
				is_batch_item = frappe.db.get_value("Item", item_code, "has_batch_no")

				if is_batch_item == 1 and record.batch:
					duplicate_flag = any(
						i.warehouse_name == record.warehouse_name and i.batch == record.batch and i.idx != record.idx
						for i in doc.warehouse_details
					)
					if duplicate_flag:
						frappe.throw(f"Warehouse : <b>{record.warehouse_name}</b> and <br>\
									Batch : <b>{record.batch}</b><br>\
									selected multiple times in Warehouse Details")
				else:
					duplicate_flag = any(
						i.warehouse_name == record.warehouse_name and not i.batch and i.idx != record.idx
						for i in doc.warehouse_details
					)
					if duplicate_flag:
						frappe.throw(f"Warehouse : <b>{record.warehouse_name}</b> selected multiple times in Warehouse Details")

		# if doc.based_on != "Item" and not doc.warehouse_details:
		# 	field_name = ""
		# 	field_label = ""
		# 	fields = "item.name"
		# 	join = ""
		# 	conditions = "1=1"
		# 	# print("line 22",doc.mitem)
		# 	if doc.mitem:
		# 		conditions += f" and item.name = '{doc.mitem}'" 
   
		# 	# if doc.based_on_batch or doc.mIs_Batch:
			
		# 	print("line 28",doc.doc_name)
		# 	print("line 29",fields)
		# 	# has_batch_no = frappe.db.get_value("Item", doc.doc_name, "has_batch_no")
		# 	# if has_batch_no == 1:
		# 	fields += ",batch.name as batch_no"
		# 	join += "LEFT JOIN `tabBatch` as batch ON item.name=batch.item"
		# 	conditions += " and batch.disabled = 0"
   
		# 	meta_item = frappe.get_meta('Item')
		# 	for field in meta_item.fields:
		# 		if field.options == doc.based_on:
		# 			field_name = field.fieldname
		# 			field_label = field.label
		# 			break
			
		# 	print("Line no 37 : ", field_name)
		# 	if field_name:
		# 		query = f"""SELECT {fields}
		# 					FROM `tabItem` as item
		# 					{join}
		# 					WHERE {conditions}
		# 					and item.{field_name} = '{doc.doc_name}'
		# 					and item.disabled=0
		# 					and item.has_variants=0
		# 					and item.is_stock_item=1
		# 					and item.custom_auto_stock_planning=1
		# 				"""
		# 		print("Line no 50 : ", query)
		# 		active_items = frappe.db.sql(query, as_dict=1)
		# 		print("Line no 52 : ", active_items)
		# 		# print("Line no 50 : ", doc.force_queue)
		# 		if active_items:
		# 			mLimit = read_parameter("Hns Item Warehouse Master","Set Queue Limit")
		# 			if mLimit and int(mLimit) > 0 and doc.force_queue:
		# 				job_name="Hns Item Warehouse Master : " + str(doc.name)
		# 				# if not frappe.db.exists("RQ Job", {
		# 				# 	'job_name':job_name,
		# 				# 	'status': ['in', ['started', 'queued']]
		# 				# }):
		# 				frappe.msgprint(("The task has been enqueued as a background job."), alert=True)
		# 				frappe.enqueue(job_name=job_name, method=generate_or_update_item, queue="long", doc=doc, active_items=active_items)
		# 			else:
		# 				generate_or_update_item(doc, active_items)
		# 		else:
		# 			frappe.msgprint(f"No Auto Stock Planning Item Found For {field_label} : <b>{doc.doc_name}</b>")
		# 	else:
		# 		frappe.msgprint(f"<b>{doc.based_on}</b> Does Not Link With Any Field in Item")
		# elif len(doc.warehouse_details) < 1 and doc.based_on == "Item":
		# 	frappe.throw("Warehouse Details are Mandatory")
		# elif doc.warehouse_details:
		# 	for record in doc.warehouse_details:
		# 		is_batch_item = frappe.db.get_value("Item", doc.name, "has_batch_no")
		# 		print("line 80",is_batch_item)
		# 		print("line 81",record.batch)
		# 		if is_batch_item==1 and record.batch:
		# 			duplicate_flag = any(
		# 				i.warehouse_name == record.warehouse_name and i.batch == record.batch and i.idx != record.idx
		# 				for i in doc.warehouse_details
		# 			)
		# 			print("line 87",duplicate_flag)
		# 			if duplicate_flag:
		# 				frappe.throw(f"Warehouse : <b>{record.warehouse_name}</b> and <br>\
		# 		   						Batch : <b>{record.batch}</b><br>\
		# 								Selected multiple times in Warehouse Details")
		# 		else:
		# 			duplicate_flag = any(
		# 				i.warehouse_name == record.warehouse_name and (i.batch == "" or i.batch is None) and i.idx != record.idx for i in doc.warehouse_details
		# 			)
		# 			if duplicate_flag:
		# 				frappe.throw(f"Warehouse : <b>{record.warehouse_name}</b> selected multiple times in Warehouse Details")
	@frappe.whitelist()
	def add_warehouse(self):
		res = frappe.db.sql(
			"""
			SELECT name 
			FROM `tabWarehouse`
			WHERE parent_warehouse = %s
			""",
			(self.warehouse_group,),
			as_dict=True
		)
		return res

	def get_item_detail(doc):
		field_name = ""
		field_label = ""
		fields = "item.name"
		join = ""
		conditions = "1=1"

		if doc.mitem:
			conditions += f" and item.name = '{doc.mitem}'"
		if doc.hns_item_group:
			conditions += f" and item.custom_hns_group = '{doc.hns_item_group}'"
		if doc.hns_item_category:
			conditions += f" and item.custom_hns_category = '{doc.hns_item_category}'"

		fields += ", batch.name as batch_no"
		join += " LEFT JOIN `tabBatch` as batch ON item.name = batch.item"
		conditions += " and (batch.disabled = 0 OR batch.disabled IS NULL)"

		meta_item = frappe.get_meta('Item')
		for field in meta_item.fields:
			if field.options == doc.based_on:
				field_name = field.fieldname
				field_label = field.label
				break

		if field_name:
			query = f"""
				SELECT {fields}
				FROM `tabItem` as item
				{join}
				WHERE {conditions}
				and item.{field_name} = '{doc.doc_name}'
				and item.disabled = 0
				and item.has_variants = 0
				and item.is_stock_item = 1
				and item.custom_auto_stock_planning = 1
			"""
			# print("Line no 191 : ", query)
			active_items = frappe.db.sql(query, as_dict=1)
			# print("Line no 193 : ", active_items)
			if active_items:
				mLimit = read_parameter("Hns Item Warehouse Master", "Set Queue Limit")
				if mLimit and int(mLimit) > 0 and doc.force_queue:
					job_name = "Hns Item Warehouse Master : " + str(doc.name)
					frappe.msgprint("The task has been enqueued as a background job.", alert=True)
					frappe.enqueue(job_name=job_name, method=generate_or_update_item, queue="long", doc=doc, active_items=active_items)
				else:
					generate_or_update_item(doc, active_items)
			else:
				frappe.msgprint(f"No Auto Stock Planning Item Found For {field_label} : <b>{doc.doc_name}</b>")
		else:
			frappe.msgprint(f"<b>{doc.based_on}</b> Does Not Link With Any Field in Item")
     

def generate_or_update_item(doc, active_items):
	for item in active_items:
		if not frappe.db.exists(doc.doctype, item.name):
			new_doc = frappe.new_doc(doc.doctype)
			new_doc.based_on = "Item"
			new_doc.doc_name = item.name
			new_doc.doc_id = item.name
			new_doc.item_code = item.name
			new_doc.stock_days = doc.stock_days
			new_doc.average_days = doc.average_days
			if doc.warehouse:
				new_doc.append("warehouse_details",{
					'warehouse_name' : doc.warehouse,
					'avg_days' : doc.average_days,
					'stock_days' : doc.stock_days,
					'max_factor' : doc.max_factor,
					'batch' : item.batch_no,
					'material_request_purpose' : doc.material_request_purpose
				})
			elif doc.warehouse_group and doc.warehouse_details:
				for i in doc.warehouse_details:
					new_doc.append("warehouse_details",{
					'warehouse_name' : i.warehouse_name,
					'avg_days' : doc.average_days,
					'stock_days' : doc.stock_days,
					'max_factor' : doc.max_factor,
					'batch' : item.batch_no,
					'material_request_purpose' : doc.material_request_purpose
				})
			# print("line 42",doc.doctype,item.name,new_doc.material_request_purpose)
			new_doc.save()
		else:
			existing_doc = frappe.get_doc(doc.doctype, item.name)
			
			# #--- 28-07-2025 Rajeev Dev For If Same Warehouse & Item Group Alreday Esxits Then Not Update Stock Days & Average Days Changes given by Jigar Sir ---#
			# for detail in existing_doc.warehouse_details:
			#     print("line 196",detail)
			#     if (detail.warehouse_name == doc.warehouse and(detail.batch == item.batch_no or (not detail.batch and not item.batch_no))):
			#         frappe.throw(
			#             f"Hns Item Warehouse Master <b>{existing_doc.name}</b> with same Item <b>{item.name}</b>, "
			#             f"Warehouse <b>{doc.warehouse}</b> and Batch <b>{item.batch_no or 'N/A'}</b> already exists. "
			#         )
			# # --- 28-07-2025 Rajeev Dev For If Same Warehouse & Item Group Alreday Esxits Then Not Update Stock Days & Average Days Changes given by Jigar Sir END---#

			existing_doc.stock_days = doc.stock_days
			existing_doc.average_days = doc.average_days
			existing_doc.max_factor = doc.max_factor
			existing_doc.material_request_purpose = doc.material_request_purpose
			has_changes = False
			add_new_row = True
			
			for detail in existing_doc.warehouse_details:
				if item.batch_no:
					if any(row.warehouse_name == doc.warehouse and row.batch==item.batch_no for row in existing_doc.warehouse_details):
						add_new_row = False
						if detail.warehouse_name == doc.warehouse and detail.batch == item.batch_no:
							if doc.average_days != detail.avg_days:
								detail.avg_days = doc.average_days
								has_changes = True
							if doc.stock_days != detail.stock_days:
								detail.stock_days = doc.stock_days
								has_changes = True
							if doc.max_factor != detail.max_factor:
								detail.max_factor = doc.max_factor
								has_changes = True
							if doc.material_request_purpose != detail.material_request_purpose:
								detail.material_request_purpose = doc.material_request_purpose
								has_changes = True
							break
				else:
					if detail.warehouse_name == doc.warehouse:
						add_new_row = False
						if detail.batch != item.batch_no:
							detail.batch = item.batch_no
							has_changes = True
						if doc.average_days != detail.avg_days:
							detail.avg_days = doc.average_days
							has_changes = True
						if doc.stock_days != detail.stock_days:
							detail.stock_days = doc.stock_days
							has_changes = True
						if doc.max_factor != detail.max_factor:
							detail.max_factor = doc.max_factor
							has_changes = True
						if doc.material_request_purpose != detail.material_request_purpose:
							detail.material_request_purpose = doc.material_request_purpose
							has_changes = True
						break
			if add_new_row:
				has_changes = True
				existing_doc.append("warehouse_details", {
					'warehouse_name': doc.warehouse,
					'avg_days': doc.average_days,
					'stock_days': doc.stock_days,
					'max_factor': doc.max_factor,
					'batch' : item.batch_no,
					'material_request_purpose' : doc.material_request_purpose,
				})
			if has_changes:
				existing_doc.save()
				