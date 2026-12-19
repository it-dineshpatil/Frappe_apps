import frappe
from india_compliance.gst_india.utils.gstr_1 import GSTR1_DataField as inv_f
from india_compliance.gst_india.doctype.gstr_1_beta import gstr_1_export
from india_compliance.gst_india.doctype.gstr_1_beta.gstr_1_export import (
    BooksExcel,
    GovExcel,
    DataProcessor
)
from india_compliance.gst_india.utils import get_period
from india_compliance.gst_india.utils.gstr_1 import (
    GSTR1_ItemField,
    GovJsonKey
)

_orig_init = BooksExcel.__init__
_orig_process_data = BooksExcel.process_data

@frappe.whitelist()
def download_filed_as_excel(company_gstin, month_or_quarter, year, category=None):
    frappe.has_permission("GSTR-1 Beta", "export", throw=True)
    GovExcel().generate(company_gstin, get_period(month_or_quarter, year), category)

# @frappe.whitelist()
def download_books_as_excel(company_gstin, month_or_quarter, year, category=None):
    frappe.has_permission("GSTR-1 Beta", "export", throw=True)
    books_excel = BooksExcel(company_gstin, month_or_quarter, year, category)
    books_excel.export_data()

def __init__(self, company_gstin, month_or_quarter, year,category):
    if category:
        self.ncategory = category
    else:
        self.ncategory = None
    
    _orig_init(self, company_gstin, month_or_quarter, year)
    

def process_data(self, data):    
    final_data = data
    if getattr(self, "ncategory", None):
        final_data = {}
        for category, category_data in data.items():
            if category == self.ncategory:
                final_data[category] = category_data
                break
    
    category_wise_data = _orig_process_data(self, final_data)    
    DOC_ITEM_FIELD_MAP = {        
        inv_f.TAXABLE_VALUE: GSTR1_ItemField.TAXABLE_VALUE,
        inv_f.IGST: GSTR1_ItemField.IGST,
        inv_f.CGST: GSTR1_ItemField.CGST,
        inv_f.SGST: GSTR1_ItemField.SGST,
        inv_f.CESS: GSTR1_ItemField.CESS,
    }

    for category, category_data in category_wise_data.items():
        # filter missing in books
        category_wise_data[category] = [
            doc
            for doc in category_data
            if doc.get("upload_status") != "Missing in Books"
        ]

        # copy doc value to item fields
        if category != GovJsonKey.B2CS.value:
            continue

        for doc in category_wise_data[category]:
            for doc_field, item_field in DOC_ITEM_FIELD_MAP.items():
                doc[item_field] = doc.get(doc_field, 0)
    
    return category_wise_data

def hns_generate(self, gstin, period, category=None):
        """
        Build excel file
        """
        self.gstin = gstin
        self.period = period
        gstr_1_log = frappe.get_doc("GST Return Log", f"GSTR1-{period}-{gstin}")

        self.file_field = "filed" if gstr_1_log.filed else "books"
        data = gstr_1_log.load_data(self.file_field)[self.file_field]
        
        data = self.process_data(data, category)
        
        self.build_excel(data)

def hns_process_data(self, data, category):
    data = data.update(data.pop("aggregate_data", {}))
    
    final_data = data
    if category:
        final_data = {}
        for cate, category_data in data.items():
            if cate == category:
                final_data[cate] = category_data
                break
    
    category_wise_data = DataProcessor.process_data(self, final_data)

    for category, category_data in category_wise_data.items():
        # filter missing in books
        category_wise_data[category] = [
            row
            for row in category_data
            if row.get("upload_status") != "Missing in Books"
        ]

        if category == GovJsonKey.DOC_ISSUE.value:
            self.process_doc_issue_data(category_wise_data[category])

        if category not in [
            GovJsonKey.CDNR.value,
            GovJsonKey.CDNUR.value,
            GovJsonKey.TXP.value,
        ]:
            continue

        # convert to positive values
        for doc in category_wise_data.get(category, []):
            if doc.get(inv_f.DOC_TYPE) == "D":
                continue

            doc.update(
                {
                    key: abs(value)
                    for key, value in doc.items()
                    if isinstance(value, (int, float))
                }
            )

    return category_wise_data

# gstr_1_export.download_filed_as_excel = download_filed_as_excel
# gstr_1_export.download_books_as_excel = download_books_as_excel
# BooksExcel.__init__ = __init__
# BooksExcel.process_data = process_data
# GovExcel.generate = hns_generate
# GovExcel.process_data = hns_process_data