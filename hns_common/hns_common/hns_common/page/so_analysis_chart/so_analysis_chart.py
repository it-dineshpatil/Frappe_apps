import frappe
from frappe.query_builder import DocType
from frappe.query_builder.functions import Count


@frappe.whitelist()
def get_children(parent=None, company=None,so=None, exclude_node=None):
    if not parent:
        filters = []
        if company and company != "All Companies":
            filters.append(["company", "=", company])
            
        if so and so != "":
            filters.append(["name", "=", so])
        else:
            filters.append(["name", "=", ""])
    
        # if exclude_node:
        #     filters.append(["name", "!=", exclude_node])

        sales_orders = frappe.get_all(
            "Sales Order",
            fields=[
                "name as name", "name as id","customer as title",
                "total_qty as total_qty","rounded_total as total",
                "docstatus as status","transaction_date as date"
                ],
            filters=filters,
            order_by="name",
        )
        
        for so in sales_orders:
            if so.get("date"):
                so["date"] = so["date"].strftime("%d-%m-%Y")
            so.doctype = "Sales Order"
            so.connections = get_dn_so_connections(so.id)
            so.expandable = bool(so.connections)    

        return sales_orders

    # for Delivery Note
    delivery_notes = frappe.get_all(
        "Delivery Note",
        fields=[
            "name as name", "name as id","customer as title",
            "total_qty as total_qty","rounded_total as total",
            "docstatus as status","posting_date as date"
            ],
        filters={"custom_hns_dim_sales_order": parent},
        order_by="name"
    )

    if delivery_notes:
        for dn in delivery_notes:
            if dn.get("date"):
                dn["date"] = dn["date"].strftime("%d-%m-%Y")
            dn.doctype = "Delivery Note"
            dn.connections = get_si_dn_connections(dn.id)
            dn.expandable = bool(dn.connections)
        return delivery_notes

    # for Sales Invoice
    sales_invoices = frappe.get_all(
        "Sales Invoice",
        fields=[
            "name as name", "name as id","customer as title",
            "total_qty as total_qty","rounded_total as total",
            "docstatus as status","posting_date as date"
            ],
        filters={"delivery_note": parent},
        order_by="name"
    )
    
    if sales_invoices:
        for si in sales_invoices:
            if si.get("date"):
                si["date"] = si["date"].strftime("%d-%m-%Y")
            si.doctype = "Sales Invoice"
            si.connections = get_pay_si_connections(si.id)
            si.expandable = bool(si.connections)

        return sales_invoices

    # for Payment Entry
    payments = frappe.db.sql("""
        SELECT 
            pe.name as name,
            pe.name as id,
            pe.party_name as title,
            pe.docstatus as status,
            per.allocated_amount as total,
            pe.posting_date as date,
            pe.mode_of_payment as mode_of_payment
        FROM `tabPayment Entry` pe
        JOIN `tabPayment Entry Reference` per 
            ON per.parent = pe.name
        WHERE per.reference_name = %s 
        AND per.reference_doctype = 'Sales Invoice'
        ORDER BY pe.name
    """, (parent,), as_dict=True)

    
    if payments:
        for py in payments:
            if py.get("date"):
                py["date"] = py["date"].strftime("%d-%m-%Y")
            py.doctype = "Payment Entry"
            py.connections = []
            py.expandable = False

        return payments
    


def get_dn_so_connections(so: str) -> int:
    SO = DocType("Sales Order")
    DN = DocType("Delivery Note")

    query = (
        frappe.qb.from_(SO)
        .left_join(DN).on(DN.custom_hns_dim_sales_order == SO.name)
        .select(Count(DN.name))
        .where(SO.name == so)
    ).run()

    return query if query else 0


def get_si_dn_connections(dn: str) -> int:
    query = frappe.db.sql("""
        SELECT COUNT(DISTINCT c.name)
        FROM `tabDelivery Note` a
        LEFT JOIN `tabSales Invoice Item` b ON b.delivery_note = a.name
        LEFT JOIN `tabSales Invoice` c ON c.name = b.parent
        WHERE a.name = %s
    """, dn)

    return query if query else 0

def get_pay_si_connections(si: str) -> int:
    query = frappe.db.sql("""
        SELECT COUNT(DISTINCT c.name)
        FROM `tabSales Invoice` a
        LEFT JOIN `tabPayment Entry Reference` b ON b.reference_doctype = "Sales Invoice" and b.reference_name = a.name
        LEFT JOIN `tabPayment Entry` c ON c.name = b.parent
        WHERE a.name = %s
    """, si)

    return query if query else 0
