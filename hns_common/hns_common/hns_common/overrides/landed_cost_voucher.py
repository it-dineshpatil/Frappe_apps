from erpnext.stock.doctype.landed_cost_voucher.landed_cost_voucher import LandedCostVoucher as _LandedCostVoucher
import frappe
from frappe import _
class LandedCostVoucher(_LandedCostVoucher):
        
    def validate_asset_qty_and_status(self, receipt_document_type, receipt_document):
            for item in self.get("items"):
                if item.is_fixed_asset:
                    receipt_document_type = (
                        "purchase_invoice"
                        if item.receipt_document_type == "Purchase Invoice"
                        else "purchase_receipt"
                    )
                    docs = frappe.db.get_all(
                        "Asset",
                        filters={
                            receipt_document_type: item.receipt_document,
                            "item_code": item.item_code,
                            "docstatus": ["!=", 2],
                        },
                        fields=["name", "docstatus", "asset_quantity"],
                    )

                    total_asset_qty = sum(((d.asset_quantity)) for d in docs)

                    if not docs or total_asset_qty < item.qty:
                        frappe.throw(
                            _(
                                "For item <b>{0}</b>, only <b>{1}</b> asset have been created or linked to <b>{2}</b>. "
                                "Please create or link <b>{3}</b> more asset with the respective document."
                            ).format(
                                item.item_code, total_asset_qty, item.receipt_document, item.qty - total_asset_qty
                            )
                        )
                    if docs:
                        for d in docs:
                            if d.docstatus == 1:
                                frappe.throw(
                                    _(
                                        "{0} <b>{1}</b> has submitted Assets. Remove Item <b>{2}</b> from table to continue."
                                    ).format(item.receipt_document_type, item.receipt_document, item.item_code)
                                )