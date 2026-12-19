// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Data Transfer Map", {
    refresh: function(frm)
    {
        frm.get_field('child').grid.cannot_add_rows = true;

        if(frm.doc.select_company_field)
        {
            frm.set_query("export_to", function () {
                return {
                    filters: {
                        // from_company: frm.doc.company,
                        is_intercompany_transfer: 0
                    }
                };
            });
        }
        else
        {
            frm.set_query("export_to", function () {
                return {
                    filters: {
                        from_company: frm.doc.company
                    }
                };
            });
        }
        if(frm.doc.source_doctype)
        {
            set_field_options(frm);
            set_company_field_option(frm);
        }
        doctype_label_change(frm);
        set_check_readonly(frm);

        // if(frm.doc.export_to)
        // {
        //     set_option_export_type(frm);
        // }

        if(frm.doc.export_to && frm.doc.export_type)
        {
            unhide_user_field(frm);
        }

        frm.set_query("owner_user", function () {
            return {
                filters: {
                    enabled: 1
                }
            };
        });
    },
    onload: function(frm)
    {
        if(frm.doc.source_doctype)
        {
            set_field_options(frm);
            set_company_field_option(frm);
        }
        doctype_label_change(frm)
    },
    transfer_mode: function(frm)
    {
        doctype_label_change(frm);
    },
	source_doctype: function(frm)
    {
        set_field_options(frm);
        set_company_field_option(frm);
        if(frm.doc.transfer_mode == "Import")
            set_reqired_field(frm);
        set_check_readonly(frm);
    },
    target_doctype: function(frm)
    {
        set_check_readonly(frm);
    },
    add_child_field: function(frm)
    {
        if(frm.doc.source_doctype)
        {
            var child_items =[];
            frappe.model.with_doctype(frm.doc.source_doctype, function () {
                let meta = frappe.get_meta(frm.doc.source_doctype);
                $.map(meta.fields, function (d) {
                    if (["Table"].includes(d.fieldtype)) {
                        child_items.push(d.options);
                    }
                });
            });

            const table_fields = [
                {
                    fieldtype: 'Data',
                    fieldname: 'field',
                    label: 'Field',
                    reqd: 1,
                    read_only:1,
                    in_list_view: 1,
                    in_standard_filter: 1,           
                },
                {
                    fieldtype: 'Data',
                    fieldname: 'value',
                    label: 'Value',
                    // reqd: 1,
                    in_list_view: 1,
                    in_standard_filter: 1,
                },
                {
                    fieldtype: 'Check',
                    fieldname: 'default_value',
                    label: 'Default Value',
                    // reqd: 1,
                    in_list_view: 1,
                    in_standard_filter: 1,
                },
                {
                    fieldtype: 'Check',
                    fieldname: 'mandatory_field',
                    label: 'Mandatory Field',
                    // reqd: 1,
                    in_list_view: 1,
                    in_standard_filter: 1,
                },
                {
                    fieldtype: 'Check',
                    fieldname: 'is_link',
                    label: 'Is Link',
                    in_list_view: 1,
                    in_standard_filter: 1,
                },
                {
                    fieldtype: 'Link',
                    fieldname: 'link_doctype',
                    label: 'Link Doctype',
                    options: "DocType",
                    in_list_view: 1,
                    in_standard_filter: 1,
                },
                {
                    fieldtype: 'Check',
                    fieldname: 'primary_field',
                    label: 'Primary Field',
                    in_list_view: 1,
                    in_standard_filter: 1,
                }
            ]

            var d = new frappe.ui.Dialog({
                title: 'Child Field Selection',
                fields: [
                    {
                        fieldtype: 'Select',
                        fieldname: 'child_doctype',
                        label: 'Child Doctype',                        
                        reqd: 1,
                        options: child_items,
                        onchange: () => {
                            const child_doctype = d.get_value("child_doctype");
                            let childField = null;

                            frappe.model.with_doctype(frm.doc.source_doctype, function () {
                                let pMeta = frappe.get_meta(frm.doc.source_doctype);
                                $.map(pMeta.fields, function (d) {
                                    if (d.fieldtype == "Table" && d.options == child_doctype) {
                                        childField = d.fieldname;
                                        return false;
                                    }
                                });
                            });

                            d.set_value("child_fieldname", childField);

                            var items = [];
                            frappe.model.with_doctype(child_doctype, function () {
                                let meta = frappe.get_meta(child_doctype);
                                $.map(meta.fields, function (d) {
                                    if (!["Section Break", "Column Break"].includes(d.fieldtype)) {
                                        let item = { "field": d.fieldname };
                                        if (d.fieldtype === "Link") {
                                            item.is_link = 1;
                                            item.link_doctype = d.options;
                                        }
                                        if (d.reqd === 1) {
                                            item.mandatory_field = d.reqd;
                                            item.__checked = 1;
                                        }
                                        items.push(item);
                                    }
                                });
                            });
                            var final_data = items;
                            
                            if (cur_dialog && cur_dialog.fields_dict['child_field_table']) {
                                setTimeout(() => {
                                    cur_dialog.set_df_property('child_field_table', 'data', final_data);
                                    
                                    let cgrid = d.fields_dict['child_field_table'].grid;
                                    let fdata = cgrid.data;
                                    let cField = "";
                                    let ctField = "";
                                    
                                    if (frm.doc.child && frm.doc.child.length > 0) {
                                        $.each(frm.doc.child, function (i, n) {
                                            let item = fdata.find(item => item.field === n.field && n.child_doctype === child_doctype);
                                            if (item) {
                                                item.__checked = 1;
                                                item.value = n.value || item.value;
                                                item.default_value = n.default_value || item.default_value;
                                                item.mandatory_field = n.mandatory_field || item.mandatory_field;
                                                item.is_link = n.is_link || item.is_link;
                                                item.link_doctype = n.link_doctype || item.link_doctype;
                                                item.primary_field = n.primary_field || item.primary_field;
                                                ctField = n.target_child_fieldname || ctField;
                                                cField = n.child_fieldname || cField;
                                            }
                                        });
                                        
                                        cgrid.refresh();
                                        if(ctField)
                                            d.set_value("target_child_fieldname", ctField);
                                        if(cField)
                                            d.set_value("child_fieldname", cField);
                                    }
                                }, 100);
                            }
                        }
                    },
                    {
                        fieldtype: 'Select',
                        fieldname: 'child_fieldname',
                        label: 'Child Fieldname',
                        reqd: 1,
                        read_only: 1
                    },
                    {
                        fieldtype: 'Column Break',
                        fieldname: 'column_break_1'
                    },
                    {
                        fieldtype: 'Data',
                        fieldname: 'target_child_fieldname',
                        label: 'Target Child Fieldname',
                        reqd: 0,
                        read_only: 0
                    },
                    {
                        fieldtype: 'Check',
                        fieldname: 'set_value',
                        label: 'Set Field Value in Value'
                    },
                    {
                        fieldtype: 'Section Break',
                        fieldname: 'section_break_items'
                    },
                    {
                        fieldtype: 'Table',
                        fieldname: 'child_field_table',
                        label: 'Child Field List',
                        cannot_add_rows: 1,
                        cannot_delete_rows: 1,
                        fields: table_fields,
                        data : []
                    },
                ],
                size: 'large', // small, large, extra-large   
                primary_action: function() {
                    let selected_items = d.fields_dict.child_field_table.grid.get_selected_children();
            
                    var selectedArray = JSON.parse(JSON.stringify(selected_items));

                    var checkedValues = selectedArray.filter(function(row) {
                        return row.__checked === 1;
                    });
                    // console.log(checkedValues);
                    
                    var child_doctype = d.get_value("child_doctype");
                    var child_field = d.get_value("child_fieldname");
                    var target_child = d.get_value("target_child_fieldname");

                    $.each(checkedValues, function (i, row) {
                        const existingRow = frm.doc.child.find(item => item.child_doctype === child_doctype && item.field == row.field);
                        // console.log(existingRow);
                        if (existingRow) 
                        {
                            frappe.model.set_value(existingRow.doctype, existingRow.name, 'child_doctype', child_doctype);
                            frappe.model.set_value(existingRow.doctype, existingRow.name, 'field', row.field);
                            frappe.model.set_value(existingRow.doctype, existingRow.name, 'value', row.value);
                            frappe.model.set_value(existingRow.doctype, existingRow.name, 'default_value', row.default_value);
                            frappe.model.set_value(existingRow.doctype, existingRow.name, 'mandatory_field', row.mandatory_field);
                            frappe.model.set_value(existingRow.doctype, existingRow.name, 'is_link', row.is_link);
                            frappe.model.set_value(existingRow.doctype, existingRow.name, 'link_doctype', row.link_doctype);
                            frappe.model.set_value(existingRow.doctype, existingRow.name, 'primary_field', row.primary_field);
                            frappe.model.set_value(existingRow.doctype, existingRow.name, 'child_fieldname', child_field);
                            frappe.model.set_value(existingRow.doctype, existingRow.name, 'target_child_fieldname', target_child);
                        }
                        else
                        {
                            let child = frm.add_child('child', {});
                            frappe.model.set_value(child.doctype, child.name, 'child_doctype', child_doctype);
                            frappe.model.set_value(child.doctype, child.name, 'field', row.field);
                            frappe.model.set_value(child.doctype, child.name, 'value', row.value);
                            frappe.model.set_value(child.doctype, child.name, 'default_value', row.default_value);
                            frappe.model.set_value(child.doctype, child.name, 'mandatory_field', row.mandatory_field);
                            frappe.model.set_value(child.doctype, child.name, 'is_link', row.is_link);
                            frappe.model.set_value(child.doctype, child.name, 'link_doctype', row.link_doctype);
                            frappe.model.set_value(child.doctype, child.name, 'primary_field', row.primary_field);
                            frappe.model.set_value(child.doctype, child.name, 'child_fieldname', child_field);
                            frappe.model.set_value(child.doctype, child.name, 'target_child_fieldname', target_child);
                        }
                    });

                    frm.refresh_field('child');

                    d.hide();
                },
                primary_action_label: 'Submit',
            });

            d.get_field("child_field_table").grid.grid_pagination.page_length = 150;

            d.fields_dict.set_value.$input.off('change');
            d.fields_dict.set_value.$input.on('change', function() {
                let isChecked = $(this).prop('checked');
                // console.log('Checkbox status:', isChecked);

                let cgrid = d.fields_dict['child_field_table'].grid;
                let fdata = cgrid.data;

                if (isChecked)
                {
                    fdata.forEach(item => {
                        if(item.__checked)
                        {
                            item.value = item.field;
                        }
                    });
                    cgrid.refresh();
                } 
                else 
                {
                    fdata.forEach(item => {
                        if(item.__checked)
                        {
                            item.value = "";
                        }
                    });
                    cgrid.refresh();
                }
            });
            d.show();
        }
    },
    set_header_fields_in_value: function(frm)
    {
        if(frm.doc.set_header_fields_in_value == 1)
        {
            if(frm.doc.header.length > 0)
                $.each(frm.doc.header, function(i, v){
                    if(v.field && !v.value)
                    {
                        frappe.model.set_value(v.doctype, v.name, "value", v.field);
                    }
                })
                frm.refresh_fields("header");
        }
        else
        {
            if(frm.doc.header.length > 0)
                $.each(frm.doc.header, function(i, v){
                    if(v.value)
                    {
                        frappe.model.set_value(v.doctype, v.name, "value", "");
                    }
                })
                frm.refresh_fields("header");
        }
    },
    validate: function(frm)
    {
        set_check_readonly(frm);
        if(frm.doc.source_doctype && frm.doc.header.length > 0)
        {
            var items = [];
            var header = frm.doc.header;
            frappe.model.with_doctype(frm.doc.source_doctype, function () {
                let meta = frappe.get_meta(frm.doc.source_doctype);
                $.map(meta.fields, function (d) {
                    if (d.reqd == 1)
                    {
                        if (!["Table"].includes(d.fieldtype))
                            items.push({"field":d.fieldname});
                    }
                });
                // console.log("Line No 326 : ", items);
                // console.log("Line No 327 : ", header);
                let fieldsNotFound = items.filter(item => {
                    return !header.some(entry => entry.field === item.field);
                });
                // console.log(fieldsNotFound);
                let req_field = fieldsNotFound.map(item => item.field).join(', ');

                // console.log(req_field);
                if (req_field)
                {
                    frappe.msgprint(__("<b>{0}</b> Fields is Mandatory", [req_field]));
                    frappe.validated = false;
                }
            });
        }
        if(frm.doc.child.length > 0)
        {
            var child_doc = [];
            var child_field = frm.doc.child;
            $.each(frm.doc.child, function(i, n) {
                if(!child_doc.includes(n.child_doctype))
                {
                    child_doc.push(n.child_doctype);
                }
            });
            // console.log("Line No 365 : ",child_doc);

            var cFields = [];
            for(const item of child_doc)
            {
                frappe.model.with_doctype(item, function () {
                    let meta = frappe.get_meta(item);
                    $.map(meta.fields, function (d) {
                        if (d.reqd == 1)
                        {
                            cFields.push({"field":d.fieldname, "child_table":item});
                        }
                    });
                });
            }
            // console.log("Line No 390 : ", cFields);

            let reqdNotFound = cFields.filter(item => {
                return !child_field.some(entry => entry.field === item.field && entry.child_doctype === item.child_table);
            });
            // console.log(reqdNotFound);

            let result = {};
            child_doc.forEach(table => {
                result[table] = reqdNotFound
                    .filter(item => item.child_table === table)
                    .map(item => item.field)
            });
            // console.log(result);

            let checkEmpty = Object.values(result).every(fields => fields.length === 0);

            if(!checkEmpty)
            {
                let resultString = Object.keys(result).map(table => {
                    if (result[table].length > 0) {  
                        return `<b>${table}:</b> ${result[table].join(', ')} Fields are Mandatory`;
                    }
                    return '';  
                }).filter(Boolean).join('<br>');

                if(resultString)
                {
                    frappe.msgprint(__(resultString));
                    frappe.validated = false;
                }
            }
        }
    },
    export_to: function(frm)
    {
        // set_option_export_type(frm);
        unhide_user_field(frm);
    },
    export_type: function(frm)
    {
        unhide_user_field(frm);
    },
    before_save: function(frm)
    {
        if(frm.doc.child.length > 0)
        {
            let filteredFinal = frm.doc.child;
            filteredFinal.sort((a, b) => {
                let doctypeComparison = a.child_doctype.localeCompare(b.child_doctype);
                
                if (doctypeComparison === 0) 
                {
                    return a.idx - b.idx;
                }

                return doctypeComparison;
            });
            frm.set_value("child",filteredFinal);
            frm.refresh_fields("child");
        }
    }
});

