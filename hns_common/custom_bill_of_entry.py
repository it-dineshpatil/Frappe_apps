import frappe

def on_submit(doc, method):
    if not doc.custom_disable_rounded_total and doc.custom_rounding_adjustment != 0:
        round_off_account = ""
        cost_center = ""
        payable_filter = {
            'voucher_type' : doc.doctype,
            'voucher_no' : doc.name,
            'account' : doc.customs_payable_account,
            'is_cancelled' : 0
        }

        if frappe.db.exists("GL Entry", payable_filter):
            company_detatils = frappe.db.get_value("Company", doc.company, [
                "cost_center",
                "round_off_account",
                "round_off_cost_center"
            ], as_dict=1)

            gl_entry_details = frappe.db.get_value("GL Entry", payable_filter, [
                "cost_center",
                "voucher_subtype",
                "transaction_exchange_rate",
            ], as_dict=1)

            if not round_off_account and company_detatils.round_off_account:
                round_off_account = company_detatils.round_off_account

            if not round_off_account:
                frappe.throw(f"Select Default Round Off Account For <b>{doc.company}</b> in Company")
            
            if not cost_center and doc.cost_center:
                cost_center = doc.cost_center
            elif not cost_center and gl_entry_details.cost_center:
                cost_center = gl_entry_details.cost_center
            elif not cost_center and company_detatils.round_off_cost_center:
                cost_center = company_detatils.round_off_cost_center
            elif not cost_center and company_detatils.cost_center:
                cost_center = company_detatils.cost_center

            if not cost_center:
                frappe.throw(f"Select Default Cost Center For <b>{doc.company}</b> in Company")

            if round_off_account and cost_center:            
                frappe.db.set_value("GL Entry", payable_filter, 'credit', doc.custom_rounded_total, update_modified=False)
                frappe.db.set_value("GL Entry", payable_filter, 'credit_in_account_currency', doc.custom_rounded_total, update_modified=False)
                credit_value = 0
                debit_value = 0

                if doc.custom_rounding_adjustment < 0:
                    credit_value = abs(doc.custom_rounding_adjustment)
                    debit_value = 0
                elif doc.custom_rounding_adjustment > 0:
                    credit_value = 0
                    debit_value = abs(doc.custom_rounding_adjustment)

                gl_entry = frappe.new_doc("GL Entry")
                gl_entry.posting_date = doc.posting_date
                gl_entry.voucher_type = doc.doctype
                gl_entry.voucher_no = doc.name
                gl_entry.voucher_subtype = gl_entry_details.voucher_subtype if gl_entry_details.voucher_subtype else ""
                gl_entry.transaction_exchange_rate = gl_entry_details.transaction_exchange_rate if gl_entry_details.transaction_exchange_rate else 1
                gl_entry.cost_center = cost_center
                gl_entry.account = round_off_account
                gl_entry.credit = credit_value
                gl_entry.credit_in_account_currency = credit_value
                gl_entry.debit = debit_value
                gl_entry.debit_in_account_currency = debit_value
                gl_entry.is_cancelled = 0
                gl_entry.company = doc.company
                gl_entry.company_gstin = doc.company_gstin
                gl_entry.insert(ignore_permissions=True)
                gl_entry.submit()
                frappe.db.set_value("Bill of Entry", doc.name, 'total_amount_payable', doc.custom_rounded_total, update_modified=False)