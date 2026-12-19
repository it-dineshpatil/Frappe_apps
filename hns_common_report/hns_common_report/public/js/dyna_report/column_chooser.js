async function open_column_chooser(report,base_report) {
    if (!report._column_cache) {
        report._column_cache = {};
    }
    const choice = report.get_filter_value(base_report);
    const filtered_columns = report.columns.filter(c => c.ar_index !== 0);

    if (!report._column_cache[choice]) {
        report._column_cache[choice] = {
            all_columns: filtered_columns.slice(),
            visible_columns: filtered_columns.map(c => c.fieldname)
        };
    }

    report._all_columns = report._column_cache[choice].all_columns;
    report._visible_columns = report._column_cache[choice].visible_columns;

    let rep_det_option = {}

    await frappe.model.with_doctype("Hns Report Choice Details Items", function () {
        let det_meta = frappe.get_meta("Hns Report Choice Details Items");
        $.map(det_meta.fields, function (d) {
            if (d.options){
                rep_det_option[d.fieldname] = d.options		
            }
        });
    })

    let report_name = frappe.query_report.report_name;
    // Get saved report choice
    let records = await frappe.db.get_value(
        "Hns Report Choice Details",
        {
            variant: choice,
            report_name: report_name
        },
        ["name", "report_mode"]
    );

    if(records.message.report_mode === "Pivot"){
        frappe.msgprint(__('This action is not supported for Pivot reports.'));
        return;
    }

    let doc = null;

    if (records.message?.name) {
        doc = await frappe.db.get_doc("Hns Report Choice Details",records.message.name);
    }

    let d = new frappe.ui.Dialog({ 
        title: "Column Chooser",
        size: "extra-large",
        fields: [
            {
                fieldtype: "Select",
                fieldname: "report_mode",
                label: "Report Mode",
                reqd: 1,
                options: "Details\nDetails+Summary\nOnly Summary",
                columns: 6
            },
            {
                fieldtype: "Column Break"
            },
            {
                fieldtype: "Check",
                fieldname: "hide_report_total",
                label: "Hide Report Total",
                columns: 6
            },
            {
                fieldtype: "Section Break"
            },
            { 
                fieldname: "html", 
                fieldtype: "HTML" 
            }
        ],
        primary_action_label: "Apply",
        primary_action(values) {
            if (values.report_mode === "Pivot") {
                d.hide();
                open_pivot_designer(base_report);
            }
            else{
                apply_columns(d, base_report,values,doc)
                d.hide();
            }
        },
        secondary_action_label: "Reset",
        secondary_action() {
            reset_columns(d)
        }
    });
    
    d.$wrapper.find(".section-break").css({
        "margin-top": "0px",
        "margin-bottom": "0px",
        "padding-top": "0px",
        "padding-bottom": "0px"
    });

    await frappe.require(
        "https://cdn.jsdelivr.net/npm/sortablejs@1.15.2/Sortable.min.js"
    );
    
    let html = `
        <style>
            #column-chooser-dialog {
                --primary: #3b82f6;
                --primary-dark: #2563eb;

                --bg: #f8fafc;
                --panel-bg: #dcedfc;
                --list-bg: #ffffff;
                --border: #b7d3ec;

                --text: #374151;
                --text-light: #ffffff;

                --search-bg: #ffffff;
                --search-border: #cbd5e1;

                --button-bg: #94d2fb;
                --button-icon: #222;

                --hover: linear-gradient(135deg,#6ba9ea,#9fd3fb);
                --active: linear-gradient(135deg,#4a90e2,#7fc1f8);

                --scroll-track: #f1f5f9;
                --scroll-thumb: #cbd5e1;

                --shadow: 0 8px 24px rgba(0,0,0,.08);
            }

            /* Dark theme */
            [data-theme="dark"] #column-chooser-dialog,
            body.dark #column-chooser-dialog,
            body[data-theme="dark"] #column-chooser-dialog {

                --bg: #1b1d22;
                --panel-bg: #262b33;
                --list-bg: #20242b;
                --border: #434b57;

                --text: #eceff4;
                --text-light: #ffffff;

                --search-bg: #2a2f38;
                --search-border: #505967;

                --button-bg: #3b82f6;
                --button-icon: #ffffff;

                --hover: linear-gradient(135deg,#3f7dd8,#5797f0);
                --active: linear-gradient(135deg,#2563eb,#3b82f6);

                --scroll-track: #2d333c;
                --scroll-thumb: #5b6572;

                --shadow: 0 8px 24px rgba(0,0,0,.35);
            }

            .column-chooser-container {
                display: flex;
                gap: 18px;
                align-items: stretch;
                padding: 10px;
                background: var(--bg);
                border-radius: 12px;
            }

            /* Left & Right Panels */

            .column-box {
                flex: 1;
                display: flex;
                flex-direction: column;
                background: var(--panel-bg);
                border: 1px solid var(--border);
                border-radius: 12px;
                padding: 14px 6px 6px 6px;
                box-shadow: var(--shadow);
                min-width: 200px;
            }

            .column-box h5 {
                margin: 0 0 12px;
                color: var(--text);
                font-weight: 600;
                text-align: center;
            }

            /* Search */

            .search-box {
                width: 100%;
                padding: 4px 12px;
                margin-bottom: 12px;
                background:var(--search-bg);
                color:var(--text);
                border: 1px solid var(--search-border);
                border-radius: 8px;
                font-size: 14px;
                transition: .25s;
                outline: none;
                box-sizing: border-box;
            }

            .search-box::placeholder{
                color:#8b95a7;
            }

            .search-box:focus {
                border-color: var(--primary);
                box-shadow: 0 0 0 3px rgba(59,130,246,.15);
            }

            /* List */
            
            .column-box select {
                flex: 1;
                min-height: 300px;
                width: 100%;
                border: 1px solid #aacbeb;
                border-radius: 6px;
                background: #ffffff;
            }
            
            .column-box select option {
                padding: 6px;
                border-bottom: 1px solid #dcdcdc;
            }
            .column-box select option:checked,
            .column-box select option:focus,
            .column-box select option:hover {
                background: linear-gradient(135deg, #4a90e2, #6bbcff) !important;
                color: #fff !important;
            }

            .field-list {
                flex: 1;
                height: 340px;
                min-height: 340px;
                max-height: 340px;
                margin: 0;
                padding: 0;
                list-style: none;
                border:1px solid var(--border);
                border-radius: 6px;
                background:var(--list-bg);
                overflow-y: auto;
                overflow-x: hidden;
            }

            .field-list li{
                padding:2px 10px;
                color:var(--text);
                align-items: center;
                border-bottom:1px solid var(--border);
                cursor:pointer;
                user-select:none;
            }

            .field-list li.active{
                background:var(--active);
                color:var(--text-light);
            }

            .field-list li:hover:not(.active) {
                background:var(--hover);
                color:var(--text-light);
            }

            .sortable-ghost{
                opacity:.4;
            }

            .sortable-chosen{
                background:#d6ebff;
            }

            body.dark .sortable-chosen,
            body[data-theme="dark"] .sortable-chosen{
                background:#334155;
            }

            .sortable-drag{
                background:var(--primary);
                color:white;
            }

            /* Button Groups */

            .button-box {
                display: flex;
                flex-direction: column;
                justify-content: center;
                gap: 12px;
            }

            /* Buttons */

            .move-btn {
                width: 52px;
                height: 52px;
                border: none;
                border-radius: 10px;
                background:var(--button-bg);
                cursor: pointer;
                transition: all .25s ease;
                display: flex;
                align-items: center;
                justify-content: center;
                box-shadow: 0 4px 12px rgba(0,0,0,.12);
            }

            .move-btn:hover {
                background:var(--primary-dark);
                transform: translateY(-2px);
            }

            .move-btn:active {
                transform: scale(.95);
            }

            .move-btn i {
                font-size: 20px;
                color:var(--button-icon);
                transition: .25s;
            }

            .move-btn:hover i {
                color: white;
            }

            #move_all_left i,
            #move_all_right i {
                font-size: 24px;
            }

            /* Scrollbar */

            .field-list::-webkit-scrollbar {
                width: 8px;
            }

            .field-list::-webkit-scrollbar-track {
                background:var(--scroll-track);
                border-radius: 10px;
            }

            .field-list::-webkit-scrollbar-thumb {
                background:var(--scroll-thumb);
                border-radius: 10px;
            }

            .field-list::-webkit-scrollbar-thumb:hover {
                background: #94a3b8;
            }

            /* ================================
            Group Field Context Menu
            ================================ */

            .group-field-context-menu {
                display: none;

                position: fixed;

                z-index: 1000000;

                min-width: 180px;

                background: #ffffff;
                color: #374151;

                border: 1px solid #cbd5e1;
                border-radius: 6px;

                box-shadow: 0 8px 24px rgba(0, 0, 0, .25);

                padding: 4px 0;

                font-size: 13px;
            }


            /* Main menu item */

            .context-menu-item {
                position: relative;

                display: flex;
                align-items: center;

                min-height: 34px;

                padding: 6px 10px;

                cursor: pointer;

                white-space: nowrap;

                background: #ffffff;
                color: #374151;
            }


            .menu-icon {
                width: 24px;

                margin-right: 6px;

                text-align: center;

                font-weight: 600;
            }


            .submenu-arrow {
                margin-left: auto;

                padding-left: 20px;

                font-size: 10px;
            }


            .date-format-submenu {
                display: none;

                position: fixed;

                z-index: 1000001;

                min-width: 160px;

                background: #ffffff;
                color: #374151;

                border: 1px solid #cbd5e1;
                border-radius: 6px;

                box-shadow: 0 8px 24px rgba(0, 0, 0, .25);

                padding: 4px 0;
            }


            /* Don't use the old absolute positioning */
            /*
            .context-menu-item.has-submenu:hover > .date-format-submenu {
                display: block;
            }
            */

            .summary-submenu {
                display: none;

                position: fixed;

                z-index: 1000001;

                min-width: 160px;

                background: #ffffff;
                color: #374151;

                border: 1px solid #cbd5e1;
                border-radius: 6px;

                box-shadow: 0 8px 24px rgba(0, 0, 0, .25);

                padding: 4px 0;
            }


            /* Don't use the old absolute positioning */
            /*
            .context-menu-item.has-submenu:hover > .summary-submenu {
                display: block;
            }
            */


            .date-format-item {
                display: flex;
                align-items: center;

                min-height: 30px;

                padding: 5px 10px;

                cursor: pointer;

                white-space: nowrap;

                background: #ffffff;
                color: #374151;
            }

            .date-format-item:hover {
                background: linear-gradient(135deg, #6ba9ea, #9fd3fb);
                color: #ffffff;
            }


            .date-format-icon {
                width: 28px;

                text-align: center;

                margin-right: 5px;

                font-weight: 600;
            }


            .date-format-item.selected {
                background: linear-gradient(135deg, #4a90e2, #7fc1f8);
                color: #ffffff;
            }

            
            .summary-item {
                display: flex;
                align-items: center;

                min-height: 30px;

                padding: 5px 10px;

                cursor: pointer;

                white-space: nowrap;

                background: #ffffff;
                color: #374151;
            }

            .summary-item:hover {
                background: linear-gradient(135deg, #6ba9ea, #9fd3fb);
                color: #ffffff;
            }


            .summary-icon {
                width: 28px;

                text-align: center;

                margin-right: 5px;

                font-weight: 600;
            }


            .summary-item.selected {
                background: linear-gradient(135deg, #4a90e2, #7fc1f8);
                color: #ffffff;
            }

            .show-total-checkbox {
                margin-right: 8px;
                cursor: pointer;
            }

            #color-picker-container {
                display: none;
                position: fixed;
                z-index: 1000002;

                background: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 6px;

                box-shadow: 0 8px 24px rgba(0, 0, 0, .25);

                padding: 8px;
            }
            .color-menu-item {
                position: relative;
                display: block;
            }

            .color-picker-inline {
                display: none;
                margin-top: -24px;
                padding: 4px 0;
            }

            .color-menu-item.color-open .color-picker-inline {
                display: block;
            }
            /* Responsive */

            @media (max-width: 900px) {
                .column-chooser-container {
                    flex-direction: column;
                }

                .button-box {
                    flex-direction: row;
                    justify-content: center;
                    flex-wrap: wrap;
                }

                .move-btn {
                    width: 48px;
                    height: 48px;
                }

                .column-box select {
                    min-height: 220px;
                }
            }
        </style>
        
        <div class="column-chooser-container" id="column-chooser-dialog">
            <div class="column-box">
                <h5><b>Hidden Fields</b></h5>
                <input type="text" id="search_hidden" class="search-box" placeholder="Search...">
                <ul id="hidden_fields" class="field-list"></ul>
            </div>
            <div class="button-box">
                <button class="move-btn" id="move_all_right"><i class="fa fa-angle-double-right"></i></button>
                <button class="move-btn" id="to_right"><i class="fa fa-caret-right"></i></button>
                <button class="move-btn" id="to_left"><i class="fa fa-caret-left"></i></button>
                <button class="move-btn" id="move_all_left"><i class="fa fa-angle-double-left"></i></button>
            </div>
            <div class="column-box">
                <h5><b>Visible Fields</b></h5>
                <input type="text" id="search_visible" class="search-box" placeholder="Search...">
                <ul id="visible_fields" class="field-list"></ul>
            </div>
            <div class="button-box">
                <button class="move-btn" id="move_up"><i class="fa fa-arrow-up"></i></button>
                <button class="move-btn" id="move_down"><i class="fa fa-arrow-down"></i></button>
            </div>
            <div class="column-box">
                <h5><b>Group Fields</b></h5>
                <input type="text" id="search_group" class="search-box" placeholder="Search...">
                <ul id="group_fields" class="field-list"></ul>
            </div>
        </div>
        
        <div id="group-field-context-menu" class="group-field-context-menu">
            <div class="context-menu-item" data-action="show-total">
                <input
                    type="checkbox"
                    class="show-total-checkbox"
                    id="show-total-checkbox"
                >
                <span>Show Total</span>
            </div>

            <div class="context-menu-item color-menu-item" data-action="color">
                <span>Color</span>

                <div class="color-picker-inline">
                    <div id="field-color-picker"></div>
                </div>
            </div>

            <div class="context-menu-item has-submenu" data-action="date-format-type">
                <span>Date Format</span>
                <span class="submenu-arrow">▶</span>

                <div class="date-format-submenu">

                </div>
            </div>

            <div class="context-menu-item has-submenu" data-action="summary-type">
                <span>Summery Type</span>
                <span class="submenu-arrow">▶</span>

                <div class="summary-submenu">

                </div>
            </div>
        </div>
    `;

    let wrapper = d.$wrapper;
    // let current_fields = report._visible_columns || [];
    let current_fields = [];

    if (doc && doc.items) {
        current_fields = doc.items
            .filter(row => Number(row.show_column) === 1)
            .sort((a, b) => Number(a.idx || 0) - Number(b.idx || 0))
            .map(row => row.fieldname);
    }

    d.fields_dict.html.$wrapper.html(html);

    let color_control = frappe.ui.form.make_control({
        parent: wrapper.find("#field-color-picker"),
        df: {
            fieldtype: "Color",
            fieldname: "field_color",
            label: "",

            change: function () {

                if (!context_field || !context_field.length) {
                    return;
                }

                let color = color_control.get_value();

                let settings =
                    context_field.data("group-settings") || {};

                settings.color = color;

                context_field.data(
                    "group-settings",
                    settings
                );
            }
        },
        render_input: true
    });

    color_control.refresh();

    let group_map = {};
    let total_map = {};
    let date_format_map = {};
    let summary_type_map = {};
    let color_map = {};

    if (doc) {
        d.set_value(
            "report_mode",
            doc.report_mode || "Details"
        );

        d.set_value(
            "hide_report_total",
            doc.hide_report_total || 0
        );

        doc.items.forEach(row => {
            if (row.group) {
                group_map[row.fieldname] = Number(row.group);
            }
            total_map[row.fieldname] = Number(row.total || 0);
            if (row.date_format) {
                date_format_map[row.fieldname] = row.date_format;
            }
            if (row.summary_type) {
                summary_type_map[row.fieldname] = row.summary_type;
            }
            if (row.color) {
                color_map[row.fieldname] = row.color;
            }
        });
    }

    // let group_fieldnames = Object.keys(group_map).sort(
    //     (a, b) => group_map[a] - group_map[b]
    // );

    let group_columns = [];
    let visible_columns = [];
    let hidden_columns = [];

    report._all_columns.forEach(col => {
        let fieldname = col.fieldname;

        if (group_map[fieldname]) {
            group_columns.push(col);
        }
        else if (current_fields.includes(fieldname)) {
            visible_columns.push(col);
        }
        else {
            hidden_columns.push(col);
        }
    });

    // Group Fields → use group number
    group_columns.sort((a, b) => {
        return Number(group_map[a.fieldname] || 0) -
            Number(group_map[b.fieldname] || 0);
    });

    // Visible Fields → use idx/current_fields order
    visible_columns.sort((a, b) => {
        return current_fields.indexOf(a.fieldname) -
            current_fields.indexOf(b.fieldname);
    });

    let columns_to_render = [
        ...group_columns,
        ...visible_columns,
        ...hidden_columns
    ];

    columns_to_render.forEach(col => {
        // if (!current_fields.includes(col.fieldname)) {
        //     return;
        // }

        let target;

        if (group_map[col.fieldname]) {
            target = "#group_fields";
        }
        else if (current_fields.includes(col.fieldname)) {
            target = "#visible_fields";
        }
        else {
            target = "#hidden_fields";
        }

        let saved_color =
            color_map[col.fieldname] || "";

        wrapper.find(target).append(`
            <li data-field="${col.fieldname}">
                <span class="field-label">${col.label}</span>

                <span
                    class="field-color-indicator"
                    style="
                        background-color: ${saved_color || "transparent"};
                        ${saved_color ? "" : "display:none;"}
                    "
                ></span>
            </li>
        `);

        const li = wrapper.find(
            `${target} li[data-field="${col.fieldname}"]`
        );

        li.data("group-settings", {
            show_total: Number(total_map[col.fieldname] || 0) === 1,
            date_format: date_format_map[col.fieldname] || null,
            summary_type: summary_type_map[col.fieldname] || null,
            color: color_map[col.fieldname] || null
        });
    });


    wrapper.find('#visible_fields li:first').addClass("active");

    wrapper.on("click", ".field-list li", function (e) {
        if (!e.ctrlKey) {
            $(this).siblings().removeClass("active");
        }
        $(this).toggleClass("active");
    });
    
    let context_field = null;
    let context_fieldname = null;

    wrapper.on(
        "contextmenu",
        "#group_fields li, #visible_fields li",
        function (e) {
            e.preventDefault();
            e.stopPropagation();

            context_field = $(this);
            context_fieldname = $(this).data("field");

            let menu = wrapper.find("#group-field-context-menu");
            
            // let current_col = report._all_columns.find(
            //     col => col.fieldname === context_fieldname
            // );
            
            let current_col = doc.items.find(
                col => col.fieldname === context_fieldname
            );

            let is_date_field =
                current_col && current_col.fieldtype === "Date";

            let is_summary_type =
                current_col &&
                ["Int", "Float", "Currency"].includes(current_col.fieldtype);

            let is_visible_field =
                $(this).closest("#visible_fields").length > 0;

            let is_group_fields =
                $(this).closest("#group_fields").length > 0;


            // Show Total
            menu.find('[data-action="show-total"]')
                .toggle(is_summary_type || is_group_fields);


            // Date Format
            menu.find('[data-action="date-format-type"]')
                .toggle(is_date_field);


            // Summary Type
            menu.find('[data-action="summary-type"]')
                .toggle(is_visible_field && is_summary_type);


            // Color
            menu.find('[data-action="color"]')
                .toggle(is_group_fields);

            let has_visible_action =
                menu.find(".context-menu-item").filter(function () {
                    return $(this).css("display") !== "none";
                }).length > 0;
            
            if (!has_visible_action) {
                menu.hide();
                return;
            }


            // Field settings
            let field_data =
                context_field.data("group-settings") || {};

            color_control.set_value(field_data.color || "");

            let show_total = !!field_data.show_total;


            // Show Total checkbox
            menu.find("#show-total-checkbox")
                .prop("checked", show_total);

            menu.find('[data-action="show-total"]')
                .toggleClass("total-enabled", show_total);


            // Date format selected
            menu.find(".date-format-item")
                .removeClass("selected");

            if (field_data.date_format) {
                menu.find(
                    `.date-format-item[data-value="${field_data.date_format}"]`
                ).addClass("selected");
            }


            // Summary selected
            menu.find(".summary-item")
                .removeClass("selected");

            if (field_data.summary_type) {
                menu.find(
                    `.summary-item[data-value="${field_data.summary_type}"]`
                ).addClass("selected");
            }


            // Show menu
            menu.css({
                display: "block",
                left: e.clientX + "px",
                top: e.clientY + "px"
            });
        }
    );

    // wrapper.find('[data-action="color"]').on("click", function (e) {
    //     e.preventDefault();
    //     e.stopPropagation();

    //     if (!context_field || !context_field.length) {
    //         return;
    //     }

    //     let color_item = $(this);

    //     color_item.toggleClass("color-open");
    // });
    wrapper.on("click", '[data-action="color"]', function (e) {
        e.stopPropagation();

        let color_picker = wrapper.find(".color-picker-inline");

        color_picker.show();

        $(this).addClass("color-open");

        // Load current field's saved color
        if (context_field && context_field.length) {
            let settings =
                context_field.data("group-settings") || {};

            color_control.set_value(settings.color || "");
        }
    });
    

    $(document).off("click.groupFieldMenu").on("click.groupFieldMenu", function (e) {

        // Click inside context menu
        if ($(e.target).closest("#group-field-context-menu").length) {
            return;
        }

        // Click on a field
        if (
            $(e.target).closest("#group_fields li").length ||
            $(e.target).closest("#visible_fields li").length
        ) {
            wrapper.find("#group-field-context-menu").hide();

            wrapper.find(".color-picker-inline").hide();

            wrapper.find('[data-action="color"]')
                .removeClass("color-open");

            return;
        }

        // Click inside Frappe color picker
        if (
            $(e.target).closest(
                ".color-picker-popover, .color-picker, .color-picker-container"
            ).length
        ) {
            return;
        }

        // IMPORTANT: don't close when clicking Color button
        if ($(e.target).closest('[data-action="color"]').length) {
            return;
        }

        // Otherwise close everything
        wrapper.find("#group-field-context-menu").hide();

        wrapper.find(".color-picker-inline").hide();

        wrapper.find('[data-action="color"]')
            .removeClass("color-open");
    });
    

    wrapper.find('[data-action="show-total"]').on("click", function (e) {

        e.stopPropagation();

        if (!context_field || !context_field.length) {
            return;
        }

        let settings = context_field.data("group-settings") || {};

        settings.show_total = !settings.show_total;

        context_field.data("group-settings", settings);

        wrapper.find("#show-total-checkbox")
            .prop("checked", settings.show_total);

        // Update menu state
        $(this).toggleClass(
            "total-enabled",
            settings.show_total
        );
    });

    wrapper.find('[data-action="date-format-type"]').on("click", function (e) {

        e.preventDefault();
        e.stopPropagation();

        let parent = $(this);
        let submenu = parent.find(".date-format-submenu");

        // Populate date formats
        submenu.empty();

        let date_formats = rep_det_option.date_format || "";

        let settings = context_field.data("group-settings") || {};
        let current_date_format = settings.date_format || "";

        date_formats
        .split(/\r?\n/)
        .map(opt => opt.trim())
        .filter(Boolean)
        .forEach(format => {

            let is_selected = format === current_date_format;

            let item = $(`
                <div
                    class="date-format-item ${is_selected ? "selected" : ""}"
                    data-value="${frappe.utils.escape_html(format)}"
                >
                    <span>${frappe.utils.escape_html(format)}</span>
                </div>
            `);

            item.on("click", function (e) {

                e.preventDefault();
                e.stopPropagation();

                if (!context_field || !context_field.length) {
                    return;
                }

                let date_format = $(this).data("value");

                let settings =
                    context_field.data("group-settings") || {};

                settings.date_format = date_format;

                context_field.data(
                    "group-settings",
                    settings
                );

                submenu.find(".date-format-item")
                    .removeClass("selected");

                $(this).addClass("selected");

                submenu.hide();

                wrapper
                    .find("#group-field-context-menu")
                    .hide();
            });

            submenu.append(item);
        });

        let contextMenu = wrapper.find("#group-field-context-menu");
        let chooser = wrapper.find("#column-chooser-dialog");

        submenu.css({
            display: "block",
            visibility: "hidden"
        });

        let submenuWidth = submenu.outerWidth();
        let submenuHeight = submenu.outerHeight();

        let itemRect = this.getBoundingClientRect();
        let menuRect = contextMenu[0].getBoundingClientRect();
        let chooserRect = chooser[0].getBoundingClientRect();

        let spaceRight = chooserRect.right - menuRect.right;
        let spaceLeft = menuRect.left - chooserRect.left;

        let left;

        if (spaceRight >= submenuWidth + 5) {
            left = menuRect.right + 2;
        }
        else if (spaceLeft >= submenuWidth + 5) {
            left = menuRect.left - submenuWidth - 2;
        }
        else {
            left = menuRect.left - submenuWidth - 2;
        }

        let top = itemRect.top;

        if (top + submenuHeight > window.innerHeight) {
            top = window.innerHeight - submenuHeight - 5;
        }

        if (top < 5) {
            top = 5;
        }

        submenu.css({
            display: "block",
            position: "fixed",
            left: left + "px",
            top: top + "px",
            visibility: "visible",
            zIndex: 99999
        });
    });


    wrapper.find('[data-action="summary-type"]').on("click", function (e) {

        e.preventDefault();
        e.stopPropagation();

        let parent = $(this);
        let submenu = parent.find(".summary-submenu");
        // Populate date formats
        submenu.empty();

        let summary_type = rep_det_option.summary_type || "";

        let settings = context_field.data("group-settings") || {};
        let current_summary_type = settings.summary_type || "";

        summary_type
        .split(/\r?\n/)
        .map(opt => opt.trim())
        .filter(Boolean)
        .forEach(format => {

            let is_selected = format === current_summary_type;

            let item = $(`
                <div class="summary-item ${is_selected ? "selected" : ""}" data-value="${frappe.utils.escape_html(format)}">
                    <span>${frappe.utils.escape_html(format)}</span>
                </div>
            `);

            item.on("click", function (e) {

                e.preventDefault();
                e.stopPropagation();

                if (!context_field || !context_field.length) {
                    return;
                }

                let summary_type = $(this).data("value");

                let settings =
                    context_field.data("group-settings") || {};

                settings.summary_type = summary_type;

                context_field.data(
                    "group-settings",
                    settings
                );

                submenu.find(".date-format-item")
                    .removeClass("selected");

                $(this).addClass("selected");

                submenu.hide();

                wrapper
                    .find("#group-field-context-menu")
                    .hide();
            });

            submenu.append(item);
        });

        let contextMenu = wrapper.find("#group-field-context-menu");
        let chooser = wrapper.find("#column-chooser-dialog");

        // Temporarily show it so we can calculate its size
        submenu.css({
            display: "block",
            visibility: "hidden"
        });

        let submenuWidth = submenu.outerWidth();
        let submenuHeight = submenu.outerHeight();

        let itemRect = this.getBoundingClientRect();
        let menuRect = contextMenu[0].getBoundingClientRect();
        let chooserRect = chooser[0].getBoundingClientRect();

        let spaceRight = chooserRect.right - menuRect.right;
        let spaceLeft = menuRect.left - chooserRect.left;

        let left;

        if (spaceRight >= submenuWidth + 5) {
            left = menuRect.right + 2;
        }
        else if (spaceLeft >= submenuWidth + 5) {
            left = menuRect.left - submenuWidth - 2;
        }
        else {
            left = menuRect.left - submenuWidth - 2;
        }

        let top = itemRect.top;

        if (top + submenuHeight > window.innerHeight) {
            top = window.innerHeight - submenuHeight - 5;
        }

        if (top < 5) {
            top = 5;
        }

        submenu.css({
            display: "block",
            position: "fixed",
            left: left + "px",
            top: top + "px",
            visibility: "visible",
            zIndex: 99999
        });
    });


    // Move Right    
    wrapper.find('#to_right').click(() => {
        wrapper.find("#hidden_fields li.active")
            .removeClass("active")
            .appendTo(wrapper.find("#visible_fields"));
    });

    // Move left
    wrapper.find('#to_left').click(() => {
        wrapper.find("#visible_fields li.active")
            .removeClass("active")
            .appendTo(wrapper.find("#hidden_fields"));
    });
    // Search Hidden Fields
    wrapper.find('#search_hidden').on('keyup', function () {
        let value = $(this).val().toLowerCase()
        wrapper.find("#hidden_fields li").filter(function () {
            $(this).toggle($(this).text().toLowerCase().includes(value));
        })
    });
    // Search Visible Fields
    wrapper.find('#search_visible').on('keyup', function () {
        let value = $(this).val().toLowerCase();
        wrapper.find('#visible_fields li').filter(function () {
            $(this).toggle($(this).text().toLowerCase().includes(value))
        })
    });
    // Move Up
    wrapper.find('#move_up').click(() => {
        let item = wrapper.find("#visible_fields li.active").first();

        if (item.prev().length) {
            item.prev().before(item);
        }
    });
    // Move Down
    wrapper.find('#move_down').click(() => {
        let item = wrapper.find("#visible_fields li.active").last();

        if (item.next().length) {
            item.next().after(item);
        }
    });
    // Move ALL
    wrapper.find('#move_all_right').click(() => {
        wrapper.find("#hidden_fields li")
            .appendTo(wrapper.find('#visible_fields'))
    });
    
    // Move ALL
    wrapper.find('#move_all_left').click(() => {
        wrapper.find('#visible_fields li')
            .appendTo(wrapper.find('#hidden_fields'))
    });
    d.show();

    let html_rep_choi = "";
    let html_rep_set = "";
    
    html_rep_choi = `<h5 style="padding-top: 10px; padding-left: 20px;"><a href="${frappe.utils.get_form_link(
        "Hns Report Choice Details",records.message?.name,false,
    )}" target="_blank" style="color: crimson;">Report Choice</a></h5>`;

    await frappe.db.exists("Hns Report Setting", frappe.query_report.report_name).then((exists) => {
        if (exists){                            
            html_rep_set = `<h5 class = "hdr" style="padding-top: 10px;padding-left: 20px;"><a href="${frappe.utils.get_form_link(
                    "Hns Report Setting",
                    frappe.query_report.report_name,
                    false,                                
                )}" target="_blank" style="color: dodgerblue;">Report Header Setting</a></h5>`;
            
        }
        else{
            html_rep_set = `<h5 class = "hdr" style="padding-top: 10px;padding-left: 20px;"><a onclick="return hns.report.create_report_header_setting('${frappe.query_report.report_name}')"
                style="color: dodgerblue;">Create Report Header Setting</a></h5>`;
        }
    })

    d.header.find(".fill-width.flex.title-section").append(html_rep_choi)
    d.header.find(".fill-width.flex.title-section").append(html_rep_set)

    // frappe.call({
    //     method: "hns_common_report.hns_common_reports.doctype.hns_report_choice_details.hns_report_choice_details.get_detail",
    //     args: {
    //         report: d.get_field("report").value || frappe.query_report.report_name,
    //         base_report: d.get_field("base_report_name").value || frappe.query_report.get_filter_value(base_report),
    //     },
    //     callback: async function (r) {
    //         console.log("line 1375",r)
    //         await frappe.db.exists("Hns Report Setting", frappe.query_report.report_name).then((exists) => {
    //             if (exists){                            
    //                 html_rep_set = `<h5 class = "hdr" style="padding-top: 10px;padding-right: 20px;"><a href="${frappe.utils.get_form_link(
    //                         "Hns Report Setting",
    //                         frappe.query_report.report_name,
    //                         false,                                
    //                     )}" target="_blank" style="color: dodgerblue;">Report Header Setting</a></h5>`;
                    
    //             }
    //             else{
    //                 html_rep_set = `<h5 class = "hdr" style="padding-top: 10px;padding-right: 20px;"><a onclick="return hns.report.create_report_header_setting('${frappe.query_report.report_name}')"
    //                     style="color: dodgerblue;">Create Report Header Setting</a></h5>`;
    //             }
    //         })

                
    //         html_rep_choi = `<h5 style="padding-top: 10px;padding-right: 20px;"><a href="${frappe.utils.get_form_link(
    //                 "Hns Report Choice Details",r.message[0].name,false,                           
    //             )}" target="_blank" style="color: crimson;">Report Choice</a></h5>`;                    

            
    //         d.header.find(".fill-width.flex.title-section").append(html_rep_choi)
    //         d.header.find(".fill-width.flex.title-section").append(html_rep_set)
    //     },
    // });   

    new Sortable(wrapper.find("#hidden_fields")[0], {
        group: "columns",
        animation: 150,
        ghostClass: "sortable-ghost"
    });

    new Sortable(wrapper.find("#visible_fields")[0], {
        group: "columns",
        animation: 150,
        ghostClass: "sortable-ghost",
        onAdd: function (evt) {
            if (evt.from.id === "hidden_fields") {
                let li = $(evt.item);
                let settings = li.data("group-settings") || {};

                settings.show_total = true;
                settings.summary_type = "sum";

                li.data("group-settings", settings);
            }
        }
    });

    new Sortable(wrapper.find("#group_fields")[0], {
        group: "columns",
        animation: 150,
        ghostClass: "sortable-ghost",
        onAdd: function (evt) {
            if (evt.from.id === "visible_fields") {
                let li = $(evt.item);
                let settings = li.data("group-settings") || {};

                settings.show_total = true;

                li.data("group-settings", settings);
            }
        }
    });
}

