from erpnext.stock.utils import _
import frappe
from erpnext.stock.doctype.item.item import (Item as _Item)


class Item(_Item):
    # begin: auto-generated types
    # This code is auto-generated. Do not modify anything in this block.

    from typing import TYPE_CHECKING

    if TYPE_CHECKING:
        from erpnext.stock.doctype.item_barcode.item_barcode import ItemBarcode
        from erpnext.stock.doctype.item_customer_detail.item_customer_detail import ItemCustomerDetail
        from erpnext.stock.doctype.item_default.item_default import ItemDefault
        from erpnext.stock.doctype.item_reorder.item_reorder import ItemReorder
        from erpnext.stock.doctype.item_supplier.item_supplier import ItemSupplier
        from erpnext.stock.doctype.item_tax.item_tax import ItemTax
        from erpnext.stock.doctype.item_variant_attribute.item_variant_attribute import ItemVariantAttribute
        from erpnext.stock.doctype.uom_conversion_detail.uom_conversion_detail import UOMConversionDetail
        from frappe.types import DF

        allow_alternative_item: DF.Check
        allow_negative_stock: DF.Check
        asset_category: DF.Link | None
        asset_naming_series: DF.Literal[None]
        attributes: DF.Table[ItemVariantAttribute]
        auto_create_assets: DF.Check
        barcodes: DF.Table[ItemBarcode]
        batch_number_series: DF.Data | None
        brand: DF.Link | None
        country_of_origin: DF.Link | None
        create_new_batch: DF.Check
        customer: DF.Link | None
        customer_code: DF.SmallText | None
        customer_items: DF.Table[ItemCustomerDetail]
        customs_tariff_number: DF.Link | None
        default_bom: DF.Link | None
        default_item_manufacturer: DF.Link | None
        default_manufacturer_part_no: DF.Data | None
        default_material_request_type: DF.Literal["Purchase", "Material Transfer", "Material Issue", "Manufacture", "Customer Provided"]
        delivered_by_supplier: DF.Check
        description: DF.TextEditor | None
        disabled: DF.Check
        enable_deferred_expense: DF.Check
        enable_deferred_revenue: DF.Check
        end_of_life: DF.Date | None
        grant_commission: DF.Check
        has_batch_no: DF.Check
        has_expiry_date: DF.Check
        has_serial_no: DF.Check
        has_variants: DF.Check
        image: DF.AttachImage | None
        include_item_in_manufacturing: DF.Check
        inspection_required_before_delivery: DF.Check
        inspection_required_before_purchase: DF.Check
        is_customer_provided_item: DF.Check
        is_fixed_asset: DF.Check
        is_grouped_asset: DF.Check
        is_purchase_item: DF.Check
        is_sales_item: DF.Check
        is_stock_item: DF.Check
        is_sub_contracted_item: DF.Check
        item_code: DF.Data
        item_defaults: DF.Table[ItemDefault]
        item_group: DF.Link
        item_name: DF.Data | None
        last_purchase_rate: DF.Float
        lead_time_days: DF.Int
        max_discount: DF.Float
        min_order_qty: DF.Float
        naming_series: DF.Literal["STO-ITEM-.YYYY.-"]
        no_of_months: DF.Int
        no_of_months_exp: DF.Int
        opening_stock: DF.Float
        over_billing_allowance: DF.Float
        over_delivery_receipt_allowance: DF.Float
        purchase_uom: DF.Link | None
        quality_inspection_template: DF.Link | None
        reorder_levels: DF.Table[ItemReorder]
        retain_sample: DF.Check
        safety_stock: DF.Float
        sales_uom: DF.Link | None
        sample_quantity: DF.Int
        serial_no_series: DF.Data | None
        shelf_life_in_days: DF.Int
        standard_rate: DF.Currency
        stock_uom: DF.Link
        supplier_items: DF.Table[ItemSupplier]
        taxes: DF.Table[ItemTax]
        total_projected_qty: DF.Float
        uoms: DF.Table[UOMConversionDetail]
        valuation_method: DF.Literal["", "FIFO", "Moving Average", "LIFO"]
        valuation_rate: DF.Currency
        variant_based_on: DF.Literal["Item Attribute", "Manufacturer"]
        variant_of: DF.Link | None
        warranty_period: DF.Data | None
        weight_per_unit: DF.Float
        weight_uom: DF.Link | None
    # end: auto-generated types
    def check_item_tax(self):
        """Check whether Tax Rate is not entered twice for same Tax Type"""
        check_list = []
        for d in self.get("taxes"):
            if d.item_tax_template:
                if (d.item_tax_template, d.tax_category, d.valid_from) in check_list:
                    frappe.throw(
                        _("{0} entered twice {1} in Item Taxes").format(
                            frappe.bold(d.item_tax_template),
                            f"for tax category {frappe.bold(d.tax_category)}" if d.tax_category else "",
                        )
                    )
                else:
                    check_list.append((d.item_tax_template, d.tax_category, d.valid_from))