frappe.ui.form.on("Hns Data Transfer Header", {
    // form_render(frm, cdt, cdn)
    // {
    //     if (locals[cdt][cdn].is_link) {
    //         // console.log("Line no 467 : ",locals[cdt][cdn].is_link);
	// 		frm.trigger("link_doctype", cdt, cdn);
	// 	}
    // },
    field: function(frm, cdt, cdn)
    {
        var child = locals[cdt][cdn];
        frappe.model.with_doctype(frm.doc.source_doctype, function () {
            let meta = frappe.get_meta(frm.doc.source_doctype);
            $.map(meta.fields, function (d) {
                if(d.fieldname == child.field)
                {
                    if(d.fieldtype == "Link")
                    {
                        frappe.model.set_value(child.doctype, child.name, "is_link", 1);
                        frappe.model.set_value(child.doctype, child.name, "link_doctype", d.options);
                    }
                }
            });
        });
    },
    // link_doctype(frm, cdt, cdn)
    // {
    //     var child = locals[cdt][cdn];
    //     var link_doc = child.link_doctype;
    //     var items = [];
    //     frappe.model.with_doctype(link_doc, function () {
    //         let meta = frappe.get_meta(link_doc);
    //         $.map(meta.fields, function (d) {
    //             if (["Data", "Link", "Dynamic Link", "Select"].includes(d.fieldtype)) 
    //             {
    //                 items.push({
    //                     "label": d.fieldname,
    //                     "value": d.fieldname
    //                 });
    //             }
    //         });
    //         frm.fields_dict.header.grid.update_docfield_property(
    //             "link_field",
    //             "options",
    //             items
    //         );
    //     });
    // }
});

