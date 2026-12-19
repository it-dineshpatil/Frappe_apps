async function clone_report(report,base_report){
    let choice = report.get_filter_value(base_report);
    let report_name = report.report_name;
    if (!choice) {
        frappe.msgprint("Select Report Choice first")
        return
    }

    let records = await frappe.db.get_value(
        "Hns Report Choice Details",
        {
            variant: choice,
            report_name: report_name
        },
        ["name"]
    );

    // let records = await frappe.db.get_list("Hns Report Choice Details", {
    //     filters: { variant: choice, report_name: report_name },
    //     fields:["name"]
    // });
    if (!records.message || !records.message.name) {
        frappe.msgprint("Record not found")
        return
    }
    let doc = await frappe.db.get_doc("Hns Report Choice Details", records.message.name);
    let d = new frappe.ui.Dialog({ 
        title: "Clone Report",
        fields: [
            {
                fieldtype: "Select",
                fieldname: "report_mode",
                label: "Report Mode",
                reqd: 1,
                options: "Details\nDetails+Summary\nOnly Summary\nPivot",
                columns: 6,
            },
            { 
                fieldname: "new_variant", 
                label: "New Name", 
                fieldtype: "Data", 
                reqd: 1 
            }],
        primary_action_label: "Clone",
        primary_action: async (values) => {
            let check = await frappe.db.get_value(
                "Hns Report Choice Details",
                {
                    variant: values.new_variant,
                    report_name: report_name
                },
                ["name"]
            );
            // let check = await frappe.db.get_list("Hns Report Choice Details", {
            //     filters: { variant: values.new_variant, report_name: report_name },
            //     fields: ["name"],
            //     limit: 1
            // });
            if (check.message?.name) {
                frappe.msgprint("Already exists")
                return;
            }

            delete doc.name;
            delete doc.creation;
            delete doc.modified;
            doc.variant = values.new_variant;
            doc.report_choice = values.new_variant;
            doc.report_mode = values.report_mode;

            await frappe.call({
                method: "frappe.client.insert",
                args: { doc: doc }
            });
            // frappe.msgprint("Cloned Successfully")
            frappe.show_alert({
                message: __( `Cloned Successfully...!!!` ),
                indicator: 'blue'
            }, 5);

            frappe.query_report.get_filter(base_report).df.options.push({"label":values.new_variant,"value":values.new_variant})
            frappe.query_report.get_filter(base_report).set_options()
            frappe.query_report.get_filter(base_report).set_value(values.new_variant)
            
            if (values.report_mode === "Pivot") {
                d.hide();
                open_pivot_designer(base_report, values.new_variant);
            }
            d.hide(); 
        }
    });
    d.show();
}

window.clone_report = clone_report;

