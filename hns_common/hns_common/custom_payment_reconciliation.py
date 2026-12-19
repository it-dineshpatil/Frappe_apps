import frappe

@frappe.whitelist()
def get_doc_total(ref_doctype,reference_name,ref_party):
    doc_total = 0
    account_type = "Payable"
    if ref_doctype=="Payment Entry":
        doc_total = frappe.db.get_value(ref_doctype,reference_name,"paid_amount")
    elif ref_doctype == "Journal Entry":
        if ref_party == "Customer":
            account_type = "Receivable"

        query = f"""
                SELECT sum(amount) as total_amount
                FROM `tabPayment Ledger Entry`
                WHERE account_type='{account_type}' and
                voucher_no='{reference_name}'
                GROUP BY voucher_no
                """
        sql = frappe.db.sql(query,as_dict=1)

    elif ref_doctype in ("Sales Invoice","Purchase Invoice"):
        doc_total = frappe.db.get_value(ref_doctype,reference_name,"rounded_total")

    return doc_total