async function standard_clone(){
    // console.log("line 2",report)
    let report = frappe.query_report
    let report_name = report.report_doc.report_name
    let filters = await fetch_report_filters(report)
    let columns = report.columns

    let additional_filters = [];
    let additional_columns = [];

    let dialog = new frappe.ui.Dialog({
        title: "Clone Report",

        fields: [
            {
                label: 'Report Name',
                fieldname: 'report_name',
                fieldtype: 'Data',
                reqd: 1
            },
            {
                fieldtype: 'HTML',
                fieldname: 'tabs_html'
            }
        ],

        primary_action_label: 'Save',

        async primary_action(values) {

            if (!values.report_name) {
                frappe.msgprint(__('Please enter Report Name'));
                return;
            }
            
            const report_exists = await frappe.db.exists("Report", values.report_name);

            if (report_exists) {
                frappe.msgprint({
                    title: __('Report Already Exists'),
                    message: __('A report with the name "{0}" already exists. Please enter a different Report Name.', [
                        values.report_name
                    ]),
                    indicator: 'red'
                });
                return;
            }

            // SELECT FILTERS
            let selected_indexes = [];

            dialog.$wrapper
                .find(".clone-report-filter:checked")
                .each(function () {
                    selected_indexes.push(
                        parseInt($(this).attr("data-index"))
                    );
                });

            let selected_filters = selected_indexes.map(index => {
                return filters[index];
            });
            
            // SELECT COLUMNS
            let selected_column_indexes = [];

            dialog.$wrapper
                .find(".clone-report-column:checked")
                .each(function () {
                    selected_column_indexes.push(
                        parseInt($(this).attr("data-index"))
                    );
                });

            let selected_columns = selected_column_indexes.map(index => {
                return columns[index];
            });

            let selected_filter_label = filter_field.get_value();
            let selected_filter_fieldname = filter_map[selected_filter_label];

            try {

                let javascript = build_report_javascript(
                    values.report_name,
                    selected_filters,
                    additional_filters,
                    selected_filter_fieldname
                );

                let report_script = build_report_script(
                    values.report_name,
                    report_name,
                    selected_filters,
                    additional_filters,
                    selected_columns,
                    additional_columns,
                    selected_filter_fieldname
                );

                frappe.new_doc("Report", {
                    report_name: values.report_name,
                    ref_doctype: report.report_doc.ref_doctype,
                    report_type: report.report_doc.report_type,
                    is_standard: "No",
                    javascript: javascript,
                    report_script: report_script
                });

            } catch (error) {

                console.error(error);

                frappe.msgprint({
                    title: __('Error'),
                    message: error.message || error,
                    indicator: 'red'
                });
            }
        },

        secondary_action_label: 'Cancel',

        secondary_action() {
            dialog.hide();
        }
    });

    dialog.set_value("report_name",report_name);

    let tabs_html = `
        <style>
        .clone-report-tab-header {
            display: flex;
            align-items: center;
            gap: 30px;
            border-bottom: 1px solid #d1d8dd;
            margin: 0 -15px;
            padding: 0 15px;
        }

        .clone-report-tab {
            position: relative;
            padding: 12px 0 11px;
            font-size: 14px;
            color: #5e6062;
            cursor: pointer;
            white-space: nowrap;
        }

        .clone-report-tab:hover {
            color: var(--text-color);
        }

        .clone-report-tab.active {
            color: var(--text-color);
        }

        .clone-report-tab.active::after {
            content: "";

            position: absolute;
            left: 0;
            right: 0;
            bottom: -1px;

            height: 1px;
            background: var(--text-color);
        }

        .clone-report-tab-content {
            padding-top: 15px;
        }

        .clone-report-tab-pane {
            display: none;
        }

        .clone-report-tab-pane.active {
            display: block;
        }
        </style>
        <div class="clone-report-tabs">

            <div class="clone-report-tab-header">

                <div class="clone-report-tab active"
                    data-tab="select-filters">
                    Select Filters
                </div>

                <div class="clone-report-tab"
                    data-tab="additional-columns">
                    Additional Columns
                </div>

                <div class="clone-report-tab"
                    data-tab="additional-filters">
                    Additional Filters
                </div>

                <div class="clone-report-tab"
                    data-tab="select-columns">
                    Select Columns
                </div>

            </div>

            <div class="clone-report-tab-content">

                <div class="clone-report-tab-pane active"
                    data-tab-content="select-filters">
                    <div class="select-filters-container"></div>
                </div>

                <div class="clone-report-tab-pane"
                    data-tab-content="additional-filters">
                    <div class="additional-filters-container"></div>
                </div>

                <div class="clone-report-tab-pane"
                    data-tab-content="select-columns">
                    <div class="select-columns-container"></div>
                </div>

                <div class="clone-report-tab-pane"
                    data-tab-content="additional-columns">
                    <div class="additional-columns-container"></div>
                </div>

            </div>

        </div>
    `;

    dialog.fields_dict.tabs_html.$wrapper.html(tabs_html);

    dialog.$wrapper.on("click", ".clone-report-tab", function () {

        const tab = $(this).attr("data-tab");

        // Activate tab
        dialog.$wrapper
            .find(".clone-report-tab")
            .removeClass("active");

        $(this).addClass("active");

        // Activate content
        dialog.$wrapper
            .find(".clone-report-tab-pane")
            .removeClass("active");

        dialog.$wrapper
            .find(`[data-tab-content="${tab}"]`)
            .addClass("active");
    });

    let filter_html = `
    <style>

        .clone-filter-container {
            border: 1px solid var(--border-color);
            border-radius: 8px;
            overflow: hidden;
            color: black;
        }

        /* Header */
        .clone-filter-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 12px 12px;
            background: var(--subtle-fg);
        }

        .clone-select-all {
            display: flex;
            align-items: center;
            gap: 8px;
            margin: 0;
            line-height: 1;
            cursor: pointer;
            color: var(--text-color);
        }

        .clone-select-all input {
            margin: 0;
        }

        .clone-filter-title {
            font-weight: 600;
            font-size: 13px;
            text-transform: uppercase;
            letter-spacing: 0.3px;
        }

        .clone-filter-count {
            font-size: 12px;
            color: var(--text-muted);
        }

        /* Search */
        .clone-filter-search {
            padding: 8px 10px;
            border-bottom: 1px solid var(--border-color);
        }

        .clone-filter-search-input {
            height: 32px;
            font-size: 13px;
        }

        /* Filter list */
        .clone-filter-list {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 2px 10px;

            max-height: 250px;
            overflow-y: auto;

            padding: 8px 10px;
        }

        /* Individual filter */
        .clone-filter-item {
            display: flex;
            align-items: center;
            gap: 8px;

            padding: 3px 5px;
            margin: 0;

            font-size: 13px;
            cursor: pointer;
            border-radius: 5px;

            color: var(--text-color);
        }

        .clone-filter-item:hover {
            background: var(--control-bg);
        }

        .clone-filter-item input {
            margin: 0;
            flex-shrink: 0;
        }

        /* Scrollbar */
        .clone-filter-list::-webkit-scrollbar {
            width: 6px;
        }

        .clone-filter-list::-webkit-scrollbar-thumb {
            background: var(--border-color);
            border-radius: 10px;
        }

        /* Responsive */
        @media (max-width: 700px) {
            .clone-filter-list {
                grid-template-columns: repeat(2, 1fr);
            }
        }

        </style>

        <div class="clone-filter-link-field">
            <div class="clone-filter-link-control"></div>
        </div>

        <div class="clone-filter-container">

            <!-- Header -->
            <div class="clone-filter-header">
                <label class="clone-select-all">
                    <span>Select Filters</span>

                    <input
                        type="checkbox"
                        id="clone-select-all-filters"
                        checked
                    >
                </label>
            </div>

            

            <!-- Filter List -->
            <div class="clone-filter-list">
                ${filters.map((filter, index) => {
                    return `
                        <label
                            class="clone-filter-item"
                            data-label="${frappe.utils.escape_html(
                                filter.label || filter.fieldname
                            ).toLowerCase()}"
                        >
                            <input
                                type="checkbox"
                                class="clone-report-filter"
                                data-index="${index}"
                                checked
                            >

                            <span>
                                ${frappe.utils.escape_html(
                                    filter.label || filter.fieldname
                                )}
                            </span>
                        </label>
                    `;
                }).join("")}
            </div>

        </div>
    `;
    dialog.$wrapper.find(".select-filters-container").html(filter_html);

    // let autocomplete_filters = filters
    // .filter(filter =>
    //     (filter.fieldtype || "").toLowerCase() === "autocomplete"
    // )
    // .map(filter => ({
    //     label: filter.label || filter.fieldname,
    //     value: filter.fieldname
    // }));

    let autocomplete_filters = filters
        .filter(filter =>
            (filter.fieldtype || "").toLowerCase() === "autocomplete"
        );

    let filter_map = {};

    autocomplete_filters.forEach(filter => {
        filter_map[filter.label || filter.fieldname] = filter.fieldname;
    });

    let filter_field = frappe.ui.form.make_control({
        parent: dialog.$wrapper.find(".clone-filter-link-control"),
        df: {
            label: __("Select Report Choice Filter"),
            fieldname: "filter",
            fieldtype: "Select",
            options: autocomplete_filters
                .map(filter => filter.label || filter.fieldname)
                .join("\n"),
            placeholder: __("Select Filter")
        },
        render_input: true
    });

    
    dialog.$wrapper
    .on("change", ".select-filters-container #clone-select-all-filters", function () {
        const checked = $(this).is(":checked");

        dialog.$wrapper
            .find(".select-filters-container .clone-report-filter")
            .prop("checked", checked);
    });

    let additional_filter_html = `
        <style>
            .clone-additional-filter-container {
                border: 1px solid var(--border-color);
                border-radius: 8px;
                overflow: hidden;
                margin-top: 12px;
            }

            .clone-additional-filter-header {
                display: flex;
                align-items: center;
                justify-content: space-between;
                padding: 7px 12px;
                background: var(--subtle-fg);
            }

            .clone-additional-filter-title {
                font-weight: 600;
                font-size: 13px;
                text-transform: uppercase;
                letter-spacing: 0.3px;
            }

            .clone-add-filter-btn {
                border: none;
                background: transparent;
                color: var(--text-color);
                font-weight: 600;
                font-size: 12px;
                cursor: pointer;
            }

            .clone-add-filter-btn:hover {
                color: var(--primary);
            }

            .additional-filter-list {
                padding: 10px;
                height: 130px;
                overflow-y: auto;
            }

            .additional-filter-row {
                display: grid;
                grid-template-columns: 1fr 1fr 1fr 55px;
                gap: 8px;
                margin-bottom: 8px;
                align-items: center;
            }

            .additional-filter-actions {
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 8px;
            }

            .additional-filter-edit,
            .additional-filter-delete {
                cursor: pointer;
                text-align: center;
                font-size: 17px;
            }

            .additional-filter-edit {
                cursor: pointer;
                text-align: center;
                font-size: 13px;
                color: var(--text-muted);
            }

            .additional-filter-edit:hover {
                color: var(--text-color);
            }

            .additional-filter-delete {
                color: var(--text-muted);
            }

            .additional-filter-delete:hover {
                color: var(--red-500);
            }

            .additional-filter-row input,
            .additional-filter-row select {
                height: 32px;
                width: 100%;
            }

            .additional-filter-delete {
                cursor: pointer;
                text-align: center;
                color: var(--text-muted);
            }

            .additional-filter-delete:hover {
                color: var(--red-500);
            }

            .additional-filter-empty {
                text-align: center;
                color: var(--text-muted);
                font-size: 12px;
                padding: 8px;
            }
        </style>

        <div class="clone-additional-filter-container">

            <div class="clone-additional-filter-header">

                <span class="clone-additional-filter-title">
                    Additional Filters
                </span>

                <button
                    type="button"
                    class="clone-add-filter-btn"
                >
                    + Add Filter
                </button>

            </div>

            <div class="additional-filter-list">

                <div class="additional-filter-empty">
                    No additional filters added
                </div>

            </div>

        </div>
    `;

    dialog.$wrapper.find(".additional-filters-container").html(additional_filter_html);
    // dialog.fields_dict.additional_filters_html.$wrapper.html(additional_filter_html);

    function open_additional_filter_dialog(edit_index = null) {

        let apply_on_map = {};
        let apply_on_options = [];

        // Existing report columns
        report.columns.forEach((df) => {

            apply_on_map[df.label] = df.fieldname;
            apply_on_options.push(df.label);

        });

        // Additional columns
        additional_columns.forEach((df) => {

            apply_on_map[df.label] = df.fieldname;
            apply_on_options.push(df.label);

        });

        let editing_filter = null;

        if (edit_index !== null) {
            editing_filter = additional_filters[edit_index];
        }

        let filter_dialog = new frappe.ui.Dialog({

            title:
                edit_index !== null
                    ? __("Edit Filter")
                    : __("Add Filter"),

            fields: [

                {
                    label: __("Label"),
                    fieldname: "label",
                    fieldtype: "Data",
                    reqd: 1
                },

                {
                    label: __("Field Type"),
                    fieldname: "fieldtype",
                    fieldtype: "Select",

                    options: [
                        "Data",
                        "Select",
                        "Link",
                        "Date",
                        "Int",
                        "Float",
                        "Check",
                        "MultiSelectList"
                    ].join("\n"),

                    default: "Data",
                    reqd: 1,
                    change: function () {
                        let fieldtype = filter_dialog.get_value("fieldtype");

                        let condition_options = [];
                        
                        if (["Data", "Select"].includes(fieldtype)) {
                            condition_options = [
                                "=",
                                "!=",
                                "like",
                                "not like"
                            ];
                        }
                        else if (["Link", "Check"].includes(fieldtype)) {
                            condition_options = [
                                "=",
                                "!="
                            ];
                        }
                        else if (["Int", "Float", "Date"].includes(fieldtype)) {
                            condition_options = [
                                "=",
                                "!=",
                                ">",
                                "<",
                                ">=",
                                "<="
                            ];
                        }
                        else if (fieldtype === "MultiSelectList") {
                            condition_options = [
                                "in",
                                "not in"
                            ];
                        }
                        else {
                            condition_options = [
                                "=",
                                "!=",
                                "in",
                                "not in",
                                "like",
                                "not like"
                            ];
                        }

                        filter_dialog.set_df_property(
                            "condition",
                            "options",
                            condition_options.join("\n")
                        );

                        filter_dialog.set_value("condition", condition_options[0]);
                    }
                },

                {
                    label: __("Options"),
                    fieldname: "options_data",
                    fieldtype: "Data",
                    hidden: 1
                },

                {
                    label: __("Options"),
                    fieldname: "options_link",
                    fieldtype: "Link",
                    options: "DocType",
                    hidden: 1
                },

                {
                    label: __("Condition"),
                    fieldname: "condition",
                    fieldtype: "Select",

                    options: [
                        "=",
                        "!=",
                        ">",
                        "<",
                        ">=",
                        "<=",
                        "in",
                        "not in",
                        "like",
                        "not like"
                    ].join("\n"),

                    default: "=",
                    reqd: 1
                },

                {
                    fieldtype: "Select",
                    label: __("Apply Filter On"),
                    fieldname: "apply_filter_on",
                    options: apply_on_options.join("\n"),
                },
            ],

            primary_action_label:
                edit_index !== null
                    ? __("Update")
                    : __("Add"),

            primary_action(values) {

                let options =
                    values.options_data
                        ? values.options_data
                        : values.options_link;

                let filter_data = {

                    fieldname: frappe.scrub(values.label),

                    label: values.label,

                    fieldtype: values.fieldtype,

                    options: options || "",

                    reqd: 0,

                    on_change: values.on_change || "",

                    condition: values.condition || "",

                    apply_on:
                        apply_on_map[
                            values.apply_filter_on
                        ] || ""
                };

                if (edit_index !== null) {

                    // Update existing filter
                    additional_filters[edit_index] =
                        filter_data;

                } else {

                    // Add new filter
                    additional_filters.push(
                        filter_data
                    );
                }

                render_additional_filters();

                filter_dialog.hide();
            }
        });


        // Toggle Options field
        filter_dialog.fields_dict.fieldtype.$input.on(
            "change",
            function () {

                let fieldtype =
                    filter_dialog.get_value("fieldtype");

                // Hide both first
                filter_dialog.set_df_property(
                    "options_data",
                    "hidden",
                    true
                );

                filter_dialog.set_df_property(
                    "options_link",
                    "hidden",
                    true
                );

                // Show appropriate field
                if (fieldtype === "Select") {

                    filter_dialog.set_df_property(
                        "options_data",
                        "hidden",
                        false
                    );

                } else if (["Link", "MultiSelectList"].includes(fieldtype)) {

                    filter_dialog.set_df_property(
                        "options_link",
                        "hidden",
                        false
                    );
                }
            }
        );


        filter_dialog.show();


        // --------------------------------
        // Populate existing values
        // --------------------------------

        if (editing_filter) {

            filter_dialog.set_value(
                "label",
                editing_filter.label || ""
            );

            filter_dialog.set_value(
                "fieldtype",
                editing_filter.fieldtype || "Data"
            );

            filter_dialog.set_value(
                "condition",
                editing_filter.condition || "="
            );


            // Find label corresponding to apply_on fieldname
            let apply_on_label =
                Object.keys(apply_on_map).find(
                    label =>
                        apply_on_map[label] ===
                        editing_filter.apply_on
                );

            if (apply_on_label) {

                filter_dialog.set_value(
                    "apply_filter_on",
                    apply_on_label
                );
            }


            // Restore options
            if (
                editing_filter.fieldtype ===
                "Select"
            ) {

                filter_dialog.set_df_property(
                    "options_data",
                    "hidden",
                    false
                );

                filter_dialog.set_value(
                    "options_data",
                    editing_filter.options || ""
                );

            } else if (
                editing_filter.fieldtype ===
                "Link"
            ) {

                filter_dialog.set_df_property(
                    "options_link",
                    "hidden",
                    false
                );

                filter_dialog.set_value(
                    "options_link",
                    editing_filter.options || ""
                );
            }
        }
    }

    dialog.$wrapper.on("click",".additional-filters-container .clone-add-filter-btn", function () {
        open_additional_filter_dialog();
    })

    .on("click",".additional-filters-container .additional-filter-edit", function () {
        let index = $(this).data("index");
        open_additional_filter_dialog(index);
    })

    .on("click", ".additional-filters-container .additional-filter-delete", function () {

        let index = $(this).data("index");
        additional_filters.splice(index, 1);
        render_additional_filters();

    });

    function render_additional_filters() {

        let wrapper = dialog.$wrapper;

        let container =
            wrapper.find(".additional-filters-container .additional-filter-list");

        if (!additional_filters.length) {

            container.html(`
                <div class="additional-filter-empty">
                    No additional filters added
                </div>
            `);

            return;
        }

        container.html(
            additional_filters.map((filter, index) => {

                return `
                    <div
                        class="additional-filter-row"
                        data-index="${index}"
                    >

                        <input
                            type="text"
                            class="form-control additional-filter-fieldname"
                            placeholder="Field Name"
                            value="${frappe.utils.escape_html(
                                filter.fieldname || ""
                            )}"
                        >

                        <input
                            type="text"
                            class="form-control additional-filter-label"
                            placeholder="Label"
                            value="${frappe.utils.escape_html(
                                filter.label || ""
                            )}"
                        >

                        <select
                            class="form-control additional-filter-type"
                        >

                            <option value="Data"
                                ${filter.fieldtype === "Data" ? "selected" : ""}>
                                Data
                            </option>

                            <option value="Autocomplete"
                                ${filter.fieldtype === "Autocomplete" ? "selected" : ""}>
                                Autocomplete
                            </option>

                            <option value="Select"
                                ${filter.fieldtype === "Select" ? "selected" : ""}>
                                Select
                            </option>

                            <option value="Link"
                                ${filter.fieldtype === "Link" ? "selected" : ""}>
                                Link
                            </option>

                            <option value="Date"
                                ${filter.fieldtype === "Date" ? "selected" : ""}>
                                Date
                            </option>

                            <option value="Datetime"
                                ${filter.fieldtype === "Datetime" ? "selected" : ""}>
                                Datetime
                            </option>

                            <option value="Int"
                                ${filter.fieldtype === "Int" ? "selected" : ""}>
                                Int
                            </option>

                            <option value="Float"
                                ${filter.fieldtype === "Float" ? "selected" : ""}>
                                Float
                            </option>

                            <option value="Check"
                                ${filter.fieldtype === "Check" ? "selected" : ""}>
                                Check
                            </option>

                        </select>

                        <div class="additional-filter-actions">

                            <span
                                class="additional-filter-edit"
                                data-index="${index}"
                                title="Edit"
                            >
                                <i class="fa fa-pencil"></i>
                            </span>

                            <span
                                class="additional-filter-delete"
                                data-index="${index}"
                                title="Delete"
                            >
                                🗑
                            </span>

                        </div>

                    </div>
                `;
            }).join("")
        );
    }

    let columns_html = `
        <style>
            .clone-column-container {
                border: 1px solid var(--border-color);
                border-radius: 8px;
                overflow: hidden;
                margin-top: 12px;
            }

            .clone-column-header {
                display: flex;
                align-items: center;
                justify-content: space-between;
                padding: 12px 12px;
                background: var(--subtle-fg);
            }

            .clone-column-title {
                font-weight: 600;
                font-size: 13px;
                text-transform: uppercase;
                letter-spacing: 0.3px;
            }

            .clone-column-list {
                display: grid;
                grid-template-columns: repeat(3, 1fr);
                gap: 2px 10px;

                max-height: 250px;
                overflow-y: auto;

                padding: 8px 10px;
            }
        </style>

        <div class="clone-column-container">

            <div class="clone-column-header">
                <label class="clone-select-all">
                    <span>Select Columns</span>
                    <input
                        type="checkbox"
                        id="clone-select-all-columns"
                        checked
                    >
                </label>
            </div>

            <div class="clone-column-list">
                ${columns.map((column, index) => {
                    return `
                        <label
                            class="clone-filter-item"
                            data-label="${frappe.utils.escape_html(
                                column.label || column.fieldname
                            ).toLowerCase()}"
                        >
                            <input
                                type="checkbox"
                                class="clone-report-column"
                                data-index="${index}"
                                checked
                            >

                            <span>
                                ${frappe.utils.escape_html(
                                    column.label || column.fieldname
                                )}
                            </span>
                        </label>
                    `;
                }).join("")}
            </div>

        </div>
    `;

    dialog.$wrapper.find(".select-columns-container").html(columns_html);
    // dialog.fields_dict.columns_html.$wrapper.html(columns_html);

    dialog.$wrapper
    .on("change", ".select-columns-container #clone-select-all-columns", function () {
        const checked = $(this).is(":checked");

        dialog.$wrapper
            .find(".select-columns-container .clone-report-column")
            .prop("checked", checked);
    });

    let additional_column_html = `
        <style>
            .clone-additional-column-container {
                border: 1px solid var(--border-color);
                border-radius: 8px;
                overflow: hidden;
                margin-top: 12px;
            }

            .clone-additional-column-header {
                display: flex;
                align-items: center;
                justify-content: space-between;
                padding: 7px 12px;
                background: var(--subtle-fg);
            }

            .clone-additional-column-title {
                font-weight: 600;
                font-size: 13px;
                text-transform: uppercase;
                letter-spacing: 0.3px;
            }

            .clone-add-column-btn {
                border: none;
                background: transparent;
                color: var(--text-color);
                font-weight: 600;
                font-size: 12px;
                cursor: pointer;
            }

            .clone-add-column-btn:hover {
                color: var(--primary);
            }

            .additional-column-list {
                padding: 10px;
                height: 130px;
                overflow-y: auto;
            }

            .additional-column-row {
                display: grid;
                grid-template-columns: 1fr 1fr 1fr 55px;
                gap: 8px;
                margin-bottom: 8px;
                align-items: center;
            }
            
            .additional-column-actions {
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 8px;
            }

            .additional-column-edit,
            .additional-column-delete {
                cursor: pointer;
                text-align: center;
                font-size: 17px;
            }

            .additional-column-edit {
                cursor: pointer;
                text-align: center;
                font-size: 13px;
                color: var(--text-muted);
            }

            .additional-column-edit:hover {
                color: var(--text-color);
            }

            .additional-column-delete {
                color: var(--text-muted);
            }

            .additional-column-delete:hover {
                color: var(--red-500);
            }

            .additional-column-row input,
            .additional-column-row select {
                height: 32px;
                width: 100%;
            }

            .additional-column-delete {
                cursor: pointer;
                text-align: center;
                color: var(--text-muted);
            }

            .additional-column-delete:hover {
                color: var(--red-500);
            }

            .additional-column-empty {
                text-align: center;
                color: var(--text-muted);
                font-size: 12px;
                padding: 8px;
            }
        </style>

        <div class="clone-additional-column-container">

            <div class="clone-additional-column-header">

                <span class="clone-additional-column-title">
                    Additional Columns
                </span>

                <button
                    type="button"
                    class="clone-add-column-btn"
                >
                    + Add column
                </button>

            </div>

            <div class="additional-column-list">

                <div class="additional-column-empty">
                    No additional columns added
                </div>

            </div>

        </div>
    `;

    dialog.$wrapper.find(".additional-columns-container").html(additional_column_html);

    function open_additional_column_dialog(edit_index = null) {

        let doctypes = [];
        let dynamic_links = [];
        let dynamic_doctypes = new Set();
        let doctype_field_map = {};

        report.columns.forEach((df) => {

            if (
                df.fieldtype == "Link" &&
                df.options &&
                df.options != "Currency"
            ) {

                doctypes.push({
                    doctype: df.options,
                    fieldname: df.fieldname,
                });

            } else if (
                df.fieldtype == "Dynamic Link" &&
                df.options
            ) {

                dynamic_links.push({
                    link_name: df.options,
                    fieldname: df.fieldname,
                });
            }
        });

        report.data.forEach((row) => {

            dynamic_links.forEach((field) => {

                if (row[field.link_name]) {

                    dynamic_doctypes.add(
                        row[field.link_name] + ":" + field.fieldname
                    );
                }
            });
        });

        doctypes = doctypes.concat(
            Array.from(dynamic_doctypes).map((d) => {

                const doc_field_pair = d.split(":");

                return {
                    doctype: doc_field_pair[0],
                    fieldname: doc_field_pair[1],
                };
            })
        );

        doctypes.forEach((doc) => {

            if (!doctype_field_map[doc.doctype]) {
                doctype_field_map[doc.doctype] = {};
            }

            doctype_field_map[doc.doctype][doc.fieldname] = {
                names: new Set()
            };
        });

        report.data.forEach((row) => {

            doctypes.forEach((doc) => {

                if (
                    doctype_field_map[doc.doctype] &&
                    doctype_field_map[doc.doctype][doc.fieldname]
                ) {

                    doctype_field_map[
                        doc.doctype
                    ][
                        doc.fieldname
                    ].names.add(row[doc.fieldname]);
                }
            });
        });

        let linked_options = doctypes.map((df) => ({
            label:
                df.doctype +
                " (" +
                frappe.unscrub(df.fieldname) +
                ")",

            value: JSON.stringify({
                doctype: df.doctype,
                fieldname: df.fieldname
            })
        }));

        let editing_column = null;

        if (edit_index !== null) {
            editing_column = additional_columns[edit_index];
        }

        let field_dialog = new frappe.ui.Dialog({

            title:
                edit_index !== null
                    ? __("Edit Column")
                    : __("Add Column"),

            fields: [

                {
                    label: __("From Doctype"),
                    fieldname: "from_doctype",
                    fieldtype: "Select",
                    options: linked_options,

                    change: () => {

                        const value =
                            field_dialog.get_value("from_doctype");

                        if (!value) {
                            return;
                        }

                        const {
                            doctype,
                            fieldname
                        } = JSON.parse(value);

                        frappe.model.with_doctype(
                            doctype,
                            () => {

                                let options = frappe.meta
                                    .get_docfields(doctype)
                                    .filter(frappe.model.is_value_type)
                                    .map((df) => ({
                                        label: df.label,
                                        value: df.fieldname,
                                    }));

                                options.sort((a, b) =>
                                    a.label.localeCompare(b.label)
                                );

                                field_dialog.set_df_property(
                                    "field",
                                    "options",
                                    options
                                );

                                // Important for edit mode
                                if (
                                    editing_column &&
                                    editing_column.fieldname
                                ) {

                                    field_dialog.set_value(
                                        "field",
                                        editing_column.fieldname
                                    );
                                }
                            }
                        );
                    },

                    reqd: 1
                },

                {
                    fieldtype: "Select",
                    label: __("Field"),
                    fieldname: "field",
                    options: [],
                    reqd: 1
                },

                {
                    fieldtype: "Select",
                    label: __("Insert After"),
                    fieldname: "insert_after",
                    options: report.columns.map(
                        (df) => df.label
                    ),
                },
            ],

            primary_action_label:
                edit_index !== null
                    ? __("Update")
                    : __("Add"),

            primary_action(values) {

                const from_doctype =
                    JSON.parse(values.from_doctype);

                const field_df = frappe.meta
                    .get_docfields(from_doctype.doctype)
                    .find(
                        df =>
                            df.fieldname === values.field
                    );

                const column_data = {

                    from_doctype:
                        from_doctype.doctype,

                    link_fieldname:
                        from_doctype.fieldname,

                    fieldname:
                        values.field,

                    label:
                        field_df
                            ? field_df.label
                            : values.field,

                    fieldtype:
                        field_df
                            ? field_df.fieldtype
                            : "Data",

                    options:
                        field_df
                            ? field_df.options
                            : "",

                    insert_after:
                        values.insert_after
                };

                if (edit_index !== null) {

                    additional_columns[edit_index] =
                        column_data;

                } else {

                    additional_columns.push(
                        column_data
                    );
                }

                render_additional_columns();

                field_dialog.hide();
            }
        });

        field_dialog.show();

        if (editing_column) {

            let from_doctype_value =
                JSON.stringify({
                    doctype:
                        editing_column.from_doctype,

                    fieldname:
                        editing_column.link_fieldname
                });

            field_dialog.set_value(
                "from_doctype",
                from_doctype_value
            );

            field_dialog.set_value(
                "insert_after",
                editing_column.insert_after
            );
        }
    }

    dialog.$wrapper.on("click",".additional-columns-container .clone-add-column-btn", function () {
        open_additional_column_dialog();
    });

    dialog.$wrapper.on("click",".additional-columns-container .additional-column-edit", function () {
        let index = $(this).data("index");
        open_additional_column_dialog(index);
    })

    .on("click", ".additional-columns-container .additional-column-delete", function () {

        let index = $(this).data("index");
        additional_columns.splice(index, 1);
        render_additional_columns();

    });

    function render_additional_columns() {

        let wrapper = dialog.$wrapper;

        let container =
            wrapper.find(".additional-columns-container .additional-column-list");

        if (!additional_columns.length) {

            container.html(`
                <div class="additional-column-empty">
                    No additional columns added
                </div>
            `);

            return;
        }

        container.html(
            additional_columns.map((column, index) => {
                return `
                    <div
                        class="additional-column-row"
                        data-index="${index}"
                    >

                        <input
                            type="text"
                            class="form-control additional-column-fieldname"
                            placeholder="Field Name"
                            value="${frappe.utils.escape_html(
                                column.fieldname || ""
                            )}"
                        >

                        <input
                            type="text"
                            class="form-control additional-column-label"
                            placeholder="Label"
                            value="${frappe.utils.escape_html(
                                column.label || ""
                            )}"
                        >

                        <input
                            type="text"
                            class="form-control additional-column-doctype"
                            placeholder="From Doctype"
                            value="${frappe.utils.escape_html(
                                column.from_doctype || ""
                            )}"
                            readonly
                        >

                        <div class="additional-column-actions">

                            <span
                                class="additional-column-edit"
                                data-index="${index}"
                                title="Edit"
                            >
                                <i class="fa fa-pencil"></i>
                            </span>

                            <span
                                class="additional-column-delete"
                                data-index="${index}"
                                title="Delete"
                            >
                                🗑
                            </span>

                        </div>

                    </div>
                `;
            }).join("")
        );
    }
    dialog.show();
}

