from frappe import _
import frappe
from erpnext.accounts.doctype.promotional_scheme.promotional_scheme import (
    PromotionalScheme as _PromotionalScheme
)

from erpnext.accounts.doctype.promotional_scheme.promotional_scheme import get_pricing_rules

class PromotionalScheme(_PromotionalScheme):
    # begin: auto-generated types
    # This code is auto-generated. Do not modify anything in this block.

    from typing import TYPE_CHECKING

    if TYPE_CHECKING:
        from erpnext.accounts.doctype.campaign_item.campaign_item import CampaignItem
        from erpnext.accounts.doctype.customer_group_item.customer_group_item import CustomerGroupItem
        from erpnext.accounts.doctype.customer_item.customer_item import CustomerItem
        from erpnext.accounts.doctype.pricing_rule_brand.pricing_rule_brand import PricingRuleBrand
        from erpnext.accounts.doctype.pricing_rule_item_code.pricing_rule_item_code import PricingRuleItemCode
        from erpnext.accounts.doctype.pricing_rule_item_group.pricing_rule_item_group import PricingRuleItemGroup
        from erpnext.accounts.doctype.promotional_scheme_price_discount.promotional_scheme_price_discount import PromotionalSchemePriceDiscount
        from erpnext.accounts.doctype.promotional_scheme_product_discount.promotional_scheme_product_discount import PromotionalSchemeProductDiscount
        from erpnext.accounts.doctype.sales_partner_item.sales_partner_item import SalesPartnerItem
        from erpnext.accounts.doctype.supplier_group_item.supplier_group_item import SupplierGroupItem
        from erpnext.accounts.doctype.supplier_item.supplier_item import SupplierItem
        from erpnext.accounts.doctype.territory_item.territory_item import TerritoryItem
        from frappe.types import DF
        from hns_common.hns_common.doctype.pricing_rule_hns_category.pricing_rule_hns_category import PricingRuleHnsCategory
        from hns_common.hns_common.doctype.pricing_rule_hns_item_group.pricing_rule_hns_item_group import PricingRuleHnsItemGroup

        applicable_for: DF.Literal["", "Customer", "Customer Group", "Territory", "Sales Partner", "Campaign", "Supplier", "Supplier Group"]
        apply_on: DF.Literal["", "Item Code", "Item Group", "Brand", "Transaction"]
        apply_rule_on_other: DF.Literal["", "Item Code", "Item Group", "Brand"]
        brands: DF.Table[PricingRuleBrand]
        buying: DF.Check
        campaign: DF.TableMultiSelect[CampaignItem]
        company: DF.Link
        currency: DF.Link | None
        customer: DF.TableMultiSelect[CustomerItem]
        customer_group: DF.TableMultiSelect[CustomerGroupItem]
        disable: DF.Check
        hns_category: DF.Table[PricingRuleHnsCategory]
        hns_item_group: DF.Table[PricingRuleHnsItemGroup]
        is_cumulative: DF.Check
        item_groups: DF.Table[PricingRuleItemGroup]
        items: DF.Table[PricingRuleItemCode]
        mixed_conditions: DF.Check
        other_brand: DF.Link | None
        other_hns_category: DF.Link | None
        other_hns_item_group: DF.Link | None
        other_item_code: DF.Link | None
        other_item_group: DF.Link | None
        price_discount_slabs: DF.Table[PromotionalSchemePriceDiscount]
        product_discount_slabs: DF.Table[PromotionalSchemeProductDiscount]
        sales_partner: DF.TableMultiSelect[SalesPartnerItem]
        selling: DF.Check
        supplier: DF.TableMultiSelect[SupplierItem]
        supplier_group: DF.TableMultiSelect[SupplierGroupItem]
        territory: DF.TableMultiSelect[TerritoryItem]
        valid_from: DF.Date | None
        valid_upto: DF.Date | None
    # end: auto-generated types
    # def validate(self):
    #     if not self.selling and not self.buying:
    #         frappe.throw(_("Either 'Selling' or 'Buying' must be selected"), title=_("Mandatory"))
    #     if not (self.price_discount_slabs or self.product_discount_slabs):
    #         frappe.throw(_("Price or product discount slabs are required"))

    #     self.validate_applicable_for()
    #     self.validate_pricing_rules()
    #     self.validate_mixed_with_recursion()                
    #     self.apply_on.append("Hns Item Group")
    #     self.apply_on.append("Hns Category")
    #     self.apply_rule_on_other.append("Hns Item Group")
    #     self.apply_rule_on_other.append("Hns Category")

    def update_pricing_rules(self, pricing_rules):
        rules = {}
        count = 0
        names = []
        for rule in pricing_rules:
            names.append(rule.name)
            rules[rule.get("promotional_scheme_id")] = names
        # print("Line 229",rules)
        docs = get_pricing_rules(self, rules)

        for doc in docs:
            doc.run_method("validate")
            if doc.get("__islocal"):
                count += 1
                doc.insert()
            else:
                doc.save()
                frappe.msgprint(_("Pricing Rule {0} is updated").format(doc.name))

        if count:
            frappe.msgprint(_("New {0} pricing rules are created").format(count))

        mprice_list = frappe.db.get_all("Pricing Rule",filters={"promotional_scheme":self.name},fields=["promotional_scheme_id","name"])
        minvalid_pricing_rule = []
        if mprice_list:
            for i in mprice_list:
                if not frappe.db.exists("Promotional Scheme Price Discount",{"parent":self.name,"name":i.promotional_scheme_id}):        								
                    frappe.delete_doc("Pricing Rule", i.name)
                    minvalid_pricing_rule.append(i.name)

        if minvalid_pricing_rule:
            frappe.msgprint(
                _("The following invalid Pricing Rules are deleted:")
                + "<br><br><ul><li>"
                + "</li><li>".join(minvalid_pricing_rule)
                + "</li></ul>"
            )