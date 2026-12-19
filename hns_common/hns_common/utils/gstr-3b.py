import frappe
import json

@frappe.whitelist()
def update_gstr3b_month_or_year(affected_rows,year,month_or_quarter):
    # print("Line 6",type(affected_rows),affected_rows)
    try:
        if isinstance(affected_rows,str):            
            affected_rows = json.loads(affected_rows)
            
        for i in affected_rows:
            # print("Line 12",i)
            if i.get("purchase_doctype") in ["Purchase Invoice","Bill of Entry","Journal Entry"]:
                # print("Line 14",i.get("purchase_doctype"),i.get("purchase_invoice_name"))
                frappe.db.set_value(i.get("purchase_doctype"),i.get("purchase_invoice_name"), {"custom_gstr3b_month":month_or_quarter,"custom_gstr3b_year":year})

            frappe.publish_realtime(
                "gstr_3b_update_date_message",
                {
                    "title": "Update Gstr3B Date",
                    "message": f"Purchase Invoice : {i.get('purchase_invoice_name')} Update",
                    "indicator": "green",
                },
                user=frappe.session.user,
            )     
            
    except Exception as e:
        frappe.publish_realtime(
            "gstr_3b_update_date_failed_message",
            {
                "title": ("Update Gstr3B Date Failed"),
                "message": str(e),
                "indicator": "red",
            },
            user=frappe.session.user,
        )        
        return False
            
    return True