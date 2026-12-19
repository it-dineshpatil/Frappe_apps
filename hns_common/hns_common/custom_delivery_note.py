import frappe

@frappe.whitelist()
def get_series_option():
    return frappe.get_meta("Sales Invoice").get_naming_series_options()

def validate(doc, method):
    for i in doc.items:
        if i.against_sales_order:
            sidoc = frappe.db.get_value("Sales Order Item",{"item_code":i.item_code,"parent":i.against_sales_order,"name":i.so_detail},["custom_item_status","custom_item_status_remark","custom_reason_for_closing"], as_dict=1)
            if sidoc and sidoc.custom_item_status and (sidoc.custom_item_status == "Close" or sidoc.custom_item_status == "Hold"):
                frappe.throw("""Row : {0} This Item {1} Not Allow For Delivery. <br>
                    Item Status : {2} <br>
                    Item Status Remark : {3} <br>
                    Item Closing Reason : {4} """.format(i.idx,i.item_code,sidoc.custom_item_status,sidoc.custom_item_status_remark,sidoc.custom_reason_for_closing))
                break

def on_submit(doc, method):
    for i in doc.items:
        if i.against_sales_order:
            sodoc = frappe.db.get_value("Sales Order Item",{"item_code":i.item_code,"parent":i.against_sales_order,"name":i.so_detail},["qty","delivered_qty","name"], as_dict=1)
            if sodoc and sodoc.qty and sodoc.delivered_qty:
                if sodoc.qty == sodoc.delivered_qty:
                    frappe.db.set_value("Sales Order Item", sodoc.name, "custom_item_status", "Delivered", update_modified=False)