function set_company_field_option(frm)
{
    if(frm.doc.source_doctype)
    {
        frappe.model.with_doctype(frm.doc.source_doctype, function () {
            let meta = frappe.get_meta(frm.doc.source_doctype);
            let options = $.map(meta.fields, function (d) {
                if(d.fieldtype == "Link" && d.options == "Company")
                {
                    return d.fieldname;
                }
            });
            // console.log(options)
            if (options.length === 1)
            {
                frm.set_df_property("select_company_field", "options", [''].concat(options));
                // frm.set_df_property("select_company_field", "read_only", 1);
                // frm.set_df_property("select_company_field", "reqd", 1);
                // frm.set_value("select_company_field", options[0]);
                frm.refresh_field("select_company_field");

                frm.set_query("export_to", function () {
                    return {
                        filters: {
                            from_company: frm.doc.company
                        }
                    };
                });
            }
            else if(options.length > 1)
            {
                frm.set_df_property("select_company_field", "options", [''].concat(options));
                frm.set_df_property("select_company_field", "read_only", 0);
                // if(frm.doc.transfer_mode == "Export")
                // {
                //     frm.set_df_property("select_company_field", "reqd", 1);
                // }

                frm.set_query("export_to", function () {
                    return {
                        filters: {
                            from_company: frm.doc.company
                        }
                    };
                });
            }
            else
            {
                frm.set_df_property("select_company_field", "options", "");
                frm.set_df_property("select_company_field", "read_only", 0);
                frm.set_df_property("select_company_field", "reqd", 0);
                frm.set_value("select_company_field", "");
                frm.refresh_field("select_company_field");
                
                frm.set_query("export_to", function () {
                    return {
                        filters: {
                            from_company: frm.doc.company,
                            is_intercompany_transfer: 0
                        }
                    };
                });
            }
        });
    }
}

