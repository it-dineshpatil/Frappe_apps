import frappe
from frappe.model.document import Document
from erpnext.stock.doctype.batch.batch import get_batch_qty
import pandas as pd

class HnsAutoWarehouseStockReorder(Document):
	def validate(doc):
		if len(doc.details) < 1:
			# frappe.throw("Item Details Missing")
			pass
		else:
			for item in doc.details:
				current_stock = 0
				if item.source_warehouse:
					bin_filter = {
						'item_code' : item.item_id,
						'warehouse' : item.source_warehouse
					}
					if not item.batch:
						if frappe.db.exists("Bin", bin_filter):
							current_stock = frappe.db.get_value("Bin", bin_filter, "actual_qty")
						if frappe.db.exists(
							"Hns Item Warehouse Master", item.item_id
						) and frappe.db.exists("Hns Item Warehouse Details",{
							'parent': item.item_id,
							'warehouse_name': item.source_warehouse
						}):
							if not item.purpose:
								item.purpose = frappe.db.get_value("Hns Item Warehouse Details",{
													'parent': item.item_id,
													'warehouse_name': item.source_warehouse
												}, "material_request_purpose")
					elif item.batch:
						current_stock = get_batch_qty(
							item_code=item.item_id,
							batch_no= item.batch,
							warehouse=item.source_warehouse,
							for_stock_levels=False,
						)
						# if frappe.db.exists("Bin", bin_filter):
						# 	current_stock = frappe.db.get_value("Bin", bin_filter, "actual_qty")
						if frappe.db.exists(
							"Hns Item Warehouse Master", item.item_id
						) and frappe.db.exists("Hns Item Warehouse Details",{
							'parent': item.item_id,
							'batch': item.batch,
							'warehouse_name': item.source_warehouse
						}):
							if not item.purpose:
								item.purpose = frappe.db.get_value("Hns Item Warehouse Details",{
													'parent': item.item_id,
													'batch': item.batch,
													'warehouse_name': item.source_warehouse
												}, "material_request_purpose")
				item.current_stock = current_stock

				current_stock_t_warehouse = 0
				if doc.warehouse:
					bin_filter_t_warehouse = {
						'item_code' : item.item_id,
						'warehouse' : doc.warehouse
					}
					if not item.batch:
						if frappe.db.exists("Bin", bin_filter_t_warehouse):
							current_stock_t_warehouse = frappe.db.get_value("Bin", bin_filter_t_warehouse, "actual_qty")
					elif item.batch:
						current_stock_t_warehouse = get_batch_qty(
							item_code=item.item_id,
							batch_no= item.batch,
							warehouse=doc.warehouse,
							for_stock_levels=False,
						)
				item.current_stock_target_warehouse = current_stock_t_warehouse
				
	@frappe.whitelist()
	def material_request_update(doc):
		if len(doc.details) < 1 :
			frappe.throw("Item Details Missing")
		else:
			ar = group_data(doc.details,['purpose', 'source_warehouse'],{'required_qty': 'sum'})       
			# print(ar)
			for data in ar:
				doc.create_material_request(data)

			frappe.db.set_value(doc.doctype,doc.name,'material_request_status',"T", update_modified=False)

			return True

	def create_material_request(doc, data):
		pdoc = frappe.new_doc("Material Request")
		pdoc.company = doc.company
		pdoc.material_request_type = data["purpose"]
		pdoc.schedule_date = doc.posting_date
		pdoc.transaction_date = doc.posting_date
		pdoc.custom_hns_auto_warehouse_stock_reorder_ref = doc.name

		if data["purpose"] == "Material Transfer":
			pdoc.set_warehouse = doc.warehouse

		for row in doc.details:
			if row.required_qty > 0 and row.purpose == data["purpose"] and row.source_warehouse == data["source_warehouse"]:

				if data["purpose"] == "Material Transfer":
					pdoc.set_from_warehouse = row.source_warehouse

				pdoc.append('items', {
					"item_code": row.item_id,
					"from_warehouse": row.source_warehouse if data["purpose"] == "Material Transfer" else None,  
                	"warehouse": doc.warehouse if data["purpose"] == "Material Transfer" else row.source_warehouse, 
					# "warehouse": row.source_warehouse,
					"qty": row.required_qty,
					"custom_reference_id": row.name,
				})
		pdoc.insert(
			ignore_permissions=True,
		)
		pdoc.save()
		pdoc.submit()

def group_data(data,grp_field:list,tot_field:dict):	
	"""Summary of Common Aggregations:
	sum: Sum of values for each group.
	mean: Average of values for each group.
	median: Median of values for each group.
	min: Minimum value of each group.
	max: Maximum value of each group.
	count: Count of non-null values in each group.
	std: Standard deviation of values for each group.
	var: Variance of values for each group.
	first: First non-null value in each group.
	last: Last non-null value in each group.
	prod: Product of values in each group.
	agg: Apply multiple aggregation functions on different columns. """
	import json
	group_data = []

	if isinstance(data,list):		

		data = frappe.as_json(data)
		data = json.loads(data)
		data = pd.DataFrame(data)
		
		group_data = data.groupby(grp_field).agg(tot_field)

		# Convert the result to a dictionary
		group_data = group_data.reset_index()
		group_data = group_data.to_dict(orient='records')
		

	return group_data