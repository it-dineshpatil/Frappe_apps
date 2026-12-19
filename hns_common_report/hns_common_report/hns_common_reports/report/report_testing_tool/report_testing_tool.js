// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt


frappe.query_reports["Report Testing Tool"] = {

    filters: [

        {
            fieldname: "report_name",
            label: __("Report Name"),
            fieldtype: "Data"
        },

        {
            fieldname: "module",
            label: __("Module"),
            fieldtype: "Data"
        },

        {
            fieldname: "report_type",
            label: __("Report Type"),
            fieldtype: "Select",

            options: [
                "",
                "Script Report",
                "Query Report",
                "Custom Report",
                "Report Builder"
            ]
        },

        {
            fieldname: "only_standard",
            label: __("Only Standard"),
            fieldtype: "Check",
            default: 1
        }
    ],


    onload: function(report) {

        // ============================================================
        // REFRESH
        // ============================================================

        report.page.add_inner_button(
            __("Refresh"),
            function() {

                report.refresh();

            },
            __("Actions")
        );


        // ============================================================
        // SHOW JS
        // ============================================================

        report.page.add_inner_button(
            __("Show JS"),
            function() {

                const rows =
                    get_selected_rows(report);

                if (!rows.length) {

                    frappe.msgprint(
                        __("Please select a report.")
                    );

                    return;
                }

                show_report_js(
                    rows[0].report_name
                );

            },
            __("Actions")
        );


        // ============================================================
        // OPEN REPORT
        // ============================================================

        report.page.add_inner_button(
            __("Open Report"),
            function() {

                const rows =
                    get_selected_rows(report);

                if (!rows.length) {

                    frappe.msgprint(
                        __("Please select a report.")
                    );

                    return;
                }

                frappe.set_route(
                    "query-report",
                    rows[0].report_name
                );

            },
            __("Actions")
        );


        // ============================================================
        // START AUTO TEST
        // ============================================================

        report.page.add_inner_button(
            __("Start Auto Test"),
            function() {

                start_auto_test(report);

            },
            __("Test")
        );


        // ============================================================
        // STOP TEST
        // ============================================================

        report.page.add_inner_button(
            __("Stop Test"),
            function() {

                stop_auto_test();

            },
            __("Test")
        );
    }
};


// ====================================================================
// GLOBAL TEST STATE
// ====================================================================

let RTT_TEST_STATE = {

    running: false,

    reports: [],

    report_index: 0,

    current_report: null,

    tests: [],

    test_index: 0,

    results: [],

    report_results: {},

    dialog: null
};


// ====================================================================
// SELECTED ROWS
// ====================================================================

function get_selected_rows(report) {

    const result = [];

    try {

        if (
            !report.datatable ||
            !report.datatable.rowmanager
        ) {

            return result;
        }


        const indexes =
            report.datatable
                .rowmanager
                .getCheckedRows();


        indexes.forEach(
            function(index) {

                if (
                    report.data &&
                    report.data[index]
                ) {

                    result.push(
                        report.data[index]
                    );
                }
            }
        );

    } catch (e) {

        console.error(
            "Selected rows error:",
            e
        );
    }


    return result;
}


// ====================================================================
// START AUTO TEST
// ====================================================================

function start_auto_test(report) {

    if (RTT_TEST_STATE.running) {

        frappe.msgprint({
            title: __("Testing"),
            indicator: "orange",
            message: __(
                "Testing is already running."
            )
        });

        return;
    }


    let rows =
        get_selected_rows(report);


    // ================================================================
    // SELECTED REPORTS
    // ================================================================

    if (rows.length) {

        RTT_TEST_STATE.reports =
            rows
                .map(
                    function(row) {

                        return row.report_name;
                    }
                )
                .filter(Boolean);

    } else {

        // ============================================================
        // ALL REPORTS
        // ============================================================

        RTT_TEST_STATE.reports =
            (report.data || [])
                .map(
                    function(row) {

                        return row.report_name;
                    }
                )
                .filter(Boolean);
    }


    // ================================================================
    // REMOVE DUPLICATES
    // ================================================================

    RTT_TEST_STATE.reports =
        [...new Set(
            RTT_TEST_STATE.reports
        )];


    if (!RTT_TEST_STATE.reports.length) {

        frappe.msgprint({
            title: __("No Reports"),
            indicator: "orange",
            message: __(
                "No reports are available for testing."
            )
        });

        return;
    }


    // ================================================================
    // RESET STATE
    // ================================================================

    RTT_TEST_STATE.running = true;

    RTT_TEST_STATE.report_index = 0;

    RTT_TEST_STATE.current_report = null;

    RTT_TEST_STATE.tests = [];

    RTT_TEST_STATE.test_index = 0;

    RTT_TEST_STATE.results = [];

    RTT_TEST_STATE.report_results = {};

    RTT_TEST_STATE.dialog = null;


    // ================================================================
    // START
    // ================================================================

    load_next_report();
}


