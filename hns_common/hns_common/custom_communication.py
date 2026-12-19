import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime

@frappe.whitelist()
def get_notification(doc, method):
    doc.communication_date = now_datetime()
    doc.save()
