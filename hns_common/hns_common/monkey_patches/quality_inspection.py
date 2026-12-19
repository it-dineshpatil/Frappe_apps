# import frappe
# from frappe import _
# from erpnext.stock.doctype.quality_inspection.quality_inspection import QualityInspection
# from frappe.utils import get_link_to_form
# # from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter

# # mBypass_Qc = read_parameter("Quality Inspection","Bypass Quality Inspection In QC")
# def validate_inspection_required(self):
#     # print("Line No 9 : ", mBypass_Qc)
#     # if mBypass_Qc and mBypass_Qc.lower() == "true":

#     if self.reference_type in ["Purchase Invoice"] and not frappe.get_cached_value(
#         "Item", self.item_code, "inspection_required_before_purchase"
#     ):
#         frappe.throw(
#             _(
#                 "'Inspection Required before Purchase' has disabled for the item {0}, no need to create the QI"
#             ).format(get_link_to_form("Item", self.item_code))
#         )

#     if self.reference_type in ["Delivery Note", "Sales Invoice"] and not frappe.get_cached_value(
#         "Item", self.item_code, "inspection_required_before_delivery"
#     ):
#         frappe.throw(
#             _(
#                 "'Inspection Required before Delivery' has disabled for the item {0}, no need to create the QI"
#             ).format(get_link_to_form("Item", self.item_code))
#         )
#     # else:
#     #     if self.reference_type in ["Purchase Receipt", "Purchase Invoice"] and not frappe.get_cached_value(
#     #         "Item", self.item_code, "inspection_required_before_purchase"
#     #     ):
#     #         frappe.throw(
#     #             _(
#     #                 "'Inspection Required before Purchase' has disabled for the item {0}, no need to create the QI"
#     #             ).format(get_link_to_form("Item", self.item_code))
#     #         )

#     #     if self.reference_type in ["Delivery Note", "Sales Invoice"] and not frappe.get_cached_value(
#     #         "Item", self.item_code, "inspection_required_before_delivery"
#     #     ):
#     #         frappe.throw(
#     #             _(
#     #                 "'Inspection Required before Delivery' has disabled for the item {0}, no need to create the QI"
#     #             ).format(get_link_to_form("Item", self.item_code))
#     #         )

# QualityInspection.validate_inspection_required = validate_inspection_required