// ====================================================================
// LOAD NEXT REPORT
// ====================================================================

async function load_next_report() {

    if (!RTT_TEST_STATE.running) {

        return;
    }


    // ================================================================
    // ALL REPORTS FINISHED
    // ================================================================

    if (
        RTT_TEST_STATE.report_index >=
        RTT_TEST_STATE.reports.length
    ) {

        finish_all_tests();

        return;
    }


    const report_name =
        RTT_TEST_STATE.reports[
            RTT_TEST_STATE.report_index
        ];


    RTT_TEST_STATE.current_report =
        report_name;

    RTT_TEST_STATE.test_index = 0;

    RTT_TEST_STATE.tests = [];


    // ================================================================
    // GET TARGET REPORT JS
    // ================================================================

    frappe.call({

        method:
            "YOUR_APP.YOUR_MODULE.report.report_testing_tool.report_testing_tool.get_report_js_source",

        args: {

            report_name:
                report_name
        },

        freeze: true,

        freeze_message:
            __("Loading {0}...", [
                report_name
            ]),

        callback: async function(r) {

            if (!RTT_TEST_STATE.running) {

                return;
            }


            if (
                !r.message ||
                !r.message.success
            ) {

                show_test_error(
                    report_name,
                    r.message &&
                    r.message.error
                        ? r.message.error
                        : __("Javascript not found.")
                );

                return;
            }


            try {

                // ====================================================
                // LOAD ACTUAL REPORT JS
                // ====================================================

                const report_config =
                    load_target_report_js(
                        report_name,
                        r.message.javascript
                    );


                // ====================================================
                // BUILD TESTS FROM REAL JS
                // ====================================================

                RTT_TEST_STATE.tests =
                    await build_tests_from_report(
                        report_name,
                        report_config
                    );


            } catch (e) {

                console.error(e);


                show_test_error(
                    report_name,
                    e.message ||
                    String(e)
                );

                return;
            }


            // ========================================================
            // NO TESTS
            // ========================================================

            if (
                !RTT_TEST_STATE.tests.length
            ) {

                RTT_TEST_STATE.tests = [

                    {
                        test_name:
                            "BASE",

                        filters: {},

                        details: []
                    }
                ];
            }


            // ========================================================
            // RUN FIRST TEST
            // ========================================================

            show_current_test();
        }
    });
}


// ====================================================================
// LOAD ACTUAL TARGET REPORT JS
// ====================================================================

function load_target_report_js(
    report_name,
    javascript
) {

    if (!javascript) {

        throw new Error(
            "Javascript is empty."
        );
    }


    // ================================================================
    // SAVE OLD CONFIG
    // ================================================================

    const old_config =
        frappe.query_reports[
            report_name
        ];


    try {

        // ============================================================
        // EXECUTE ACTUAL REPORT JS
        // ============================================================

        const fn =
            new Function(
                javascript
            );


        fn();


    } catch (e) {

        console.error(
            "Target report JS execution error:",
            e
        );

        throw new Error(
            "Target report JS could not be loaded: "
            + e.message
        );
    }


    const config =
        frappe.query_reports[
            report_name
        ];


    if (!config) {

        throw new Error(
            "frappe.query_reports['"
            + report_name
            + "'] was not found."
        );
    }


    return config;
}


// ====================================================================
// BUILD TESTS FROM REAL REPORT JS
// ====================================================================

