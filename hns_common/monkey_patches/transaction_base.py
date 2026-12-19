import frappe
from frappe import _
from erpnext.utilities.transaction_base import TransactionBase

def compare_values(self, ref_doc, fields, doc=None):
    for reference_doctype, ref_dn_list in ref_doc.items():
        prev_doc_detail_map = self.get_prev_doc_reference_details(ref_dn_list, reference_doctype, fields)
        for reference_name in ref_dn_list:
            ##### 28-07-2025 : Nisha : override for Avoid customer mapping from previous doc #####
            trail_basis = frappe.get_cached_value(reference_doctype, reference_name, "custom_trial_basis")
            if trail_basis == 1:
                fields = [f for f in fields if f[0] != 'customer']
            else:
                fields = fields
            # print("Line no 13 : ", fields)
            ##### 28-07-2025 : Nisha : override for Avoid customer mapping from previous doc End #####
            prevdoc_values = prev_doc_detail_map.get(reference_name)
            if not prevdoc_values:
                frappe.throw(_("Invalid reference {0} {1}").format(reference_doctype, reference_name))

            for field, condition in fields:
                if prevdoc_values[field] is not None and field not in self.exclude_fields:
                    self.validate_value(field, condition, prevdoc_values[field], doc)
                    
TransactionBase.compare_values = compare_values