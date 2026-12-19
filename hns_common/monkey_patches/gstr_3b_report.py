from india_compliance.gst_india.doctype.gstr_3b_report.gstr_3b_report import GSTR3BReport
# from india_compliance.gst_india.doctype.gstr_3b_report.gstr_3b_report import (
#     GST_TAX_TYPE_MAP
# )
from frappe.utils import cstr, flt
import frappe
from frappe.query_builder.functions import IfNull, Sum
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter
# create by Ashish Rathod
def get_itc_details(self):
        purchase_invoice = frappe.qb.DocType("Purchase Invoice")
        purchase_invoice_item = frappe.qb.DocType("Purchase Invoice Item")
        hns_gstr3b_filters = read_parameter("Add Hns GSTR3B Filters","Add Hns GSTR3B Filters")        
        query  = (
            frappe.qb.from_(purchase_invoice)
            .inner_join(purchase_invoice_item)
            .on(
                (purchase_invoice_item.parent == purchase_invoice.name)
                & (purchase_invoice_item.parenttype == "Purchase Invoice")
            )
            .select(
                purchase_invoice.itc_classification,
                Sum(purchase_invoice_item.igst_amount).as_("itc_integrated_tax"),
                Sum(purchase_invoice_item.cgst_amount).as_("itc_central_tax"),
                Sum(purchase_invoice_item.sgst_amount).as_("itc_state_tax"),
                Sum(purchase_invoice_item.cess_amount).as_("itc_cess_amount"),
            )
            .where(
                (purchase_invoice.docstatus == 1)
                & (purchase_invoice.is_opening == "No")    
                # (purchase_invoice.posting_date[self.from_date : self.to_date])                            
                & (purchase_invoice.company == self.company)
                & (purchase_invoice.company_gstin == self.company_gstin)
                & (
                    purchase_invoice.company_gstin
                    != IfNull(purchase_invoice.supplier_gstin, "")
                )
                & (IfNull(purchase_invoice.itc_classification, "") != "")
                & (
                    IfNull(purchase_invoice.ineligibility_reason, "")
                    != "ITC restricted due to PoS rules"
                )  # Ignore as it is Ineligible for ITC
                # & (purchase_invoice.custom_gstr3b_month == self.month_or_quarter)
                # & (purchase_invoice.custom_gstr3b_year == self.year)    
            )
        )
        if hns_gstr3b_filters.lower() == "true":
            query = query.where(
                (purchase_invoice.custom_gstr3b_month == self.month_or_quarter)
                & (purchase_invoice.custom_gstr3b_year == self.year)    
            )
        else:
            query = query.where(
                (purchase_invoice.posting_date[self.from_date : self.to_date])                
            )
            
        itc_amounts =  query.groupby(purchase_invoice.itc_classification).run(as_dict=True)

        itc_details = {}
        for d in itc_amounts:
            itc_details.setdefault(
                d.itc_classification,
                {
                    "iamt": d.itc_integrated_tax,
                    "camt": d.itc_central_tax,
                    "samt": d.itc_state_tax,
                    "csamt": d.itc_cess_amount,
                },
            )

        self.update_imports_from_bill_of_entry(itc_details)

        return itc_details
    
def update_imports_from_bill_of_entry(self, itc_details):
        boe = frappe.qb.DocType("Bill of Entry")
        boe_taxes = frappe.qb.DocType("India Compliance Taxes and Charges")
        hns_gstr3b_filters = read_parameter("Add Hns GSTR3B Filters","Add Hns GSTR3B Filters")
        def _get_tax_amount(account_type):
            query = (
                frappe.qb.from_(boe)
                .select(Sum(boe_taxes.tax_amount))
                .join(boe_taxes)
                .on(boe_taxes.parent == boe.name)
                .where(
                    # boe.posting_date[self.from_date : self.to_date] & 
                    boe.company_gstin.eq(self.gst_details.get("gstin"))
                    & boe.docstatus.eq(1)
                    & boe_taxes.gst_tax_type.eq(account_type)
                )
                .where(boe_taxes.parenttype == "Bill of Entry")                
            )
            
            if hns_gstr3b_filters.lower() == "true":
                query = query.where(
                    boe.custom_gstr3b_month.eq(self.month_or_quarter)
                    & boe.custom_gstr3b_year.eq(self.year) 
                )
            else:
                query = query.where(
                    boe.posting_date[self.from_date : self.to_date]
                )            
            return query.run()[0][0] or 0

        igst, cess = _get_tax_amount("igst"), _get_tax_amount("cess")
        itc_details.setdefault("Import Of Goods", {"iamt": 0, "csamt": 0})
        itc_details["Import Of Goods"]["iamt"] += igst
        itc_details["Import Of Goods"]["csamt"] += cess    
        
