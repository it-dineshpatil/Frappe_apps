const HNS_NUMERIC_TYPES = ['Float', 'Int', 'Currency'];

async function hns_get_current_variant_context(base_report) {
    let choice = frappe.query_report.get_filter_value(base_report || "filt_repo_choice");
    let report_name = frappe.query_report.report_name;

    if (!choice) {
        throw new Error("Select Report Choice first");
    }

    let variant_records = await frappe.db.get_value(
        "Hns Report Choice Details",
        {
            variant: choice,
            report_name: report_name
        },
        ["name", "variant", "report_mode"]
    );

    if(variant_records.message.report_mode === "Pivot"){
        frappe.msgprint(__('This action is not supported for Pivot reports.'));
        return;
    }

    if (!variant_records.message) {
        throw new Error("No Report Choice records found for this report");
    }

    let current_record = variant_records.message.name

    let vdoc = await frappe.db.get_doc("Hns Report Choice Details", current_record);

    if (!vdoc.report_choice || !vdoc.variant) {
        console.error("Corrupt Hns Report Choice Details record:", vdoc);
        throw new Error(
            `Record "${current_record.name}" is missing mandatory fields (Report Choice / Variant). Please fix this record manually.`
        );
    }

    let items = vdoc["items"] || [];

    return { vdoc, items, current_record };
}


async function delete_custom_field(base_report, fieldname) {
    let ctx = await hns_get_current_variant_context(base_report);
    let vdoc = ctx.vdoc;
    let items = ctx.items;

    let filtered = items.filter(it => it.fieldname !== fieldname);

    if (filtered.length === items.length) {
        throw new Error(`Field "${fieldname}" not found — nothing to delete.`);
    }

    filtered.forEach((it, i) => { it.idx = i + 1; });
    vdoc["items"] = filtered;

    return frappe.call({
        method: "frappe.client.save",
        args: { doc: vdoc }
    });
}

function open_running_field_editor(report, base_report, edit_options = {}) {
    show_add_rinning_unbound_field(report, base_report, edit_options).then((result) => {
        if (result) {
            // console.log('Running field saved:', result);
        }
    });
}

async function show_running_balance_field_list(report, base_report) {
    let ctx;
    try {
        ctx = await hns_get_current_variant_context(base_report);
    } catch (err) {
        frappe.msgprint({ title: __('Error'), message: err.message, indicator: 'red' });
        return;
    }
    let custom_fields = (ctx.items || []).filter(it => (it.running_balance_based_on || "").trim());
    if (!custom_fields.length) {
        open_running_field_editor(report, base_report, { edit_mode: false });
        return;
    }

    let { dialog: list_dialog, wrapper: $wrap } = open_field_list_dialog(
        report,
        base_report,
        {
            title: 'Running Fields',
            fieldname: 'running_field_list_html',
            open_editor: open_running_field_editor
        }
    );
    
    $wrap.html(`
        <style>
            .hns-cf-list {
                max-height: 340px;
                overflow-y: auto;
                display: flex;
                flex-direction: column;
                gap: 6px;
            }
            .hns-cf-card {
                display: flex;
                align-items: center;
                justify-content: space-between;
                padding: 10px 12px;
                border: 1px solid var(--border-color);
                border-radius: 8px;
                background: var(--fg-color);
                transition: box-shadow .15s ease, border-color .15s ease;
            }
            .hns-cf-card:hover {
                border-color: var(--primary);
                box-shadow: 0 2px 8px rgba(0,0,0,.06);
            }
            .hns-cf-name {
                flex: 1;
                overflow: hidden;
                text-overflow: ellipsis;
                white-space: nowrap;
                font-size: 13.5px;
                font-weight: 500;
                color: var(--text-color);
                cursor: pointer;
                text-decoration: none;
            }
            .hns-cf-actions {
                display: flex;
                align-items: center;
                gap: 4px;
                margin-left: 10px;
                flex-shrink: 0;
            }
            .hns-cf-icon-btn {
                display: flex;
                align-items: center;
                justify-content: center;
                width: 28px;
                height: 28px;
                border-radius: 6px;
                cursor: pointer;
                color: var(--text-muted);
                font-size: 13px;
                transition: background .15s ease, color .15s ease;
            }
            .hns-cf-icon-btn.edit:hover {
                background: rgba(59,130,246,.1);
                color: var(--primary);
            }
            .hns-cf-icon-btn.delete:hover {
                background: rgba(226,76,76,.1);
                color: #e24c4c;
            }
        </style>
        <div class="hns-cf-list">
            ${custom_fields.map(it => `
                <div class="hns-cf-card">
                    <span class="hns-cf-name" data-fieldname="${frappe.utils.escape_html(it.fieldname)}">
                        ${frappe.utils.escape_html(it.label || it.fieldname)}
                    </span>
                    <span class="hns-cf-actions">
                        <span class="hns-cf-icon-btn edit" data-fieldname="${frappe.utils.escape_html(it.fieldname)}" title="Edit">
                            <i class="fa fa-pencil"></i>
                        </span>
                        <span class="hns-cf-icon-btn delete" data-fieldname="${frappe.utils.escape_html(it.fieldname)}" title="Delete">
                            <i class="fa fa-trash"></i>
                        </span>
                    </span>
                </div>
            `).join('')}
        </div>
    `);

    function open_rinning_edit_form(fieldname) {
        let row = custom_fields.find(it => it.fieldname === fieldname);
        // console.log("line 175",row)
        if (!row) return;
        list_dialog.hide();
        open_running_field_editor(report, base_report, {
            edit_mode: true,
            edit_fieldname: row.fieldname,
            initial_label: row.label,
            initial_field_name: row.fieldname,
            initial_column_type: row.fieldtype,
            initial_running_field: row.running_balance_based_on
        });
    }

    $wrap.find('.hns-cf-name, .hns-cf-icon-btn.edit').on('click', function () {
        open_rinning_edit_form($(this).data('fieldname'));
    });

    $wrap.find('.hns-cf-icon-btn.delete').on('click', function (e) {
        e.stopPropagation();
        let fieldname = $(this).data('fieldname');
        let row = custom_fields.find(it => it.fieldname === fieldname);
        if (!row) return;

        frappe.confirm(
            __('Are you sure you want to delete the custom field "{0}"?', [row.label || row.fieldname]),
            async () => {
                try {
                    await delete_custom_field(base_report, fieldname);
                    frappe.show_alert({ message: __('Running field deleted'), indicator: 'green' });
                    list_dialog.hide();
                    show_running_balance_field_list(report, base_report);
                    frappe.query_report.refresh();
                } catch (err) {
                    console.error('Delete failed:', err);
                    frappe.msgprint({
                        title: __('Delete Failed'),
                        message: (err && err.message) || __('Unknown error — check console for details.'),
                        indicator: 'red'
                    });
                }
            }
        );
    });

    list_dialog.show();
}

