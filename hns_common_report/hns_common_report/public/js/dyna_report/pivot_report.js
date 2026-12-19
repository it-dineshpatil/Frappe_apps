const HNS_PIVOT_ITEMS_FIELDNAME = "items";

// Column Area business rule: only ONE field is allowed here.
const COLUMN_AREA_ZONE_ID = "zone_column";
const COLUMN_AREA_MAX_FIELDS = 1;

let _pivot_select_options_cache = null;


async function get_pivot_select_options() {
    if (_pivot_select_options_cache) return _pivot_select_options_cache;

    let options = { summary_type: [], date_format: [] };
    await frappe.model.with_doctype("Hns Report Choice Details Items", function () {
        let meta = frappe.get_meta("Hns Report Choice Details Items");
        meta.fields.forEach(f => {
            if (f.fieldname === "summary_type" && f.options) {
                options.summary_type = f.options.split("\n").filter(Boolean);
            }
            if (f.fieldname === "date_format" && f.options) {
                options.date_format = f.options.split("\n").filter(Boolean);
            }
        });
    });

    _pivot_select_options_cache = options;
    return options;
}

async function open_pivot_designer(base_report, new_choice = null) {
    let choice = new_choice || frappe.query_report.get_filter_value(base_report);
    let report_name = frappe.query_report.report_name;

    if (!choice) {
        frappe.msgprint("Select Report Choice first");
        return;
    }

    let records = await frappe.db.get_value(
        "Hns Report Choice Details",
        {
            variant: choice,
            report_name: report_name
        },
        ["name"]
    );

    if (!records.message) {
        frappe.msgprint("Record not found");
        return;
    }

    let docname = records.message.name;
    let doc = await frappe.db.get_doc("Hns Report Choice Details", docname);

    // Gate: Pivot Designer only works when Report Mode is "Pivot"
    if (doc.report_mode !== "Pivot") {
        frappe.msgprint(
            "Pivot Designer only works when Report Mode is Pivot "
        );
        return;
    }

    let items = doc[HNS_PIVOT_ITEMS_FIELDNAME] || [];
    let select_options = await get_pivot_select_options();

    let d = new frappe.ui.Dialog({
        title: "Pivot Designer",
        size: "medium",
        fields: [{ fieldname: "pivot_html", fieldtype: "HTML" }],
        primary_action_label: "Save",
        primary_action: async () => {
            await save_pivot_layout(d, doc);
        }
    });

        // Inject 2 iOS-style toggle switches right next to "Pivot Designer" title
    d.$wrapper.find(".modal-title").html(`
    <div>Pivot Designer</div>
    <span class="pv-header-toggles">
        <span class="pv-toggle-item">
            <label class="pv-switch">
                <input type="checkbox" id="toggle_remove_zero_row" ${doc.remove_zero_row_total ? "checked" : ""}>
                <span class="pv-switch-slider"></span>
            </label>
            <span class="pv-toggle-text">Remove Zero Row Total</span>
        </span>
        <span class="pv-toggle-item">
            <label class="pv-switch">
                <input type="checkbox" id="toggle_remove_zero_col" ${doc.remove_zero_col_total ? "checked" : ""}>
                <span class="pv-switch-slider"></span>
            </label>
            <span class="pv-toggle-text">Remove Zero Col Total</span>
        </span>
    </span>
    `);

    d.fields_dict.pivot_html.$wrapper.html(build_pivot_designer_html());
    let wrapper = d.$wrapper;

    const ZONE_BY_AREA = {
        "": "list_filter",
        "Row": "list_row",
        "Column": "list_column",
        "Value": "list_data"
    };

    items.forEach(row => {
        if (!row.fieldname) return;
        let target = ZONE_BY_AREA[row.pivot_area] || "list_filter";
        let $row = build_pivot_row(row, select_options);
        wrapper.find(`#${target}`).append($row);
    });

    setup_pivot_dragdrop(wrapper);
    setup_pivot_options_toggle(wrapper);
    setup_pivot_suffix_updates(wrapper);
    update_pivot_empty_hints(wrapper);
    update_zone_controls(wrapper);
    refresh_pivot_suffixes(wrapper);

    // FIX: this handler was broken (referenced undefined `fieldtype` /
    // `$summary` and never actually called .toggle()), so the search box
    // threw a ReferenceError on every keystroke and never filtered anything.
    wrapper.find("#search_filter").on("keyup", function () {
        let val = $(this).val().toLowerCase();
        wrapper.find("#list_filter .pivot-row").each(function () {
            $(this).toggle($(this).find(".pivot-row-label").text().toLowerCase().includes(val));
        });
    });

    d.show();
}