async function allow_access(base_report){
    let choice = frappe.query_report.get_filter_value(base_report);
    let report_name = frappe.query_report.report_name;
    if (!choice) {
        frappe.msgprint("Select Report Choice first")
        return;
    }
    // let records = await frappe.db.get_list("Hns Report Choice Details", {
    //     filters: { variant: choice, report_name: report_name },
    //     fields: ["name", "allowed_user_list", "allowed_role_list"]
    // })
    let records = await frappe.db.get_value(
        "Hns Report Choice Details",
        {
            variant: choice,
            report_name: report_name
        },
        ["name", "allowed_user_list", "allowed_role_list"]
    );
    
    if (!records.message || !records.message.name) {
        frappe.msgprint("Record not found")
        return
    }
    let docname = records.message.name;

    let d = new frappe.ui.Dialog({
        title: "Allow Access",
        fields: [
            {
                fieldname: "user",
                label: "Select Allowed User",
                fieldtype: "MultiSelectPills",
                get_data: function(txt) {
                    return frappe.db.get_link_options("User", txt);
                },
                reqd: 1
            },
            {
                fieldname: "role",
                label: "Select Allowed Role",
                fieldtype: "MultiSelectPills",
                get_data: function(txt) {
                    return frappe.db.get_link_options("Role", txt);
                },
            }
        ],
        primary_action_label: "Allow",
        primary_action: async (values) => {
            let r = await frappe.call({
                method: "frappe.client.get",
                args: {
                    doctype: "Hns Report Choice Details",
                    name: docname
                }
            });
            let doc = r.message;
            if (!doc.select_allowed_user) {
                doc.select_allowed_user = [];
                doc.select_allowed_role = [];
            }
            let user_exists = doc.select_allowed_user.some(
                row => row.user_name === values.user
            );
            let role_exists = doc.select_allowed_role.some(
                row => row.role === values.role
            );
            if (user_exists && role_exists) {
                frappe.msgprint("User & Role already added")
                return;
            }

            for (let user of (values.user || [])) {
                let exists = doc.select_allowed_user.some(
                    row => row.user_name === user
                );

                if (!exists) {
                    doc.select_allowed_user.push({
                        user_name: user
                    });
                    doc.allowed_user_list = doc.select_allowed_user
                    .map(row => row.user_name)
                    .join(",");
                }
            }

            for (let role of (values.role || [])) {
                let exists = doc.select_allowed_role.some(
                    row => row.role === role
                );

                if (!exists) {
                    doc.select_allowed_role.push({
                        role: role
                    });

                    doc.allowed_role_list = doc.select_allowed_role
                    .map(row => row.role)
                    .join(",");
                }
            }
            await frappe.call("frappe.client.save", { doc })
            // frappe.msgprint("Access given successfully")
            frappe.show_alert({
                message: __( `Access given successfully...!!!` ),
                indicator: 'blue'
            }, 5);
            frappe.query_report.refresh()
            d.hide();
        }
    });
    if (records.message.allowed_user_list){   
        let allow_usr = records.message.allowed_user_list
        .replace(/,$/, "")
        .split(",");

        d.set_value("user",allow_usr)
    }

    if (records.message.allowed_role_list){   
        let allow_role = records.message.allowed_role_list
        .replace(/,$/, "")
        .split(",");
        
        d.set_value("role",allow_role)
    }

    d.show();
}

window.allow_access = allow_access;

async function delete_repo_choice(base_report){
    let choice = frappe.query_report.get_filter_value(base_report);
    let report_name = frappe.query_report.report_name;
    if (!choice) {
        frappe.msgprint("Please select Report Choice first")
        return;
    }

    frappe.confirm("Are you sure you want to delete this Report Choice?", async () => {
        // let records = await frappe.db.get_list("Hns Report Choice Details", {
        //     filters: {
        //         variant: choice,
        //         report_name: report_name
        //     },
        //     fields: ["name"]
        // });

        let records = await frappe.db.get_value(
            "Hns Report Choice Details",
            {
                variant: choice,
                report_name: report_name
            },
            ["name"]
        );

        if (!records.message || !records.message.name) {
            frappe.msgprint("Record not found");
            return;
        }

        await frappe.db.delete_doc(
            "Hns Report Choice Details",
            records.message.name
        );

        frappe.msgprint("Report Choice Deleted Successfully")

        let filter = frappe.query_report.get_filter(base_report);

        filter.df.options = filter.df.options.filter(
            opt => opt.value !== choice
        );

        filter.set_options();

        filter.set_value("");
    });
}

window.delete_repo_choice = delete_repo_choice;


