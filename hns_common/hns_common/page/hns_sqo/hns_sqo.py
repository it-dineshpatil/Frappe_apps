import frappe
from frappe.utils import today
import json
from frappe import _

@frappe.whitelist()
def get_data(quotation=None):
    
    if not quotation:
        return {"suppliers": [], "rows": []}
    
    data = frappe.db.sql("""
        select 
            rq.custom_subject,
            rq.custom_note,
            rqi.item_name,
            rq.name as rfq_name,
            rqi.qty,
            rqi.uom,
            bin.actual_qty,
            sq.name as supplier_quotation,
            sq.supplier,
            sq.custom_payment_terms_template,
            sq.custom_is_approve,
            sqi.custom_negotiated_rate,
            sqi.base_rate,
            sqi.base_amount,
            sup.supplier_name,
            dt.terms_name as DT,
            dti.idx,
            dti.terms_type,
            dti.terms_description
        from `tabRequest for Quotation` rq
        left join `tabRequest for Quotation Item` rqi on rqi.parent = rq.name
        left join (
            select item_code, sum(actual_qty) as actual_qty
            from `tabBin`
            group by item_code
        ) bin on bin.item_code = rqi.item_code
        left join `tabSupplier Quotation Item` sqi on sqi.request_for_quotation = rq.name and sqi.item_code = rqi.item_code
        left join `tabSupplier Quotation` sq on sqi.parent = sq.name
        left join `tabSupplier` sup on sup.name = sq.supplier
        left join `tabHns Delivery Terms Items` dti ON dti.parent = sq.name
        left join `tabHns Delivery Terms` dt on dt.name = sq.custom_delivery_terms
        where rq.docstatus = 1 and sq.status in ('Submitted', 'Expired')
        {where}
    """.format(where="AND rq.name=%(quotation)s" if quotation else ""),
    {"quotation": quotation} if quotation else {},
    as_dict=True)

    suppliers = sorted(set(d.supplier_name for d in data if d.supplier_name))

    pivoted = {}
    supplier_map = {}
    payment_terms_map = {}
    delivery_terms_detail = {}
    for row in data:
        key = (row.rfq_name,row.custom_subject,row.custom_note,row.item_name, row.qty, row.uom, row.actual_qty)
        if key not in pivoted:
            pivoted[key] = {
                "name": row.rfq_name,
                "subject": row.custom_subject,
                "note": row.custom_note,
                "item_code": row.item_name,
                "qty": row.qty,
                "uom": row.uom,
                "stock_qty":row.actual_qty,
                **{supplier: {"custom_negotiated_rate":"","rate": "", "amount": ""} for supplier in suppliers}
            }
        if row.supplier_name:
            pivoted[key][row.supplier_name] = {
                "custom_negotiated_rate":row.custom_negotiated_rate,
                "rate": row.base_rate,
                "amount": row.base_amount,
                "terms_description":row.terms_description
            }
            
            supplier_map[row.supplier_name] = row.supplier_quotation
            
            if row.custom_payment_terms_template and row.supplier_name not in payment_terms_map:
                payment_terms_map[row.supplier_name] = row.custom_payment_terms_template
                
            if row.supplier_name not in delivery_terms_detail:
                delivery_terms_detail[row.supplier_name] = []

            if row.terms_type or row.terms_description:
                delivery_terms_detail[row.supplier_name].append({
                    "idx": row.idx,
                    "terms_type": row.terms_type,
                    "terms_description": row.terms_description
                })
                
            for supp in delivery_terms_detail:
                delivery_terms_detail[supp].sort(key=lambda x: x["idx"])
    
    # Taxes Details
    tax_data = frappe.db.sql("""
        select
            parent AS quotation,
            tax_type,
            percentage,
            amount
        from `tabHns Taxes And Charges`
        where parenttype = 'Supplier Quotation'
    """, as_dict=True)  
    
    taxes_by_supplier = {}
    for tax in tax_data:
        if tax.quotation not in taxes_by_supplier:
            taxes_by_supplier[tax.quotation] = []
        taxes_by_supplier[tax.quotation].append({
            "tax_type": tax.tax_type,
            "percentage": tax.percentage,
            "amount": tax.amount
        })

    supplier_taxes = {}
    for row in data:
        if row.supplier_name:
            quotation_name = row.supplier_quotation
            if quotation_name in taxes_by_supplier:
                supplier_taxes[row.supplier_name] = taxes_by_supplier[quotation_name]
                
    # GST Details
    gst_data = frappe.db.sql("""
        select
            parent AS quotation,
            description,
            tax_amount
        from `tabPurchase Taxes and Charges`
        where parenttype = 'Supplier Quotation'
    """, as_dict=True)

    gst_by_supplier = {}
    for gst in gst_data:
        if gst.quotation not in gst_by_supplier:
            gst_by_supplier[gst.quotation] = []
        gst_by_supplier[gst.quotation].append({
            "gst_tax_type": gst.description,
            "tax_amount": gst.tax_amount
        })

    supplier_gst = {}
    for row in data:
        if row.supplier_name:
            quotation_name = row.supplier_quotation
            if quotation_name in gst_by_supplier:
                supplier_gst[row.supplier_name] = gst_by_supplier[quotation_name]
                
    # Collect approved suppliers
    approved_suppliers = {}
    for row in data:
        if row.supplier_name and row.custom_is_approve:
            approved_suppliers[row.supplier_name] = True

    print("line 146",supplier_map)

    return {
        "suppliers": suppliers,
        "supplier_map": supplier_map, 
        "rows": list(pivoted.values()),
        "payment_terms": payment_terms_map,
        "delivery_terms_detail": delivery_terms_detail,
        "taxes_detail": supplier_taxes,
        "gst_detail": supplier_gst,
        "approved_suppliers": approved_suppliers, 
    }


