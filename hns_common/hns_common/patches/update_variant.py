import frappe

def execute():
    filters = {
	    "variant":None
	} 
    fields = ['name']  
    rep_doc = frappe.get_all("Hns Report Choice Details")
    for j in rep_doc:
        fdoc = frappe.get_doc("Hns Report Choice Details",j.name)
        if fdoc.variant is None:
            fdoc.variant = fdoc.report_choice
            fdoc.save(ignore_permissions=True)