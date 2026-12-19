import frappe

def execute():
    if frappe.get_meta("Purchase Invoice").has_field("custom_tds_base"):
        query = f"""UPDATE `tabPurchase Invoice` SET custom_tds_base = 'Gross(Total + Tax Total)'
                        where custom_tds_base not in ('Taxable(Total)', 'Net(Net Total)', 'Gross(Total + Tax Total)')
                """
        sql = frappe.db.sql(query)

    if frappe.get_meta("Fiscal Year").has_field("custom_hns_fiscal") and \
        frappe.get_meta("Purchase Invoice").has_field("custom_hns_fiscal") and \
        frappe.get_meta("Sales Invoice").has_field("custom_hns_fiscal"):
        fiscal_year_list = frappe.get_all("Fiscal Year")

        for fy in fiscal_year_list:
                fy_start_date = frappe.db.get_value("Fiscal Year",{"name":fy.name}, "year_start_date")
                fy_end_date = frappe.db.get_value("Fiscal Year",{"name":fy.name}, "year_end_date")
                hns_fiscal = frappe.db.get_value("Fiscal Year",{"name":fy.name}, "custom_hns_fiscal")
                
                pi_query = f"""UPDATE `tabPurchase Invoice` SET custom_hns_fiscal = '{hns_fiscal}'
                        WHERE posting_date >= '{fy_start_date}' and posting_date <= '{fy_end_date}'
                        """
                pi_sql = frappe.db.sql(pi_query, as_dict=1)
                
                si_query = f"""UPDATE `tabSales Invoice` SET custom_hns_fiscal = '{hns_fiscal}'
                        WHERE posting_date >= '{fy_start_date}' and posting_date <= '{fy_end_date}'
                        """
                si_sql = frappe.db.sql(si_query, as_dict=1)