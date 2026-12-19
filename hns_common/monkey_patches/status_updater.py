import frappe
from frappe import _
from erpnext.controllers.status_updater import OverAllowanceError
from erpnext.controllers.status_updater import StatusUpdater


def custom_limits_crossed_error(self, args, item, qty_or_amount):
    # print("Line no 8 : ", args)
    # print("Line no 9 : ", item)
    # print("Line no 10 : ", qty_or_amount)
    """Raise exception for limits crossed"""
    if (
        self.doctype in ["Sales Invoice", "Delivery Note"]
        and qty_or_amount == "amount"
        and self.is_internal_customer
    ):
        return

    elif (
        self.doctype in ["Purchase Invoice", "Purchase Receipt"]
        and qty_or_amount == "amount"
        and self.is_internal_supplier
    ):
        return

    if qty_or_amount == "qty":
        action_msg = _(
            'To allow over receipt / delivery, update "Over Receipt/Delivery Allowance" in Stock Settings or the Item.'
        )
    else:
        action_msg = _(
            'To allow over billing, update "Over Billing Allowance" in Accounts Settings or the Item.'
        )

    frappe.throw(
        _(
            "This document is over limit by {0} {1} for Row No {5} item {4}. Are you making another {3} against the same {2}?"
        ).format(
            frappe.bold(_(item["target_ref_field"].title())),
            frappe.bold(item["reduce_by"]),
            frappe.bold(_(args.get("target_dt"))),
            frappe.bold(_(self.doctype)),
            frappe.bold(item.get("item_code")),
            frappe.bold(item.get("idx")),
        )
        + "<br><br>"
        + action_msg,
        OverAllowanceError,
        title=_("Limit Crossed"),
    )

StatusUpdater.limits_crossed_error = custom_limits_crossed_error