function build_pivot_designer_html() {
    return `
    <style>
        :root {
            --pv-primary: #3b82f6;
            --pv-primary-dark: #2563eb;

            --pv-bg: #f8fafc;
            --pv-panel-bg: #dcedfc;
            --pv-list-bg: #ffffff;
            --pv-border: #b7d3ec;

            --pv-text: #374151;
            --pv-text-light: #ffffff;
            --pv-text-muted: #5b6b82;

            --pv-search-bg: #ffffff;
            --pv-search-border: #cbd5e1;

            --pv-count-bg: #ffffff;
            --pv-count-border: #aacbeb;
            --pv-count-text: #4a90e2;

            --pv-hover: linear-gradient(135deg,#6ba9ea,#9fd3fb);
            --pv-panel-accent: #4a90e2;
            --pv-panel-border: #dbe7f7;

            --pv-icon-filter: #e2a03f;
            --pv-icon-row: #28a745;
            --pv-icon-column: #4a90e2;
            --pv-icon-data: #e14e4e;

            --pv-shadow: 0 8px 24px rgba(0,0,0,.08);
            --pv-shadow-soft: 0 4px 12px rgba(0,0,0,.12);
        }

        [data-theme="dark"],
        body[data-theme="dark"],
        body.dark {
            --pv-primary: #3b82f6;
            --pv-primary-dark: #2563eb;

            --pv-bg: #1b1d22;
            --pv-panel-bg: #262b33;
            --pv-list-bg: #20242b;
            --pv-border: #434b57;

            --pv-text: #eceff4;
            --pv-text-light: #ffffff;
            --pv-text-muted: #9aa5b5;

            --pv-search-bg: #2a2f38;
            --pv-search-border: #505967;

            --pv-count-bg: #2a2f38;
            --pv-count-border: #505967;
            --pv-count-text: #7fb8ff;

            --pv-hover: linear-gradient(135deg,#3f7dd8,#5797f0);
            --pv-panel-accent: #3b82f6;
            --pv-panel-border: #3a4150;

            --pv-icon-filter: #e2a03f;
            --pv-icon-row: #34d058;
            --pv-icon-column: #5797f0;
            --pv-icon-data: #f16b6b;

            --pv-shadow: 0 8px 24px rgba(0,0,0,.35);
            --pv-shadow-soft: 0 4px 12px rgba(0,0,0,.3);
        }

        .pivot-wrapper {
            display:flex; flex-direction:column; gap:10px;
            max-width:640px; margin:0 auto;
            background: var(--pv-bg);
            padding: 10px;
            border-radius: 12px;
        }
        .pivot-grid {
            display:grid;
            grid-template-columns: 1fr 1fr;
            grid-template-rows: 1fr 1fr;
            gap:12px;
        }
        .pivot-box {
            background: var(--pv-panel-bg);
            border: 1px solid var(--pv-border);
            border-radius:6px;
            padding:6px;
            box-shadow: var(--pv-shadow);
            transition:all .15s ease;
            display:flex;
            flex-direction:column;
        }
        .pivot-box.dragover {
            border-color: var(--pv-primary);
            box-shadow: 0 0 0 3px rgba(59,130,246,.25);
        }
        .pivot-box h6 {
            display:flex; align-items:center; gap:6px;
            font-weight:600; margin-bottom:6px; color: var(--pv-text);
            text-transform:uppercase; font-size:11px; letter-spacing:.4px;
        }
        .pivot-box .zone-count {
            background: var(--pv-count-bg); color: var(--pv-count-text);
            border-radius:10px;
            padding:0 7px; font-size:10.5px; font-weight:600;
            border:1px solid var(--pv-count-border);
        }
        #zone_filter h6 i { color: var(--pv-icon-filter); }
        #zone_row h6 i { color: var(--pv-icon-row); }
        #zone_column h6 i { color: var(--pv-icon-column); }
        #zone_data h6 i { color: var(--pv-icon-data); }

        /* Reduced-width, fixed-height scrollable LIST (Column-Chooser style) */
        .pivot-list {
            list-style:none; margin:0; padding:0;
            height:185.8px;
            overflow-y:auto;
            border:1px solid var(--pv-border);
            border-radius:px;
            background: var(--pv-list-bg);
            box-shadow: inset 0 1px 3px rgba(0,0,0,0.1);
        }
        .pivot-row {
            display:flex;
            align-items:center;
            gap:6px;
            padding:6px 6px;
            border-bottom:1px solid var(--pv-border);
            font-size:12px;
            color: var(--pv-text);
            cursor:grab;
            background: var(--pv-list-bg);
        }
        .pivot-row:last-child { border-bottom:1px solid var(--pv-border); }
        .pivot-row:hover {
            background: var(--pv-hover) !important;
            color: var(--pv-text-light) !important;
        }
        .pivot-row:hover .gear-toggle { color: var(--pv-text-light); }
        .pivot-row.dragging { opacity:.35; }
        .pivot-row-label { flex:1; }

        /* Insertion indicator lines for reordering up/down within a list */
        .pivot-row.drop-above { box-shadow: inset 0 2px 0 0 var(--pv-primary); }
        .pivot-row.drop-below { box-shadow: inset 0 -2px 0 0 var(--pv-primary); }

        .pivot-row .gear-toggle {
            display:none; /* only shown per update_zone_controls() rules */
            color: var(--pv-text-muted); cursor:pointer; font-size:12px;
            padding:2px 5px; border-radius:5px;
        }

        /* .show-gear = row is currently allowed to open its options panel:
           - any row inside Data Area
           - a Date/Datetime row inside Row Area / Column Area
           - ANY row inside Column Area (needed for the Total toggle) */
        .pivot-row.show-gear { cursor:pointer; }
        .pivot-row.show-gear .gear-toggle { display:inline-block; }

        /* Options panel — elevated card style, opens right under its row */
        .pivot-options-panel {
            display:none;
            margin:2px 6px 6px 16px;
            padding:5px 8px;
            background: var(--pv-list-bg);
            border:1px solid var(--pv-panel-border);
            border-left:3px solid var(--pv-panel-accent);
            border-radius:6px;
            box-shadow:0 2px 6px rgba(74,144,226,0.12);
            gap:12px;
            flex-wrap:wrap;
            align-items:flex-end;
            font-size:12px;
        }
        .pivot-options-panel.open { display:flex; }
        .pivot-options-panel .opt-group { display:flex; flex-direction:column; gap:3px; }
        .pivot-options-panel label {
            font-size:10px; color: var(--pv-text-muted); text-transform:uppercase;
            letter-spacing:.4px; font-weight:600;
        }
        .pivot-options-panel select {
            font-size:12px; padding:4px 6px; border:1px solid var(--pv-search-border);
            border-radius:5px; min-width:110px; background: var(--pv-search-bg);
            color: var(--pv-text); cursor:pointer;
        }
        .pivot-options-panel select:focus {
            outline:none; border-color: var(--pv-primary);
            box-shadow:0 0 0 2px rgba(59,130,246,.15);
        }
        /* Total toggle (Column Area only) */
        .pivot-options-panel .opt-group.total-group {
            flex-direction:row;
            align-items:center;
            gap:6px;
        }
        .pivot-options-panel .opt-total {
            cursor:pointer;
        }

        .pivot-search {
            width:100%; padding:4px 6px; margin-bottom:6px;
            border:1px solid var(--pv-search-border); border-radius:2px; font-size:12px;
            background: var(--pv-search-bg); color: var(--pv-text);
            box-sizing: border-box;
        }
        .pivot-search::placeholder { color: var(--pv-text-muted); }

        .pivot-empty-hint { color: var(--pv-text-muted); font-size:11px; font-style:italic; padding:8px; text-align:center; }

        /* Scrollbar — matches Column Chooser's field-list scrollbar */
        .pivot-list::-webkit-scrollbar { width: 8px; }
        .pivot-list::-webkit-scrollbar-track { background: var(--pv-bg); border-radius: 10px; }
        .pivot-list::-webkit-scrollbar-thumb { background: var(--pv-border); border-radius: 10px; }
        .pivot-list::-webkit-scrollbar-thumb:hover { background: var(--pv-primary); }


        /* iOS-style toggle switches next to dialog title */
        .pv-header-toggles {
            display:flex;
            align-items:center;
            justify-content:center;
            gap:20px;
            width:100%;
            margin-top:8px;
            padding-top:8px;
        }
        .pv-toggle-item {
            display:inline-flex;
            align-items:center;
            gap:7px;
        }
        .pv-toggle-item .pv-toggle-text {
            font-size:11px;
            font-weight:600;
            color: var(--pv-primary);
            text-transform:none;
            letter-spacing:0;
        }
        .pv-switch { position:relative; display:inline-block; width:34px; height:19px; flex-shrink:0; }
        .pv-switch input { opacity:0; width:0; height:0; position:absolute; }
        .pv-switch-slider {
            position:absolute; inset:0; cursor:pointer;
            background:#c9d3e0; transition:.2s; border-radius:19px;
        }
        .pv-switch-slider:before {
            content:""; position:absolute; height:15px; width:15px; left:2px; bottom:2px;
            background:#fff; transition:.2s; border-radius:50%;
            box-shadow:0 1px 3px rgba(0,0,0,.3);
        }
        .pv-switch input:checked + .pv-switch-slider { background: var(--pv-primary); }
        .pv-switch input:checked + .pv-switch-slider:before { transform: translateX(15px); }
        [data-theme="dark"] .pv-switch-slider,
        body.dark .pv-switch-slider { background:#4a5160; }
    </style>

    <div class="pivot-wrapper">
        <div class="pivot-grid">
            <div class="pivot-box" id="zone_filter" data-zone="">
                <h6><i class="fa fa-filter"></i> Filter Area </h6>
                <input type="text" class="pivot-search" id="search_filter" placeholder="Search fields...">
                <ul class="pivot-list" id="list_filter"></ul>
            </div>
             <div class="pivot-box" id="zone_column" data-zone="Column" >
                <h6><i class="fa fa-columns"></i> Column Area </h6>
                <ul style="height: 219px;" class="pivot-list" id="list_column"></ul>
            </div>
            <div class="pivot-box" id="zone_row" data-zone="Row">
                <h6><i class="fa fa-align-justify"></i> Row Area </h6>
                <ul  style="height: 219px;"class="pivot-list" id="list_row"></ul>
            </div>
            <div class="pivot-box" id="zone_data" data-zone="Value">
                <h6><i class="fa fa-calculator"></i> Data Area </h6>
                <ul  style="height: 219px;" class="pivot-list" id="list_data"></ul>
            </div>
        </div>
    </div>`;
}