async function build_tests_from_report(
    report_name,
    config
) {

    const report_filters =
        config.filters || [];


    if (!report_filters.length) {

        return [

            {
                test_name:
                    "BASE",

                filters: {},

                details: []
            }
        ];
    }


    // ================================================================
    // BASE FILTERS
    // ================================================================

    const base_filters = {};

    const filter_details = [];


    // ================================================================
    // READ EACH REAL FILTER
    // ================================================================

    for (
        const filter of report_filters
    ) {

        if (!filter) {
            continue;
        }


        const fieldname =
            filter.fieldname;


        if (!fieldname) {
            continue;
        }


        let default_value = null;


        // ============================================================
        // ACTUAL DEFAULT
        // ============================================================

        try {

            if (
                typeof filter.default ===
                "function"
            ) {

                default_value =
                    await filter.default();

            } else {

                default_value =
                    filter.default;
            }

        } catch (e) {

            console.warn(
                "Default error:",
                fieldname,
                e
            );
        }


        // ============================================================
        // DEFAULT VALUES
        // ============================================================

        if (
            default_value !== undefined &&
            default_value !== null &&
            default_value !== ""
        ) {

            base_filters[
                fieldname
            ] = default_value;
        }


        filter_details.push({

            fieldname:
                fieldname,

            label:
                filter.label ||
                fieldname,

            fieldtype:
                filter.fieldtype ||
                "",

            options:
                filter.options,

            default:
                default_value,

            filter:
                filter
        });
    }


    // ================================================================
    // TEST LIST
    // ================================================================

    const tests = [];


    // ================================================================
    // TEST 1 - BASE / DEFAULTS
    // ================================================================

    tests.push({

        test_name:
            "BASE / DEFAULTS",

        filters:
            copy_object(
                base_filters
            ),

        details:
            filter_details
                .map(
                    function(info) {

                        return {

                            fieldname:
                                info.fieldname,

                            value:
                                base_filters[
                                    info.fieldname
                                ],

                            source:
                                base_filters[
                                    info.fieldname
                                ] !== undefined
                                    ? "DEFAULT"
                                    : "BLANK"
                        };
                    }
                )
    });


    // ================================================================
    // EACH FILTER
    // ================================================================

    for (
        const info of filter_details
    ) {

        const filter =
            info.filter;


        let values = [];


        // ============================================================
        // 1. STATIC OPTIONS
        // ============================================================

        values =
            await get_filter_values(
                filter
            );


        // ============================================================
        // NO VALUE
        // ============================================================

        if (!values.length) {

            continue;
        }


        // ============================================================
        // ONE TEST PER VALUE
        // ============================================================

        for (
            const item of values
        ) {

            const test_filters =
                copy_object(
                    base_filters
                );


            test_filters[
                info.fieldname
            ] = item.value;


            tests.push({

                test_name:
                    info.fieldname
                    + " = "
                    + format_test_value(
                        item.value
                    ),

                fieldname:
                    info.fieldname,

                fieldtype:
                    info.fieldtype,

                source:
                    item.source,

                filters:
                    test_filters,

                details: [

                    {
                        fieldname:
                            info.fieldname,

                        value:
                            item.value,

                        source:
                            item.source
                    }

                ]
            });
        }
    }


    return tests;
}


// ====================================================================
// GET FILTER TEST VALUES
// ====================================================================

async function get_filter_values(
    filter
) {

    const result = [];


    const fieldtype =
        filter.fieldtype || "";


    const default_value =
        filter.default;


    // ================================================================
    // DEFAULT
    // ================================================================

    if (
        default_value !== undefined &&
        default_value !== null &&
        default_value !== ""
    ) {

        result.push({

            value:
                default_value,

            source:
                "DEFAULT"
        });
    }


    // ================================================================
    // SELECT / STATIC OPTIONS
    // ================================================================

    if (
        fieldtype === "Select"
        ||
        fieldtype === "Autocomplete"
    ) {

        const options =
            parse_actual_options(
                filter.options
            );


        for (
            const value of options
        ) {

            if (
                value === undefined ||
                value === null ||
                value === ""
            ) {
                continue;
            }


            add_unique_test_value(
                result,
                value,
                "OPTION"
            );
        }
    }


    // ================================================================
    // CHECK
    // ================================================================

    if (
        fieldtype === "Check"
    ) {

        add_unique_test_value(
            result,
            0,
            "AUTO"
        );

        add_unique_test_value(
            result,
            1,
            "AUTO"
        );
    }


    // ================================================================
    // INT / FLOAT / CURRENCY
    // ================================================================

    if (
        fieldtype === "Int" ||
        fieldtype === "Float" ||
        fieldtype === "Currency"
    ) {

        add_unique_test_value(
            result,
            0,
            "AUTO"
        );

        add_unique_test_value(
            result,
            1,
            "AUTO"
        );

        add_unique_test_value(
            result,
            10,
            "AUTO"
        );

        add_unique_test_value(
            result,
            100,
            "AUTO"
        );
    }


    // ================================================================
    // DATE
    // ================================================================

    if (
        fieldtype === "Date"
    ) {

        const today =
            frappe.datetime.get_today();


        add_unique_test_value(
            result,
            today,
            "AUTO"
        );


        add_unique_test_value(
            result,
            frappe.datetime.add_days(
                today,
                -1
            ),
            "AUTO"
        );


        add_unique_test_value(
            result,
            frappe.datetime.add_days(
                today,
                -7
            ),
            "AUTO"
        );
    }


    // ================================================================
    // DATETIME
    // ================================================================

    if (
        fieldtype === "Datetime"
    ) {

        add_unique_test_value(
            result,
            frappe.datetime.now_datetime(),
            "AUTO"
        );
    }


    // ================================================================
    // LINK
    // ================================================================

    if (
        fieldtype === "Link"
    ) {

        const link_values =
            await get_link_values(
                filter
            );


        for (
            const value of link_values
        ) {

            add_unique_test_value(
                result,
                value,
                "LINK"
            );
        }
    }


    // ================================================================
    // MULTISELECT LIST
    // ================================================================

    if (
        fieldtype === "MultiSelectList"
    ) {

        const dynamic_values =
            await get_get_data_values(
                filter
            );


        for (
            const value of dynamic_values
        ) {

            add_unique_test_value(
                result,
                value,
                "GET_DATA"
            );
        }
    }


    // ================================================================
    // AUTOCOMPLETE WITH get_data
    // ================================================================

    if (
        typeof filter.get_data ===
        "function"
    ) {

        const dynamic_values =
            await get_get_data_values(
                filter
            );


        for (
            const value of dynamic_values
        ) {

            add_unique_test_value(
                result,
                value,
                "GET_DATA"
            );
        }
    }


    return result;
}