async function fetch_report_filters(report) {
    let report_name = report.report_doc.report_name
    if (!report_name) {
        return [];
    }
    let r = await frappe.call({
        method: "frappe.desk.query_report.get_script",
        args: {
            report_name: report_name,
        }
    });

    frappe.dom.eval(r.message.script || "");
    return frappe.query_reports[report_name]?.filters
}


async function fetch_report_columns(report_name) {
    if (!report_name) {
        return [];
    }

    let r = await frappe.call({
        method: "frappe.desk.query_report.run",
        args: {
            report_name: report_name,
            filters: JSON.stringify({})
        }
    });

    return r.message?.columns || [];
}



function build_report_javascript(
    report_name,
    filters,
    additional_filters,
    selected_filter_fieldname
) {

    let repo_choice_name = selected_filter_fieldname ? selected_filter_fieldname : "filt_repo_choice";

    let report_filters = [...filters];

    if (selected_filter_fieldname) {

        let matched_filter_index = report_filters.findIndex(
            filter => filter.fieldname === selected_filter_fieldname
        );

        if (matched_filter_index !== -1) {

            // Remove matched filter
            report_filters.splice(matched_filter_index, 1);

            // Append replacement filter at the end
            report_filters.push({
                fieldname: "filt_repo_choice",
                label: "Select Report Choice",
                fieldtype: "Autocomplete",
                options: "hns.report.get_report_choice_options()",
                reqd: 1,
                is_dynamic_options: true
            });

            repo_choice_name = "filt_repo_choice";
        }
    }

    let standard_filter_string = report_filters
        .map(filter => {

            let filter_copy = { ...filter };

            // Handle dynamic JS option
            if (filter_copy.is_dynamic_options) {
                delete filter_copy.is_dynamic_options;

                let code = `{
    "fieldname": ${JSON.stringify(filter_copy.fieldname)},
    "label": ${JSON.stringify(filter_copy.label)},
    "fieldtype": ${JSON.stringify(filter_copy.fieldtype)},
    "options": hns.report.get_report_choice_options(),
    "reqd": 1
}`;

                return code
                    .split("\n")
                    .map(line => "        " + line)
                    .join("\n");
            }

            return JSON.stringify(filter_copy, null, 4)
                .split("\n")
                .map(line => "        " + line)
                .join("\n");
        })
        .join(",\n");

    let additional_filter_string = additional_filters
        .map(filter => {

            let code = `{
    "fieldname": ${JSON.stringify(filter.fieldname)},
    "label": __(${JSON.stringify(filter.label)}),
    "fieldtype": ${JSON.stringify(filter.fieldtype)}`;

            if (filter.options) {
                code += `,
    "options": ${JSON.stringify(filter.options)}`;
            }

            if (filter.reqd) {
                code += `,
    "reqd": 1`;
            }

            if (filter.on_change) {
                code += `,
    "on_change": function () {
        ${filter.on_change}
    }`;
            }

            if (filter.fieldtype == "MultiSelectList") {
                code += `,
    "get_data": function (txt) {
        return frappe.db.get_link_options(${JSON.stringify(filter.options)}, txt)
    }`;
            }

            code += `
}`;

            return code
                .split("\n")
                .map(line => "        " + line)
                .join("\n");

        })
        .join(",\n");

    if (!selected_filter_fieldname) {

        let existing_report_choice_index = report_filters.findIndex(
            filter =>
                filter.fieldname === "filt_repo_choice" ||
                filter.fieldname === "filt_repo_type"
        );

        if (existing_report_choice_index !== -1) {

            report_filters.splice(existing_report_choice_index, 1);

            report_filters.push({
                fieldname: "filt_repo_choice",
                label: "Select Report Choice",
                fieldtype: "Autocomplete",
                options: "hns.report.get_report_choice_options()",
                reqd: 1,
                is_dynamic_options: true
            });

            repo_choice_name = "filt_repo_choice";

            standard_filter_string = report_filters
                .map(filter => {

                    let filter_copy = { ...filter };

                    if (filter_copy.is_dynamic_options) {
                        delete filter_copy.is_dynamic_options;

                        let code = `{
    "fieldname": ${JSON.stringify(filter_copy.fieldname)},
    "label": ${JSON.stringify(filter_copy.label)},
    "fieldtype": ${JSON.stringify(filter_copy.fieldtype)},
    "options": hns.report.get_report_choice_options(),
    "reqd": 1
}`;

                        return code
                            .split("\n")
                            .map(line => "        " + line)
                            .join("\n");
                    }

                    return JSON.stringify(filter_copy, null, 4)
                        .split("\n")
                        .map(line => "        " + line)
                        .join("\n");
                })
                .join(",\n");

        } else {

            let default_report_choice_filter = `{
    "fieldname": "filt_repo_choice",
    "label": "Select Report Choice",
    "fieldtype": "Autocomplete",
    "options": hns.report.get_report_choice_options(),
    "reqd": 1
}`;

            if (additional_filter_string) {

                additional_filter_string += ",\n" +
                    default_report_choice_filter
                        .split("\n")
                        .map(line => "        " + line)
                        .join("\n");

            } else if (standard_filter_string) {

                standard_filter_string += ",\n" +
                    default_report_choice_filter
                        .split("\n")
                        .map(line => "        " + line)
                        .join("\n");

            } else {

                standard_filter_string =
                    default_report_choice_filter
                        .split("\n")
                        .map(line => "        " + line)
                        .join("\n");
            }
        }
    }

    let all_filters = [
        standard_filter_string,
        additional_filter_string
    ]
        .filter(Boolean)
        .join(",\n");

    return `frappe.query_reports[${JSON.stringify(report_name)}] = {
    "filters": [
${all_filters}
    ],

    onload: function (report) {
        hns.report.report_choice(report,${JSON.stringify(repo_choice_name)})
    },

    formatter:function(value, row, column, data, default_formatter){
        return hns.report.default_formatter(value, row, column, data, default_formatter);
    }
};`;
}