function build_pivot_row(row, select_options) {
    let fieldname = row.fieldname;
    let label = row.label || row.fieldname;
    let fieldtype = String(row.fieldtype || "").trim();

    let is_date_field = ["date", "datetime"].includes(fieldtype.toLowerCase());

    let summary_options_html =
        select_options.summary_type
            .map(o => `<option value="${o}" ${row.summary_type === o ? "selected" : ""}>${o}</option>`)
            .join("");

    let date_format_options_html =
        select_options.date_format
            .map(o => `<option value="${o}" ${row.date_format === o ? "selected" : ""}>${o}</option>`)
            .join("");

    let $li = $(`
        <li class="pivot-row ${is_date_field ? "is-date-field" : ""}" draggable="true"
            data-fieldname="${fieldname}"
            data-fieldtype="${fieldtype}"
            data-label="${label}">
            <span class="pivot-row-label">${label}</span>
            <i class="fa fa-sliders gear-toggle" title="Field options"></i>
        </li>
    `);

    let $panel = $(`<li class="pivot-options-panel"></li>`);
    $panel.append(`
        <div class="opt-group summary-group">
            <label>Summary Type</label>
            <select class="opt-summary-type">${summary_options_html}</select>
        </div>
    `);
    if (is_date_field) {
        $panel.append(`
            <div class="opt-group date-group">
                <label>Date Format</label>
                <select class="opt-date-format">${date_format_options_html}</select>
            </div>
        `);
    }

    // Total toggle — only shown/enabled when this row sits in Column Area
    // (visibility is controlled dynamically in update_zone_controls, since a
    // row's zone can change any time via drag/drop).
    $panel.append(`
        <div class="opt-group total-group">
            <label style="margin-bottom:0;">
                <input type="checkbox" class="opt-total" ${row.total ? "checked" : ""}>
                Show Total
            </label>
        </div>
    `);

     $panel.append(`
        <div class="opt-group unique-group">
            <label style="margin-bottom:0;">
                <input type="checkbox" class="opt-unique" ${row.is_unique_pivot_col ? "checked" : ""}>
                Show Unique
            </label>
        </div>
    `);

    $li.data("panel", $panel);
    return $li;
}

