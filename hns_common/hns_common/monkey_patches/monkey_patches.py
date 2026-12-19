
import frappe
def apply_monkey_patches():
    
    # accounts_controller
    from erpnext.controllers.accounts_controller import AccountsController
    from hns_common.monkey_patches.accounts_controller import apply_pricing_rule_on_items,validate_qty_is_not_zero,validate_zero_qty_for_return_invoices_with_stock
    AccountsController.apply_pricing_rule_on_items = apply_pricing_rule_on_items
    AccountsController.validate_qty_is_not_zero = validate_qty_is_not_zero
    AccountsController.validate_zero_qty_for_return_invoices_with_stock = validate_zero_qty_for_return_invoices_with_stock
    
    # fright_charges_add_less
    from erpnext.controllers import sales_and_purchase_return as sp_return
    from erpnext.buying import utils as buying_utils
    from hns_common.monkey_patches.fright_charges_add_less import make_return_doc,validate_returned_items,validate_for_items
    sp_return.make_return_doc = make_return_doc
    sp_return.validate_returned_items = validate_returned_items
    buying_utils.validate_for_items = validate_for_items
    
    
    # # gstr_1_export
    
    # from india_compliance.gst_india.doctype.gstr_1_beta import gstr_1_export
    # from india_compliance.gst_india.doctype.gstr_1_beta.gstr_1_export import (
    #     BooksExcel,
    #     GovExcel,
    # )    
    # from hns_common.monkey_patches.gstr_1_export import (
    #     download_filed_as_excel,
    #     download_books_as_excel,
    #     __init__,
    #     process_data,
    #     hns_generate,
    #     hns_process_data
    # )
    
    # gstr_1_export.download_filed_as_excel = download_filed_as_excel
    # gstr_1_export.download_books_as_excel = download_books_as_excel
    # BooksExcel.__init__ = __init__
    # BooksExcel.process_data = process_data
    # GovExcel.generate = hns_generate
    # GovExcel.process_data = hns_process_data

    # # gstr_3b_report
    # from india_compliance.gst_india.doctype.gstr_3b_report.gstr_3b_report import GSTR3BReport
    # from hns_common.monkey_patches.gstr_3b_report import (
    #     get_itc_details,
    #     update_imports_from_bill_of_entry,
    #     update_itc_reversal_from_journal_entry,
    #     # get_inward_nil_exempt,
    #     get_outward_items,
    #     get_query_with_conditions
    # )    
    # GSTR3BReport.get_itc_details = get_itc_details
    # GSTR3BReport.update_imports_from_bill_of_entry = update_imports_from_bill_of_entry
    # # GSTR3BReport.update_itc_reversal_from_journal_entry = update_itc_reversal_from_journal_entry
    # # GSTR3BReport.get_inward_nil_exempt = get_inward_nil_exempt
    # # GSTR3BReport.get_outward_items = get_outward_items
    # GSTR3BReport.get_query_with_conditions = get_query_with_conditions
    
    # party
    from erpnext.accounts import party
    from hns_common.monkey_patches.party import hns_get_party_shipping_address
    party.get_party_shipping_address = hns_get_party_shipping_address
    
    # payment_reconcilliation
    from erpnext.accounts.doctype.payment_reconciliation import payment_reconciliation
    from hns_common.monkey_patches.payment_reconcilliation import hns_reconcile_dr_cr_note
    payment_reconciliation.reconcile_dr_cr_note = hns_reconcile_dr_cr_note
    
    # pricing_rule
    from erpnext.accounts.doctype.pricing_rule import utils
    from erpnext.accounts.doctype.pricing_rule import pricing_rule
    from hns_common.monkey_patches.pricing_rule import get_pricing_rule_items,get_pricing_rules,_get_pricing_rules,get_qty_and_rate_for_other_item,update_pricing_rule_uom
    utils.get_pricing_rule_items = get_pricing_rule_items
    utils.get_pricing_rules = get_pricing_rules
    utils._get_pricing_rules = _get_pricing_rules
    utils.get_qty_and_rate_for_other_item = get_qty_and_rate_for_other_item
    pricing_rule.update_pricing_rule_uom = update_pricing_rule_uom
    
    # promotional_scheme
    from erpnext.accounts.doctype.promotional_scheme import promotional_scheme
    from hns_common.monkey_patches.promotional_scheme import set_args
    promotional_scheme.set_args = set_args
    
    
    # quality_inspection
    # from erpnext.stock.doctype.quality_inspection.quality_inspection import QualityInspection
    # from hns_common.monkey_patches.quality_inspection import validate_inspection_required
    # QualityInspection.validate_inspection_required = validate_inspection_required        
    
    # safe_exec
    from frappe.utils import safe_exec
    from hns_common.monkey_patches.safe_excec import a_check_safe_sql_query    
    safe_exec.check_safe_sql_query = a_check_safe_sql_query

    
    # status_updater    
    from erpnext.controllers.status_updater import StatusUpdater
    from hns_common.monkey_patches.status_updater import custom_limits_crossed_error
    StatusUpdater.limits_crossed_error = custom_limits_crossed_error
    
    # stock_controller
    from erpnext.controllers.stock_controller import StockController    
    from hns_common.monkey_patches.stock_controller import validate_inspection
    StockController.validate_inspection = validate_inspection
    
    # taxes_and_totals
    from erpnext.controllers.taxes_and_totals import calculate_taxes_and_totals
    from hns_common.monkey_patches.taxes_and_totals import calculate_item_values
    calculate_taxes_and_totals.calculate_item_values = calculate_item_values
    
    # tcs_in_purchase_Invoice
    from erpnext.accounts.doctype.tax_withholding_category import tax_withholding_category
    from hns_common.monkey_patches.tcs_in_purchase_Invoice import hns_get_tds_amount,hns_get_deducted_tax,hns_get_tcs_amount
    tax_withholding_category.get_tds_amount = hns_get_tds_amount
    tax_withholding_category.get_deducted_tax = hns_get_deducted_tax
    tax_withholding_category.get_tcs_amount = hns_get_tcs_amount
    
    # transaction_base    
    from erpnext.utilities.transaction_base import TransactionBase
    from hns_common.monkey_patches.transaction_base import compare_values
    TransactionBase.compare_values = compare_values
    
    # BaseDocument
    from frappe.model.base_document import BaseDocument
    from hns_common.monkey_patches.base_document import get_valid_dict
    BaseDocument.get_valid_dict = get_valid_dict
    
    
    
    # BaseDocument
    from erpnext.controllers import website_list_for_contact
    from hns_common.monkey_patches.website_list_for_contact import get_transaction_list
    website_list_for_contact.get_transaction_list = get_transaction_list
    
  
