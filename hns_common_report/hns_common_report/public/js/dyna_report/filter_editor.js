async function open_filter_editor(base_report) {
    let report = frappe.query_report;

    let choice = report.get_filter_value(base_report);
    let report_name = report.report_name;

    let records = await frappe.db.get_value(
        "Hns Report Choice Details",
        {
            variant: choice,
            report_name: report_name
        },
        ["name"]
    );
    let saved_preset_filters = "";

    let doc = null

    if (records.message) {

        doc = await frappe.db.get_doc(
            "Hns Report Choice Details",
            records.message.name
        );

        saved_preset_filters = doc.preset_filters || "";
    }
    
    let parsed_filters =
    parse_preset_filters(saved_preset_filters);
    
    // Get available fields
    let fields = (report.columns || [])
        .filter(col => col.fieldname)
        .map(col => ({
            fieldname: col.fieldname,
            label: col.label || col.fieldname,
            fieldtype: col.fieldtype || "Data"
        }));

    let d = new frappe.ui.Dialog({
        title: __("Filter Editor"),
        size: "large",

        fields: [
            {
                fieldname: "filter_editor",
                fieldtype: "HTML"
            }
        ],

        primary_action_label: __("Apply"),

        primary_action: async function () {

            let wrapper =
                d.fields_dict
                    .filter_editor
                    .$wrapper;

            let filters = [];

            wrapper
                .find(".filter-row")
                .each(function () {

                    let row = $(this);

                    let fieldname =
                        row.find(".filter-field").val();

                    let operator =
                        row.find(".filter-operator").val();

                    let value =
                        row.find(".filter-value").val();

                    // if (fieldname && operator) {

                        filters.push({
                            fieldname: fieldname,
                            operator: operator,
                            value: value
                        });
                    // }
                });

            let success = await apply_filter_editor_filters(
                report,
                filters,
                base_report,
                wrapper,
                doc
            );
            
            if (!success) {
                return;
            }
            frappe.query_report.refresh();
            d.hide();
        }
    });

    d.show();

    let html = `
        <style>
            #filter-editor-dialog {

                --primary: #3b82f6;
                --primary-dark: #2563eb;

                --bg: #f1f8ff;
                --panel-bg: #ffffff;
                --header-bg: #f8fafc;

                --border: #d9e0e7;
                --border-light: #e5e7eb;
                --border-hover: #cbd5e1;

                --text: #374151;
                --text-muted: #6b7280;
                --text-light: #ffffff;

                --input-bg: #ffffff;
                --menu-bg: #ffffff;

                --hover: #f3f4f6;
                --active: #eff6ff;

                --active-text: #2563eb;

                --button-bg: #eff6ff;
                --button-border: #bfdbfe;
                --button-hover: #dbeafe;

                --danger: #ef4444;
                --danger-bg: #fef2f2;
                --danger-border: #fecaca;

                --shadow:
                    0 1px 3px rgba(0, 0, 0, 0.04);

                --menu-shadow:
                    0 8px 20px rgba(0, 0, 0, 0.10),
                    0 2px 5px rgba(0, 0, 0, 0.05);
            }

            [data-theme="dark"] #filter-editor-dialog,
            body.dark #filter-editor-dialog,
            body[data-theme="dark"] #filter-editor-dialog {

                --primary: #60a5fa;
                --primary-dark: #3b82f6;

                --bg: #1b1d22;
                --panel-bg: #20242b;
                --header-bg: #262b33;

                --border: #434b57;
                --border-light: #3b424d;
                --border-hover: #596474;

                --text: #eceff4;
                --text-muted: #9ca3af;
                --text-light: #ffffff;

                --input-bg: #2a2f38;
                --menu-bg: #252a32;

                --hover: #303640;
                --active: #263d5d;

                --active-text: #60a5fa;

                --button-bg: #263d5d;
                --button-border: #3b82f6;
                --button-hover: #304f78;

                --danger: #f87171;
                --danger-bg: #42272b;
                --danger-border: #7f343d;

                --shadow:
                    0 1px 3px rgba(0, 0, 0, 0.30);

                --menu-shadow:
                    0 8px 20px rgba(0, 0, 0, 0.40),
                    0 2px 5px rgba(0, 0, 0, 0.25);
            }

            .filter-editor {
                padding: 4px;

                background: var(--bg);

                min-height: 230px;

                color: var(--text);

                border-radius: 8px;
            }

            .filter-group {
                background: var(--panel-bg);

                border: 1px solid var(--border);

                border-radius: 8px;

                overflow: visible;

                box-shadow: var(--shadow);
            }

            .filter-group-header {
                position: relative;

                display: flex;
                align-items: center;

                min-height: 48px;

                padding: 8px 12px;

                background: var(--header-bg);

                border-bottom: 1px solid var(--border-light);

                border-radius: 8px 8px 0 0;
            }

            .condition-label {
                margin-left: 8px;

                color: #6b7280;

                font-size: 12px;
                font-weight: 500;
            }

            .condition-badge {
                display: inline-flex;

                align-items: center;
                gap: 7px;

                min-width: 64px;
                height: 30px;

                padding: 0 10px;

                background: var(--button-bg);

                color: var(--active-text);

                border: 1px solid var(--button-border);

                border-radius: 6px;

                font-size: 12px;
                font-weight: 600;

                cursor: pointer;

                transition: all 0.15s ease;
            }

            .condition-badge:hover {
                background: var(--button-hover);

                border-color: var(--primary);
            }

            .condition-badge:focus {
                outline: none;

                box-shadow:
                    0 0 0 2px rgba(59, 130, 246, 0.15);
            }

            .condition-arrow {
                margin-left: auto;

                font-size: 10px;

                opacity: 0.65;
            }

            .condition-menu {
                display: none;

                position: absolute;

                top: 43px;
                left: 12px;

                width: 165px;

                padding: 5px;

                background: var(--menu-bg);

                border: 1px solid var(--border);

                border-radius: 7px;

                box-shadow: var(--menu-shadow);

                z-index: 1000;
            }

            .condition-menu.open {
                display: block;
            }

            .condition-option {
                display: flex;

                align-items: center;

                gap: 9px;

                padding: 8px 9px;

                border-radius: 5px;

                color: var(--text);

                font-size: 13px;

                cursor: pointer;

                transition: background 0.12s ease;
            }

            .condition-option:hover {
                background: var(--hover);
            }

            .condition-option.selected {
                background: var(--active);

                color: var(--active-text);

                font-weight: 600;
            }

            .condition-icon {
                position: relative;

                width: 16px;
                height: 16px;

                flex-shrink: 0;
            }

            .condition-icon::before,
            .condition-icon::after {
                content: "";

                position: absolute;

                width: 8px;
                height: 8px;

                top: 4px;

                border-radius: 50%;
            }

            .and-icon::before {
                left: 0;
                background: #10b981;
            }

            .and-icon::after {
                right: 0;
                background: #10b981;
            }

            .or-icon::before {
                left: 0;
                background: #3b82f6;
            }

            .or-icon::after {
                right: 0;
                background: #3b82f6;
            }

            .not-and-icon::before {
                left: 0;
                background: #f59e0b;
            }

            .not-and-icon::after {
                right: 0;
                background: #f59e0b;
            }

            .not-or-icon::before {
                left: 0;
                background: #ef4444;
            }

            .not-or-icon::after {
                right: 0;
                background: #ef4444;
            }

            .filter-rows {
                padding: 14px;
                min-height: 65px;
            }

            .filter-row {
                display: flex;

                align-items: center;

                gap: 7px;

                padding: 8px;

                margin-bottom: 8px;

                background: var(--panel-bg);

                border: 1px solid var(--border-light);

                border-radius: 7px;

                box-shadow: var(--shadow);

                transition:
                    border-color 0.15s ease,
                    box-shadow 0.15s ease;
            }

            .filter-row:hover {
                border-color: var(--border-hover);

                box-shadow:
                    0 2px 5px rgba(0, 0, 0, 0.04);
            }

            .filter-row .remove-filter {
                display: flex;

                align-items: center;
                justify-content: center;

                width: 32px;
                height: 32px;

                padding: 0;

                color: var(--text-muted);

                background: var(--input-bg);

                border: 1px solid var(--border-light);

                border-radius: 5px;

                transition: all 0.15s ease;
            }

            .filter-row .remove-filter:hover {
                color: var(--danger);

                background: var(--danger-bg);

                border-color: var(--danger-border);
            }

            .filter-actions {
                padding: 0 14px 14px;
            }

            .add-filter {
                display: inline-flex;

                align-items: center;

                gap: 6px;

                height: 32px;

                padding: 0 12px;

                color: var(--active-text);

                background: var(--button-bg);

                border: 1px solid var(--button-border);

                border-radius: 5px;

                font-size: 12px;

                font-weight: 600;

                transition: all 0.15s ease;
            }

            .add-filter:hover {
                color: var(--primary-dark);

                background: var(--button-hover);

                border-color: var(--primary);
            }

            .filter-empty {
                display: flex;
                align-items: center;
                justify-content: center;

                min-height: 55px;

                color: #9ca3af;

                font-size: 12px;
            }

            .filter-connector {
                display: flex;
                align-items: center;
                justify-content: center;

                height: 18px;

                color: #9ca3af;

                font-size: 10px;
                font-weight: 600;
            }

            @media (max-width: 700px) {

                .filter-row {
                    flex-wrap: wrap;
                }

                .filter-row .filter-field,
                .filter-row .filter-operator,
                .filter-row .filter-value {
                    width: 100%;
                    min-width: 100%;
                }

            }

        </style>


        <div class="filter-editor" id="filter-editor-dialog">

            <div class="filter-group">

                <!-- Group Header -->
                <div class="filter-group-header">

                    <button
                        type="button"
                        class="condition-badge condition-toggle">

                        <span class="condition-text">
                            ${__("And")}
                        </span>

                        <span class="condition-arrow">
                            <i class="fa fa-chevron-down"></i>
                        </span>

                    </button>

                    <!-- Condition Dropdown -->
                    <div class="condition-menu">

                        <div
                            class="condition-option selected"
                            data-condition="And">
                            <span>${__("And")}</span>

                        </div>


                        <div
                            class="condition-option"
                            data-condition="Or">
                            <span>${__("Or")}</span>

                        </div>


                        <div
                            class="condition-option"
                            data-condition="Not And">
                            <span>${__("Not And")}</span>

                        </div>


                        <div
                            class="condition-option"
                            data-condition="Not Or">
                            <span>${__("Not Or")}</span>

                        </div>

                    </div>

                </div>


                <!-- Filter Rows -->
                <div class="filter-rows">

                </div>


                <!-- Actions -->
                <div class="filter-actions">

                    <button
                        type="button"
                        class="btn btn-sm add-filter">

                        <i class="fa fa-plus"></i>

                        ${__("Add Filter")}

                    </button>

                </div>

            </div>

        </div>
    `;

    let wrapper =
        d.fields_dict
            .filter_editor
            .$wrapper;

    wrapper.html(html);

    let header =
        wrapper.find(".filter-group-header");

    let condition =
        parsed_filters.condition || "And";

    // Store condition
    header.data(
        "condition",
        condition
    );

    // Set text
    header
        .find(".condition-text")
        .text(condition);

    // Set icon
    let icon_class = "condition-icon and-icon";

    if (condition === "Or") {
        icon_class = "condition-icon or-icon";
    }
    else if (condition === "Not And") {
        icon_class = "condition-icon not-and-icon";
    }
    else if (condition === "Not Or") {
        icon_class = "condition-icon not-or-icon";
    }

    header
        .find(".condition-toggle .condition-icon")
        .attr(
            "class",
            icon_class
        );

    if (parsed_filters.filters.length) {
        
        parsed_filters.filters.forEach(filter => {
            add_filter_row(
                wrapper,
                fields,
                filter
            );

        });

    } else {

        add_filter_row(
            wrapper,
            fields
        );
    }

    wrapper.on(
        "click",
        ".add-filter",
        function () {

            add_filter_row(
                wrapper,
                fields
            );

        }
    );

    wrapper.on(
        "click",
        ".remove-filter",
        function () {

            $(this)
                .closest(".filter-row")
                .remove();

        }
    );

    // wrapper.html(html);

    // Open / close condition menu
    wrapper.on("click", ".condition-toggle", function (e) {

        e.stopPropagation();

        let menu = $(this)
            .closest(".filter-group-header")
            .find(".condition-menu");

        menu.toggleClass("open");
    });


    wrapper.on("click", ".condition-option", function (e) {
        e.stopPropagation();
        let option = $(this);

        let condition = option.data("condition");

        let header = option.closest(".filter-group-header");

        let toggle = header.find(".condition-toggle");

        // Change text
        toggle.find(".condition-text")
            .text(condition);

        // Change icon
        let icon = option
            .find(".condition-icon")
            .attr("class");

        toggle.find(".condition-icon")
            .attr("class", icon);

        // Store selected condition
        header.data("condition", condition);

        // Close menu
        header.find(".condition-menu")
            .removeClass("open");
    });

    $(document).on("click.filter-editor", function () {
        wrapper.find(".condition-menu")
            .removeClass("open");
    });
}