async function apply_columns(d, base_report, values, doc) {
    let wrapper = d.$wrapper
    let report = frappe.query_report

    let selected_ids = [];
    let group_ids = [];

    let total_map = {};
    let date_format_map = {};
    let summary_type_map = {};
    let color_map = {};

    // Visible fields
    wrapper.find('#visible_fields li').each(function () {
        let fieldname = $(this).data("field");

        selected_ids.push(fieldname);

        let settings = $(this).data("group-settings") || {};

        total_map[fieldname] = settings.show_total ? 1 : 0;
        date_format_map[fieldname] = settings.date_format || "";

        summary_type_map[fieldname] = settings.summary_type || "";
    });

    // Group fields
    wrapper.find('#group_fields li').each(function () {
        let fieldname = $(this).data("field");

        group_ids.push(fieldname);
        let settings = $(this).data("group-settings") || {};
    
        total_map[fieldname] = settings.show_total ? 1 : 0;
        date_format_map[fieldname] = settings.date_format || "";
        color_map[fieldname] = settings.color || "";
    });

    // report._visible_columns = selected_ids;
    const column_map = {};
    report._all_columns.forEach(col => {
        column_map[col.fieldname] = col;
    });

    // Preserve order from visible_fields
    // report.columns = selected_ids
    //     .map(id => column_map[id])
    //     .filter(Boolean);

    // report.render_datatable();

    // let choice = frappe.query_report.get_filter_value(base_report);
    // let report_name = frappe.query_report.report_name;

    // let records = await frappe.db.get_value(
    //     "Hns Report Choice Details",
    //     {
    //         variant: choice,
    //         report_name: report_name
    //     },
    //     ["name", "report_mode"]
    // );

    // let doc = await frappe.db.get_doc("Hns Report Choice Details", records.message.name);

    let child_table = doc.items;

    let child_map = {};

    child_table.forEach(row => {
        child_map[row.fieldname] = row;
    });

    let new_rows = [];

    // Visible columns
    let new_idx = 1;
    selected_ids.forEach(fieldname => {
        if (child_map[fieldname]) {
            let row = child_map[fieldname];
            row.show_column = 1;
            row.idx = new_idx++;
            new_rows.push(row);
        }
    });

    // Hidden columns
    child_table.forEach(row => {

        if (!selected_ids.includes(row.fieldname)) {

            row.show_column = 0;
            row.idx = new_idx++;

            new_rows.push(row);
        }

        row.group = "";
        row.total = 0;

        if (total_map[row.fieldname]) {
            row.total = total_map[row.fieldname];
        }

        if (date_format_map[row.fieldname]) {
            row.date_format = date_format_map[row.fieldname];
        }

        if (summary_type_map[row.fieldname]) {
            row.summary_type = summary_type_map[row.fieldname];
        }

        if (color_map[row.fieldname]) {
            row.color = color_map[row.fieldname];
        }
    });

    // // Reset group and total
    // child_table.forEach(row => {
    //     row.group = "";
    //     row.total = 0;
    // });

    // Set group
    group_ids.forEach((fieldname, index) => {
        if (child_map[fieldname]) {
            child_map[fieldname].group = index + 1;
        }
    });

    // Set total for BOTH visible fields and group fields
    // Object.keys(total_map).forEach(fieldname => {
    //     if (child_map[fieldname]) {
    //         child_map[fieldname].total =
    //             total_map[fieldname] || 0;
    //     }
    // });

    // // Set date format
    // Object.keys(date_format_map).forEach(fieldname => {
    //     if (child_map[fieldname]) {
    //         child_map[fieldname].date_format =
    //             date_format_map[fieldname] || "";
    //     }
    // });

    // Object.keys(summary_type_map).forEach(fieldname => {
    //     if (child_map[fieldname]) {
    //         child_map[fieldname].summary_type =
    //             summary_type_map[fieldname] || "";
    //     }
    // });

    // Object.keys(color_map).forEach(fieldname => {
    //     if (child_map[fieldname]) {
    //         child_map[fieldname].color =
    //             color_map[fieldname] || "";
    //     }
    // });

    report._all_columns.forEach(col => {
        col.hidden = !selected_ids.includes(col.fieldname);
    });
    // new_rows.forEach((row, i) => {
    //     row.idx = i + 1;
    // });
    
    doc.items = new_rows;
    doc.report_mode = values.report_mode
    doc.hide_report_total = values.hide_report_total

    await frappe.call({
        method: "frappe.client.save",
        args: {
            doc: doc
        }
    });
    frappe.show_alert({
        message: __( `Columns updated...!!!` ),
        indicator: 'blue'
    }, 5);
    frappe.query_report.refresh()
}

function reset_columns(d) {
    let report = frappe.query_report
    report.columns = report._all_columns.slice();
    report.render_datatable();
    let wrapper = d.$wrapper;
    wrapper.find('#hidden_fields').empty();
    wrapper.find('#visible_fields').empty();

    report._all_columns.forEach(col => {
        let col_id = col.fieldname || col.id || col.label
        let label = col.label || col.fieldname || col.id
        wrapper.find('#visible_fields').append(`
            <li data-field="${col_id}">
                ${label}
            </li>
        `);
    });
}


window.open_column_chooser = open_column_chooser;