function set_field_options(frm)
{
    if(frm.doc.source_doctype)
    {
        var items = [];
        frappe.model.with_doctype(frm.doc.source_doctype, function () {
            let meta = frappe.get_meta(frm.doc.source_doctype);
            $.map(meta.fields, function (d) {
                if (!["Section Break", "Column Break", "Tab Break", "Table"].includes(d.fieldtype)) 
                {
                    items.push(d.fieldname);
                }
            });
        });

        frm.fields_dict['header'].grid.update_docfield_property('field', 'options', items);
        frappe.meta.get_docfield('Hns Data Transfer Header', 'field').options = items;
        frm.refresh_fields("header");
    }
}

function set_reqired_field(frm)
{
    if(frm.doc.source_doctype)
    {
        var items = [];
        frappe.model.with_doctype(frm.doc.source_doctype, function () {
            let meta = frappe.get_meta(frm.doc.source_doctype);
            // console.log(meta);
            $.map(meta.fields, function (d) {
                if (d.reqd == 1)
                {
                    if (["Link"].includes(d.fieldtype))
                    {
                        items.push({
                            "field":d.fieldname,
                            "is_link":1,
                            "link_doctype":d.options
                        });
                    }
                    else
                    {
                        if (!["Table"].includes(d.fieldtype))
                        {
                            items.push({"field":d.fieldname});
                        }
                    }
                }
            });
            frm.set_value("header", items);
        });
    }
}

