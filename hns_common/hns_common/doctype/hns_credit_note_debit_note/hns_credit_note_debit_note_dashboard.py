from frappe import _

def get_data():
    return {
        "fieldname": "custom_hns_credit_note_debit_note",
        "transactions": [
            {
                "label": _("References"),
                "items": ["Sales Invoice", "Journal Entry"]
            }
        ],
        "non_standard_fieldnames": {
            "Sales Invoice": "custom_hns_credit_note_debit_note",
            "Journal Entry": "custom_reference_doc"
        }
    }