# def update_itc_reversal_from_journal_entry(self):
#         journal_entry = frappe.qb.DocType("Journal Entry")
#         journal_entry_account = frappe.qb.DocType("Journal Entry Account")
#         hns_gstr3b_filters = read_parameter("Add Hns GSTR3B Filters","Add Hns GSTR3B Filters")        
#         reversal_entries = (
#             frappe.qb.from_(journal_entry)
#             .join(journal_entry_account)
#             .on(journal_entry_account.parent == journal_entry.name)
#             .select(
#                 journal_entry_account.gst_tax_type,
#                 journal_entry.ineligibility_reason,
#                 Sum(journal_entry_account.credit_in_account_currency).as_("amount"),
#             )
#             .where(journal_entry.voucher_type == "Reversal Of ITC")
#             .where(IfNull(journal_entry_account.gst_tax_type, "") != "")
#             .groupby(
#                 journal_entry_account.gst_tax_type, journal_entry.ineligibility_reason
#             )
#         )
#         if hns_gstr3b_filters.lower() == "true":
#             reversal_entries = reversal_entries.where(
#                 journal_entry.custom_gstr3b_month.eq(self.month_or_quarter)
#                 & journal_entry.custom_gstr3b_year.eq(self.year)
#             )
                    
#         reversal_entries = self.get_query_with_conditions(
#             journal_entry, reversal_entries, party_gstin=""
#         ).run(as_dict=True)

#         net_itc = self.report_dict["itc_elg"]["itc_net"]

#         for entry in reversal_entries:
#             if entry.ineligibility_reason == "As per rules 42 & 43 of CGST Rules":
#                 index = 0
#             else:
#                 index = 1

#             tax_amount_key = GST_TAX_TYPE_MAP.get(entry.gst_tax_type)
#             self.report_dict["itc_elg"]["itc_rev"][index][
#                 tax_amount_key
#             ] += entry.amount

#             net_itc[tax_amount_key] -= entry.amount    
            
def get_query_with_conditions(self, invoice, query, party_gstin):
    hns_gstr3b_filters = read_parameter("Add Hns GSTR3B Filters","Add Hns GSTR3B Filters")        
    if invoice in ("tabPurchase Invoice","tabJournal Entry","tabBill of Entry") and hns_gstr3b_filters.lower() == "true":
        return (
            query.where(invoice.docstatus == 1)
            .where(
                invoice.custom_gstr3b_month.eq(self.month_or_quarter)
                & invoice.custom_gstr3b_year.eq(self.year)
            )
            .where(invoice.company == self.company)            
            .where(invoice.company_gstin == self.gst_details.get("gstin"))
            .where(invoice.is_opening == "No")
            .where(invoice.company_gstin != IfNull(party_gstin, ""))
        )
    else:
        return (
            query.where(invoice.docstatus == 1)
            .where(invoice.posting_date[self.from_date : self.to_date])
            .where(invoice.company == self.company)            
            .where(invoice.company_gstin == self.gst_details.get("gstin"))
            .where(invoice.is_opening == "No")
            .where(invoice.company_gstin != IfNull(party_gstin, ""))
        )

             
# def get_inward_nil_exempt(self, state):
#     filters = ""    
#     hns_gstr3b_filters = read_parameter("Add Hns GSTR3B Filters","Add Hns GSTR3B Filters")      
#     if hns_gstr3b_filters.lower() == "true":
#         filters += " and p.custom_gstr3b_month = '" + self.month_or_quarter + "'"
#         filters += " and p.custom_gstr3b_year = '" + self.year + "'"
#     else:
#         filters += f" and p.posting_date between '{self.from_date}' and '{self.to_date}' "        
        