// ====================================================================
// ACTUAL OPTIONS
// ====================================================================

function parse_actual_options(
    options
) {

    const result = [];


    if (!options) {
        return result;
    }


    // ================================================================
    // ARRAY
    // ================================================================

    if (
        Array.isArray(options)
    ) {

        options.forEach(
            function(value) {

                if (
                    typeof value ===
                    "string"
                ) {

                    value =
                        value.trim();

                    if (value) {

                        result.push(
                            value
                        );
                    }
                }
            }
        );

        return result;
    }


    // ================================================================
    // STRING
    // ================================================================

    if (
        typeof options ===
        "string"
    ) {

        return options
            .split("\n")
            .map(
                function(value) {

                    return value.trim();
                }
            )
            .filter(Boolean);
    }


    return result;
}


// ====================================================================
// GET LINK VALUES
// ====================================================================

async function get_link_values(
    filter
) {

    const result = [];


    if (!filter.options) {

        return result;
    }


    let doctype =
        filter.options;


    // ================================================================
    // OPTIONS MAY BE ARRAY / OBJECT
    // ================================================================

    if (
        typeof doctype !==
        "string"
    ) {

        return result;
    }


    doctype =
        doctype.trim();


    if (!doctype) {

        return result;
    }


    try {

        const rows =
            await frappe.db.get_list(
                doctype,
                {

                    fields: [
                        "name"
                    ],

                    limit_page_length:
                        3,

                    order_by:
                        "name asc"
                }
            );


        rows.forEach(
            function(row) {

                if (row.name) {

                    result.push(
                        row.name
                    );
                }
            }
        );


    } catch (e) {

        console.warn(
            "Link value error:",
            doctype,
            e
        );
    }


    return result;
}


// ====================================================================
// EXECUTE REAL get_data()
// ====================================================================

async function get_get_data_values(
    filter
) {

    const result = [];


    if (
        typeof filter.get_data !==
        "function"
    ) {

        return result;
    }


    try {

        // ============================================================
        // CALL THE ACTUAL REPORT get_data()
        // ============================================================

        let values =
            await filter.get_data("");


        // ============================================================
        // PROMISE SAFETY
        // ============================================================

        if (
            values &&
            typeof values.then ===
            "function"
        ) {

            values =
                await values;
        }


        if (!Array.isArray(values)) {

            return result;
        }


        // ============================================================
        // GET FIRST 3
        // ============================================================

        values
            .slice(0, 3)
            .forEach(
                function(row) {

                    let value = null;


                    // ------------------------------------------------
                    // {value, description}
                    // ------------------------------------------------

                    if (
                        row &&
                        typeof row ===
                        "object"
                    ) {

                        value =
                            row.value ||
                            row.name ||
                            row.label;

                    } else {

                        value =
                            row;
                    }


                    if (
                        value !== undefined &&
                        value !== null &&
                        value !== ""
                    ) {

                        result.push(
                            value
                        );
                    }
                }
            );


    } catch (e) {

        console.warn(
            "get_data() error:",
            filter.fieldname,
            e
        );
    }


    return result;
}


