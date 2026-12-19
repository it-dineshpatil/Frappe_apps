import frappe
import math
from frappe.boot import get_bootinfo
from frappe.utils import getdate
from hns_common.hns_common.doctype.hns_parameters.hns_parameters import read_parameter

def upper_roundoff_tds_cal(self,method):
    if self.tax_withholding_category and self.taxes:
        withholding_cat_round_flag = frappe.db.get_value("Tax Withholding Category",self.tax_withholding_category,"round_off_tax_amount")
        if withholding_cat_round_flag==0:
            withholding_para = read_parameter("Global","upper_roundoff_for_taxwithholding")
            if withholding_para == 'True':
                def_company = frappe.defaults.get_user_default("company")
                filter_date = self.get("transaction_date") or self.get("posting_date") or self.get("receive_date") or getdate()
                if self.company:
                    def_company = self.company
                tax_withholding_rate = frappe.db.get_value("Tax Withholding Rate",{"parent":self.tax_withholding_category,
                                                                                "from_date" : ['<=', filter_date],"to_date" : ['>=', filter_date]}
                                                                                ,["tax_withholding_rate"])
                
                tax_withholding_ac = frappe.db.get_value("Tax Withholding Account",{"parent":self.tax_withholding_category
                                                                                    ,"company":def_company},"account")
                for tax in self.taxes:
                    if tax.account_head == tax_withholding_ac:
                        non_round_amount = (self.total*tax_withholding_rate)/100
                        tax_amount = math.ceil(non_round_amount)
                        tax.tax_amount = tax_amount
                        self.calculate_taxes_and_totals()