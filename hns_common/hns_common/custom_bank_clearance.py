import frappe
from erpnext.accounts.utils import get_balance_on
from datetime import datetime, timedelta

@frappe.whitelist()
def get_bank_balance(bank_account, from_date):
    if bank_account and from_date:
        sql = frappe.db.sql(f"""
            SELECT sum(round(a.debit)) - sum(round(a.credit)) as balance
            FROM `tabGL Entry` a
            left join `tabPayment Entry` b on a.voucher_no=b.name
            WHERE a.account='{bank_account}' AND b.clearance_date < '{from_date}'
            and b.docstatus=1
            """, as_dict=1)
        return sql

@frappe.whitelist()
def get_ledger_balance(bank_account, from_date):
    if bank_account and from_date:
        current_date = datetime.strptime(from_date, "%Y-%m-%d")
        date_minus_one_day = current_date - timedelta(days=1)

        final_date = date_minus_one_day.strftime("%Y-%m-%d")

        ledger_balance = get_balance_on(bank_account, final_date)
        return ledger_balance