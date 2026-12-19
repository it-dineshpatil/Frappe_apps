import frappe

def before_save(self, method):
    if self.items:
        for i in self.items:
            if frappe.db.exists("Item",i.item_code):
                default_bom = frappe.db.get_value("Item",i.item_code,"default_bom")
                if default_bom is not None:
                    i.bom_no = default_bom

def before_submit(self, method):
    if self.custom_reference_document:
        mdoc = self.custom_reference_document
        mall_doc = frappe.db.get_list("BOM",{"custom_reference_document":mdoc},["item","docstatus","name"])
        for i in self.items:
            for j in mall_doc:
                if i.item_code == j.item:
                    if j.docstatus == 0:
                        msg = f"{j.name} BOM Submit First."
                        frappe.throw(msg)

def on_trash(self, method):
    mdoc = self.custom_reference_document
    auto_bom = frappe.db.get_value("Hns Bom Generation Tool", mdoc, "auto_bom")
    if auto_bom is not None and auto_bom != "":
        if self.name in auto_bom:
            value_to_remove = self.name
            updated_string = auto_bom.replace(value_to_remove, "").strip()
            frappe.db.set_value("Hns Bom Generation Tool", mdoc, "auto_bom", updated_string, update_modified=False)