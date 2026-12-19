import frappe


def get_property_setters(*, include_defaults=False):
    properties = [       
        # get_options_property_setter(
        #     "Purchase Receipt",
        #     "naming_series",
        #     ["PR-.YY.-", "PRRET-.YY.-", ""],
        # ),
        # get_options_property_setter(
        #     "Journal Entry Account",
        #     "reference_type",
        #     ["Bill of Entry"],
        #     prepend=False,
        # ),
        {
            "doctype_or_field": "DocField",
            "doctype": "Sales Invoice",
            "fieldname": "return_against",
            "property": "depends_on",
            "property_type": "Data",
            "value": "eval:doc.is_return || doc.is_debit_note",
        },
        {
            "doctype_or_field": "DocField",
            "doctype": "Sales Invoice",
            "fieldname": "return_against",
            "property": "read_only_depends_on",
            "property_type": "Data",
            "value": "",
        },       
        {
            "doctype_or_field": "DocField",
            "doctype": "Purchase Invoice",
            "fieldname": "return_against",
            "property": "depends_on",
            "property_type": "Data",
            "value": "eval:doc.is_return",
        },
        {
            "doctype_or_field": "DocField",
            "doctype": "Purchase Invoice",
            "fieldname": "return_against",
            "property": "read_only_depends_on",
            "property_type": "Data",
            "value": "",
        },
        {
            "doctype_or_field": "DocField",
            "doc_type": "Pricing Rule",
            "fieldname": "apply_on",
            "property": "options",
            "property_type": "Select",
            "value": "\nItem Code\nItem Group\nBrand\nTransaction\nHns Item Group\nHns Category"
        },
        {
            "doctype_or_field": "DocField",
            "doc_type": "Pricing Rule",
            "fieldname": "apply_rule_on_other",
            "property": "options",
            "property_type": "Select",
            "value": "\nItem Code\nItem Group\nBrand\nTransaction\nHns Item Group\nHns Category"
        },
        {
            "doctype_or_field": "DocField",
            "doc_type": "Promotional Scheme",
            "fieldname": "apply_rule_on_other",
            "property": "options",
            "property_type": "Select",
            "value": "\nItem Code\nItem Group\nBrand\nTransaction\nHns Item Group\nHns Category"
        },
        {
            "doctype_or_field": "DocField",
            "doc_type": "Promotional Scheme",
            "fieldname": "apply_on",
            "property": "options",
            "property_type": "Select",
            "value": "\nItem Code\nItem Group\nBrand\nTransaction\nHns Item Group\nHns Category"
        },
        {
            "doctype_or_field": "DocField",
            "doc_type": "Bank Account",
            "fieldname": "custom_upi_id",
            "property": "set_only_once",
            "property_type": "Data",
            "value": "1"
        },
    ]

    if "hrms" in frappe.get_installed_apps():
        properties += [
            {
                "doctype_or_field": "DocType",
                "doctype": "Employee",            
                "property": "track_changes",
                "property_type": "Check",
                "value": "1",
            },
            {
                "doctype_or_field": "DocType",
                "doctype": "Employee",            
                "property": "_seen",
                "property_type": "Check",
                "value": "1",
            },
            {
                "doctype_or_field": "DocType",
                "doctype": "Leave Application",            
                "property": "track_changes",
                "property_type": "Check",
                "value": "1",
            },
            {
                "doctype_or_field": "DocType",
                "doctype": "Leave Application",            
                "property": "_seen",
                "property_type": "Check",
                "value": "1",
            },
            {
                "doctype_or_field": "DocType",
                "doctype": "Salary Component",            
                "property": "track_changes",
                "property_type": "Check",
                "value": "1",
            },
            # {
            #     "doctype_or_field": "DocType",
            #     "doctype": "Salary Component",            
            #     "property": "_seen",
            #     "property_type": "Check",
            #     "value": "1",
            # },        
            {
                "doctype_or_field": "DocType",
                "doctype": "Payroll Entry",            
                "property": "track_changes",
                "property_type": "Check",
                "value": "1",
            },
            {
                "doctype_or_field": "DocType",
                "doctype": "Payroll Entry",            
                "property": "_seen",
                "property_type": "Check",
                "value": "1",
            },
            {
                "doctype_or_field": "DocType",
                "doctype": "Salary Slip",            
                "property": "track_changes",
                "property_type": "Check",
                "value": "1",
            },
            {
                "doctype_or_field": "DocType",
                "doctype": "Salary Slip",            
                "property": "_seen",
                "property_type": "Check",
                "value": "1",
            }, 
        ]

    if "hns_hr" in frappe.get_installed_apps():
        properties += [
            {
                "doctype_or_field":"DocField",
                "doc_type":"Attendance",
                "field_name":"status",
                "property":"options",
                "property_type":"Select",
                "value":"\nPresent\nAbsent\nOn Leave\nHalf Day\nQuarter Day\nThree Fourth Day\nWork From Home",
            }
        ]
    
    return properties

def get_options_property_setter(doctype, fieldname, new_options, prepend=True):
    existing_options = frappe.get_meta(doctype).get_options(fieldname).split("\n")
    if prepend:
        options = new_options + existing_options
    else:
        options = existing_options + new_options

    # using dict.fromkeys to get unique ordered options
    # https://stackoverflow.com/a/53657523/4767738
    options = "\n".join(dict.fromkeys(options))

    return {
        "doctype": doctype,
        "fieldname": fieldname,
        "property": "options",
        "value": options,
    }