// ====================================================================
// ADD UNIQUE VALUE
// ====================================================================

function add_unique_test_value(
    array,
    value,
    source
) {

    if (
        value === undefined ||
        value === null ||
        value === ""
    ) {

        return;
    }


    const exists =
        array.some(
            function(item) {

                return String(
                    item.value
                ) === String(value);
            }
        );


    if (!exists) {

        array.push({

            value:
                value,

            source:
                source
        });
    }
}


// ====================================================================
// SHOW CURRENT TEST
// ====================================================================

function show_current_test() {

    if (!RTT_TEST_STATE.running) {

        return;
    }


    if (
        RTT_TEST_STATE.test_index >=
        RTT_TEST_STATE.tests.length
    ) {

        move_to_next_report();

        return;
    }


    const report_name =
        RTT_TEST_STATE.current_report;


    const test =
        RTT_TEST_STATE.tests[
            RTT_TEST_STATE.test_index
        ];


    run_report_test(
        report_name,
        test
    );
}


// ====================================================================
// RUN ONE REPORT TEST
// ====================================================================

function run_report_test(
    report_name,
    test
) {

    frappe.call({

        method:
            "YOUR_APP.YOUR_MODULE.report.report_testing_tool.report_testing_tool.run_report_test",

        args: {

            report_name:
                report_name,

            test_name:
                test.test_name,

            filters:
                JSON.stringify(
                    test.filters || {}
                )
        },

        freeze: true,

        freeze_message:
            __(
                "Testing {0}",
                [
                    report_name
                ]
            ),

        callback: function(r) {

            if (!RTT_TEST_STATE.running) {

                return;
            }


            if (!r.message) {

                show_test_error(
                    report_name,
                    __("No response from server.")
                );

                return;
            }


            const result =
                r.message;


            // ========================================================
            // SAVE RESULT
            // ========================================================

            RTT_TEST_STATE.results.push(
                result
            );


            if (
                !RTT_TEST_STATE.report_results[
                    report_name
                ]
            ) {

                RTT_TEST_STATE.report_results[
                    report_name
                ] = [];
            }


            RTT_TEST_STATE.report_results[
                report_name
            ].push(result);


            // ========================================================
            // SHOW
            // ========================================================

            show_test_result(
                report_name,
                test,
                result
            );
        }
    });
}


// ====================================================================
// SHOW TEST RESULT
// ====================================================================

