# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class HnsBomGenerationTool(Document):
	pass

	@frappe.whitelist()
	def generate_multi_bom(self):
		if self.hns_bom_item:
			bom_item = []
			for i in self.hns_bom_item:
				if {i.manufacture_item : i.mfg_item_qty} not in bom_item:
					bom_item.append({i.manufacture_item : i.mfg_item_qty})
			bom = []
			for item in bom_item:
				key_item, qty_value = list(item.items())[0]
				bdoc = frappe.new_doc("BOM")
				bdoc.item = key_item
				bdoc.quantity = qty_value
				if self.customer:
					bdoc.custom_preffered_buyer = self.customer
				if self.final_item == key_item:
					if self.tna_planner:
						bdoc.custom_tna_planner = self.tna_planner
					if self.tna_base_document_no:
						bdoc.custom_tna_base_document_no = self.tna_base_document_no
					if self.tna_base_document_item:
						bdoc.custom__tna_base_document_item = self.tna_base_document_item
					if self.tna_status:
						bdoc.custom_tna_status = self.tna_status
					if self.task:
						bdoc.custom_task = self.task
					if self.tna_remark:
						bdoc.custom_tna_remark = self.tna_remark
					if self.tna_end_date:
						bdoc.custom_tna_end_date = self.tna_end_date
					if self.delay_remark:
						bdoc.custom_delay_remark = self.delay_remark
				
				items = []
				operation = []
				
				for j in self.hns_bom_item:
					if j.manufacture_item == key_item:
						items.append({
							"item_code": j.item_code,
							"uom": j.uom,
							"stock_qty": j.qty,
							"stock_uom": j.uom,
							"qty": j.qty,
							"bom_allowance": j.bom_allowance,
							"actual_qty": j.actual_qty
						})
						if not any(op['operation'] == j.operation for op in operation):
							operation.append({
								"operation":j.operation,
								"workstation":j.workstation_type
								})
							
				bdoc.set("items", items)

				if operation is not None:
					bdoc.with_operations = 1
					for nop in operation:
						bdoc.append("operations",
						{
							"operation":nop['operation'],
							"workstation_type":nop['workstation']
						})
				bdoc.custom_reference_document = self.name
				bdoc.insert(ignore_permissions=True)
				bom.append(bdoc.name)
				bdoc.save(ignore_permissions=True)
			auto_bom = "\n".join(bom)
			frappe.db.set_value("Hns Bom Generation Tool",self.name,"auto_bom",auto_bom,update_modified=False)
			frappe.msgprint("BOM Generated In Draft Mode")
			return True

	@frappe.whitelist()
	def set_default_bom(self):
		if self.auto_bom is not None or self.auto_bom != "":
			bom = self.auto_bom
			split_result = bom.split("\n")
			default_boms = 0
			for item in split_result:
				if frappe.db.exists("BOM",{
					'name':item,
					'docstatus' : 1,
					'is_default' : 0
				}):
					finish_item = frappe.db.get_value("BOM",item,"item")
					bom_list = frappe.db.get_all("BOM",{"item":finish_item})
					for i in bom_list:
						frappe.db.set_value("BOM",i.name,"is_default",0,update_modified=False)
					frappe.db.set_value("BOM",item,"is_default",1,update_modified=False)
					default_boms += 1
			if default_boms > 0:
				msg = f"{default_boms} BOM Set as Default"
			else:
				msg = "All the Related BOM are either already set as Default or are not Submitted"
			frappe.msgprint(msg)

	@frappe.whitelist()
	def set_bom_status(self, def_status):		
		if def_status and self.auto_bom is not None or self.auto_bom != "":
			bom_status = 1
			bom_filter = {
				'custom_reference_document' : self.name,
				'docstatus' : ["!=", 2]
			}
			if def_status == 'Activeted':
				bom_filter['is_active'] = 0
			elif def_status == 'Deactiveted':
				bom_filter['is_active'] = 1
				bom_status = 0

			if frappe.db.exists("BOM",bom_filter):
				bom_list = frappe.get_all("BOM", bom_filter)
				for bom in bom_list:
					frappe.db.set_value("BOM", {'name': bom.name}, "is_active", bom_status, update_modified=False)
					frappe.db.set_value("BOM", {'name': bom.name}, "is_default", bom_status, update_modified=False)
				frappe.msgprint(f"{def_status} <b>{len(bom_list)}</b> BOM")
			else:
				frappe.msgprint(f"All The Realted BOMs Are Already {def_status[:-3]}")

	def validate(self):
		if self.hns_bom_item:
			items = []
			item_details = []
			for item in self.hns_bom_item:
				if {item.manufacture_item : item. mfg_item_qty} not in item_details:
					item_details.append({item.manufacture_item : item. mfg_item_qty})

			if item_details:
				for mfg_item in item_details:
					key_item, qty_value = list(mfg_item.items())[0]
					if key_item not in items:
						items.append(key_item)
					elif key_item in items:
						frappe.throw(f"Manufacture Item Qty Should Be Same for Manufacture Item : <b>{key_item}</b>")

	def before_cancel(self):
		if self.name:
			if frappe.db.exists("BOM",{"custom_reference_document":self.name}):
				bdoc = frappe.db.get_list("BOM",{"custom_reference_document":self.name},['docstatus','name'])
				bom = []
				for b in bdoc:
					fdata = "BOM Already Exists as <b>"+ b.name + "</b>"
					bom.append(fdata)
				msg = "<br>".join(bom)
				frappe.throw(msg)