function doctype_label_change(frm)
{
    if(frm.doc.transfer_mode=="Export")
    {
        frm.fields_dict.source_doctype.df.label = 'Export From Doctype';
        frm.fields_dict.target_doctype.df.label = 'Import To Doctype';
        frm.fields_dict.company.df.label = 'Export From Company';
        frm.refresh_field('source_doctype');
        frm.refresh_field('target_doctype');
        frm.refresh_field('company');
    }
    else if(frm.doc.transfer_mode=="Import")
    {
        frm.fields_dict.target_doctype.df.label = 'Import From Doctype';
        frm.fields_dict.source_doctype.df.label = 'Export To Doctype';
        frm.fields_dict.company.df.label = 'Import From Company';
        frm.refresh_field('source_doctype');
        frm.refresh_field('target_doctype');
        frm.refresh_field('company');
    }
}

function set_check_readonly(frm)
{
    if(frm.doc.transfer_mode == "Import" && frm.doc.source_doctype && frm.doc.target_doctype)
    {
        if(frm.doc.source_doctype != frm.doc.target_doctype)
        {
            frm.set_value("document_name_auto_generated", 1);
            frm.set_df_property("document_name_auto_generated", "read_only", 1);
        }
        else
        {
            frm.set_df_property("document_name_auto_generated", "read_only", 0);
        }
    }
}

function unhide_user_field(frm)
{
    frappe.db.get_value('Hns Data Transfer Setting', frm.doc.export_to, 'is_intercompany_transfer')
    .then(r => {
        let iTransfer = r.message.is_intercompany_transfer;
        // console.log("Line No 706 : ", iTransfer);
        if(iTransfer === 1)
        {
            if(frm.doc.export_type == "Auto")
            {
                frm.set_df_property("owner_user", "hidden", 0);
                frm.refresh_field("owner_user");
            }
            else
            {
                frm.set_df_property("owner_user", "hidden", 1);
                frm.refresh_field("owner_user");
            }
        }
    });
}

// function set_option_export_type(frm)
// {
//     frappe.db.get_value('Hns Data Transfer Setting', frm.doc.export_to, 'is_intercompany_transfer')
//     .then(r => {
//         console.log(r.message.is_intercompany_transfer);
//         let iTransfer = r.message.is_intercompany_transfer;
//         if(iTransfer === 1)
//         {
//             frappe.model.with_doctype(frm.doc.doctype, function () {
//                 let meta = frappe.get_meta(frm.doc.doctype);
//                 let field = meta.fields.find(d => d.fieldname === "export_type");
//                 if (field && field.options) {
//                     let options = field.options.split("\n");
                    
//                     if (!options.includes("Quick Entry")) {
//                         options.push("Quick Entry");
//                         frm.set_df_property("export_type", "options", options.join("\n"));
//                     }
//                 }
//             });
//         }
//     });
// }