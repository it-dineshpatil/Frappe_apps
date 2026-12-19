# import frappe

def before_save(doc, method):
    if doc.items:
        total_qty = 0
        for item in doc.items:
            total_qty += item.qty
        doc.custom_total_quantity = total_qty