function build_column_string(columns, additional_columns = []) {

    if (!columns || !columns.length) {
        return "col_string = []";
    }

    let lines = [];

    columns.forEach((column, index) => {

        
        // Existing column
        let fieldname = column.fieldname || "";
        let label = column.label || fieldname;
        let fieldtype = column.fieldtype || "Data";
        let align = column.align || "left";
        let width = column.width || 150;

        let options = column.options
            ? `,0,${JSON.stringify(column.options)}`
            : "";

        let existing_column;

        if (index === 0) {

            existing_column =
                `col_string = hns.set_df_column(` +
                `${JSON.stringify(fieldname)},` +
                `${JSON.stringify(label)},` +
                `${JSON.stringify(fieldtype)},` +
                `${JSON.stringify(align)},` +
                `${width}${options})`;

        } else {

            existing_column =
                `col_string = col_string+hns.set_df_column(` +
                `${JSON.stringify(fieldname)},` +
                `${JSON.stringify(label)},` +
                `${JSON.stringify(fieldtype)},` +
                `${JSON.stringify(align)},` +
                `${width}${options})`;
        }

        lines.push(existing_column);


        
        // Additional columns after this column
        let columns_after = additional_columns.filter(
            additional_column =>
                additional_column.insert_after === label
        );

        columns_after.forEach(additional_column => {

            let additional_fieldname =
                additional_column.fieldname || "";

            let additional_label =
                additional_column.label || additional_fieldname;

            let additional_fieldtype =
                additional_column.fieldtype || "Data";

            let additional_align =
                additional_column.align || "left";

            let additional_width =
                additional_column.width || 120;

            let additional_precision =
                additional_column.precision ?? 2;

            let additional_options =
                additional_column.options || "";

            let additional_show_column =
                additional_column.show_column ?? 1;

            let additional_group =
                additional_column.group || "";

            let additional_total =
                additional_column.total ?? 0;

            let additional_ar_index =
                additional_column.ar_index ?? 1;

            let additional_ref_doctype =
                additional_column.from_doctype || "";

            let additional_link_field =
                `'{"fieldname": ${JSON.stringify(additional_column.link_fieldname || "")}, "names": {}}'`;


            lines.push(
                `col_string = col_string+hns.set_df_column(` +
                `${JSON.stringify(additional_fieldname)},` +
                `${JSON.stringify(additional_label)},` +
                `${JSON.stringify(additional_fieldtype)},` +
                `${JSON.stringify(additional_align)},` +
                `${additional_width},` +
                `${additional_precision},` +
                `${JSON.stringify(additional_options)},` +
                `${additional_show_column},` +
                `${JSON.stringify(additional_group)},` +
                `${additional_total},` +
                `${additional_ar_index},` +
                `${JSON.stringify(additional_ref_doctype)},` +
                `${additional_link_field}` +
                `)`
            );

        });

    });

    return `col_string = []
${lines.join("\n")}`;
}

