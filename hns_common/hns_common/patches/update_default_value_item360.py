import frappe

def execute():
    meta = frappe.get_meta("Item")
    if all(meta.has_field(f) for f in ["custom_history", "custom_top_sales_order", "custom_top_delivery_note", "custom_top_sales_invoice", "custom_top_purchase_order", "custom_top_purchase_receipt_", "custom_top_purchase_invoice", "custom_top_stock_entry"]):
        frappe.db.sql("""UPDATE `tabItem`
                    SET custom_history=6,
                    custom_top_sales_order=5,
                    custom_top_delivery_note=5,
                    custom_top_sales_invoice=5,
                    custom_top_purchase_order=5,
                    custom_top_purchase_receipt_=5,
                    custom_top_purchase_invoice=5,
                    custom_top_stock_entry=5""")