# import frappe
# from frappe.utils import cint, cstr

# @frappe.whitelist()
# @frappe.validate_and_sanitize_search_inputs
# def item_query(doctype, txt, searchfield, start, page_len, filters):
#     from frappe.desk.reportview import get_match_cond

#     from_doctype = cstr(filters.get("from"))
#     if not from_doctype or not frappe.db.exists("DocType", from_doctype):
#         return []

#     mcond = get_match_cond(from_doctype)
#     cond, qi_condition = "", "and (quality_inspection is null or quality_inspection = '')"

#     if filters.get("parent"):
#         if (
#             from_doctype in ["Purchase Invoice Item", "Purchase Receipt Item"]
#             and filters.get("inspection_type") != "In Process"
#         ):
#             cond = """and item_code in (select name from `tabItem` where
#                 inspection_required_before_purchase IN (0, 1))"""
#         elif (
#             from_doctype in ["Sales Invoice Item", "Delivery Note Item"]
#             and filters.get("inspection_type") != "In Process"
#         ):
#             cond = """and item_code in (select name from `tabItem` where
#                 inspection_required_before_delivery IN (0, 1))"""
#         elif from_doctype == "Stock Entry Detail":
#             cond = """and s_warehouse is null"""

#         if from_doctype in ["Supplier Quotation Item"]:
#             qi_condition = ""
			
#         return frappe.db.sql(
#             """
#                 SELECT item_code
#                 FROM `tab{doc}`
#                 WHERE parent=%(parent)s and docstatus < 2 and item_code like %(txt)s
#                 {qi_condition} {cond} {mcond}
#                 ORDER BY item_code limit {page_len} offset {start}
#             """.format(
#                 doc=from_doctype,
#                 cond=cond,
#                 mcond=mcond,
#                 start=cint(start),
#                 page_len=cint(page_len),
#                 qi_condition=qi_condition,
#             ),
#             {"parent": filters.get("parent"), "txt": "%%%s%%" % txt},
#         )

#     elif filters.get("reference_name"):
#         return frappe.db.sql(
#             """
#                 SELECT production_item
#                 FROM `tab{doc}`
#                 WHERE name = %(reference_name)s and docstatus < 2 and production_item like %(txt)s
#                 {qi_condition} {cond} {mcond}
#                 ORDER BY production_item
#                 limit {page_len} offset {start}
#             """.format(
#                 doc=from_doctype,
#                 cond=cond,
#                 mcond=mcond,
#                 start=cint(start),
#                 page_len=cint(page_len),
#                 qi_condition=qi_condition,
#             ),
#             {"reference_name": filters.get("reference_name"), "txt": "%%%s%%" % txt},
#         )

# @frappe.whitelist()
# def setbatch(ref_no,ref_type,item):
# 	sdoc = frappe.db.get_value("Stock Ledger Entry",{"voucher_type":ref_type,"voucher_no":ref_no,"item_code":item},["serial_and_batch_bundle","batch_no"], as_dict=1)
# 	if sdoc:
# 		if sdoc.serial_and_batch_bundle is not None:
# 			sql_query = f"""
# 							SELECT c.batch_no
# 							FROM `tabStock Ledger Entry` as a
# 							INNER JOIN `tabSerial and Batch Bundle` as b ON a.serial_and_batch_bundle=b.name
# 							INNER JOIN `tabSerial and Batch Entry` as c ON b.name = c.parent
# 							WHERE a.voucher_type="{ref_type}" AND 
# 							a.voucher_no="{ref_no}" AND a.item_code="{item}"
# 						"""
# 		else:
# 			sql_query = f"""
# 						SELECT batch_no
# 						FROM `tabStock Ledger Entry`
# 						WHERE voucher_type="{ref_type}" AND 
# 						voucher_no="{ref_no}" AND item_code="{item}"
# 					"""
			
# 		results = frappe.db.sql(sql_query, as_dict=True)
# 		return results

# @frappe.whitelist()
# def getqty(ref_no,ref_type,item,batch):
# 	doc = frappe.get_doc(ref_type, ref_no)
# 	for i in doc.items:
# 		if batch is not None:
# 			if i.item_code == item and i.custom_batch == batch:
# 				qty = i.qty

# 				return qty

