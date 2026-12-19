frappe.ui.form.on('Report', {
    report_name: function (frm) {
        if (frm.is_new() && frm.doc.report_name && frm.doc.ref_doctype && frm.doc.report_type == 'Script Report') {
           add_create_report_button(frm)
        }
    },
    report_type: function (frm) {
        if (frm.is_new() && frm.doc.report_name && frm.doc.ref_doctype && frm.doc.report_type == 'Script Report') {
           add_create_report_button(frm)
        } 
    },
    ref_doctype: function (frm) {
       if (frm.is_new() && frm.doc.report_name && frm.doc.ref_doctype && frm.doc.report_type == 'Script Report') {
           add_create_report_button(frm)
        } 
    }
});

async function add_create_report_button(frm) {
    let rep_det_option = {}; 
    frappe.model.with_doctype("Hns Report Choice Details Items", function () {
        let det_meta = frappe.get_meta("Hns Report Choice Details Items");
        rep_det_option["fieldtype"] = [];
        $.map(det_meta.fields, function (d) {
            if (d.options) {
                rep_det_option[d.fieldname] = d.options.split("\n");
            }
        });
        rep_det_option["fieldtype"].push("MultiSelectList");
    });
    let ai_setting = null;
    await frappe.call({
    method: "frappe.client.get_list",
    args: {
        doctype: "Hns AI Setting",
        filters: { name: "Groq" },
        pluck: "name"
    }
    }).then(r => {
        ai_setting = r.message[0];
        // console.log(r.message);
    });
    frm.add_custom_button('Create Report', () => {
        const d = new frappe.ui.Dialog({
            title: 'Run SQL Query',
            size: "extra-large",
            fields: [
                {
                    fieldname: 'ai_query',
                    label: 'Ask to AI For SQL Query',
                    fieldtype: 'Data',
                    reqd: 0,                    
                    hidden: ai_setting ? 0 : 1
                },
                {
                    fieldname: 'ai_execute_btn',
                    fieldtype: 'Button',
                    label: 'Ask AI',
                    hidden: ai_setting ? 0 : 1,
                    click: function () {
                        let values = d.fields_dict["ai_query"].get_value();
                        if (!values) {
                            frappe.msgprint(__('Please enter AI Query'));
                            return;
                        }

                        frappe.call({
                            method: 'hns_common_report.utils.report_generate.ask_ai_query',
                            args: { ask_ai: values },
                            freeze: true,
                            freeze_message: 'Running query...',
                            callback: function (r) {
                                if (r.message) {                                                                      
                                    d.fields_dict["query"].set_value(r.message)
                                }
                            }
                        });
                    }
                },
                {
                    fieldname: 'query',
                    label: 'SQL Query',
                    fieldtype: 'Long Text',
                    reqd: 1
                },
                {
                    fieldname: 'execute_btn',
                    fieldtype: 'Button',
                    label: 'Execute',
                    click: function () {
                        // let values = d.get_values();
                        let values = d.fields_dict["query"].get_value();
                        if (!values) {
                            frappe.msgprint(__('Please enter SQL Query'));
                            return;
                        }

                        frappe.call({
                            method: 'hns_common_report.utils.report_generate.execute_query',
                            args: { query: values },
                            freeze: true,
                            freeze_message: 'Running query...',
                            callback: function (r) {
                                if (r.message) {
                                    // console.log("Columns received:", r.message);

                                    d.fields_dict.columns_table.df.data = r.message;
                                    d.fields_dict.columns_table.grid.refresh();
                                  
                                    d.fields_dict.columns_table.grid.refresh();
                                    d.fields_dict.columns_table.$wrapper.show();
                                    d.fields_dict.all_show.$wrapper.show();
                                    d.fields_dict.generate_btn.$wrapper.show();
                                }
                            }
                        });
                    }
                },
                {
                    fieldname: 'col_break',
                    fieldtype: 'Column Break'
                },
                {
                    fieldname: 'all_show',
                    label: 'All Columns Show',
                    fieldtype: 'Check',
                    onchange: function () {
                        let checked = d.get_value('all_show') ? 1 : 0;
                        let grid = d.fields_dict.columns_table.grid;
            
                        grid.df.data.forEach(row => {
                            row.show = checked;
                        });
            
                        grid.refresh();
                    }
                },
                {
                    fieldname: 'columns_table',
                    label: 'Columns',
                    fieldtype: 'Table',
                    cannot_add_rows: true,
                    cannot_delete_rows: false,
                    fields: [
                        {
                            fieldname: 'show',
                            label: 'Show',
                            fieldtype: 'Check',
                            in_list_view: 1,
                            columns: 2
                        },
                        {
                            fieldname: 'is_filter',
                            label: 'Is Filter',
                            fieldtype: 'Check',
                            in_list_view: 1,
                            columns: 2
                        },
                        {
                            fieldname: 'label',
                            label: 'Label',
                            fieldtype: 'Data',
                            in_list_view: 1
                        },
                        {
                            fieldname: 'field',
                            label: 'Field Name',
                            fieldtype: 'Data',
                            read_only: 1
                        },
                        {
                            fieldname: 'field_type',
                            label: 'Field Type',
                            fieldtype: 'Select',
                            options: rep_det_option.fieldtype,
                            in_list_view: 1
                        },
                        {
                            fieldname: 'option',
                            label: 'Option',
                            fieldtype: 'Small Text',
                            in_list_view: 1
                        },
                        {
                            fieldname: 'doctype',
                            label: 'Doctype',
                            fieldtype: 'Link',
                            options: 'DocType',
                            in_list_view: 1,
                            get_query: function () {
                                return {
                                    filters: {
                                        issingle: 0,
                                        istable: 0
                                    }
                                };
                            }
                        },
                        {
                            fieldname: 'width',
                            label: 'Width',
                            fieldtype: 'Int',
                            in_list_view: 1
                        },
                        {
                            fieldname: 'precision',
                            label: 'Precision',
                            fieldtype: 'Int',
                            in_list_view: 1
                        }
                    ]
                },
                {
                    fieldname: 'generate_btn',
                    fieldtype: 'Button',
                    label: 'Generate',
                    click: function () {
                        let table_data = d.fields_dict.columns_table.grid.get_data();

                        let invalid = table_data.some(row =>
                            ['Link', 'Select'].includes(row.field_type) && !row.option
                        );
                
                        if (invalid) {
                            frappe.msgprint(__('Option is required for Link fields'));
                            return;
                        }
                        let query_data = d.get_values().query;
                        console.log("query_data", query_data);
                        console.log("table_data", table_data);

                    
                        // 1st call -- generate JS
                        frappe.call({
                            method: "hns_common_report.utils.report_generate.generate_report",
                            args: {
                                table_data: table_data,
                                report_name: frm.doc.report_name
                            },
                            callback: function (r) {
                                if (r.message) {
                                    frm.set_value("javascript", r.message)
                                }
                            }
                        });
                    
                        // 2nd call -- generate PY
                        frappe.call({
                            method: "hns_common_report.utils.report_generate.generate_py_report",
                            args: {
                                query: query_data,
                                table_data: table_data,
                                report_name: frm.doc.report_name
                            },
                            callback: function (r) {
                                if (r.message) {
                                    frm.set_value("report_script", r.message)
                                }
                                d.hide();
                            }
                        });
                    }

                }
            ]
        });

        d.fields_dict.columns_table.$wrapper.hide();
        d.fields_dict.generate_btn.$wrapper.hide();
        d.fields_dict.all_show.$wrapper.hide();
        d.$wrapper.find('.grid-row-check').css('display', 'none');
        d.get_field("columns_table").grid.grid_pagination.page_length = 15;
        d.show();
    });
    frm.btn_hns("Create Report")
}

function script_code(frm) {
    if (frm.doc.report_name && frm.doc.report_type == 'Script Report') {
        let value = `
report_columns = None
report_data  = None
report_header = "${frm.doc.report_name}"
mreport_name = "${frm.doc.report_name}"
report_name = mreport_name
chart = None
report_card_summary = None

mfilt_repo_type = filters.filt_repo_type
mfilt_period = filters.filt_period
mfilt_fdat = filters.from_date
mfilt_tdat = filters.to_date
mfilt_log = filters.checkbut
`;
        frm.set_value("report_script", value);
    }
}


