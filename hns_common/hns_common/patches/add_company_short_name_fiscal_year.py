import frappe

def execute():   
    fy_doc = frappe.get_all("Fiscal Year")
    for j in fy_doc:
        fdoc = frappe.get_doc("Fiscal Year",j.name)
        if fdoc.custom_hns_fiscal is None:
            start_year_str = str(fdoc.year_start_date.year)
            end_year_str = str(fdoc.year_end_date.year)
            
            sdate = start_year_str[2:4]
            edate = end_year_str[2:4]
            
            final = sdate+""+edate
            frappe.db.set_value("Fiscal Year",j.name,"custom_hns_fiscal",final,update_modified=False)