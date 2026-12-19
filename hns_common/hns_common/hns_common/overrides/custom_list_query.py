import frappe

def sales_invoice_query(user):
    pass
    if not user:
        user = frappe.session.user
    # todos that belong to user or assigned by user
    mfy = frappe.defaults.get_user_default("Fiscal Year")
    if mfy:
        hns_fiscal = frappe.db.get_value("Fiscal Year",mfy,["custom_hns_fiscal"])

        if not hns_fiscal:
            hns_fiscal = mfy

        return "`tabSales Invoice`.custom_hns_fiscal = {fy_year}".format(fy_year=hns_fiscal)
   