function setup_pivot_options_toggle(wrapper) {
    wrapper.on("click", ".pivot-row", function (e) {
        let $row = $(this);
        if (!$row.hasClass("show-gear")) return;

        let $panel = $row.data("panel");
        if (!$panel) return;

        if (!$panel.parent().length) {
            $row.after($panel);
        }
        $panel.toggleClass("open");
    });
}
// IF You Want give hint like label(Sum),label(Unique),label(total) then use this.... 
// function update_pivot_row_suffix($row) {
//     let base_label = $row.attr("data-label") || $row.find(".pivot-row-label").text();
//     let $panel = $row.data("panel");

//     let zone_id = $row.closest(".pivot-box").attr("id");
//     let in_data_area = zone_id === "zone_data";
//     let in_row_or_column = zone_id === "zone_row" || zone_id === "zone_column";
//     let in_column_area = zone_id === COLUMN_AREA_ZONE_ID;
//     let in_row_area = zone_id == "zone_row"; 
//     let is_date_field = $row.hasClass("is-date-field");

//     let parts = [];

//     if ($panel) {
//         if (in_data_area) {
//             let $summary = $panel.find(".opt-summary-type");
//             if ($summary.length && $summary.val()) {
//                 parts.push($summary.val().toLowerCase());
//             }
//         }
//         if ((in_data_area || in_row_or_column) && is_date_field) {
//             let $dateFmt = $panel.find(".opt-date-format");
//             if ($dateFmt.length && $dateFmt.val()) {
//                 parts.push($dateFmt.val());
//             }
//         }
//         if (in_column_area) {
//             let $total = $panel.find(".opt-total");
//             if ($total.length && $total.is(":checked")) {
//                 parts.push("total");
//             }
//         }
//         if (in_row_area) { 
//             let $unique = $panel.find(".opt-unique");
//             if ($unique.length && $unique.is(":checked")) {
//                 parts.push("unique");
//             }
//         }
//     }

