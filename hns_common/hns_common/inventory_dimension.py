import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
from erpnext.stock.doctype.inventory_dimension.inventory_dimension import InventoryDimension
from frappe import _


##### 07-05-2026 - Nisha - Inventory Dimension - Filed open in own doctype - Start #####
def on_update(doc, method):
    hns_add_custom_fields(doc)

def hns_add_custom_fields(doc):
    custom_fields = {}

    dimension_fields = []
    if doc.apply_to_all_doctypes:
        for doctype in hns_get_inventory_documents():
            dimension_fields = hns_get_dimension_fields(doc, doctype[0])
            
            hns_add_transfer_field(doc, doctype[0], dimension_fields)
            custom_fields.setdefault(doctype[0], dimension_fields)
        
    else:
        dimension_fields = hns_get_dimension_fields(doc)
        hns_add_transfer_field(doc, doc.document_type, dimension_fields)
        custom_fields.setdefault(doc.document_type, dimension_fields)

    if (
        dimension_fields
        and not frappe.db.get_value(
            "Custom Field", {"dt": "Stock Ledger Entry", "fieldname": doc.target_fieldname}
        )
        and not field_exists("Stock Ledger Entry", doc.target_fieldname)
    ):
        dimension_field = dimension_fields[1]
        dimension_field["mandatory_depends_on"] = ""
        dimension_field["reqd"] = 0
        dimension_field["fieldname"] = doc.target_fieldname
        custom_fields["Stock Ledger Entry"] = dimension_field

    filter_custom_fields = {}
    ignore_doctypes = [
        "Serial and Batch Bundle",
        "Serial and Batch Entry",
        "Pick List Item",
        "Maintenance Visit Purpose",
    ]

    if custom_fields:
        for doctype, fields in custom_fields.items():
            if doctype in ignore_doctypes:
                continue

            if isinstance(fields, dict):
                fields = [fields]

            for field in fields:
                if not field_exists(doctype, field["fieldname"]):
                    filter_custom_fields.setdefault(doctype, []).append(field)
    create_custom_fields(filter_custom_fields)
    
def hns_get_dimension_fields(doc, doctype=None):
    if not doctype:
        doctype = doc.document_type

    label_start_with = ""
    if doctype in ["Gate Pass InOut Item"]:
        label_start_with = "Target"
    if doctype in ["Gate Pass InOut Item"]:
        # print("Line no 75 : ", doctype)
        label_start_with = "Source"
    
    label = doc.dimension_name
    if label_start_with:
        label = f"{label_start_with} {doc.dimension_name}"
        
    dimension_fields = [
        dict(
            fieldname="inventory_dimension",
            fieldtype="Section Break",
            insert_after=doc.get_insert_after_fieldname(doctype),
            label=_("Inventory Dimension"),
            collapsible=1,
        ),
        dict(
            fieldname=doc.source_fieldname,
            fieldtype="Link",
            insert_after="inventory_dimension",
            options=doc.reference_document,
            label=_(label),
            search_index=1,
            reqd=doc.reqd,
            mandatory_depends_on=doc.mandatory_depends_on,
        ),
    ]

    if doctype in ["Purchase Invoice Item", "Purchase Receipt Item"]:
        dimension_fields.append(
            dict(
                fieldname="rejected_" + doc.source_fieldname,
                fieldtype="Link",
                insert_after=doc.source_fieldname,
                options=doc.reference_document,
                label=_("Rejected " + doc.dimension_name),
                search_index=1,
                mandatory_depends_on="eval:doc.rejected_qty > 0",
            )
        )

    return dimension_fields

