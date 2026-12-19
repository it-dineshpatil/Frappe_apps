import frappe
from frappe.model.mapper import get_mapped_doc

@frappe.whitelist()
def map_work_order_to_stock_entry(work_order, target_doc=None):
	source_name = frappe.get_doc("Work Order",work_order)
	def update_item(source, target, source_parent):
		calculate_qty = 0
		item_details = frappe.db.get_value("Item", {
			'name' : source.item_code
        }, ['name', 'stock_uom'], as_dict=1)
		calculate_qty = source.transferred_qty - source.consumed_qty
		target.idx = source.idx
		target.qty = calculate_qty
		target.uom = item_details.get("stock_uom")
		target.conversion_factor = 1
		target.s_warehouse = source_parent.wip_warehouse
		# target.t_warehouse = source_parent.source_warehouse
	
	def set_missing_values(source, target):
		target.run_method("set_missing_values")

	target_doc = get_mapped_doc(source_name.doctype, source_name.name, {
        source_name.doctype: {
			"doctype": "Stock Entry",
			"field_map": {
				"work_order": "name"
			}
		},
        "Work Order Item": {
			"doctype": "Stock Entry Detail",
			"field_map": {
				"transferred_qty":"qty",
				"source_warehouse":"t_warehouse"
			},
			"postprocess": update_item,
			"condition": lambda doc: (doc.transferred_qty - doc.consumed_qty) > 0
		},
    }, target_doc,
	set_missing_values
	)
	target_doc.from_bom = 1
	target_doc.use_multi_level_bom = 1
	target_doc.bom_no = source_name.bom_no
	target_doc.custom_fg_returned_qty = source_name.material_transferred_for_manufacturing - source_name.produced_qty
	target_doc.stock_entry_type = "Material Transfer"
	target_doc.purpose = "Material Transfer"
	# target_doc.is_return = 1
	return target_doc