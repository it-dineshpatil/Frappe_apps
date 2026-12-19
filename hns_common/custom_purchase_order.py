import frappe
from frappe.model.mapper import get_mapped_doc
from frappe.contacts.doctype.address.address import get_address_display
from frappe.contacts.doctype.contact.contact import get_contact_details

def validate(doc, method):
    for i in doc.items:
        if i.material_request:
            midoc = frappe.db.get_value("Material Request Item",{"name":i.material_request_item},["custom_item_status","custom_item_status_remark","custom_reason_for_closing"], as_dict=1)
            if midoc and midoc.custom_item_status and (midoc.custom_item_status == "Close" or midoc.custom_item_status == "Hold"):
                frappe.throw("""Row : {0} This Item {1} Not Allow For Purchase Order. <br>
                    Item Status : {2} <br>
                    Item Status Remark : {3} <br>
                    Item Closing Reason : {4} """.format(i.idx,i.item_code,midoc.custom_item_status,midoc.custom_item_status_remark,midoc.custom_reason_for_closing))
                break  

def on_submit(doc, method):
    for item in doc.items:
        if item.material_request:
            midoc = frappe.db.get_value("Material Request Item", item.material_request_item, ["qty","ordered_qty"], as_dict=1)
            if midoc and midoc.qty and midoc.ordered_qty:
                if midoc.qty == midoc.ordered_qty:
                    frappe.db.set_value("Material Request Item", item.material_request_item, "custom_item_status", "Delivered", update_modified=False)

        if item.custom_hns_logistics_order:
            if not frappe.db.exists("Hns Logistics Order",{
                "name" : item.custom_hns_logistics_order,
                "order_status": "T"
            }):
                frappe.db.set_value("Hns Logistics Order",{
                    "name" : item.custom_hns_logistics_order
                }, "order_status", "T")

def on_cancel(doc, method):
    for item in doc.items:
        if item.custom_hns_logistics_order:
            if not frappe.db.exists("Hns Logistics Order",{
                "name" : item.custom_hns_logistics_order,
                "order_status": "F"
            }):
                frappe.db.set_value("Hns Logistics Order",{
                    "name" : item.custom_hns_logistics_order
                }, "order_status", "F")

       
##### 28-05-2025 : Get Items from Template Group #####
@frappe.whitelist()
def get_items_of_porder(source_name, target_doc):
    tdoc = frappe.parse_json(target_doc)
    po_items = frappe._dict(
		frappe.db.get_all(
			"Purchase Order Item",
			{"custom_against_porder": source_name, "docstatus": 1},
			["item_code", "sum(qty)"],
			group_by="item_code",
			as_list=1,
		)
	)
    
    def update_item(obj, target, source_parent):
        balance_qty = obj.qty - po_items.get(obj.item_code, 0.0)
        target.qty = balance_qty if balance_qty > 0 else 0

    doclist = get_mapped_doc(
        "Purchase Order",
        source_name,
        {
            "Purchase Order": {
                "doctype": "Purchase Order",
            },
            "Purchase Order Item": {
                "doctype": "Purchase Order Item",
                "field_map": {"parent": "custom_against_porder"},
                "postprocess": update_item,
                "condition": lambda doc: doc.qty > 0,
            },
            "Purchase Taxes and Charges": {"doctype": "Purchase Taxes and Charges", "reset_value": True},
        },
        target_doc
    )
    
    
    if tdoc.supplier:
        doclist.supplier = tdoc.supplier
        supplier_name = frappe.get_cached_value("Supplier", tdoc.supplier, "supplier_name")

        doclist.supplier_name = supplier_name

        supplier_address = frappe.db.get_value("Dynamic Link", {
			"link_doctype": "Supplier",
			"link_name": tdoc.supplier,
			"parenttype": "Address"
		}, "parent")

        contact_person = frappe.db.get_value("Dynamic Link", {
			"link_doctype": "Supplier",
			"link_name": tdoc.supplier,
			"parenttype": "Contact"
		}, "parent")

        if supplier_address:
            doclist.supplier_address = supplier_address

        if contact_person:
            doclist.contact_person = contact_person
   
        if supplier_address:
            doclist.address_display = get_address_display(supplier_address)

        if contact_person:
            contact = get_contact_details(contact_person)
            doclist.contact_display = contact.get('contact_display') or ""
            doclist.contact_email = contact.get('contact_email')
            doclist.contact_mobile = contact.get('contact_mobile')
		
    doclist.items = [d for d in doclist.items if d.qty > 0]

    return doclist

@frappe.whitelist()
def get_porder_items(company, name=None, template_group=None):
    # print("Line no 84 : ", filters)
	condition = ""

	if name:
		condition += f" AND q.name = '{name}'"
  
	if template_group:
		condition += f" AND q.custom_template_group = '{template_group}'"

	qitems = frappe.db.sql(f"""SELECT q.name, q.total_qty, q.supplier, q.custom_template_group
									FROM `tabPurchase Order` q
									LEFT JOIN (
										SELECT b.custom_against_porder, SUM(b.qty) AS used_qty
										FROM `tabPurchase Order Item` b
										WHERE b.docstatus = 1
										AND b.custom_against_porder IS NOT NULL
										AND b.custom_against_porder != ''
										GROUP BY b.custom_against_porder
									) AS ref ON q.name = ref.custom_against_porder
									WHERE IFNULL(ref.used_qty, 0) != q.total_qty
									AND q.company = '{company}'
									{condition}
							""", as_dict=1)
	return qitems

##### 28-05-2025 : Get Items from Template Group #####


@frappe.whitelist()
def check_material_request_item(material_request, material_request_item):
    res = frappe.db.get_value(
        "Material Request Item",
        {
            "parent": material_request,
            "name": material_request_item,
            "custom_item_status": ["in", ["Close", "Hold"]]
        },
        "name"
    )
    return True if res else False