def hns_add_transfer_field(self, doctype, dimension_fields):
    if doctype not in [
        "Stock Entry Detail",
        "Sales Invoice Item",
        "Delivery Note Item",
        "Purchase Invoice Item",
        "Purchase Receipt Item",
        "Gate Pass InOut Item",
    ]:
        return

    fieldname_start_with = "to"
    label_start_with = "Target"
    display_depends_on = ""

    if doctype in ["Purchase Invoice Item", "Purchase Receipt Item"]:
        fieldname_start_with = "from"
        label_start_with = "Source"
        display_depends_on = "eval:parent.is_internal_supplier == 1"
    elif doctype not in ["Stock Entry Detail", "Gate Pass InOut Item"]:
        display_depends_on = "eval:parent.is_internal_customer == 1"
    elif doctype == "Stock Entry Detail":
        display_depends_on = "eval:parent.purpose != 'Material Issue'"

    fieldname = f"{fieldname_start_with}_{self.source_fieldname}"
    label = f"{label_start_with} {self.dimension_name}"
   
    if field_exists(doctype, fieldname):
        return

    dimension_fields.extend(
        [
            dict(
                fieldname="inventory_dimension_col_break",
                fieldtype="Column Break",
                insert_after=self.source_fieldname,
            ),
            dict(
                fieldname=fieldname,
                fieldtype="Link",
                insert_after="inventory_dimension_col_break",
                options=self.reference_document,
                label=label,
                depends_on=display_depends_on,
            ),
        ]
    )

def field_exists(doctype, fieldname) -> str or None: # type: ignore
	return frappe.db.get_value("DocField", {"parent": doctype, "fieldname": fieldname}, "name")

@frappe.whitelist()
def hns_get_inventory_documents(
	doctype=None, txt=None, searchfield=None, start=None, page_len=None, filters=None
):
    and_filters = [["DocField", "parent", "not in", ["Batch", "Serial No", "Item Price"]]]
    or_filters = [
        ["DocField", "options", "in", ["Batch", "Serial No"]],
        ["DocField", "parent", "in", ["Putaway Rule"]],
    ]

    if txt:
        and_filters.append(["DocField", "parent", "like", f"%{txt}%"])

    result = list(frappe.get_all(
        "DocField",
        fields=["distinct parent"],
        filters=and_filters,
        or_filters=or_filters,
        start=start,
        page_length=page_len,
        as_list=1,
    ))
    
    if ("Gate Pass InOut Item",) not in result:
        result.append(("Gate Pass InOut Item",))
        
    return result

##### 07-05-2026 - Nisha - Inventory Dimension - Filed open in own doctype - End #####

def before_save(doc, method):
    if doc.reference_document == "Hns Bin Location Master":
        create_client_scripts()

