import frappe
from frappe import _
from erpnext.manufacturing.doctype.blanket_order.blanket_order import (
    BlanketOrder as _BlanketOrder
)

class BlanketOrder(_BlanketOrder):
    # begin: auto-generated types
    # This code is auto-generated. Do not modify anything in this block.

    from typing import TYPE_CHECKING

    if TYPE_CHECKING:
        from erpnext.manufacturing.doctype.blanket_order_item.blanket_order_item import BlanketOrderItem
        from frappe.types import DF

        amended_from: DF.Link | None
        blanket_order_type: DF.Literal["", "Selling", "Purchasing"]
        company: DF.Link
        customer: DF.Link | None
        customer_name: DF.Data | None
        from_date: DF.Date
        items: DF.Table[BlanketOrderItem]
        naming_series: DF.Literal["MFG-BLR-.YYYY.-"]
        order_date: DF.Date | None
        order_no: DF.Data | None
        order_uom: DF.Link | None
        supplier: DF.Link | None
        supplier_name: DF.Data | None
        tc_name: DF.Link | None
        terms: DF.TextEditor | None
        to_date: DF.Date
    # end: auto-generated types
    def validate_duplicate_items(self):
        print("Line 09")
        item_list = []
        for item in self.items:
            if item.item_code in item_list:
                # frappe.throw(_("Note: Item {0} added multiple times").format(frappe.bold(item.item_code)))
                frappe.msgprint(_("Note: Item {0} added multiple times").format(frappe.bold(item.item_code)))
            item_list.append(item.item_code)