function show_add_rinning_unbound_field(report, base_report, edit_options = {}) {
    // const columns = (report && report.columns) || [];
    const edit_mode = !!edit_options.edit_mode;
    const edit_fieldname = edit_options.edit_fieldname || "";

    return new Promise((resolve) => {

        let dialog;
        let resolved = false;
        let suppress_onhide = false;

        let expression_value = edit_options.initial_running_field || '';

        const ctx_promise = hns_get_current_variant_context(base_report);

        function are_mandatory_fields_filled() {
            let label = (dialog.get_value('label') || '').trim();
            let field_type = dialog.get_value('field_type');
            return !!(label && field_type);
        }

        let $wrap = null;

        function toggle_expr_btn() {
            if (!$wrap) return;
            $wrap.find('.hns-expr-btn').prop('disabled', !are_mandatory_fields_filled());
        }

        function update_field_name(frm_or_dialog) {
            let label_val = dialog.get_value('label') || '';
            dialog.set_value('field_name', frappe.scrub(label_val));
            toggle_expr_btn();
        }

        async function save_to_hns_report_choice_details_items(values) {

            let ctx = await ctx_promise;
            let vdoc = ctx.vdoc;
            let items = ctx.items;

            let fieldname = values.field_name;

            let already_exists = items.some(
                it => (it.fieldname || "").trim() === fieldname && it.fieldname !== edit_fieldname
            );
            if (already_exists) {
                throw new Error(`Column "<b>${fieldname}</b>" already exists. Please choose a different fieldname.`);
            }

            let is_numeric = HNS_NUMERIC_TYPES.includes(values.field_type);

            let new_row = {
                fieldname:         fieldname,
                label:             values.label,
                fieldtype:         values.field_type,
                width:             values.width,
                align:             "right",
                options:           "",
                show_column:       1,
                total:             0,
                decimal:           values.precision,
                running_balance_based_on: values.running_balance_based_on
            };

            if (edit_mode && edit_fieldname) {

                // Find existing running field
                let old_idx = items.findIndex(
                    it => it.fieldname === edit_fieldname
                );

                if (old_idx > -1) {

                    // Update existing row
                    let updated_row = {
                        ...items[old_idx],
                        ...new_row
                    };

                    // Remove it from its current position
                    items.splice(old_idx, 1);

                    // Find the selected field
                    let target_idx = items.findIndex(
                        it => it.fieldname === values.running_balance_based_on
                    );

                    if (target_idx > -1) {
                        items.splice(target_idx + 1, 0, updated_row);

                    } else {
                        items.push(updated_row);
                    }

                } else {
                    items.push(new_row);
                }

            } else {

                let pos = items.findIndex(
                    it => it.fieldname === values.col_insert_after
                );

                if (pos > -1) {
                    // Insert immediately after selected field
                    items.splice(pos + 1, 0, new_row);
                } else {
                    // Fallback: add at the end
                    items.push(new_row);
                }
            }

            items.forEach((it, i) => { it.idx = i + 1; });
            vdoc["items"] = items;

            return frappe.call({
                method: "frappe.client.save",
                args: { doc: vdoc }
            });
        }

        async function do_save() {
            let values = dialog.get_values(true);

            if (!values.label) {
                frappe.msgprint({
                    title: __('Missing Field'),
                    message: __('Label is required.'),
                    indicator: 'red'
                });
                return false;
            }

            if (!values.running_balance_based_on) {
                frappe.msgprint({
                    title: __('Missing Running Field'),
                    message: __('Please set the Running Field before saving.'),
                    indicator: 'red'
                });
                return false;
            }

            let field_name = frappe.scrub(values.label);

            // Selected field on which running balance is based
            const running_field = values.running_balance_based_on;

            // Find selected field from report columns
            const column = report.columns?.find(
                col =>
                    col.fieldname === running_field ||
                    col.label === running_field
            );

            if (!column) {
                frappe.msgprint({
                    title: __('Invalid Running Field'),
                    message: __('Selected running balance field was not found.'),
                    indicator: 'red'
                });
                return false;
            }

            let payload = {
                label: values.label,
                field_name: field_name,

                // Take properties from selected running field
                field_type: column.fieldtype,
                width: column.width,
                precision: column.precision,

                // This is the field after which it should be inserted
                col_insert_after: column.fieldname,

                // Store actual fieldname
                running_balance_based_on: column.fieldname
            };

            dialog.get_primary_btn()
                .prop('disabled', true)
                .text(__('Saving...'));

            try {
                let r = await save_to_hns_report_choice_details_items(payload);

                resolved = true;
                dialog.hide();

                frappe.query_report.refresh();

                frappe.show_alert({
                    message: __('Field saved'),
                    indicator: 'green'
                });

                resolve({
                    ...payload,
                    doc: r.message
                });

                return true;

            } catch (err) {
                dialog.get_primary_btn()
                    .prop('disabled', false)
                    .text(__('Save'));

                let readable_msg =
                    (err && err.message) ||
                    (err && err.responseJSON &&
                        (err.responseJSON.exception ||
                        err.responseJSON._server_messages)) ||
                    (typeof err === 'string' ? err : null) ||
                    __('Unknown error — check the browser console for details.');

                frappe.msgprint({
                    title: __('Save Failed'),
                    message: readable_msg,
                    indicator: 'red'
                });

                return false;
            }
        }

        dialog = new frappe.ui.Dialog({
            title: edit_mode ? 'Edit Running Field' : 'Running Field',
            fields: [
                {
                    label: 'Label',
                    fieldname: 'label',
                    fieldtype: 'Data',
                    reqd: 1,
                    default: edit_options.initial_label || '',
                    onchange: () => update_field_name()
                },
                {
                    label: 'Running Balance Based On',
                    fieldname: 'running_balance_based_on',
                    fieldtype: 'Select',
                    options: "",
                    default: edit_options.initial_running_field || '',
                    onchange: () => toggle_expr_btn()
                },
            ],
            primary_action_label: 'Save',
            async primary_action() { await do_save(); },
            secondary_action_label: 'Cancel',
            secondary_action() { dialog.hide(); },
            onhide() {
                if (!resolved && !suppress_onhide) resolve(null);
            }
        });

        
        dialog.fields_dict.label.$input.on('input', update_field_name);

        // if (!edit_mode) {
        //     ctx_promise.then(ctx => {
        //         let options = [""].concat(
        //             (ctx.items || [])
        //                 .filter(it => ["Int", "Float", "Currency"].includes(it.fieldtype))
        //                 .map(it => it.label || it.fieldname)
        //         );
        //         dialog.set_df_property("running_balance_based_on", "options", options.join("\n"));
        //     }).catch(err => console.error("Failed to load Insert After options:", err));
        // }
        ctx_promise.then(ctx => {

            // Get the existing running field row in edit mode
            const edit_item = edit_mode
                ? (ctx.items || []).find(
                    it => it.fieldname === edit_fieldname
                )
                : null;

            // Build options using FIELDNAME as the actual value
            let options = [""].concat(
                (ctx.items || [])
                    .filter(it =>
                        ["Int", "Float", "Currency"].includes(it.fieldtype)
                    )
                    .map(it => it.label || it.fieldname)
            );

            dialog.set_df_property(
                "running_balance_based_on",
                "options",
                options.join("\n")
            );

            // In edit mode, fetch running_balance_based_on
            // from the existing item
            if (edit_item) {
                // console.log("line 518",edit_item)
                const existing_running_field =
                    edit_item.running_balance_based_on || "";
                
                const running_field_label = edit_mode
                    ? (ctx.items || []).find(
                        it => it.fieldname === existing_running_field
                    )
                    : null;

                dialog.set_value(
                    "running_balance_based_on",
                    running_field_label.label
                );

                // console.log(
                //     "Edit field:",
                //     edit_fieldname,
                //     "Running field:",
                //     existing_running_field
                // );
            }

            toggle_expr_btn();

        }).catch(err => {
            console.error(
                "Failed to load Running Balance options:",
                err
            );
        });
        dialog.show();
    });
}

window.show_running_balance_field_list = show_running_balance_field_list;