function rename_field(report, base_report) {

    const filtered_columns = report.columns.filter(c => c.ar_index !== 0);

    let columns = report._all_columns || filtered_columns || [];

    columns = columns.filter(col => {
        return col.fieldname && !col.hidden;
    });

    let d = new frappe.ui.Dialog({
    title: __("Rename Field"),
    size: "small",
    fields: [
        {
            fieldtype: "Table",
            fieldname: "rename_fields",
            label: "",
            data: [],

            cannot_add_rows: true,
            cannot_delete_rows: true,
            in_place_edit: true,

            fields: [
                {
                    fieldtype: "Data",
                    fieldname: "fieldname",
                    label: __("Field Name"),
                    read_only: 1,
                    in_list_view: 1
                },
                {
                    fieldtype: "Data",
                    fieldname: "caption",
                    label: __("Caption"),
                    read_only: 0,
                    in_list_view: 1
                }
            ]
        }
    ],

    primary_action_label: __("OK"),
    primary_action: async function () {

        let rename_map = {};

        // Get existing rows from Frappe Table
        let rows =
            d.fields_dict.rename_fields.grid.get_data();

        rows.forEach(row => {

            if (
                row.fieldname &&
                row.caption !== undefined
            ) {
                rename_map[row.fieldname] =
                    row.caption;
            }

        });


        let report = frappe.query_report;

        report._renamed_fields = rename_map;

        if (report.columns) {

            report.columns.forEach(col => {

                if (
                    col.fieldname &&
                    rename_map[col.fieldname] !== undefined
                ) {

                    col.label =
                        rename_map[col.fieldname];

                }

            });
        }

        if (report._all_columns) {

            report._all_columns.forEach(col => {

                if (
                    col.fieldname &&
                    rename_map[col.fieldname] !== undefined
                ) {

                    col.label =
                        rename_map[col.fieldname];

                }

            });
        }

        let choice =
            frappe.query_report.get_filter_value(
                base_report
            );

        let report_name =
            frappe.query_report.report_name;


        // let records = await frappe.db.get_list(
        //     "Hns Report Choice Details",
        //     {
        //         filters: {
        //             variant: choice,
        //             report_name: report_name
        //         },
        //         fields: ["name"]
        //     }
        // );


        // if (!records.length) {

        //     frappe.msgprint(
        //         __("Report Choice not found.")
        //     );

        //     return;
        // }

        let records = await frappe.db.get_value(
            "Hns Report Choice Details",
            {
                variant: choice,
                report_name: report_name
            },
            ["name"]
        );

        if (!records.message || !records.message.name) {
            frappe.msgprint("Record not found");
            return;
        }

        let doc = await frappe.db.get_doc(
            "Hns Report Choice Details",
            records.message.name
        );

        let child_table = doc.items || [];

        child_table.forEach(row => {

            if (
                row.fieldname &&
                rename_map[row.fieldname] !== undefined
            ) {

                // Only update existing row
                row.label =
                    rename_map[row.fieldname];

            }

        });

        doc.items = child_table;

        await frappe.call({
            method: "frappe.client.save",
            args: {
                doc: doc
            }
        });

        frappe.query_report.refresh();


        d.hide();


        frappe.show_alert({
            message: __("Field names updated successfully."),
            indicator: "blue"
        }, 5);
    }
    });
    
    let rename_data = columns.map(col => ({
        fieldname: col.fieldname || "",
        caption: col.label || col.fieldname || ""
    }));
    
    d.fields_dict.rename_fields.df.data = rename_data;

    d.fields_dict.rename_fields.grid.refresh();
    
    d.show();

    d.$wrapper
    .closest(".modal")
    .find(".modal-dialog")
    .css({
        "max-width": "400px"
    });
    
    d.$wrapper
    .closest(".modal")
    .find(".modal-body")
    .css({
        "max-height": "500px",
        "overflow-y": "auto"
    });

    d.$wrapper.find(".grid-row-check").hide();
    d.$wrapper.find(".grid-heading-row .row-check").hide();
    d.$wrapper.find(".grid-row .row-check").hide();

    let grid = d.fields_dict.rename_fields.grid;

    grid.wrapper.on(
        "focus",
        'input[data-fieldname="caption"]',
        function () {
            this.select();
        }
    );


    // Enter -> move to next row's Caption field
    grid.wrapper.on(
        "keydown",
        'input[data-fieldname="caption"]',
        function (e) {

            if (e.which !== 13) {
                return;
            }

            e.preventDefault();
            e.stopPropagation();

            let $currentField = $(this);
            let $currentRow = $currentField.closest(".grid-row");

            // Get next grid row
            let $nextRow = $currentRow.next(".grid-row");

            // No next row
            if (!$nextRow.length) {
                return;
            }

            // Get Caption cell in next row
            let $nextCaption = $nextRow.find(
                '[data-fieldname="caption"]'
            );

            if (!$nextCaption.length) {
                return;
            }

            // Click the cell so Frappe puts it into edit mode
            setTimeout(() => {

                $nextCaption.click();

                // Wait for Frappe to create the input
                setTimeout(() => {

                    let $nextInput = $nextCaption.find("input");

                    if ($nextInput.length) {

                        $nextInput.focus();
                        $nextInput.select();

                    }

                }, 20);

            }, 10);
        }
    );
}

window.rename_field = rename_field