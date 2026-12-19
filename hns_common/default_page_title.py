# Import the necessary modules
import frappe
from frappe.model.naming import parse_naming_series
from frappe.utils import nowdate
from frappe.utils.safe_exec import get_safe_globals

def set_default_page_title(doc):

    if frappe.db.exists("DocType", "Hns Doctype Configuration"):    

        doc_page = frappe.db.sql(f"""Select ref_doctype,title_formula,conditions
            from `tabHns Doctype Configuration`
            where disabled=0
            and title_formula <> ''
            """,as_dict=1            
        )

        if doc_page:            
            for i in doc_page:                
                if i.ref_doctype == doc.doctype:
                    title = ""                    
                    if i.conditions:
                            if frappe.safe_eval(i.conditions, None, get_context(doc.as_dict())):                                
                                parts = i.title_formula.split(".")
                                title = parse_naming_series(parts, doc=doc)
                                if title:                                    
                                    doc.custom_doctype_title = title
                                    return title
                    else:
                        parts = i.title_formula.split(".")
                        title = parse_naming_series(parts, doc=doc)
                        if title:                            
                            doc.custom_doctype_title = title
                            return title
    else:        
        return ""


def on_doctype_event(doc,method):        
    title = set_default_page_title(doc)    
    if title:
        doc.custom_doctype_title = title
  
def get_context(doc):
	return {"doc": doc, "nowdate": nowdate, "frappe": frappe._dict(utils=get_safe_globals().get("frappe").get("utils"))}
