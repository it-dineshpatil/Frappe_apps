import frappe
from frappe.query_builder.functions import IfNull, Sum

@frappe.whitelist()
def Material_Req(items,warehouse):
    mr_items=frappe.db.sql(
        """
        SELECT t2.item_code
        ,( (sum(t2.qty)) - (sum(t2.ordered_qty)) ) as qty
        ,t2.warehouse
        FROM `tabMaterial Request` as t1
        LEFT JOIN `tabMaterial Request Item` as t2 on t1.name=t2.parent
        WHERE 1=1
        and t1.docstatus=1
        and t1.status='Pending'
        and t2.item_code='{item}'
        and t2.warehouse='{warehouse}'
        GROUP BY t2.item_code
        """.format(
            item=items,
            warehouse=warehouse
        ),
        as_dict=1,
    )

    return mr_items

@frappe.whitelist()
def Def_Warehouse(item_code, company):
    def_warehouse=frappe.db.sql(
        f"""
        SELECT t1.default_warehouse
        FROM `tabItem Default` as t1
        WHERE t1.parent='{item_code}'
        AND t1.company='{company}'
        """,
        as_dict=1
    )

    return def_warehouse

@frappe.whitelist()
def BOM(bom_no):
    bom_item=frappe.db.sql(
        """
        SELECT t2.item_code
        ,t2.stock_qty
        FROM `tabBOM` as t1
        LEFT JOIN `tabBOM Explosion Item` as t2 on t2.parent='{conditions}'
        WHERE t1.name='{conditions}'
        """.format(
            conditions=bom_no
        ),
        as_dict=1,
    )

    return bom_item

@frappe.whitelist()
def Sales_Order(sales_order,item_code):
    so_item=frappe.db.sql(
        """
        SELECT t1.item_code
        ,t1.production_plan_qty
        FROM `tabSales Order Item` as t1
        WHERE t1.parent='{sales_order}'
        and t1.item_code='{item_code}'
        """.format(
            sales_order=sales_order,
            item_code=item_code
        ),
        as_dict=1,
    )

    return so_item

@frappe.whitelist()
def Related_Material_Req(material_request,item_code):
    mr_item=frappe.db.sql(
        """
        SELECT t1.item_code
        ,sum(t1.planned_qty) as production_plan_qty
        FROM `tabProduction Plan Item` as t1
        LEFT JOIN `tabProduction Plan` as t2 on t1.parent=t2.name
        where t2.docstatus=1
        and t1.material_request='{material_request}'
        and t1.item_code='{item_code}'
        GROUP BY t1.item_code
        """.format(
            material_request=material_request,
            item_code=item_code
        ),
        as_dict=1,
    )
    
    return mr_item

@frappe.whitelist()
def Actual_Qty(item_code,warehouse):
    ac_qty = frappe.db.get_value('Bin', 
    {'item_code': item_code, 'warehouse': warehouse}, ['actual_qty'], as_dict=0)
    
    return ac_qty

@frappe.whitelist()    
def bin_qty(warehouse,item_code):
    
	bin = frappe.qb.DocType("Bin")
	wh = frappe.qb.DocType("Warehouse")
    
	subquery = frappe.qb.from_(wh).select(wh.name).where(wh.name == warehouse)

	if warehouse:
		lft, rgt = frappe.db.get_value("Warehouse", warehouse, ["lft", "rgt"])
		subquery = subquery.where((wh.lft >= lft) & (wh.rgt <= rgt) & (wh.name == bin.warehouse))

	query = (
		frappe.qb.from_(bin)
		.select(
			bin.warehouse,
			IfNull(Sum(bin.projected_qty), 0).as_("projected_qty"),
			IfNull(Sum(bin.actual_qty), 0).as_("actual_qty"),
			IfNull(Sum(bin.ordered_qty), 0).as_("ordered_qty"),
			IfNull(Sum(bin.reserved_qty_for_production), 0).as_("reserved_qty_for_production"),
			IfNull(Sum(bin.planned_qty), 0).as_("planned_qty"),
		)
		.where((bin.item_code == item_code) & (bin.warehouse.isin(subquery)))
		.groupby(bin.item_code, bin.warehouse)
	)
        
	return query.run(as_dict=True)