function add_filter_row(
    wrapper,
    fields,
    existing_filter = null
) {

    let selected_operator =
        existing_filter?.operator || "=";

    let row = $(`
        <div class="filter-row">

            <!-- Field -->
            <input
                type="text"
                class="filter-field form-control"
                value="${frappe.utils.escape_html(
                    existing_filter?.fieldname || ""
                )}"
                placeholder="${__("Enter field name")}"
            />

            <!-- Operator -->
            <select class="filter-operator form-control">

                <option value="="
                    ${selected_operator === "=" ? "selected" : ""}>
                    Equals
                </option>

                <option value="!="
                    ${selected_operator === "!=" ? "selected" : ""}>
                    Does not equal
                </option>

                <option value=">"
                    ${selected_operator === ">" ? "selected" : ""}>
                    Is greater than
                </option>

                <option value=">="
                    ${selected_operator === ">=" ? "selected" : ""}>
                    Is greater than or equal to
                </option>

                <option value="<"
                    ${selected_operator === "<" ? "selected" : ""}>
                    Is less than
                </option>

                <option value="<="
                    ${selected_operator === "<=" ? "selected" : ""}>
                    Is less than or equal to
                </option>

                <option value="between"
                    ${selected_operator === "between" ? "selected" : ""}>
                    Is between
                </option>

                <option value="not between"
                    ${selected_operator === "not between" ? "selected" : ""}>
                    Is not between
                </option>

                <option value="like"
                    ${selected_operator === "like" ? "selected" : ""}>
                    Contains
                </option>

                <option value="not like"
                    ${selected_operator === "not like" ? "selected" : ""}>
                    Does not contain
                </option>

                <option value="begins with"
                    ${selected_operator === "begins with" ? "selected" : ""}>
                    Begins with
                </option>

                <option value="ends with"
                    ${selected_operator === "ends with" ? "selected" : ""}>
                    Ends with
                </option>

                <option value="in"
                    ${selected_operator === "in" ? "selected" : ""}>
                    Is any of
                </option>

            </select>

            <!-- Value -->
            <input
                type="text"
                class="filter-value form-control"
                value="${frappe.utils.escape_html(
                    existing_filter?.value || ""
                )}"
                placeholder="${__("Enter a value")}"
            />

            <!-- Remove -->
            <button
                type="button"
                class="remove-filter btn btn-default">

                <i class="fa fa-times"></i>

            </button>

        </div>
    `);

    wrapper
        .find(".filter-rows")
        .append(row);
}

