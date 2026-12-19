async function add_aging(base_report){
    let choice = frappe.query_report.get_filter_value(base_report || "filt_repo_choice");
    let report_name = frappe.query_report.report_name;

    if (!choice) {
        throw new Error("Select Report Choice first.");
    }

    let records = await frappe.db.get_value(
        "Hns Report Choice Details",
        {
            variant: choice,
            report_name: report_name
        },
        ["name", "report_mode"]
    );

    if (!records.message) {
        throw new Error("No Report Choice records found for this report");
    }

    if(records.message.report_mode === "Pivot"){
        frappe.msgprint(__('This action is not supported for Pivot reports.'));
        return;
    }

    let current_repo_choice = records.message.name

    let repo_doc = await frappe.db.get_doc("Hns Report Choice Details", current_repo_choice);


    dialog = new frappe.ui.Dialog({
        title: "Add Aging",
        fields: [
            {
                label: 'Aging Range',
                fieldname: 'aging_range',
                fieldtype: 'Data',
                placeholder: "For ex. 30,60,90",
                reqd: 1
            },
            {
                label: 'Value Field for Aging',
                fieldname: 'value_field_for_aging',
                fieldtype: 'Select',
                options: "",
                reqd: 1,
            },
            {
                label: 'Insert After',
                fieldname: 'insert_after_aging',
                fieldtype: 'Select',
                options: "",
                reqd: 1,
            },
            // {
            //     label: 'Include Above Aging',
            //     fieldname: 'include_above_aging',
            //     fieldtype: 'Check',
            //     default: 1
            // },
            {
                fieldtype: "Column Break"
            },
            {
                label: 'Aging Days Field',
                fieldname: 'aging_days_field',
                fieldtype: 'Select',
                options: "",
                onchange: function () {
                    toggle_reference_date();
                }
            },
            {
                label: 'Reference Date',
                fieldname: 'reference_date',
                fieldtype: 'Select',
                options: ""
            },
            {
                label: 'Date Field',
                fieldname: 'date_field_for_aging',
                fieldtype: 'Select',
                options: "",
                reqd: 1,
                onchange: function () {
                    toggle_aging_days();
                }
            },
            {
                label: 'Column Prefix',
                fieldname: 'aging_column_prefix',
                fieldtype: 'Data'
            },
            {
                label: 'Enable Aging',
                fieldname: 'enable_aging',
                fieldtype: 'Check',
                default: 1
            },
        ],
        primary_action_label: 'Save',
        async primary_action(values) {
            let aging_range = (values.aging_range || "").trim();

            // Only numbers and commas
            if (!/^[0-9]+(?:,[0-9]+)*$/.test(aging_range)) {
                frappe.msgprint({
                    title: __("Invalid Aging Range"),
                    message: __("Enter aging values as comma-separated numbers."),
                    indicator: "red"
                });
                return;
            }

            // Convert to numbers
            let ranges = aging_range.split(",").map(value => Number(value));

            // Check ascending order
            for (let i = 1; i < ranges.length; i++) {
                if (ranges[i] < ranges[i - 1]) {
                    frappe.msgprint({
                        title: __("Invalid Aging Range"),
                        message: __(
                            `Aging value ${ranges[i]} cannot be less than the previous value ${ranges[i - 1]}.`
                        ),
                        indicator: "red"
                    });
                    return;
                }
            }

            repo_doc.aging_range = aging_range
            repo_doc.aging_column_prefix = values.aging_column_prefix
            // repo_doc.include_above_aging = values.include_above_aging
            repo_doc.enable_aging = values.enable_aging

            const value_field_map = dialog.value_field_for_aging_map || {};
            const date_field_map = dialog.date_field_for_aging_map || {};
            const aging_days_map = dialog.aging_days_field_map || {};
            const reference_date_map = dialog.reference_date_map || {};
            const insert_after_map = dialog.insert_after_aging_map || {};

            const value_field_for_aging = value_field_map[values.value_field_for_aging] || values.value_field_for_aging;
            const date_field_for_aging = date_field_map[values.date_field_for_aging] || values.date_field_for_aging;
            const aging_days_field = aging_days_map[values.aging_days_field] || values.aging_days_field;
            const reference_date = reference_date_map[values.reference_date] || values.reference_date;
            const insert_after_aging = insert_after_map[values.insert_after_aging] || values.insert_after_aging;

            // Now save FIELDNAMES
            repo_doc.value_field_for_aging = value_field_for_aging;
            repo_doc.date_field_for_aging = date_field_for_aging;
            repo_doc.aging_days_field = aging_days_field;
            repo_doc.reference_date = reference_date;
            repo_doc.insert_after_aging = insert_after_aging;

            await frappe.call("frappe.client.save", {
                doc: repo_doc
            });
            // frappe.msgprint("Access given successfully")
            frappe.show_alert({
                message: __( `Aging Added Successfully...!!!` ),
                indicator: 'blue'
            }, 5);
            frappe.query_report.refresh()
            dialog.hide();

        },
        secondary_action_label: 'Cancel',
        secondary_action() { dialog.hide(); },
    });


    // Numeric fields
    set_field_options(
        dialog,
        repo_doc.items,
        "value_field_for_aging",
        ["Int", "Float", "Currency"]
    );

    // Date fields
    set_field_options(
        dialog,
        repo_doc.items,
        "date_field_for_aging",
        ["Date"]
    );

    // Aging Days Field - Int, Float fields
    set_field_options(
        dialog,
        repo_doc.items,
        "aging_days_field",
        ["Int", "Float"]
    );

    // Reference date - Date fields
    set_field_options(
        dialog,
        repo_doc.items,
        "reference_date",
        ["Date"],
        ["Today"]
    );
    // dialog.set_value("reference_date", "Today");
    
    // All fields
    set_field_options(
        dialog,
        repo_doc.items,
        "insert_after_aging"
    );
    
    if (repo_doc) {
        let aging_range = repo_doc.aging_range;
        let value_field_for_aging = repo_doc.value_field_for_aging;
        let date_field_for_aging = repo_doc.date_field_for_aging;
        let reference_date = repo_doc.reference_date;
        let aging_days_field = repo_doc.aging_days_field;
        let aging_column_prefix = repo_doc.aging_column_prefix;
        let insert_after_aging = repo_doc.insert_after_aging;

        dialog.set_value("aging_range", aging_range);
        dialog.set_value(
            "value_field_for_aging",
            dialog.value_field_for_aging_reverse_map[value_field_for_aging] ||
            value_field_for_aging
        );
        dialog.set_value(
            "date_field_for_aging",
            dialog.date_field_for_aging_reverse_map[date_field_for_aging] ||
            date_field_for_aging
        );
        dialog.set_value(
            "reference_date",
            dialog.reference_date_reverse_map[reference_date] ||
            reference_date
        );
        dialog.set_value(
            "aging_days_field",
            dialog.aging_days_field_reverse_map[aging_days_field] ||
            aging_days_field
        );
        dialog.set_value(
            "aging_column_prefix",
            aging_column_prefix
        );
        dialog.set_value(
            "insert_after_aging",
            dialog.insert_after_aging_reverse_map[insert_after_aging] ||
            insert_after_aging
        );

        if (repo_doc.aging_range && repo_doc.insert_after_aging) {
            // dialog.set_value(
            //     "include_above_aging",
            //     repo_doc.include_above_aging ? 1 : 0
            // );
            dialog.set_value(
                "enable_aging",
                repo_doc.enable_aging ? 1 : 0
            );
        }
        else{
            // dialog.set_value("include_above_aging",1);
            dialog.set_value("enable_aging",1);
        }
        
        toggle_reference_date();
    }

    dialog.show();
}


