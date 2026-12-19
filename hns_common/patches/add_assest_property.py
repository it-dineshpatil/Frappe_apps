import frappe

def execute():
    Flag = False

    if not frappe.db.exists("Property Setter",{"doctype_or_field":'DocField',"doc_type":'Item',"field_name":'is_fixed_asset',"property":'set_only_once'}):
        item_property = frappe.new_doc("Property Setter")
        item_property.doctype_or_field='DocField'
        item_property.doc_type='Item'
        item_property.field_name='is_fixed_asset'
        item_property.property='set_only_once'
        item_property.property_type='Check'
        item_property.value=0
        item_property.save()