function show_test_result(
    report_name,
    test,
    result
) {

    // ================================================================
    // CLOSE PREVIOUS
    // ================================================================

    if (RTT_TEST_STATE.dialog) {

        try {

            RTT_TEST_STATE.dialog.hide();

        } catch (e) {}
    }


    const status =
        result.status ||
        "FAIL";


    const status_html =
        status === "PASS"
            ? `<span style="
                    color:green;
                    font-weight:bold;
               ">PASS</span>`
            : `<span style="
                    color:red;
                    font-weight:bold;
               ">FAIL</span>`;


    const report_position =
        RTT_TEST_STATE.report_index + 1;


    const total_reports =
        RTT_TEST_STATE.reports.length;


    const test_position =
        RTT_TEST_STATE.test_index + 1;


    const total_tests =
        RTT_TEST_STATE.tests.length;


    const dialog =
        new frappe.ui.Dialog({

            title:
                __("Report Testing"),

            size:
                "extra-large",

            fields: [

                {
                    fieldname:
                        "html",

                    fieldtype:
                        "HTML"
                }
            ]
        });


    RTT_TEST_STATE.dialog =
        dialog;


    // ================================================================
    // FILTER HTML
    // ================================================================

    let filter_html = "";


    Object.keys(
        test.filters || {}
    ).forEach(
        function(fieldname) {

            filter_html += `

                <tr>

                    <td>
                        <b>
                            ${escape_html(
                                fieldname
                            )}
                        </b>
                    </td>

                    <td>
                        ${escape_html(
                            format_test_value(
                                test.filters[
                                    fieldname
                                ]
                            )
                        )}
                    </td>

                </tr>
            `;
        }
    );


    if (!filter_html) {

        filter_html = `

            <tr>

                <td colspan="2">
                    <i>
                        No filters supplied
                    </i>
                </td>

            </tr>
        `;
    }


    // ================================================================
    // ERROR
    // ================================================================

    let error_html = "";


    if (result.error) {

        error_html = `

            <div style="
                margin-top:15px;
            ">

                <div style="
                    color:red;
                    font-weight:bold;
                    margin-bottom:5px;
                ">
                    ${__("Error")}
                </div>

                <pre style="
                    max-height:300px;
                    overflow:auto;
                    padding:10px;
                    border:1px solid var(--border-color);
                    background:var(--subtle-fg);
                    white-space:pre-wrap;
                ">${escape_html(
                    result.error
                )}</pre>

            </div>
        `;
    }


    // ================================================================
    // MAIN HTML
    // ================================================================

    const html = `

        <div style="
            padding:5px;
        ">

            <!-- ================================================ -->
            <!-- PROGRESS -->
            <!-- ================================================ -->

            <div style="
                margin-bottom:15px;
                padding:10px;
                border:1px solid var(--border-color);
                border-radius:5px;
            ">

                <div style="
                    font-size:16px;
                    font-weight:bold;
                    margin-bottom:5px;
                ">

                    ${escape_html(
                        report_name
                    )}

                </div>

                <div>

                    ${__(
                        "Report {0} of {1}",
                        [
                            report_position,
                            total_reports
                        ]
                    )}

                    &nbsp;&nbsp; | &nbsp;&nbsp;

                    ${__(
                        "Test {0} of {1}",
                        [
                            test_position,
                            total_tests
                        ]
                    )}

                </div>

            </div>


            <!-- ================================================ -->
            <!-- TEST -->
            <!-- ================================================ -->

            <div style="
                margin-bottom:15px;
            ">

                <span style="
                    font-size:15px;
                    font-weight:bold;
                ">
                    ${escape_html(
                        test.test_name
                    )}
                </span>

            </div>


            <!-- ================================================ -->
            <!-- STATUS -->
            <!-- ================================================ -->

            <div style="
                display:flex;
                gap:35px;
                margin-bottom:15px;
            ">

                <div>

                    <b>
                        ${__("Status")}
                    </b>

                    <br>

                    ${status_html}

                </div>


                <div>

                    <b>
                        ${__("Rows")}
                    </b>

                    <br>

                    ${result.row_count || 0}

                </div>

            </div>


            <!-- ================================================ -->
            <!-- FILTERS -->
            <!-- ================================================ -->

            <div style="
                margin-bottom:15px;
            ">

                <b>
                    ${__("Filters Used")}
                </b>


                <table class="table table-bordered"
                    style="
                        margin-top:7px;
                    ">

                    <thead>

                        <tr>

                            <th>
                                ${__("Field")}
                            </th>

                            <th>
                                ${__("Value")}
                            </th>

                        </tr>

                    </thead>

                    <tbody>

                        ${filter_html}

                    </tbody>

                </table>

            </div>


            ${error_html}


            <!-- ================================================ -->
            <!-- REPORT OUTPUT -->
            <!-- ================================================ -->

            ${
                !result.error
                ? `

                    <div style="
                        margin-top:15px;
                    ">

                        <b>
                            ${__("Report Output")}
                        </b>

                        <div id="rtt-result-table"
                            style="
                                margin-top:7px;
                                max-height:400px;
                                overflow:auto;
                                border:1px solid var(--border-color);
                            ">
                        </div>

                    </div>

                `
                : ""
            }

        </div>
    `;


    dialog.fields_dict
        .html
        .$wrapper
        .html(html);


    dialog.show();


    // ================================================================
    // RENDER RESULT
    // ================================================================

    if (
        result.columns &&
        result.columns.length &&
        result.data
    ) {

        render_test_table(
            dialog,
            result.columns,
            result.data
        );
    }


    // ================================================================
    // CONTINUE
    // ================================================================

    dialog.set_primary_action(
        get_continue_text(),
        function() {

            dialog.hide();

            continue_test();
        }
    );


    // ================================================================
    // STOP
    // ================================================================

    dialog.add_custom_action(
        __("Stop"),
        function() {

            stop_auto_test();

            dialog.hide();
        }
    );
}


// ====================================================================
// CONTINUE TEXT
// ====================================================================

function get_continue_text() {

    const next_test =
        RTT_TEST_STATE.test_index + 1;


    const total_tests =
        RTT_TEST_STATE.tests.length;


    const next_report =
        RTT_TEST_STATE.report_index + 1;


    const total_reports =
        RTT_TEST_STATE.reports.length;


    // ================================================================
    // NEXT TEST
    // ================================================================

    if (
        next_test <
        total_tests
    ) {

        return __(
            "Continue — Test {0} of {1}",
            [
                next_test + 1,
                total_tests
            ]
        );
    }


    // ================================================================
    // NEXT REPORT
    // ================================================================

    if (
        next_report <
        total_reports
    ) {

        return __(
            "Continue — Next Report {0} of {1}",
            [
                next_report + 1,
                total_reports
            ]
        );
    }


    return __("Finish");
}


