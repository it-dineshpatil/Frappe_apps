frappe.provide('hns.dialogs');

const HNS_DEFAULT_OPERATORS = [
    '+', '-', '*', '/', '%',
    '=', '<>', '>', '<', '>=', '<=',
    'AND', 'OR', 'NOT',
    '(', ')'
];

const HNS_DEFAULT_FUNCTIONS = {
    DateTime: ['today()', 'now()', 'year(fieldname)', 'month(fieldname)', 'day(fieldname)', 'date_diff(fieldname1,fieldname2)', 'date_add(fieldname,days)','weekday(fieldname)','month_name(fieldname)','quarter(fieldname)','day_of_week(fieldname)','week(fieldname)'],
    Logical:  ['if(cond,true,false)', 'isnull(fieldname)', 'notnull(fieldname)','str(fieldname)','int(fieldname)','float(fieldname)', 'len(fieldname)', 'and', 'or', 'not'],
    Math:     ['abs(fieldname)', 'round(fieldname,number)', 'sum(fieldname)', 'avg(fieldname)', 'min(fieldname)', 'max(fieldname)','avg(fieldname)','ceil(fieldname)','floor(fieldname)','sqrt(fieldname)'],
    String:   ['concat(fieldname_1,fieldname_2,sep="")','trim(fieldname)','left(fieldname,number)', 'right(fieldname,number)', 'upper(fieldname)', 'lower(fieldname)','is_numeric(fieldname)','capped(fieldname,0,15)','between(fieldname,11,20)','title(fieldname)','replace(fieldname,old_value,new_value)','contains(fieldname,"XYZ")','starts_with(fieldname,"ABC")','ends_with(fieldname,"XYZ")','pad_left(fieldname,6,"*")','pad_right(fieldname,6,"*")']
};

const HNS_FIELD_TYPES = [
    'Data', 'Float',  'Int', 'Currency',
    'Date', 'Datetime'
];

const HNS_NUMERIC_TYPES = ['Float', 'Int', 'Currency'];

const HNS_ADD_COL_ITEMS_FIELDNAME = "items";

async function hns_get_current_variant_context(base_report) {
    let choice = frappe.query_report.get_filter_value(base_report || "filt_repo_choice");
    let report_name = frappe.query_report.report_name;

    if (!choice) {
        throw new Error("Select Report Choice first");
    }

    // let variant_records = await frappe.db.get_list("Hns Report Choice Details", {
    //     filters: { report_name: report_name },
    //     fields: ["name", "variant"]
    // });

    let variant_records = await frappe.db.get_value(
        "Hns Report Choice Details",
        {
            variant: choice,
            report_name: report_name
        },
        ["name", "variant"]
    );

    if (!variant_records.message) {
        throw new Error("No Report Choice records found for this report");
    }

    let current_record = variant_records.message.name
    // let current_record = variant_records.find(r => r.variant === choice);
    // if (!current_record) {
    //     throw new Error("Current variant record not found");
    // }

    let vdoc = await frappe.db.get_doc("Hns Report Choice Details", current_record);

    if (!vdoc.report_choice || !vdoc.variant) {
        console.error("Corrupt Hns Report Choice Details record:", vdoc);
        throw new Error(
            `Record "${current_record.name}" is missing mandatory fields (Report Choice / Variant). Please fix this record manually.`
        );
    }

    let items = vdoc[HNS_ADD_COL_ITEMS_FIELDNAME] || [];

    return { vdoc, items, current_record };
}

// Current variant ke items array se ek row hata ke save karta hai
async function delete_custom_field(base_report, fieldname) {
    let ctx = await hns_get_current_variant_context(base_report);
    let vdoc = ctx.vdoc;
    let items = ctx.items;

    let filtered = items.filter(it => it.fieldname !== fieldname);

    if (filtered.length === items.length) {
        throw new Error(`Field "${fieldname}" not found — nothing to delete.`);
    }

    filtered.forEach((it, i) => { it.idx = i + 1; });
    vdoc[HNS_ADD_COL_ITEMS_FIELDNAME] = filtered;

    return frappe.call({
        method: "frappe.client.save",
        args: { doc: vdoc }
    });
}