async function apply_filter_editor_filters(report, filters, base_report, wrapper, doc) {
    if (!filters) {
        filters = [];
    }

    let sql_conditions = [];

    for (let i = 0; i < filters.length; i++) {
        let filter = filters[i];

        // Validate field
        if (!filter.fieldname) {
            frappe.msgprint(
                __("Row {0}: Please select a field in filter.", [i + 1])
            );
            return false;
        }

        // Validate operator
        if (!filter.operator) {
            frappe.msgprint(
                __("Row {0}: Please select an operator in filter.", [i + 1])
            );
            return false;
        }

        // Validate value
        if (
            filter.value === undefined ||
            filter.value === null ||
            String(filter.value).trim() === ""
        ) {
            frappe.msgprint(
                __("Row {0}: Please enter a value in filter.", [i + 1])
            );
            return false;
        }

        let fieldname = filter.fieldname;
        let operator = filter.operator;
        let value = filter.value;

        function escape_sql(value) {
            return String(value).replace(/'/g, "''");
        }

        let sql_condition = "";

        // BETWEEN / NOT BETWEEN validation
        if (
            operator === "between" ||
            operator === "not between"
        ) {
            let values = String(value)
                .split(",")
                .map(v => v.trim());

            if (
                values.length < 2 ||
                !values[0] ||
                !values[1]
            ) {
                frappe.msgprint(
                    __(
                        "Row {1}: Please enter both values for '{0}' in filter.",
                        [operator, i + 1]
                    )
                );
                return false;
            }

            if (operator === "between") {
                sql_condition =
                    `${fieldname} BETWEEN '${escape_sql(values[0])}' AND '${escape_sql(values[1])}'`;
            } else {
                sql_condition =
                    `${fieldname} NOT BETWEEN '${escape_sql(values[0])}' AND '${escape_sql(values[1])}'`;
            }
        }

        else if (operator === "=") {
            sql_condition =
                `${fieldname} = '${escape_sql(value)}'`;
        }

        else if (operator === "!=") {
            sql_condition =
                `${fieldname} != '${escape_sql(value)}'`;
        }

        else if (operator === ">") {
            sql_condition =
                `${fieldname} > '${escape_sql(value)}'`;
        }

        else if (operator === ">=") {
            sql_condition =
                `${fieldname} >= '${escape_sql(value)}'`;
        }

        else if (operator === "<") {
            sql_condition =
                `${fieldname} < '${escape_sql(value)}'`;
        }

        else if (operator === "<=") {
            sql_condition =
                `${fieldname} <= '${escape_sql(value)}'`;
        }

        else if (operator === "like") {
            sql_condition =
                `${fieldname} LIKE '%${escape_sql(value)}%'`;
        }

        else if (operator === "not like") {
            sql_condition =
                `${fieldname} NOT LIKE '%${escape_sql(value)}%'`;
        }

        else if (operator === "begins with") {
            sql_condition =
                `${fieldname} LIKE '${escape_sql(value)}%'`;
        }

        else if (operator === "ends with") {
            sql_condition =
                `${fieldname} LIKE '%${escape_sql(value)}'`;
        }

        else if (operator === "in") {
            let values = String(value)
                .split(",")
                .map(v => v.trim())
                .filter(Boolean);

            let sql_values = values
                .map(v => `'${escape_sql(v)}'`)
                .join(", ");

            sql_condition =
                `${fieldname} IN (${sql_values})`;
        }

        if (sql_condition) {
            sql_conditions.push(sql_condition);
        }
    }

    let condition =
    wrapper
        .find(".filter-group-header")
        .data("condition");

    let preset_filters = "";
    
    if (sql_conditions.length === 0) {
        preset_filters = "";
    }

    else if (condition === "And") {
        preset_filters =
            "and " + sql_conditions.join(" and ");
    }

    else if (condition === "Or") {
        preset_filters =
            "or " + sql_conditions.join(" or ");
    }

    else if (condition === "Not And") {

        if (sql_conditions.length === 1) {
            preset_filters =
                "not " + sql_conditions[0];
        } else {
            preset_filters =
                `not (${sql_conditions.join(" and ")})`;
        }
    }

    else if (condition === "Not Or") {

        if (sql_conditions.length === 1) {
            preset_filters =
                "not " + sql_conditions[0];
        } else {
            preset_filters =
                `not (${sql_conditions.join(" or ")})`;
        }
    }

    doc.preset_filters = preset_filters;

    await frappe.call({
        method: "frappe.client.save",
        args: {
            doc: doc
        }
    });

    // Update the current report state
    report._preset_filters = preset_filters;

    // Refresh report
    frappe.query_report.refresh()

    frappe.show_alert({
        message: sql_conditions.length
            ? __("Filters updated successfully...!!!")
            : __("All filters removed successfully."),
        indicator: "blue"
    }, 5);
    return true
}

function parse_preset_filters(preset_filters) {
    if (!preset_filters) {
        return {
            condition: "And",
            filters: []
        };
    }

    let sql = preset_filters.trim();
    let condition = "And";

    // Get condition
    if (/^and\s+/i.test(sql)) {
        condition = "And";
        sql = sql.replace(/^and\s+/i, "");
    }
    else if (/^or\s+/i.test(sql)) {
        condition = "Or";
        sql = sql.replace(/^or\s+/i, "");
    }
    else if (/^not\s*\(/i.test(sql)) {
        condition = "Not And";
        sql = sql
            .replace(/^not\s*\(/i, "")
            .replace(/\)\s*$/i, "");
    }

    // Split by AND / OR without splitting inside quotes
    let connector =
        condition === "Or" ? "or" : "and";

    let parts = [];
    let current = "";
    let in_quotes = false;

    for (let i = 0; i < sql.length; i++) {

        let char = sql[i];

        if (char === "'") {

            // SQL escaped quote ''
            if (
                in_quotes &&
                sql[i + 1] === "'"
            ) {
                current += "''";
                i++;
                continue;
            }

            in_quotes = !in_quotes;
            current += char;
            continue;
        }

        if (!in_quotes) {

            let remaining = sql.substring(i);

            let regex = new RegExp(
                "^\\s+" + connector + "\\s+",
                "i"
            );

            let match = remaining.match(regex);

            if (match) {
                parts.push(current.trim());
                current = "";

                i += match[0].length - 1;
                continue;
            }
        }

        current += char;
    }

    if (current.trim()) {
        parts.push(current.trim());
    }

    let filters = [];

    parts.forEach(part => {

        let match = part.match(
            /^(.+?)\s+(not\s+between|between|not\s+like|like|begins\s+with|ends\s+with|!=|>=|<=|=|>|<|in)\s+(.+)$/i
        );

        if (!match) {
            console.warn(
                "Could not parse:",
                part
            );
            return;
        }

        let fieldname = match[1]
            .trim()
            .replace(/^not\s+/i, "");

        // let fieldname = match[1]

        let operator = match[2]
            .trim()
            .toLowerCase();

        let value = match[3].trim();

        // Remove quotes
        if (
            value.startsWith("'") &&
            value.endsWith("'")
        ) {
            value = value.substring(
                1,
                value.length - 1
            );

            value = value.replace(/''/g, "'");
        }

        // IN
        if (operator === "in") {

            value = value
                .replace(/^\(/, "")
                .replace(/\)$/, "")
                .split(",")
                .map(v => {
                    v = v.trim();

                    if (
                        v.startsWith("'") &&
                        v.endsWith("'")
                    ) {
                        v = v.substring(
                            1,
                            v.length - 1
                        );
                    }

                    return v.replace(/''/g, "'");
                })
                .join(", ");
        }

        // BETWEEN
        if (
            operator === "between" ||
            operator === "not between"
        ) {

            let between_match = value.match(
                /^'(.*?)'\s+and\s+'(.*?)'$/i
            );

            if (between_match) {
                value =
                    `${between_match[1]}, ${between_match[2]}`;
            }
        }

        filters.push({
            fieldname: fieldname,
            operator: operator,
            value: value
        });
    });

    return {
        condition: condition,
        filters: filters
    };
}

window.open_filter_editor = open_filter_editor