// ====================================================================
// CONTINUE
// ====================================================================

function continue_test() {

    if (!RTT_TEST_STATE.running) {

        return;
    }


    RTT_TEST_STATE.test_index++;


    // ================================================================
    // MORE TESTS IN CURRENT REPORT
    // ================================================================

    if (
        RTT_TEST_STATE.test_index <
        RTT_TEST_STATE.tests.length
    ) {

        show_current_test();

        return;
    }


    // ================================================================
    // CURRENT REPORT FINISHED
    // ================================================================

    move_to_next_report();
}


// ====================================================================
// NEXT REPORT
// ====================================================================

function move_to_next_report() {

    RTT_TEST_STATE.report_index++;

    RTT_TEST_STATE.test_index = 0;

    RTT_TEST_STATE.tests = [];

    RTT_TEST_STATE.current_report = null;


    if (
        RTT_TEST_STATE.report_index >=
        RTT_TEST_STATE.reports.length
    ) {

        finish_all_tests();

        return;
    }


    load_next_report();
}


// ====================================================================
// STOP
// ====================================================================

function stop_auto_test() {

    RTT_TEST_STATE.running = false;


    if (RTT_TEST_STATE.dialog) {

        try {

            RTT_TEST_STATE.dialog.hide();

        } catch (e) {}
    }


    frappe.msgprint({

        title:
            __("Testing Stopped"),

        indicator:
            "orange",

        message:
            __("Automatic testing has been stopped.")
    });
}


// ====================================================================
// FINISH
// ====================================================================

function finish_all_tests() {

    RTT_TEST_STATE.running = false;


    const total =
        RTT_TEST_STATE.results.length;


    const passed =
        RTT_TEST_STATE.results.filter(
            function(result) {

                return result.status === "PASS";
            }
        ).length;


    const failed =
        total - passed;


    show_summary(
        total,
        passed,
        failed
    );
}


// ====================================================================
// SUMMARY
// ====================================================================

function show_summary(
    total,
    passed,
    failed
) {

    let rows = "";


    Object.keys(
        RTT_TEST_STATE.report_results
    ).forEach(
        function(report_name) {

            const results =
                RTT_TEST_STATE.report_results[
                    report_name
                ];


            const report_pass =
                results.filter(
                    function(r) {

                        return r.status === "PASS";
                    }
                ).length;


            const report_fail =
                results.length -
                report_pass;


            rows += `

                <tr>

                    <td>
                        ${escape_html(
                            report_name
                        )}
                    </td>

                    <td>
                        ${results.length}
                    </td>

                    <td style="color:green">
                        ${report_pass}
                    </td>

                    <td style="color:red">
                        ${report_fail}
                    </td>

                </tr>
            `;
        }
    );


    frappe.msgprint({

        title:
            __("Report Testing Complete"),

        indicator:
            failed
                ? "orange"
                : "green",

        wide:
            true,

        message: `

            <div>

                <div style="
                    display:flex;
                    gap:40px;
                    margin-bottom:20px;
                    font-size:15px;
                ">

                    <div>

                        <b>
                            ${__("Total Tests")}
                        </b>

                        <br>

                        ${total}

                    </div>


                    <div>

                        <b style="color:green">
                            ${__("Passed")}
                        </b>

                        <br>

                        ${passed}

                    </div>


                    <div>

                        <b style="color:red">
                            ${__("Failed")}
                        </b>

                        <br>

                        ${failed}

                    </div>

                </div>


                <table class="table table-bordered">

                    <thead>

                        <tr>

                            <th>
                                ${__("Report")}
                            </th>

                            <th>
                                ${__("Tests")}
                            </th>

                            <th>
                                ${__("Pass")}
                            </th>

                            <th>
                                ${__("Fail")}
                            </th>

                        </tr>

                    </thead>

                    <tbody>

                        ${rows}

                    </tbody>

                </table>

            </div>
        `
    });
}


// ====================================================================
// RENDER REPORT RESULT
// ====================================================================