# @frappe.whitelist()
# def setserialno(ref_no,ref_type,item):
# 	sdoc = frappe.db.get_value("Stock Ledger Entry",{"voucher_type":ref_type,"voucher_no":ref_no,"item_code":item},["serial_and_batch_bundle","serial_no"], as_dict=1)
# 	if sdoc:
# 		if sdoc.serial_and_batch_bundle is not None:
# 			sql_query = f"""
# 							SELECT c.serial_no
# 							FROM `tabStock Ledger Entry` as a
# 							INNER JOIN `tabSerial and Batch Bundle` as b ON a.serial_and_batch_bundle=b.name
# 							INNER JOIN `tabSerial and Batch Entry` as c ON b.name = c.parent
# 							WHERE a.voucher_type="{ref_type}" AND 
# 							a.voucher_no="{ref_no}" AND a.item_code="{item}"
# 						"""
# 		else:
# 			sql_query = f"""
# 						SELECT serial_no
# 						FROM `tabStock Ledger Entry`
# 						WHERE voucher_type="{ref_type}" AND 
# 						voucher_no="{ref_no}" AND item_code="{item}"
# 					"""
			
# 		results = frappe.db.sql(sql_query, as_dict=True)
# 		return results

# def on_submit(self,method):
# 	if self.reference_type == "Purchase Receipt":
# 		if self.custom_target_warehouse:
# 			if self.batch_no and self.custom_qty > 0:
# 				if frappe.db.exists("Stock Ledger Entry",{"voucher_type":self.reference_type,"voucher_no":self.reference_name,"item_code":self.item_code,"batch_no":self.batch_no}):
# 					sql_query = f"""SELECT warehouse,batch_qty as qty
# 								FROM `tabStock Ledger Entry` AS a
# 								LEFT JOIN `tabBatch` AS b on a.batch_no = b.name
# 								WHERE a.voucher_type="{self.reference_type}" AND 
# 								a.voucher_no="{self.reference_name}" AND a.item_code="{self.item_code}" 
# 								AND a.batch_no="{self.batch_no}"
# 							"""
# 				else:
# 					sql_query = f"""
# 									SELECT c.warehouse,c.qty
# 									FROM `tabStock Ledger Entry` AS a
# 									INNER JOIN `tabSerial and Batch Bundle` as b ON a.serial_and_batch_bundle=b.name
# 									INNER JOIN `tabSerial and Batch Entry` as c ON b.name = c.parent
# 									WHERE a.voucher_type="{self.reference_type}" AND 
# 									a.voucher_no="{self.reference_name}" AND a.item_code="{self.item_code}" 
# 									AND c.batch_no="{self.batch_no}"
# 								"""
# 				results = frappe.db.sql(sql_query, as_dict=True)
# 			else:
# 				sql_query = f"""SELECT warehouse,actual_qty as qty
# 								FROM `tabStock Ledger Entry`
# 								WHERE voucher_type="{self.reference_type}" AND 
# 								voucher_no="{self.reference_name}" AND item_code="{self.item_code}"
# 							"""
# 				results = frappe.db.sql(sql_query, as_dict=True)
			
# 			item = []
# 			uom = frappe.get_value("Item",{"name":self.item_code},"stock_uom")
# 			for i in results:
# 				item.append({
# 					"s_warehouse":i.warehouse,
# 					"t_warehouse":self.custom_target_warehouse,
# 					"item_code":self.item_code,
# 					"item_name":self.item_name,
# 					"qty":i.qty,
# 					"use_serial_batch_fields":1,
# 					"serial_no":self.item_serial_no,
# 					"batch_no":self.batch_no,
# 					"uom":uom
# 				})
# 			# print("items : ",item)

# 			doc = frappe.new_doc("Stock Entry")
# 			doc.stock_entry_type = "Material Transfer"
# 			doc.posting_date = frappe.utils.today()
# 			doc.posting_time = frappe.utils.nowtime()
# 			doc.set("items", item)
# 			doc.custom_ref_doc = self.name
# 			doc.save(ignore_permissions=True)
# 			doc.submit()

# def before_cancel(self,method):
# 	if self.name and self.custom_target_warehouse:
# 		if frappe.db.exists("Stock Entry", {"custom_ref_doc": self.name}):
# 			se = frappe.get_doc("Stock Entry", {"custom_ref_doc": self.name})
# 			se.cancel()
# 			frappe.msgprint("Material Transfer Entry {0} Cancel !!!".format(se))