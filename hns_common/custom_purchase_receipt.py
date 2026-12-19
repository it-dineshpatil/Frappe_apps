import frappe
from frappe import _
from erpnext.accounts.utils import get_fiscal_year
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter
from frappe.model.mapper import get_mapped_doc

def validate(self,method):
    for i in self.items:
        if i.purchase_order:
            pidoc = frappe.db.get_value("Purchase Order Item",{"item_code":i.item_code,"parent":i.purchase_order,"name":i.purchase_order_item},["custom_item_status","custom_item_status_remark","custom_reason_for_closing"], as_dict=1)
            if pidoc and pidoc.custom_item_status and (pidoc.custom_item_status == "Close" or pidoc.custom_item_status == "Hold"):
                frappe.throw("""Row : {0} This Item {1} Not Allow For Receive. <br>
                    Item Status : {2} <br>
                    Item Status Remark : {3} <br>
                    Item Closing Reason : {4} """.format(i.idx,i.item_code,pidoc.custom_item_status,pidoc.custom_item_status_remark,pidoc.custom_reason_for_closing))
                break

    if self.supplier_delivery_note and not self.is_return:        
        if read_parameter("Purchase Receipt","purchase_receipt_no_uniqueness").lower() == 'true':
            fiscal_year = get_fiscal_year(self.posting_date, company=self.company, as_dict=True)

            pi = frappe.db.sql(
                """select name from `tabPurchase Receipt`
                where
                    supplier_delivery_note = %(supplier_delivery_note)s
                    and supplier = %(supplier)s
                    and name != %(name)s
                    and docstatus < 2
                    and posting_date between %(year_start_date)s and %(year_end_date)s""",
                {
                    "supplier_delivery_note": self.supplier_delivery_note,
                    "supplier": self.supplier,
                    "name": self.name,
                    "year_start_date": fiscal_year.year_start_date,
                    "year_end_date": fiscal_year.year_end_date,
                },
            )

            if pi:
                pi = pi[0][0]
                frappe.throw(_("Supplier Delivery Note No exists in Purchase Receipt {0}").format(pi))

def on_submit(doc, method):
    for i in doc.items:
        if i.purchase_order:
            pidoc = frappe.db.get_value("Purchase Order Item",{"item_code":i.item_code,"parent":i.purchase_order,"name":i.purchase_order_item},["qty","received_qty","name"],as_dict=1)
            if pidoc and pidoc.qty:
                if (pidoc.received_qty or 0) >= pidoc.qty:
                    frappe.db.set_value("Purchase Order Item", pidoc.name, "custom_item_status", "Received", update_modified=False)


def on_cancel(doc, method):
    for i in doc.items:
        if i.purchase_order:
            pidoc = frappe.db.get_value("Purchase Order Item",{"item_code":i.item_code,"parent":i.purchase_order,"name":i.purchase_order_item},["qty","received_qty","name"],as_dict=1)
            if pidoc and pidoc.qty:
                if (pidoc.received_qty or 0) < pidoc.qty:
                    frappe.db.set_value("Purchase Order Item", pidoc.name, "custom_item_status", "Pending", update_modified=False)

#-------------------------generate quality inspection--------------
@frappe.whitelist()
def generate_quality_inspection(purchase_receipt, target_doc=None):
    source_name = frappe.get_doc("Purchase Receipt",purchase_receipt)
    item = ""
    if len(source_name.items) >= 1:
        for i in source_name.items:
            qc_template = frappe.db.get_value("Item", i.item_code, "quality_inspection_template")
            if qc_template:
                if not i.quality_inspection:
                    item = i.item_code
                    
    def update_item(source, target, source_parent):
        target.inspection_type = "Incoming"
        target.reference_type = "Purchase Receipt"
        target.reference_name = source.name
        target.item_code = item
        target.inspected_by =  frappe.session.user

    def set_missing_values(source, target):
        target.run_method("set_missing_values")

    target_doc = get_mapped_doc("Purchase Receipt", source_name.name, {
        "Purchase Receipt": {
            "doctype": "Quality Inspection",
            "field_map": {
                "posting_date": "date",
                "name":"purchase_receipt"
            },
            "postprocess": update_item,
        },
    }, target_doc,
    set_missing_values
    )
    return target_doc