function build_report_script(
    report_name,
    stdreport_name,
    filters,
    additional_filters,
    selected_columns,
    additional_columns,
    selected_filter_fieldname
) {
    let repo_choice_name = selected_filter_fieldname ? selected_filter_fieldname : "filt_repo_choice"
    let custom_filter_lines = filters.map(filter => {

        let fieldname = filter.fieldname;

        return `    "${fieldname}": filters.${fieldname}`;
    });

    let custom_filter = custom_filter_lines.join(",\n");

    let custom_filters = ""
    if(additional_filters.length > 0){
        let custom_filter_line = additional_filters.map(filter => {

            return `if filters.${filter.fieldname}:
    cust_filters["${filter.apply_on}"] = ("${filter.condition}", filters.${filter.fieldname})`;
        });

        custom_filters = custom_filter_line.join(",\n");
    }

    // Build selected columns
    let column_string = build_column_string(selected_columns,additional_columns);

    return `stdreport_name = ${JSON.stringify(stdreport_name)}

report = frappe.get_doc("Report", stdreport_name)

custom_filter = {
${custom_filter}
}

report_data = report.get_data(limit=500,user='Administrator',filters=custom_filter,as_dict=True,ignore_prepared_report=True,are_default_filters=True)

columns = report_data[0]
rep_data = report_data[1]

${column_string}

cust_filters = {}

${custom_filters}

result  = hns.gen_report(rep_data,${JSON.stringify(report_name)},filters.${repo_choice_name},col_string,cust_filters)

data = result
`;
}


window.standard_clone = standard_clone;