def create_client_scripts():
    STOCK_ENTRY_SCRIPT = """
let DIMENSION_NAME = null;
let TO_FIELD = null;

frappe.db.get_value(
    "Inventory Dimension",
    { reference_document: "Hns Bin Location Master" },
    "name"
).then(r => {
    if (!r.message) return;

     DIMENSION_NAME = r.message.name
        .toLowerCase()
        .replace(/\s+/g, '_');
    FROM_FIELD = `${DIMENSION_NAME}`;
    TO_FIELD   = `to_${DIMENSION_NAME}`;
});

frappe.ui.form.on('Stock Entry', {
    from_warehouse: function(frm, cdt, cdn) {
        frm.fields_dict['items'].grid.get_field(FROM_FIELD).get_query = function(doc, cdt, cdn) {
            let child = locals[cdt][cdn];
            return {
                filters: {
                    warehouse: child.s_warehouse
                }
            };
        };
    },

    to_warehouse: function(frm, cdt, cdn) {
        frm.fields_dict['items'].grid.get_field(TO_FIELD).get_query = function(doc, cdt, cdn) {
            let child = locals[cdt][cdn];
            return {
                filters: {
                    warehouse: child.t_warehouse
                }
            };
        };
    },

    onload_post_render: function(frm) {
        frm.fields_dict['items'].grid.get_field(FROM_FIELD).get_query = function(doc, cdt, cdn) {
            let child = locals[cdt][cdn];
            return {
                filters: {
                    warehouse: child.s_warehouse
                }
            };
        };
        frm.fields_dict['items'].grid.get_field(TO_FIELD).get_query = function(doc, cdt, cdn) {
            let child = locals[cdt][cdn];
            return {
                filters: {
                    warehouse: child.t_warehouse
                }
            };
        };
    }
});

frappe.ui.form.on('Stock Entry Detail', {
    items_add(frm, cdt, cdn) {
        setTimeout(() => {
            set_default_bin(cdt, cdn, 's_warehouse', FROM_FIELD);
            set_default_bin(cdt, cdn, 't_warehouse', TO_FIELD);
        }, 300); 
    },
    s_warehouse(frm, cdt, cdn) {
        set_default_bin(cdt, cdn, 's_warehouse', FROM_FIELD);
    },
    t_warehouse(frm, cdt, cdn) {
        set_default_bin(cdt, cdn, 't_warehouse', TO_FIELD);
    }
});

function set_default_bin(cdt, cdn, warehouse_field, bin_field) {
    let row = locals[cdt][cdn];
    if (row[warehouse_field]) {
        frappe.db.get_value("Warehouse", row[warehouse_field], "custom_default_bin")
            .then(r => {
                if (r.message?.custom_default_bin) {
                    frappe.model.set_value(cdt, cdn, bin_field, r.message.custom_default_bin);
                }
            });
    }
}

"""
    PURCHASE_RECEIPT_SCRIPT = """
let DIMENSION_NAME = null;
let TO_FIELD = null;

frappe.db.get_value(
    "Inventory Dimension",
    { reference_document: "Hns Bin Location Master" },
    "name"
).then(r => {
    if (!r.message) return;

     DIMENSION_NAME = r.message.name
        .toLowerCase()
        .replace(/\s+/g, '_');
    FROM_FIELD = `from_${DIMENSION_NAME}`;
    TO_FIELD   = `${DIMENSION_NAME}`;
});
frappe.ui.form.on('Purchase Receipt', {
    from_warehouse: function(frm, cdt, cdn) {
        frm.fields_dict['items'].grid.get_field(FROM_FIELD).get_query = function(doc, cdt, cdn) {
            let child = locals[cdt][cdn];
            return {
                filters: {
                    warehouse: child.warehouse
                }
            };
        };
    },

    rejected_warehouse: function(frm, cdt, cdn) {
        frm.fields_dict['items'].grid.get_field(TO_FIELD).get_query = function(doc, cdt, cdn) {
            let child = locals[cdt][cdn];
            return {
                filters: {
                    warehouse: child.rejected_warehouse
                }
            };
        };
    },

    onload_post_render: function(frm) {
        frm.fields_dict['items'].grid.get_field(FROM_FIELD).get_query = function(doc, cdt, cdn) {
            let child = locals[cdt][cdn];
            return {
                filters: {
                    warehouse: child.warehouse
                }
            };
        };
        frm.fields_dict['items'].grid.get_field(TO_FIELD).get_query = function(doc, cdt, cdn) {
            let child = locals[cdt][cdn];
            return {
                filters: {
                    warehouse: child.rejected_warehouse
                }
            };
        };
    }
});

frappe.ui.form.on('Purchase Receipt Item', {
    items_add(frm, cdt, cdn) {
        setTimeout(() => {
            set_default_bin(cdt, cdn, 'warehouse', FROM_FIELD);
            set_default_bin(cdt, cdn, 'rejected_warehouse', TO_FIELD);
        }, 300); 
    },
    warehouse(frm, cdt, cdn) {
        set_default_bin(cdt, cdn, 'warehouse', FROM_FIELD);
    },
    rejected_warehouse(frm, cdt, cdn) {
        set_default_bin(cdt, cdn, 'rejected_warehouse', TO_FIELD);
    }
});

function set_default_bin(cdt, cdn, warehouse_field, bin_field) {
    let row = locals[cdt][cdn];
    if (row[warehouse_field]) {
        frappe.db.get_value("Warehouse", row[warehouse_field], "custom_default_bin")
            .then(r => {
                if (r.message?.custom_default_bin) {
                    frappe.model.set_value(cdt, cdn, bin_field, r.message.custom_default_bin);
                }
            });
    }
}

"""

    scripts = [
        {
            "name": "Stock Entry Bin Dimension Script",
            "doctype": "Stock Entry",
            "script": STOCK_ENTRY_SCRIPT
        },
        {
            "name": "Purchase Receipt Bin Dimension Script",
            "doctype": "Purchase Receipt",
            "script": PURCHASE_RECEIPT_SCRIPT
        }
    ]

    for s in scripts:
        if not frappe.db.exists("Client Script", s["name"]):
            cs = frappe.get_doc({
                "doctype": "Client Script",
                "script_type": "Client",
                "dt": s["doctype"],
                "enabled": 1,
                "name": s["name"],
                "script": s["script"]
            })
            cs.insert(ignore_permissions=True)

    frappe.db.commit()