import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

def setup_fields():
    custom_fields = {
        "Contact": [
            {
                "fieldname": "ai_id_document",
                "label": "AI ID Document",
                "fieldtype": "Attach",
                "insert_after": "image",
            },
            {
                "fieldname": "visiting_card_address",
                "label": "Visiting Card Address",
                "fieldtype": "Text",
                "insert_after": "address",
                "read_only": 1,
            },
            {
                "fieldname": "token_usage",
                "label": "Token Usage",
                "fieldtype": "JSON",
                "insert_after": "visiting_card_address",
                "read_only": 1,
            },
        ],
        "File": [
            {
                "fieldname": "is_processed_with_ai",
                "label": "Is Processed With AI?",
                "fieldtype": "Check",
                "insert_after": "is_private",
                "in_list_view": 1,
                "in_standard_filter": 1,
            },
            {
                "fieldname": "prompt",
                "label": "Prompt",
                "fieldtype": "Link",
                "options": "Hns AI Prompt",
                "insert_after": "is_processed_with_ai",
                "depends_on": "eval:doc.is_processed_with_ai",
                "mandatory_depends_on": "eval:doc.is_processed_with_ai",
            },
            {
                "fieldname": "is_merged_to_pdf",
                "label": "Is Merged to PDF?",
                "fieldtype": "Check",
                "insert_after": "prompt",
                "default": "0",
                "read_only": 1,
                "in_list_view": 1,
                "in_standard_filter": 1,
            },
            {
                "fieldname": "is_generated_merged_pdf",
                "label": "Is Generated Merged PDF?",
                "fieldtype": "Check",
                "insert_after": "is_merged_to_pdf",
                "default": "0",
                "read_only": 1,
                "hidden": 1,
            },
            {
                "fieldname": "ai_doc_info",
                "label": "AI Doc Info",
                "fieldtype": "Tab Break",
                "insert_after": "uploaded_to_google_drive",
            },
            {
                "fieldname": "doc_title",
                "label": "Doc Title",
                "fieldtype": "Data",
                "insert_after": "ai_doc_info",
                "read_only": 1,
            },
            {
                "fieldname": "doc_tags",
                "label": "Doc Tags",
                "fieldtype": "Long Text",
                "insert_after": "doc_title",
                "read_only": 1,
            },
            {
                "fieldname": "column_break_ai_info",
                "label": "",
                "fieldtype": "Column Break",
                "insert_after": "doc_tags",
            },
            {
                "fieldname": "doc_datetime",
                "label": "Doc Date/Time",
                "fieldtype": "Datetime",
                "insert_after": "column_break_ai_info",
                "read_only": 1,
            },
            {
                "fieldname": "doc_short_summary",
                "label": "Doc Short Summary",
                "fieldtype": "Small Text",
                "insert_after": "doc_datetime",
                "read_only": 1,
            },
            {
                "fieldname": "token_usage",
                "label": "Token Usage",
                "fieldtype": "JSON",
                "insert_after": "doc_short_summary",
                "read_only": 1,
            },
        ],
    }
    create_custom_fields(custom_fields)
    print("Custom fields created successfully.")