function set_field_options(
    dialog,
    items,
    dialog_field,
    fieldtypes = null,
    extra_options = []
) {
    const field_items = (items || []).filter(it =>
        !fieldtypes || fieldtypes.includes(it.fieldtype)
    );
    // Store label -> fieldname mapping
    dialog[`${dialog_field}_map`] = {};
    dialog[`${dialog_field}_reverse_map`] = {};
    field_items.forEach(it => {
        const label = it.label || it.fieldname;
        dialog[`${dialog_field}_map`][label] = it.fieldname;
        dialog[`${dialog_field}_reverse_map`][it.fieldname] = label;
    });

    const options = [""]
        .concat(extra_options)
        .concat(field_items.map(it => it.label || it.fieldname));

    dialog.set_df_property(
        dialog_field,
        "options",
        options.join("\n")
    );
}

function toggle_reference_date() {
    let aging_days_field = dialog.get_value("aging_days_field");

    if (aging_days_field) {
        dialog.set_df_property("reference_date", "hidden", 1);
        dialog.set_df_property("reference_date", "reqd", 0);
        dialog.set_value("reference_date", "");

        dialog.set_df_property("date_field_for_aging", "hidden", 1);
        dialog.set_df_property("date_field_for_aging", "reqd", 0);
        dialog.set_value("date_field_for_aging", "");
    } else {
        dialog.set_df_property("reference_date", "hidden", 0);
        dialog.set_df_property("reference_date", "reqd", 1);

        dialog.set_df_property("date_field_for_aging", "hidden", 0);
    }
}

function toggle_aging_days() {
    let date_field_for_aging = dialog.get_value("date_field_for_aging");

    if (date_field_for_aging) {
        dialog.set_df_property("aging_days_field", "hidden", 1);
        dialog.set_value("aging_days_field", "");
    } else {
        dialog.set_df_property("aging_days_field", "hidden", 0);
    }
}

window.add_aging = add_aging