//     let suffix = parts.length ? ` (${parts.join(", ")})` : "";
//     $row.find(".pivot-row-label").text(base_label + suffix);
// }

// otherwise Use this for simple label
function update_pivot_row_suffix($row) {
    let base_label = $row.attr("data-label") || $row.find(".pivot-row-label").text();
    $row.find(".pivot-row-label").text(base_label);
}

function refresh_pivot_suffixes(wrapper) {
    wrapper.find(".pivot-row").each(function () {
        update_pivot_row_suffix($(this));
    });
}

function close_all_pivot_panels(wrapper) {
    wrapper.find(".pivot-row").each(function () {
        let $panel = $(this).data("panel");
        if ($panel) $panel.removeClass("open");
    });
}

function setup_pivot_suffix_updates(wrapper) {
    wrapper.on("change", ".opt-summary-type, .opt-date-format, .opt-total, .opt-unique", function () {
        let $panel = $(this).closest(".pivot-options-panel");
        let $row = $panel.prev(".pivot-row");
        if ($row.length) update_pivot_row_suffix($row);
    });
}


function column_area_limit_exceeded(wrapper, target_zone_id, source_zone_id) {
    if (target_zone_id !== COLUMN_AREA_ZONE_ID) return false;
    if (source_zone_id === COLUMN_AREA_ZONE_ID) return false; 

    let current_count = wrapper.find("#list_column .pivot-row").length;

    if (current_count >= COLUMN_AREA_MAX_FIELDS) {
        frappe.msgprint({
            title: __("Not Allowed"),
            message: __("Only 1 field is allowed in the Column Area."),
            indicator: "orange"
        });
        return true;
    }
    return false;
}

