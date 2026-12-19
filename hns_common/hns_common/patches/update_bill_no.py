import frappe
from hns_common.custom_sales_invoice import get_number


def before_save(self,method):
    bill_no = get_number(self)
    # print("Line 7:",int(bill_no)-1)