#     sql_query = f"""
#         SELECT p.place_of_supply, p.supplier_address,
#         i.taxable_value, i.gst_treatment
#         FROM `tabPurchase Invoice` p , `tabPurchase Invoice Item` i
#         WHERE p.docstatus = 1 and p.name = i.parent 
#         and p.is_opening = 'No'
#         and p.company_gstin != IFNULL(p.supplier_gstin, "")
#         and (i.gst_treatment != 'Taxable' or p.gst_category = 'Registered Composition')            
#         and p.company = %s and p.company_gstin = %s
#         {filters}
#     """            
    
#     inward_nil_exempt = frappe.db.sql(
#         sql_query,
#         (
#             self.company,
#             self.gst_details.get("gstin")
#         ),
#         as_dict=1,
#     )

#     inward_nil_exempt_details = {
#         "gst": {"intra": 0.0, "inter": 0.0},
#         "non_gst": {"intra": 0.0, "inter": 0.0},
#     }

#     address_state_map = {}

#     for d in inward_nil_exempt:
#         if not d.place_of_supply:
#             d.place_of_supply = "00-" + cstr(state)

#         supplier_state = address_state_map.get(d.supplier_address) or state
#         is_intra_state = cstr(supplier_state) == cstr(
#             d.place_of_supply.split("-")[1]
#         )
#         amount = flt(d.taxable_value, 2)

#         if d.gst_treatment != "Non-GST":
#             if is_intra_state:
#                 inward_nil_exempt_details["gst"]["intra"] += amount
#             else:
#                 inward_nil_exempt_details["gst"]["inter"] += amount
#         else:
#             if is_intra_state:
#                 inward_nil_exempt_details["non_gst"]["intra"] += amount
#             else:
#                 inward_nil_exempt_details["non_gst"]["inter"] += amount

#     return inward_nil_exempt_details   
                
# def get_outward_items(self, doctype):
    
#     if not self.invoice_map:
#         return {}

#     tax_fields = ", ".join(f"d.{tax}_amount" for tax in GST_TAX_TYPE_MAP)

#     if doctype == "Purchase Invoice":

#         filters = ""
#         hns_gstr3b_filters = read_parameter("Add Hns GSTR3B Filters","Add Hns GSTR3B Filters")
#         if hns_gstr3b_filters.lower() == "true":
#             filters += " and h.custom_gstr3b_month = '" + self.month_or_quarter + "'"
#             filters += " and h.custom_gstr3b_year = '" + self.year + "'"

#         sql_query = f"""
#             SELECT
#             {tax_fields}, d.item_code, d.item_name, d.parent, d.taxable_value, d.gst_treatment
#             FROM
#                 `tabPurchase Invoice Item` d
#             left join `tabPurchase Invoice` h on d.parent = h.name
#             where d.parent in %s
#             {filters}
#         """

#         item_details = frappe.db.sql(
#             sql_query,(                    
#                 tuple(self.invoice_map),
#             ),
#             as_dict=1,
#         )
 
#     else:
#         item_details = frappe.db.sql(
#             f"""
#             SELECT
#             {tax_fields}, d.item_code, d.item_name, d.parent, d.taxable_value, d.gst_treatment
#             FROM
#                 `tab{doctype} Item` d
#             where d.parent in ({", ".join(["%s"] * len(self.invoice_map))})
#             """,
#                 tuple(self.invoice_map)               
#             ,            
#             as_dict=1,
#         )
        
    
#     return item_details
        
# GSTR3BReport.get_itc_details = get_itc_details
# GSTR3BReport.update_imports_from_bill_of_entry = update_imports_from_bill_of_entry
# GSTR3BReport.update_itc_reversal_from_journal_entry = update_itc_reversal_from_journal_entry
# GSTR3BReport.get_inward_nil_exempt = get_inward_nil_exempt
# GSTR3BReport.get_outward_items = get_outward_items
# GSTR3BReport.get_query_with_conditions = get_query_with_conditions
