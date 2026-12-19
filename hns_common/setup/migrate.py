import frappe
from hns_common.setup.property_setters import get_property_setters
from hns_common.setup.add_field import add_new_field
# from hns_common.setup.std_hns_help_link import add_standard_navbar_items
installed_app = frappe.get_installed_apps()

def after_migrate():
    add_session_defaults("Fiscal Year")
    create_property_setters(include_defaults=True)
    add_new_field()
    remove_fetch_from_broker()
    add_property_setter_in_je()
    
    # add_standard_navbar_items()

    ######Update Add Less Detail in Item Code###############
    frappe.db.sql("UPDATE `tabHns Add Less Detail` SET item_code=item_id WHERE item_id IS NOT NULL AND item_code IS NULL")

    ######Update Tax Withholding Category in Calculation Type###############
    frappe.db.sql("UPDATE `tabTax Withholding Category` SET custom_calculation_type='Actual' WHERE custom_calculation_type IS NULL")

    cmp_doc = frappe.get_all("Company")
    if cmp_doc:
        for i in cmp_doc:
            cdoc = frappe.get_doc("Company",i.name)
            if frappe.get_meta("Company").has_field("custom_short_name"):
                if cdoc.custom_short_name is None:
                    short_name = cdoc.company_name[:15]
                    frappe.db.set_value("Company",i.name,"custom_short_name",short_name,update_modified=False)


def add_session_defaults(mdoctype):
    msd  = frappe.get_single("Session Default Settings")
    mflag = True
    for i in msd.session_defaults:
        if i.ref_doctype == mdoctype:
            mflag = False
            break
    if mflag:
        settings = frappe.get_single("Session Default Settings")
        settings.append("session_defaults", {"ref_doctype": mdoctype})		
        settings.save()

def create_property_setters(*, include_defaults=False):
    for property_setter in get_property_setters(include_defaults=include_defaults):
        frappe.make_property_setter(
            property_setter,
            validate_fields_for_doctype=False,
            is_system_generated=property_setter.get("is_system_generated", True),
        )
  
def remove_fetch_from_broker():
    filters = {
        "dt": "Sales Invoice",
        "fieldname": "custom_broker",
        "options": "Supplier"
    }

    fetch_from = frappe.db.get_value("Custom Field", filters, "fetch_from")

    if fetch_from:
        if 'yarn_texturizer' not in installed_app:
            frappe.db.set_value("Custom Field", filters, "fetch_from", "")
            frappe.db.commit()
            
def add_property_setter_in_je():
    ps_name = "Journal Entry-voucher_type-options"
    extra_options = ["Salary Entry"]

    if frappe.db.exists("Property Setter", ps_name):
        existing_value = frappe.db.get_value("Property Setter", ps_name, "value") or ""
        options_list = [opt.strip() for opt in existing_value.split("\n") if opt.strip()]

        changed = False
        for extra in extra_options:
            if extra not in options_list:
                options_list.append(extra)
                changed = True

        new_value = "\n".join(options_list)
        if changed or new_value != existing_value:
            frappe.db.set_value("Property Setter", ps_name, "value", new_value)
    else:
        standard_options = frappe.db.get_value(
            "DocField",
            {"parent": "Journal Entry", "fieldname": "voucher_type"},
            "options",
        ) or ""

        options_list = [opt.strip() for opt in standard_options.split("\n") if opt.strip()]

        for extra in extra_options:
            if extra not in options_list:
                options_list.append(extra)

        frappe.get_doc({
            "doctype": "Property Setter",
            "doc_type": "Journal Entry",
            "doctype_or_field": "DocField",
            "field_name": "voucher_type",
            "property": "options",
            "property_type": "Small Text",
            "value": "\n".join(options_list),
        }).insert(ignore_permissions=True)

    frappe.clear_cache(doctype="Journal Entry")