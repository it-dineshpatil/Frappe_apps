const HNS_ADD_COL_ITEMS_FIELDNAME = "items";

const HNS_STANDARD_FIELDTYPES = [
    "Data", "Float", "Dynamic Link",
    "Int", "Currency", "Percent",
    "Date", "Datetime", "Time", "Duration",
    "Check", "Select", "Link", "Fold", "HTML"
];

async function open_add_column_designer(base_report) {
    let choice = frappe.query_report.get_filter_value(base_report);
    let report_name = frappe.query_report.report_name;

    if (!choice) {
        frappe.msgprint("Select Report Choice first");
        return;
    }

    let variant_records = await frappe.db.get_value(
        "Hns Report Choice Details",
        {
            variant: choice,
            report_name: report_name
        },
        ["name", "variant"]
    );
    
    if (!variant_records.message) {
        frappe.msgprint("No Report Choice records found for this report");
        return;
    }
    let current_docname = variant_records.message.name;
    let current_doc = await frappe.db.get_doc("Hns Report Choice Details", current_docname);
    let current_items = current_doc[HNS_ADD_COL_ITEMS_FIELDNAME] || [];

    let insert_after_options = [""].concat(
        current_items.map(it => it.label || it.fieldname)
    );

    let d = new frappe.ui.Dialog({
        title: "Add Column",
        size: "small",
        fields: [
            {
                fieldname: "col_label",
                fieldtype: "Data",
                label: "Label",
                reqd: 1
            },
            {
                fieldname: "col_fieldname",
                fieldtype: "Data",
                label: "Field Name",
                reqd: 1
            },
            {
                fieldname: "col_fieldtype",
                fieldtype: "Select",
                label: "Field Type",
                options: HNS_STANDARD_FIELDTYPES.join("\n"),
                default: "Data",
                reqd: 1
            },
            {
                fieldname: "col_options_link",
                fieldtype: "Link",
                label: "Options (DocType)",
                options: "DocType",
                depends_on: 'eval:doc.col_fieldtype=="Link"'
            },
            {
                fieldname: "col_options_select",
                fieldtype: "Small Text",
                label: "Select Options (one per line)",
                depends_on: 'eval:doc.col_fieldtype=="Select"',
                description: "Enter one option per line"
            },
            {
                fieldname: "col_insert_after",
                fieldtype: "Select",
                label: "Insert After (Apply This Report Choice Only)",
                options: insert_after_options.join("\n")
            },
            {
                fieldname: "col_apply_to_all",
                fieldtype: "Check",
                label: "Apply to All Report Choices",
                default: 0
            }
        ],
        primary_action_label: "Add Column",
        primary_action: async (values) => {
            await save_new_column(d, values, variant_records.message, current_docname, current_items, current_doc);
        }
    });

    // "Insert After" label ko toggle state ke hisaab se dynamic karo
    d.fields_dict.col_apply_to_all.df.onchange = () => {
        let apply_to_all = d.get_value("col_apply_to_all");
        let new_label = apply_to_all ? "Insert After" : "Insert After (Apply This Report Choice Only)";
        d.set_df_property("col_insert_after", "label", new_label);
    };

    d.show();
}

async function save_new_column(d, values, variant_record, current_docname, current_items, current_doc) {
    let label = (values.col_label || "").trim();
    let fieldname = (values.col_fieldname || "").trim();
    let fieldtype = values.col_fieldtype;
    let insert_after_label = values.col_insert_after;
    let apply_to_all = cint(values.col_apply_to_all);
    
    let insert_after = "";
    if (insert_after_label) {
        let match = (current_items || []).find(
            it => (it.label || it.fieldname) === insert_after_label
        );
        insert_after = match ? match.fieldname : "";
    }
    
    let options = "";
    if (fieldtype === "Link") {
        options = values.col_options_link || "";
    } else if (fieldtype === "Select") {
        options = (values.col_options_select || "").trim();
    }

    if (!label || !fieldname) {
        frappe.msgprint("Label and Fieldname are required");
        return;
    }

    let already_exists = (current_items || []).some(
        it => (it.fieldname || "").trim() === fieldname
    );
    if (already_exists) {
        frappe.msgprint(`Column "<b>${fieldname}</b>" already exists. Rename/update is not allowed — please choose a different fieldname.`);
        return;
    }

    let width = 120;
    let align = (fieldtype === "Float" || fieldtype === "Int") ? "Right" : "Left";

    let target_records = apply_to_all
        ? [variant_record]
        : [variant_record];

    let updated_count = 0;

    for (let rec of target_records) {
        let is_current = rec.name === current_docname;
        // let vdoc = await frappe.db.get_doc("Hns Report Choice Details", rec.name);
        // console.log("line 166",vdoc)
        let items = current_doc[HNS_ADD_COL_ITEMS_FIELDNAME] || [];

        if (items.some(it => (it.fieldname || "").trim() === fieldname)) continue;

        let row_data = {
            fieldname: fieldname,
            label: label,
            fieldtype: fieldtype,
            width: width,
            align: align,
            options: options,
            show_column: is_current ? 1 : 0
        };

        if (is_current && insert_after) {
            let pos = items.findIndex(it => it.fieldname === insert_after);
            if (pos > -1) {
                items.splice(pos + 1, 0, row_data);
            } else {
                items.push(row_data);
            }
        } else {
            items.push(row_data);
        }

        items.forEach((it, i) => { it.idx = i + 1; });

        current_doc[HNS_ADD_COL_ITEMS_FIELDNAME] = items;
        await frappe.call({
            method: "frappe.client.save",
            args: { doc: current_doc }
        });
        updated_count++;
    }

    frappe.msgprint(
        apply_to_all ? "Column added in " + updated_count + " variant(s)" : "Column added in current variant"
    );
    d.hide();

    frappe.query_report.refresh();
  
}

window.open_add_column_designer = open_add_column_designer;