function setup_pivot_dragdrop(wrapper) {
    wrapper.on("dragstart", ".pivot-row", function (e) {
        e.originalEvent.dataTransfer.setData("text/plain", $(this).data("fieldname"));
        e.originalEvent.dataTransfer.effectAllowed = "move";
        $(this).addClass("dragging");
        close_all_pivot_panels(wrapper);
    });
    wrapper.on("dragend", ".pivot-row", function () {
        $(this).removeClass("dragging");
        wrapper.find(".pivot-box").removeClass("dragover");
    });

    wrapper.on("dragenter", ".pivot-box", function (e) {
        e.preventDefault();
    });

    wrapper.on("dragover", ".pivot-box", function (e) {
        e.preventDefault();
        e.originalEvent.dataTransfer.dropEffect = "move";
        $(this).addClass("dragover");
    });

    wrapper.on("dragleave", ".pivot-box", function (e) {
        if (!$(this).has(e.relatedTarget).length && this !== e.relatedTarget) {
            $(this).removeClass("dragover");
        }
    });

    wrapper.on("dragover", ".pivot-row", function (e) {
        e.preventDefault();
        e.stopPropagation();

        let $target = $(this);
        let rect = this.getBoundingClientRect();
        let offset = e.originalEvent.clientY - rect.top;

        $target.removeClass("drop-above drop-below");
        if (offset < rect.height / 2) {
            $target.addClass("drop-above");
        } else {
            $target.addClass("drop-below");
        }
    });

    wrapper.on("dragleave", ".pivot-row", function () {
        $(this).removeClass("drop-above drop-below");
    });


    wrapper.on("drop", ".pivot-row", function (e) {
        e.preventDefault();
        e.stopPropagation();

        let $target = $(this);
        let insert_above = $target.hasClass("drop-above");
        $target.removeClass("drop-above drop-below");

        let fieldname = e.originalEvent.dataTransfer.getData("text/plain");
        if (!fieldname) return;

        let $row = wrapper.find(`.pivot-row[data-fieldname="${fieldname}"]`);
        if (!$row.length || $row.is($target)) return;

        // Column Area 1-field limit check
        let target_zone_id = $target.closest(".pivot-box").attr("id");
        let source_zone_id = $row.closest(".pivot-box").attr("id");
        if (column_area_limit_exceeded(wrapper, target_zone_id, source_zone_id)) {
            return;
        }

        
        let $panel = $row.data("panel");
        if ($panel) {
            $panel.removeClass("open").detach();
            if (target_zone_id === COLUMN_AREA_ZONE_ID && source_zone_id !== COLUMN_AREA_ZONE_ID) {
                $panel.find(".opt-total").prop("checked", true);
            }
        }

        if (insert_above) {
            $target.before($row);
        } else {
            $target.after($row);
        }

        update_pivot_empty_hints(wrapper);
        update_zone_controls(wrapper);
        refresh_pivot_suffixes(wrapper); // zone/eligibility may have changed
    });

    wrapper.on("drop", ".pivot-box", function (e) {
        e.preventDefault();
        e.stopPropagation();
        $(this).removeClass("dragover");

        let fieldname = e.originalEvent.dataTransfer.getData("text/plain");
        if (!fieldname) return;

        let $row = wrapper.find(`.pivot-row[data-fieldname="${fieldname}"]`);
        if (!$row.length) return;

        // Column Area 1-field limit check
        let target_zone_id = $(this).attr("id");
        let source_zone_id = $row.closest(".pivot-box").attr("id");
        if (column_area_limit_exceeded(wrapper, target_zone_id, source_zone_id)) {
            return;
        }

        let $panel = $row.data("panel");
        if ($panel) {
            $panel.removeClass("open").detach();
            if (target_zone_id === COLUMN_AREA_ZONE_ID && source_zone_id !== COLUMN_AREA_ZONE_ID) {
                $panel.find(".opt-total").prop("checked", true);
            }
        }

        $(this).find(".pivot-list").append($row);

        update_pivot_empty_hints(wrapper);
        update_zone_controls(wrapper);
        refresh_pivot_suffixes(wrapper);
    });
}

function update_zone_controls(wrapper) {
    wrapper.find(".pivot-row").each(function () {
        let $row = $(this);
        let zone_id = $row.closest(".pivot-box").attr("id");
        let is_date_field = $row.hasClass("is-date-field");

        let in_data_area = zone_id === "zone_data";
        let in_row_or_column = zone_id === "zone_row" || zone_id === "zone_column";
        let in_column_area = zone_id === COLUMN_AREA_ZONE_ID;
        let in_row_area = zone_id === "zone_row";
        // Gear/options panel is available for: Data Area rows, date fields in
        // Row/Column Area, and now ALSO any row in Column Area (so the Total
        // toggle is reachable even for non-date fields).
        let show_gear = in_data_area || (in_row_or_column && is_date_field) || in_column_area || in_row_area;

        $row.toggleClass("in-data-area", in_data_area);
        $row.toggleClass("show-gear", show_gear);

        let $panel = $row.data("panel");
        if (!$panel) return;

        if (!show_gear) {
            $panel.removeClass("open").detach();
        } else {
            $panel.find(".summary-group").toggle(in_data_area);
            $panel.find(".date-group").toggle((in_data_area || in_row_or_column) && is_date_field);
            $panel.find(".total-group").toggle(in_column_area);
            $panel.find(".unique-group").toggle(in_row_area);
        }
    });
}