@frappe.whitelist()
def set_custom_is_approve(supplier_quotation,base_url):
    current_value = frappe.db.get_value("Supplier Quotation", supplier_quotation, "custom_is_approve")
    if current_value == 0:
        frappe.db.set_value("Supplier Quotation", supplier_quotation, "custom_is_approve", 1)
        frappe.db.set_value("Supplier Quotation", supplier_quotation, "custom_supplier_quotation_comparison_url", base_url) # komal --29-10-2025 --- set url
        return {"status": "updated"}
    else:
        return {"status": "no_change"}
    
# Add Mail Function -- 29-10-2025 -- komal -- start
@frappe.whitelist()
def send_comparison_mail(users, quotation, sender, url):
    
    if isinstance(users, str):
        try:
            users = json.loads(users)
        except Exception:
            users = [users]

    if not isinstance(users, (list, tuple)):
        users = [users]

    full_name = frappe.db.get_value("User", sender, "full_name")
    sender_email = frappe.db.get_value("User", sender, "email")

    subject = f"Supplier Quotation Comparison - {quotation}"
    message = f"""
        <p>Hello,</p>
        <p>Please check the quotation comparison for <b>{quotation}</b> here:</p>
        <p><a href="{url}" target="_blank">{url}</a></p>
        <p>Regards,<br>{full_name}</p>
    """
    frappe.sendmail(
        recipients=users,
        sender=sender_email,
        subject=subject,
        message=message,
        now=True
    )

    return {"status": "send"}

# Add Mail Function -- 29-10-2025 -- komal -- End

@frappe.whitelist()
def get_quotation_date(quotation):
    if not quotation:
        return None

    date = frappe.db.get_value("Request for Quotation", quotation, "transaction_date")
    return {"date": date}

@frappe.whitelist()
def get_rfq_with_received_status(doctype, txt, searchfield, start, page_len, filters):
    return frappe.db.sql("""
        select distinct t1.name
        from `tabRequest for Quotation` t1
        left join `tabRequest for Quotation Supplier` t2 ON t2.parent = t1.name
        where t2.quote_status = 'Received' and t1.docstatus = 1 and t1.name like %(txt)s
        order by t1.name limit %(start)s, %(page_len)s
    """, {"txt": "%" + txt + "%", "start": start, "page_len": page_len})



# @frappe.whitelist()
# def get_exists_po(supplier_quotation):
#     return frappe.db.exists("Purchase Order Item", {
#         "supplier_quotation": supplier_quotation,
#         "docstatus": ["!=", 2]
#     })
													
# @frappe.whitelist()
# def create_po(supplier_quotation):
#     exists = get_exists_po(supplier_quotation)
#     if exists:
#         return {"exists": True}

#     sq = frappe.get_doc("Supplier Quotation", supplier_quotation)

#     po = frappe.new_doc("Purchase Order")
#     po.supplier = sq.supplier
#     po.schedule_date = today()
#     po.custom_delivery_terms = sq.custom_delivery_terms

#     for item in sq.items:
#         po.append("items", {
#             "item_code": item.item_code,
#             "item_name": item.item_name,
#             "description": item.description,
#             "gst_hsn_code": item.gst_hsn_code,
#             "is_ineligible_for_itc": item.is_ineligible_for_itc,
#             "custom_item_status": "Pending",
#             "qty": item.qty,
#             "uom": item.uom,
#             "price_list_rate": item.price_list_rate,
#             "supplier_quotation": supplier_quotation,
#             "discount_percentage": item.discount_percentage,
#             "discount_amount": item.discount_amount,
#             "rate": item.base_rate,
#             "warehouse": item.warehouse,
#             "cost_center": item.cost_center,
#             "conversion_factor":item.conversion_factor,
#             "stock_uom":item.stock_uom
#         })

#     return {
#         "exists": False,
#         "data":po.as_dict()  
#     }