// report, base_report + optional edit_options (edit_mode, edit_fieldname, initial_* values)
function open_custom_field_editor(report, base_report, edit_options = {}) {
    hns.dialogs.show_add_unbound_field(report, base_report, edit_options).then((result) => {
        if (result) {
            // console.log('Custom field saved:', result);
        }
    });
}

$.extend(hns.dialogs, {

    // ────────────────────────────────────────────────────────────────
    //  DIALOG 0 — Custom Field List (entry point)
    // ────────────────────────────────────────────────────────────────
    show_custom_field_list: async function (report, base_report) {
        let ctx;
        try {
            ctx = await hns_get_current_variant_context(base_report);
        } catch (err) {
            frappe.msgprint({ title: __('Error'), message: err.message, indicator: 'red' });
            return;
        }
        let custom_fields = (ctx.items || []).filter(it => (it.expression_editor || "").trim());
        if (!custom_fields.length) {
            open_custom_field_editor(report, base_report, { edit_mode: false });
            return;
        }
        // let list_dialog = new frappe.ui.Dialog({
        //     title: 'Custom Fields',
        //     size: 'small',
        //     fields: [{ fieldtype: 'HTML', fieldname: 'cf_list_html' }],
        //     primary_action_label: 'Add New Field',
        //     primary_action() {
        //         list_dialog.hide();
        //         open_custom_field_editor(report, base_report, { edit_mode: false });
        //     }
        // });
        // let $wrap = list_dialog.fields_dict.cf_list_html.$wrapper;
        let { dialog: list_dialog, wrapper: $wrap } = open_field_list_dialog(
            report,
            base_report,
            {
                title: 'Custom Fields',
                fieldname: 'cf_list_html',
                open_editor: open_custom_field_editor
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

        function open_edit_form(fieldname) {
            let row = custom_fields.find(it => it.fieldname === fieldname);
            if (!row) return;
            list_dialog.hide();
            open_custom_field_editor(report, base_report, {
                edit_mode: true,
                edit_fieldname: row.fieldname,
                initial_label: row.label,
                initial_field_name: row.fieldname,
                initial_column_type: row.fieldtype,
                initial_expression: row.expression_editor
            });
        }

        $wrap.find('.hns-cf-name, .hns-cf-icon-btn.edit').on('click', function () {
            open_edit_form($(this).data('fieldname'));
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
                        frappe.show_alert({ message: __('Custom field deleted'), indicator: 'green' });
                        list_dialog.hide();
                        hns.dialogs.show_custom_field_list(report, base_report);
                        if (frappe.query_report && frappe.query_report.refresh) {
                            frappe.query_report.refresh();
                        }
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
    },

    // ────────────────────────────────────────────────────────────────
    //  DIALOG 1 — Add/Edit Custom Field
    // ────────────────────────────────────────────────────────────────
    show_add_unbound_field: function (report, base_report, edit_options = {}) {
        const columns = (report && report.columns) || [];
        const edit_mode = !!edit_options.edit_mode;
        const edit_fieldname = edit_options.edit_fieldname || "";

        return new Promise((resolve) => {

            let dialog;
            let resolved = false;
            let suppress_onhide = false;

            let expression_value = edit_options.initial_expression || '';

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
                    width:             120,
                    align:             is_numeric ? "Right" : "Left",
                    options:           "",
                    show_column:       1,
                    total:             is_numeric ? 1 : 0,
                    decimal:           is_numeric ? 2 : "",
                    expression_editor: values.expression_editor
                };

                if (edit_mode && edit_fieldname) {
                    let idx = items.findIndex(it => it.fieldname === edit_fieldname);
                    idx > -1 ? (items[idx] = { ...items[idx], ...new_row }) : items.push(new_row);

                } else {
                    let match = values.col_insert_after
                        ? items.find(it => (it.label || it.fieldname) === values.col_insert_after)
                        : null;
                    let pos = match ? items.findIndex(it => it.fieldname === match.fieldname) : -1;

                    pos > -1 ? items.splice(pos + 1, 0, new_row) : items.push(new_row);
                }

                items.forEach((it, i) => { it.idx = i + 1; });
                vdoc[HNS_ADD_COL_ITEMS_FIELDNAME] = items;

                return frappe.call({
                    method: "frappe.client.save",
                    args: { doc: vdoc }
                });
            }

            async function do_save() {
                let values = dialog.get_values(true);

                if (!values.label) {
                    frappe.msgprint({ title: __('Missing Field'), message: __('Label is required.'), indicator: 'red' });
                    return false;
                }
                if (!edit_mode && !values.col_insert_after) {
                    frappe.msgprint({ title: __('Missing Field'), message: __('Insert After is required.'), indicator: 'red' });
                    return false;
                }
                if (!expression_value || !expression_value.trim()) {
                    frappe.msgprint({ title: __('Missing Expression'), message: __('Please set the Internal Expression before saving.'), indicator: 'red' });
                    return false;
                }

                let field_name = frappe.scrub(values.label);

                let payload = {
                    label:             values.label,
                    field_name:        field_name,
                    field_type:        values.field_type,
                    col_insert_after:  values.col_insert_after,
                    expression_editor: expression_value
                };

                dialog.get_primary_btn().prop('disabled', true).text(__('Saving...'));

                try {
                    let r = await save_to_hns_report_choice_details_items(payload);

                    resolved = true;
                    dialog.hide();
                    frappe.show_alert({ message: __('Field saved'), indicator: 'green' });

                    resolve({ ...payload, doc: r.message });
                    return true;

                } catch (err) {
                    dialog.get_primary_btn().prop('disabled', false).text(__('Save'));

                    let readable_msg =
                        (err && err.message) ||
                        (err && err.responseJSON && (err.responseJSON.exception || err.responseJSON._server_messages)) ||
                        (typeof err === 'string' ? err : null) ||
                        __('Unknown error — check the browser console for details.');

                    frappe.msgprint({ title: __('Save Failed'), message: readable_msg, indicator: 'red' });
                    return false;
                }
            }

            dialog = new frappe.ui.Dialog({
                title: edit_mode ? 'Edit Custom Field' : 'Custom Field',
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
                        label: 'Field Name',
                        fieldname: 'field_name',
                        fieldtype: 'Data',
                        hidden: 1,
                        default: frappe.scrub(edit_options.initial_label || '')
                    },
                    {
                        label: 'Field Type',
                        fieldname: 'field_type',
                        fieldtype: 'Select',
                        options: HNS_FIELD_TYPES.join('\n'),
                        default: edit_options.initial_column_type || 'Data',
                        onchange: () => toggle_expr_btn()
                    },
                    {
                        fieldname: "col_insert_after",
                        fieldtype: "Select",
                        label: "Insert After",
                        options: "",
                        reqd: !edit_mode,
                        hidden: edit_mode
                    },
                    {
                        label: 'Internal Expression',
                        fieldname: 'internal_expression_html',
                        fieldtype: 'HTML'
                    }
                ],
                primary_action_label: 'Save',
                async primary_action() { await do_save(); 
                frappe.query_report.refresh();
                },
                secondary_action_label: 'Cancel',
                secondary_action() { dialog.hide(); },
                onhide() 
                
                {
                    if (!resolved && !suppress_onhide) resolve(null);
                }
                
            });

           
            dialog.fields_dict.label.$input.on('input', update_field_name);

            if (!edit_mode) {
                ctx_promise.then(ctx => {
                    let options = [""].concat((ctx.items || []).map(it => it.label || it.fieldname));
                    dialog.set_df_property("col_insert_after", "options", options.join("\n"));
                }).catch(err => console.error("Failed to load Insert After options:", err));
            }

            $wrap = dialog.fields_dict.internal_expression_html.$wrapper;
            $wrap.html(`
                <div style="display:flex; gap:6px;">
                    <input type="text" class="form-control hns-expr-input" readonly
                           style="flex:1; background:#f5f5f5;" value="${frappe.utils.escape_html(expression_value)}">
                    <button type="button" class="btn btn-default btn-sm hns-expr-btn" disabled>➜</button>
                </div>
            `);

            toggle_expr_btn();

            $wrap.find('.hns-expr-btn').on('click', () => {
                if (!are_mandatory_fields_filled()) {
                    frappe.msgprint({ title: __('Missing Fields'), message: __('Please fill Label and Field Type first.'), indicator: 'orange' });
                    return;
                }

                suppress_onhide = true;
                dialog.hide();

                hns.dialogs.show_expression_editor(report, base_report, {
                    initial_expression: expression_value,
                    on_direct_save: async (expr) => {
                        expression_value = expr;
                        $wrap.find('.hns-expr-input').val(expression_value);
                        suppress_onhide = false;
                        let ok = await do_save();
                        if (!ok) dialog.show();
                    }
                }).then((expr) => {
                    if (expr === null) {
                        suppress_onhide = false;
                        dialog.show();
                    }
                });
            });

            dialog.show();
        });
    },

    // ────────────────────────────────────────────────────────────────
    //  DIALOG 2 — Expression Editor
    // ────────────────────────────────────────────────────────────────
    show_expression_editor: function (report, base_report, expr_options = {}) {
        const columns   = (report && report.columns) || [];
        const operators = expr_options.operators || HNS_DEFAULT_OPERATORS;
        const functions = expr_options.functions || HNS_DEFAULT_FUNCTIONS;
        const on_direct_save = expr_options.on_direct_save || null;

        return new Promise((resolve) => {

            let dialog;
            let resolved = false;

            dialog = new frappe.ui.Dialog({
                title: 'Expression Editor',
                size: 'Medium',
                fields: [
                    { fieldtype: 'HTML', fieldname: 'expr_editor_html' }
                ],
                primary_action_label: 'Save',
                async primary_action() {
                    let text = dialog.$wrapper.find('.hns-expr-textarea').val();

                    if (!text || !text.trim()) {
                        frappe.msgprint({
                            title: __('Expression Required'),
                            message: __('Please enter an expression before saving.'),
                            indicator: 'red'
                        });
                        return;
                    }

                    resolved = true;
                    dialog.hide();
                    frappe.query_report.refresh();

                    if (on_direct_save) {
                        await on_direct_save(text);
                    } else {
                        resolve(text);
                    }
                },
                secondary_action_label: 'Cancel',
                secondary_action() {
                    dialog.hide();
                },
                onhide() {
                    if (!resolved) resolve(null);
                }
            });

            let $wrap = dialog.fields_dict.expr_editor_html.$wrapper;
            $wrap.html(`
                <div class="hns-expr-root">
                    <textarea class="hns-expr-textarea form-control"
                        style="width:100%; height:130px; margin-bottom:10px; font-family:monospace; resize:vertical;"
                        placeholder="Drag items from below, or type your expression here..."
                    >${frappe.utils.escape_html(expr_options.initial_expression || '')}</textarea>

                    <div style="display:flex; gap:10px; height:260px;">
                        <div class="hns-expr-categories" style="width:150px; border:1px solid #d1d8dd; border-radius:4px; overflow-y:auto;"></div>
                        <div class="hns-expr-items" style="flex:1; border:1px solid #d1d8dd; border-radius:4px; overflow-y:auto; padding:6px;">
                            <div class="hns-expr-items-search" style="margin-bottom:6px;"></div>
                            <div class="hns-expr-items-list"></div>
                        </div>
                    </div>
                </div>
            `);

            let $textarea  = $wrap.find('.hns-expr-textarea');
            let $categories = $wrap.find('.hns-expr-categories');
            let $itemsList   = $wrap.find('.hns-expr-items-list');
            let $itemsSearch = $wrap.find('.hns-expr-items-search');

            function insert_at_cursor(text) {
                let el = $textarea.get(0);
                let start = el.selectionStart, end = el.selectionEnd;
                let val = el.value;
                el.value = val.slice(0, start) + text + val.slice(end);
                el.focus();
                el.selectionStart = el.selectionEnd = start + text.length;
            }

            function render_items(items, on_pick_value) {
                $itemsSearch.html(`<input type="text" class="form-control input-sm hns-expr-search" placeholder="Search...">`);
                $itemsList.empty();

                function draw(filter) {
                    $itemsList.empty();
                    items
                        .filter(i => !filter || i.toLowerCase().includes(filter.toLowerCase()))
                        .forEach(i => {
                            $(`<div class="hns-expr-item" draggable="true"
                                    style="padding:4px 6px; cursor:grab; border-radius:3px;">${frappe.utils.escape_html(i)}</div>`)
                                .on('dragstart', (e) => {
                                    e.originalEvent.dataTransfer.setData('text/plain', on_pick_value ? on_pick_value(i) : i);
                                })
                                .on('dblclick', () => insert_at_cursor(on_pick_value ? on_pick_value(i) : i))
                                .on('mouseenter', function () { $(this).css('background', '#f0f4f7'); })
                                .on('mouseleave', function () { $(this).css('background', ''); })
                                .appendTo($itemsList);
                        });
                }
                draw('');
                $itemsSearch.find('.hns-expr-search').on('keyup', function () { draw($(this).val()); });
            }

            function render_categories() {
                $categories.empty();

                let cats = [
                    { label: 'Columns',   action: () => render_items(columns.map(c => c.label || c.fieldname), (val) => {
                            let col = columns.find(c => (c.label || c.fieldname) === val);
                            return (col ? col.fieldname : val);
                        })
                    },
                    { label: 'Operators', action: () => render_items(operators) },
                ];

                cats.forEach(c => {
                    $(`<div class="hns-expr-cat" style="padding:6px 8px; cursor:pointer;">${c.label}</div>`)
                        .on('click', function () {
                            $categories.find('.hns-expr-cat').css('background', '');
                            $(this).css('background', '#e8f0fe');
                            c.action();
                        })
                        .appendTo($categories);
                });

                let $fnRow = $(`<div class="hns-expr-cat" style="padding:6px 8px; cursor:pointer;">Functions ▾</div>`)
                    .appendTo($categories);
                let $fnSub = $(`<div class="hns-expr-fn-sub" style="display:none; padding-left:14px;"></div>`)
                    .appendTo($categories);

                Object.keys(functions).forEach(group => {
                    $(`<div class="hns-expr-cat" style="padding:4px 8px; cursor:pointer; font-size:12px; color:#555;">${group}</div>`)
                        .on('click', function (e) {
                            e.stopPropagation();
                            $categories.find('.hns-expr-cat').css('background', '');
                            $(this).css('background', '#e8f0fe');
                            render_items(functions[group]);
                        })
                        .appendTo($fnSub);
                });

                $fnRow.on('click', () => $fnSub.slideToggle(100));
            }

            $textarea.on('dragover', (e) => e.preventDefault());
            $textarea.on('drop', (e) => {
                e.preventDefault();
                let text = e.originalEvent.dataTransfer.getData('text/plain');
                insert_at_cursor(text);
            });

            render_categories();
            dialog.show();
        });
    }
}
);

window.show_custom_field_list = hns.dialogs.show_custom_field_list;