function update_pivot_empty_hints(wrapper) {
    ["list_row", "list_column", "list_data"].forEach(id => {
        let box = wrapper.find(`#${id}`);
        box.find(".pivot-empty-hint").remove();
        if (!box.find(".pivot-row").length) {
            box.append(`<li class="pivot-empty-hint">Drag fields here...</li>`);
        }
    });
}


async function save_pivot_layout(d, doc) {
    let wrapper = d.$wrapper;

    let area_map = {};
    let show_column_map = {};
    let summary_type_map = {};
    let date_format_map = {};
    let total_map = {};
    let unique_map = {};

    const ZONE_TO_AREA = {
        list_filter: "",
        list_row: "Row",
        list_column: "Column",
        list_data: "Value"
    };

    Object.keys(ZONE_TO_AREA).forEach(list_id => {
        wrapper.find(`#${list_id} .pivot-row`).each(function () {
            let $row = $(this);
            let fieldname = $row.data("fieldname");
            area_map[fieldname] = ZONE_TO_AREA[list_id];

            show_column_map[fieldname] = (list_id === "list_filter") ? 0 : 1;

            let $panel = $row.data("panel");
            if (!$panel) return;

            if (list_id === "list_data") {
                let $summary = $panel.find(".opt-summary-type");
                if ($summary.length) summary_type_map[fieldname] = $summary.val();
            }

            if (list_id === "list_column") {
                let $total = $panel.find(".opt-total");
                if ($total.length) total_map[fieldname] = $total.is(":checked") ? 1 : 0;
            }
             if (list_id === "list_row") { 
                let $unique = $panel.find(".opt-unique");
                if ($unique.length) unique_map[fieldname] = $unique.is(":checked") ? 1 : 0;
            }

            let $dateFmt = $panel.find(".opt-date-format");
            if ($dateFmt.length) date_format_map[fieldname] = $dateFmt.val();
        });
    });

    let fresh_doc = doc
    let child_items = fresh_doc[HNS_PIVOT_ITEMS_FIELDNAME] || [];

    child_items.forEach(row => {
        if (row.fieldname in area_map) {
            row.pivot_area = area_map[row.fieldname];
            row.show_column = show_column_map[row.fieldname];

            if (row.fieldname in summary_type_map) {
                row.summary_type = summary_type_map[row.fieldname];
            }
            if (row.fieldname in date_format_map) {
                row.date_format = date_format_map[row.fieldname];
            }
            if (row.fieldname in total_map) {
                row.total = total_map[row.fieldname];
            }
            if (row.fieldname in unique_map) { 
                row.is_unique_pivot_col = unique_map[row.fieldname];
            }
        }
    });
    fresh_doc[HNS_PIVOT_ITEMS_FIELDNAME] = child_items;

     // Patch the 2 header toggle switches onto the parent doc
    fresh_doc.remove_zero_row_total = wrapper.find("#toggle_remove_zero_row").is(":checked") ? 1 : 0;
    fresh_doc.remove_zero_col_total = wrapper.find("#toggle_remove_zero_col").is(":checked") ? 1 : 0;

    await frappe.call({
        method: "frappe.client.save",
        args: { doc: fresh_doc }
    });

    frappe.msgprint("Pivot layout saved successfully");
    d.hide();

    if (frappe.query_report && frappe.query_report.refresh) {
        frappe.query_report.refresh();
    }
}


window.open_pivot_designer = open_pivot_designer;

async function toggle_column_chooser(button, report, base_report) {
    let choice = frappe.query_report.get_filter_value(base_report);
    let report_name = frappe.query_report.report_name;

    let records = await frappe.db.get_value(
        "Hns Report Choice Details",
        {
            variant: choice,
            report_name: report_name
        },
        ["report_mode"]
    );

    let is_pivot = records.message &&
                   records.message.report_mode === "Pivot";

    $(button).toggle(!is_pivot);
}

window.toggle_column_chooser = toggle_column_chooser