function render_test_table(
    dialog,
    columns,
    data
) {

    const wrapper =
        dialog.fields_dict
            .html
            .$wrapper
            .find(
                "#rtt-result-table"
            );


    if (!wrapper.length) {

        return;
    }


    if (!Array.isArray(data)) {

        wrapper.html(
            "<i>No report data.</i>"
        );

        return;
    }


    let html = `

        <table class="table table-bordered table-hover">

            <thead>

                <tr>
    `;


    columns.forEach(
        function(column) {

            let label = "";


            if (
                typeof column ===
                "string"
            ) {

                label = column;

            } else {

                label =
                    column.label ||
                    column.fieldname ||
                    "";
            }


            html += `

                <th>
                    ${escape_html(
                        label
                    )}
                </th>
            `;
        }
    );


    html += `

                </tr>

            </thead>

            <tbody>
    `;


    data.forEach(
        function(row) {

            // Skip special chart/summary rows

            if (
                !row ||
                typeof row !==
                "object"
            ) {

                return;
            }


            html += "<tr>";


            columns.forEach(
                function(column) {

                    let fieldname = "";


                    if (
                        typeof column ===
                        "string"
                    ) {

                        fieldname =
                            column;

                    } else {

                        fieldname =
                            column.fieldname ||
                            "";
                    }


                    let value =
                        row[fieldname];


                    if (
                        value === undefined ||
                        value === null
                    ) {

                        value = "";
                    }


                    html += `

                        <td>
                            ${escape_html(
                                String(value)
                            )}
                        </td>
                    `;
                }
            );


            html += "</tr>";
        }
    );


    html += `

            </tbody>

        </table>
    `;


    wrapper.html(html);
}


// ====================================================================
// SHOW TEST ERROR
// ====================================================================

function show_test_error(
    report_name,
    error
) {

    frappe.msgprint({

        title:
            __("Test Preparation Error"),

        indicator:
            "red",

        wide:
            true,

        message: `

            <div>

                <b>
                    ${escape_html(
                        report_name
                    )}
                </b>

                <pre style="
                    margin-top:10px;
                    max-height:400px;
                    overflow:auto;
                    white-space:pre-wrap;
                ">${escape_html(
                    error || ""
                )}</pre>

            </div>
        `
    });
}


// ====================================================================
// SHOW REPORT JS
// ====================================================================

function show_report_js(
    report_name
) {

    frappe.call({

        method:
            "YOUR_APP.YOUR_MODULE.report.report_testing_tool.report_testing_tool.get_report_js_source",

        args: {

            report_name:
                report_name
        },

        freeze: true,

        freeze_message:
            __("Reading Javascript..."),

        callback: function(r) {

            if (
                !r.message ||
                !r.message.success
            ) {

                frappe.msgprint({

                    title:
                        __("Error"),

                    indicator:
                        "red",

                    message:
                        r.message &&
                        r.message.error
                            ? r.message.error
                            : __("Javascript not found.")
                });

                return;
            }


            const js =
                r.message.javascript ||
                "";


            const dialog =
                new frappe.ui.Dialog({

                    title:
                        __("JS - {0}", [
                            report_name
                        ]),

                    size:
                        "extra-large",

                    fields: [

                        {
                            fieldname:
                                "html",

                            fieldtype:
                                "HTML"
                        }
                    ]
                });


            dialog.fields_dict
                .html
                .$wrapper
                .html(`

                    <div style="
                        height:650px;
                        overflow:auto;
                        border:1px solid var(--border-color);
                    ">

                        <pre style="
                            padding:15px;
                            font-size:12px;
                            white-space:pre-wrap;
                        ">${escape_html(
                            js
                        )}</pre>

                    </div>
                `);


            dialog.show();
        }
    });
}


// ====================================================================
// COPY OBJECT
// ====================================================================

function copy_object(
    object
) {

    return Object.assign(
        {},
        object || {}
    );
}


// ====================================================================
// FORMAT TEST VALUE
// ====================================================================

function format_test_value(
    value
) {

    if (
        value === undefined
    ) {

        return "";
    }


    if (
        value === null
    ) {

        return "NULL";
    }


    if (
        typeof value ===
        "object"
    ) {

        try {

            return JSON.stringify(
                value
            );

        } catch (e) {

            return String(value);
        }
    }


    return String(value);
}


// ====================================================================
// ESCAPE HTML
// ====================================================================

function escape_html(
    value
) {

    return String(
        value ?? ""
    )
    .replace(
        /&/g,
        "&amp;"
    )
    .replace(
        /</g,
        "&lt;"
    )
    .replace(
        />/g,
        "&gt;"
    )
    .replace(
        /"/g,
        "&quot;"
    )
    .replace(
        /'/g,
        "&#039;"
    );
}