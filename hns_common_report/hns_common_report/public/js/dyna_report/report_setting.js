async function open_report_setting(report,base_report){
    let mPerm = true;
    let rep_det_option = {}
    
    await frappe.model.with_doctype("Hns Report Setting", function () {
        let meta = frappe.get_meta("Hns Report Setting");
        if (!frappe.perm.has_perm('Hns Report Setting',0, 'write',meta)) {
            mPerm = false;
            return false;
        }
    })
    await frappe.model.with_doctype("Hns Report Choice Details Items", function () {
        let det_meta = frappe.get_meta("Hns Report Choice Details Items");
        $.map(det_meta.fields, function (d) {
            if (d.options){
                rep_det_option[d.fieldname] = d.options		
            }
        });
    })
    await frappe.model.with_doctype("Hns Report Choice Details", function () {
        let header_meta = frappe.get_meta("Hns Report Choice Details");			
    })
    
    if (mPerm){         
        const table_fields = [
            {
                fieldtype: 'Check',
                fieldname: 'show_column',
                label: 'Show Column',
                in_list_view: 1,
                columns:1,
            },
            {
                fieldtype: 'Data',
                fieldname: 'label',
                label: 'Label',
                in_list_view: 1,
                columns:2,
                reqd: 1
            },
            {
                fieldtype: 'Data',
                fieldname: 'fieldname',
                label: 'Field Name',
                read_only:0,
                reqd: 1
            },
            {
                fieldtype: 'Select',
                fieldname: 'fieldtype',
                label: 'Type',
                in_list_view: 1,
                columns:1,
                reqd: 1,
                options:rep_det_option.fieldtype //"Data\nFloat\nInt\nLink\nDate\nCurrency\nPercent\nDynamic Link\nCheck\nDatetime\nDuration\nFold\nLink\nSelect\nTime\nAutocomplete"
            },
            {
                fieldtype: 'Select',
                fieldname: 'align',
                label: 'Align',
                in_list_view: 1,
                columns:1,
                reqd: 1,
                options:rep_det_option.align //"left\nright\ncenter"
            },
            {
                fieldtype: 'Float',
                fieldname: 'width',
                label: 'Width',
                in_list_view: 1,
                columns:1
            },			
            {
                fieldtype: 'Int',
                fieldname: 'precision',
                label: 'Precision',
                in_list_view: 1,
                columns:1
            },				
            {
                fieldtype: "Data",
                fieldname: "options",
                label: "Options",
                in_list_view: 0,
                hidden:0
            },
            {
                fieldtype: 'Select',
                fieldname: 'group',
                label: 'Group',
                in_list_view: 1,
                columns:1,
                options:rep_det_option.group //"\n1\n2"
            },
            {
                fieldtype: 'Check',
                fieldname: 'total',
                label: 'Total',
                in_list_view: 1,
                columns:1
            },
            {
                fieldtype: 'Select',
                fieldname: 'sort',
                label: 'Sort',
                options:rep_det_option.sort, //"\n1\n2\n3\n4\n5\n6\n7\n8\n9",
                in_list_view: 1,                    
                columns:1
            },
            {
                fieldtype: 'Select',
                fieldname: 'sort_by',
                label: 'Sort By',
                options:rep_det_option.sort_by, //"ascending\ndescending",
                in_list_view: 0,
                columns:0,
                default:"ascending"
            },
            {
                fieldtype: 'Link',
                fieldname: 'doctype',
                label: 'Doctype',
                options:"DocType",
                in_list_view: 0,
                columns:0,  
                // read_only:1,                              
            },
            {
                fieldtype: 'Data',
                fieldname: 'link_field',
                label: 'Link Field',
                in_list_view: 0,
                columns:0,
                // read_only:1,
            },
            {
                fieldtype: 'Select',
                fieldname: 'pivot_area',
                label: 'Pivot Area',      
                options:rep_det_option.pivot_area, //"\nRow\nColumn\nValue",                        
                in_list_view: 1,
                columns:1,
                // read_only:1,
            },
            {
                fieldtype: 'Select',
                fieldname: 'summary_type',
                label: 'Summary Type',                        
                in_list_view: 0,
                columns:0,
                options:rep_det_option.summary_type //"\nsum\nmin\nmax\navg\ncount"
                // read_only:1,
            },
            {
                fieldtype: 'Select',
                fieldname: 'date_format',
                label: 'Date Format',     
                options:rep_det_option.date_format, //"\nDay\nWeek\nMonth\nQuarter\nYear\nMonth of Year\nMonth(Short Name) of Year\nMonth(Full Name) of Year\nQuarter of Year\nWeek of Year\nDay-Month-Year",
                in_list_view: 0,
                columns:0,
                // read_only:1,
            },
            {
                fieldtype: 'Check',
                fieldname: 'pivot_unique_col',
                label: 'Pivot Column Unique Show',
                in_list_view: 0,
                columns:0
            },
            {
                fieldtype: 'Color',
                fieldname: 'color',
                label: 'Color',
                in_list_view: 0,
                columns:0
            },
            {
                fieldtype: 'Code',
                fieldname: 'expression_editor',
                label: 'Expression Editor',
                in_list_view: 0,
                columns:0,
                hidden: 1,
            },
            {
                fieldtype: 'Check',
                fieldname: 'add_filter',
                label: 'Add Filter',
                in_list_view: 0,
                columns:0
            },
            {
                fieldtype: 'Check',
                fieldname: 'filter_field',
                label: 'Add Field',
                in_list_view: 0,
                columns:0
            },

        ]
        var mcolumn = frappe.query_report.columns.filter( function(obj){
            if(obj.ar_index != 0){
                return obj;
            }
        });    	
        let d = new frappe.ui.Dialog({
            title: 'Report Setting',
            fields: [                                     
                {
                    fieldtype: 'Data',
                    fieldname: 'report',
                    label: 'Report',
                    reqd: 1,
                    read_only:1,
                    default:frappe.query_report.report_name
                },   
                {
                    fieldtype: 'Data',
                    fieldname: 'sort_order',
                    label: 'Report Order'
                },
                {
                    fieldtype: 'Check',
                    fieldname: 'all_col_show',
                    label: 'All Column Show',
                    default:1,
                    onchange: function () {
                        ischecked = 0
                        if (d.get_value("all_col_show")){
                            ischecked = 1
                        }
                        d.fields_dict['report_table'].grid.grid_rows.forEach((row) => {
                            row.doc.show_column = ischecked
                            row.refresh_field('show_column');
                        })
                    }
                }, 		                   
                {
                    fieldtype: 'Column Break',
                    fieldname: 'column_break_1',
                    label: null
                },				
                {
                    fieldtype: 'Data',
                    fieldname: 'base_report_name',
                    label: 'Base Report Name',
                    reqd: 1,
                    default:frappe.query_report.get_filter_value(base_report),                            
                },
                {
                    fieldtype: 'Select',
                    fieldname: 'report_mode',
                    label: 'Report Mode',
                    in_list_view: 1,
                    columns:1,
                    reqd: 1,
                    options:"Details\nDetails+Summary\nOnly Summary\nPivot\nCross Tab",
                    onchange: function () {
                        hns_report_field_hide(d);
                        if (d.get_value("report_mode") == "Pivot"){
                            d.fields_dict['remove_zero_row_total'].toggle(1)
                            d.fields_dict['remove_zero_col_total'].toggle(1)
                        }
                        else{
                            d.fields_dict['remove_zero_row_total'].toggle(0)
                            d.fields_dict['remove_zero_col_total'].toggle(0)
                        }

                        if (["Details", "Details+Summary"].includes(d.get_value("report_mode"))) {
                            d.fields_dict['hide_report_total'].toggle(1);
                        }
                        else {
                            d.fields_dict['hide_report_total'].toggle(0);
                        }
                    }
                },      
                {
                    fieldtype: 'Check',
                    fieldname: 'remove_zero_row_total',
                    label: 'Remove Zero Row Total',                            
                }, 	   
                {
                    fieldtype: 'Check',
                    fieldname: 'remove_zero_col_total',
                    label: 'Remove Zero Column Total',                            
                },
                {
                    fieldtype: 'Check',
                    fieldname: 'hide_report_total',
                    label: 'Hide Report Total',                            
                },  	          
                {
                    fieldtype: 'Section Break',
                    fieldname: 'section_break_items'
                },
                {
                    fieldtype: 'Table',
                    fieldname: 'report_table',
                    cannot_add_rows: 0,
                    cannot_delete_rows: 1,
                    fields: table_fields,
                    data : mcolumn
                },
                {
                    fieldtype: 'Page Break',
                    fieldname: 'page_break_items'
                },                
                {
                    label: __('Allowed User List'),
                    fieldname: 'allowed_user_list',
                    fieldtype: 'MultiSelectPills',
                    get_data: function (txt) {
                        return frappe.db.get_link_options("User", txt, {
                            enabled: 1,
                        });
                    },
                    // get_data: function (txt) {                            
                    //     return frappe.db.get_list("User", { limit: 0 }).then((res) => {
                    //         let options = [];
                    //         res.forEach((r) => {
                    //             options.push(r.name);
                    //         }); 
                    //         return options                               
                    //     });                            
                    // },                      
                },     
                {
                    label: __('Allowed Role List'),
                    fieldname: 'allowed_role_list',
                    fieldtype: 'MultiSelectPills',
                    get_data: function (txt) {
                        return frappe.db.get_link_options("Role", txt, {
                            disabled: 0,
                        });
                    },
                    // get_data: function (txt) {                            
                    //     return frappe.db.get_list("User", { limit: 0 }).then((res) => {
                    //         let options = [];
                    //         res.forEach((r) => {
                    //             options.push(r.name);
                    //         }); 
                    //         return options                               
                    //     });                            
                    // },                      
                },              
                {
                    fieldtype: 'Section Break',
                    fieldname: 'column_break_1',
                    label: null
                },
                {
                    fieldtype: 'Check',
                    fieldname: 'group_page_eject',
                    label: 'Group wise page eject',
                    default:0
                },	  
                {
                    fieldtype: 'Small Text',
                    fieldname: 'report_parameters',
                    label: 'Report Parameters'
                },         
                {
                    fieldtype: 'Long Text',
                    fieldname: 'additional_fields',
                    label: 'Additional Fields'
                },   
                {
                    fieldtype: 'Long Text',
                    fieldname: 'join_table',
                    label: 'Join Table'
                },              
                {
                    fieldtype: 'Column Break',
                    fieldname: 'column_break_1',
                    label: null
                },	     
                {
                    fieldtype: 'Check',
                    fieldname: 'report_list_separator',
                    label: 'Report List Separator',
                    default:0
                },
                {
                    fieldtype: 'Small Text',
                    fieldname: 'formatting_parameters',
                    label: 'Formatting Parameters'
                },     
                {
                    fieldtype: 'Long Text',
                    fieldname: 'preset_filters',
                    label: 'Preset Filters'
                } 
            ],
            size: 'large', // small, large, extra-large 
            primary_action_label: 'Save',
            primary_action(values) {
                let mRep_ex = frappe.query_report.get_filter(base_report).df.options.filter(
                    row => {
                        return values.base_report_name == row.label
                    }
                )

                if (mRep_ex && mRep_ex.length == 0){
                    frappe.query_report.get_filter(base_report).df.options.push({"label":values.base_report_name,"value":values.base_report_name})
                    frappe.query_report.get_filter(base_report).set_options()
                    frappe.query_report.get_filter(base_report).set_value(values.base_report_name)
                }

                if (values.report_table){
                    var mPivot_Column_Flag = false;
                    var mPivot_Row_Flag = false;
                    var mPivot_Value_Flag = false;
                    for (const row of values.report_table) {
                        if (row && row.group == "" && row.show_column){                                
                            if ((row.fieldtype == "Date" || row.fieldtype == "Datetime") && row.idx == 1){
                                frappe.throw("Date field not allowed as a column in the first row.")                                        
                            }
                            if (!("Pivot","Cross Tab").includes(values.report_mode)){
                                break
                            }

                        }                                
                        if (row && row.pivot_area == "Column" && row.fieldtype == "Date" && !row.date_format){                                
                            frappe.throw("Date format cannot be blank if the date is a column in the pivot table.")
                            break
                        }

                        if (("Pivot","Cross Tab").includes(values.report_mode) && row.pivot_area == "Column"){
                            mPivot_Column_Flag = true;
                        }
                        if (("Pivot","Cross Tab").includes(values.report_mode) && row.pivot_area == "Row"){
                            mPivot_Row_Flag = true;
                        }
                        if (("Pivot","Cross Tab").includes(values.report_mode) && row.pivot_area == "Value"){
                            mPivot_Value_Flag = true;
                        }

                    }
                    if (("Pivot","Cross Tab").includes(values.report_mode)){
                        var pivot_msg = "";
                        if (!mPivot_Column_Flag){
                            pivot_msg += "Column field cannot be selected in the pivot report.<br>"
                        }
                        if (!mPivot_Row_Flag){
                            pivot_msg += "Row field cannot be selected in the pivot report.<br>"
                        }
                        if (!mPivot_Value_Flag){
                            pivot_msg += "Value field cannot be selected in the pivot report.<br>"
                        }
                        if (pivot_msg){
                            frappe.throw(pivot_msg)                                
                        }	
                    }
                    // values.report_table.forEach((row) =>{
                    // 	if (row && row.group == "" && row.show_column){                                
                    // 		if (row.fieldtype == "Date" || row.fieldtype == "Datetime"){
                    // 			frappe.throw("Date Field Column not validated in First Row")
                    // 		}                                
                    // 	}
                    // });
                };

                var user_list = d.fields_dict.allowed_user_list.get_values().join(","); //"";
                var role_list = d.fields_dict.allowed_role_list.get_values().join(","); //"";
                // if (values.allowed_user_list){
                //     values.allowed_user_list.forEach((row) =>{ 
                //         if (row){
                //             user_list = user_list + row +','
                //         }
                //     });
                // }
                frappe.call({
                    method: "hns_common_report.hns_common_reports.doctype.hns_report_choice_details.hns_report_choice_details.save_report",
                    args: {
                        report: values.report,
                        base_report: values.base_report_name,
                        report_mode:values.report_mode,
                        item:values.report_table,
                        group_page_eject : values.group_page_eject,                                
                        formatting_parameters : values.formatting_parameters || "",                            
                        report_parameters : values.report_parameters || "",                            
                        allowed_user_list : user_list,
                        allowed_role_list : role_list,
                        sort_order : values.sort_order || "",
                        report_list_separator:values.report_list_separator,
                        additional_fields : values.additional_fields || "",
                        join_table : values.join_table || "",
                        preset_filters : values.preset_filters || "",
                        remove_zero_row_total : values.remove_zero_row_total ? values.remove_zero_row_total : false,
                        remove_zero_col_total : values.remove_zero_col_total ? values.remove_zero_col_total : false,
                        hide_report_total : values.hide_report_total ? values.hide_report_total : false,
                    },
                    callback: function (r) {
                        if (r.message){                                
                            frappe.query_report.refresh()
                            d.hide();
                        }
                    },
                });
                d.hide();
            },
            secondary_action_label:'Get Base Query',
            secondary_action() {
                const report_name =  frappe.query_report.report_name
                
                if (!report_name) {
                    frappe.msgprint(__('Please select Report'));
                    return;
                }

                const queries = frappe.boot.report_queries || {};

                if (queries[report_name]) {
                    frappe.msgprint({
                        title: __('Base Query'),
                        message: queries[report_name],
                        indicator: 'green'
                    });
                } else {
                    frappe.msgprint({
                        message: __('No query found for this report'),
                        indicator: 'orange'
                    });
                }
            }
        });
        d.$wrapper.find('.grid-row-check').css('display', 'none');
        d.get_field("report_table").grid.grid_pagination.page_length = 50;
        
        d.show();
        $(document).on('change', '[data-fieldname="report_mode"]', function(event) {
            if (d.get_value("report_mode") == "Pivot"){
                d.set_value("remove_zero_row_total",1)
                d.set_value("remove_zero_col_total",1)
            }
            else{
                d.set_value("remove_zero_row_total",0)
                d.set_value("remove_zero_col_total",0)
            }
        })

        setTimeout(() => {
            var a_list = frappe.query_report.datatable.datamanager.columns.map(c => c.id);
            d.fields_dict['report_table'].grid.grid_rows.forEach((row) => {
                let isChecked = false;
                if (a_list.includes(row.doc.fieldname)){
                    row.doc.show_column = 1;
                    isChecked = true;
                }
                else{
                    row.doc.show_column = 0;
                }
                if (["Float","Int"].includes(row.doc.fieldtype)){
                    row.doc.total = 1;
                }
                row.refresh_field('show_column');
                row.refresh_field('total');

                const checkbox = $(row.row).find('.row-check');
                checkbox.prop('checked', isChecked);

            })
        },200);

        let html_rep_choi = "";
        let html_rep_set = "";
        
        frappe.call({
            method: "hns_common_report.hns_common_reports.doctype.hns_report_choice_details.hns_report_choice_details.get_detail",
            args: {
                report: d.get_field("report").value || frappe.query_report.report_name,
                base_report: d.get_field("base_report_name").value || frappe.query_report.get_filter_value(base_report),
            },
            callback: async function (r) {
                console.log("line 562",r)
                await frappe.db.exists("Hns Report Setting", frappe.query_report.report_name).then((exists) => {
                    if (exists){                            
                        html_rep_set = `<h5 class = "hdr" style="padding-top: 10px;padding-right: 20px;"><a href="${frappe.utils.get_form_link(
                                "Hns Report Setting",
                                frappe.query_report.report_name,
                                false,                                
                            )}" target="_blank" style="color: dodgerblue;">Report Header Setting</a></h5>`;
                        
                    }
                    else{
                        html_rep_set = `<h5 class = "hdr" style="padding-top: 10px;padding-right: 20px;"><a onclick="return hns.report.create_report_header_setting('${frappe.query_report.report_name}')"
                            style="color: dodgerblue;">Create Report Header Setting</a></h5>`;
                    }
                })

                    
                html_rep_choi = `<h5 style="padding-top: 10px;padding-right: 20px;"><a href="${frappe.utils.get_form_link(
                        "Hns Report Choice Details",r.message[0].name,false,                           
                    )}" target="_blank" style="color: crimson;">Report Choice</a></h5>`;                    

                // r.message.forEach((a) =>{
                var hdr_data = r.message[0];
                if (hdr_data.report_mode){
                    d.set_value("report_mode",hdr_data.report_mode)                            
                }

                d.set_value("remove_zero_row_total",hdr_data.remove_zero_row_total)
                d.set_value("remove_zero_col_total",hdr_data.remove_zero_col_total)
                d.set_value("hide_report_total",hdr_data.hide_report_total)

                if (hdr_data.group_page_eject){
                    d.set_value("group_page_eject",hdr_data.group_page_eject)
                }
                if (hdr_data.allowed_user_list){   
                    var allow_usr = [];                         
                    if (hdr_data.allowed_user_list.substr(hdr_data.allowed_user_list.length-1,1) == ",") 
                    {
                        allow_usr = hdr_data.allowed_user_list.slice(0,-1).split(",");
                    }
                    else
                    {
                        allow_usr = hdr_data.allowed_user_list.split(",")
                    }
                        
                    d.set_value("allowed_user_list",allow_usr)
                }
                if (hdr_data.allowed_role_list){   
                    var allow_role = [];                         
                    if (hdr_data.allowed_role_list.substr(hdr_data.allowed_role_list.length-1,1) == ",") 
                    {
                        allow_role = hdr_data.allowed_role_list.slice(0,-1).split(",");
                    }
                    else
                    {
                        allow_role = hdr_data.allowed_role_list.split(",")
                    }
                        
                    d.set_value("allowed_role_list",allow_role)
                }
                if (hdr_data.sort_order){
                    d.set_value("sort_order",hdr_data.sort_order)
                }
                if (hdr_data.report_parameters){
                    d.set_value("report_parameters",hdr_data.report_parameters)
                }
                if (hdr_data.report_list_separator){
                    d.set_value("report_list_separator",hdr_data.report_list_separator)
                }                        
                if (hdr_data.formatting_parameters){
                    d.set_value("formatting_parameters",hdr_data.formatting_parameters)
                }
                if (hdr_data.additional_fields){
                    d.set_value("additional_fields",hdr_data.additional_fields)
                }
                if (hdr_data.join_table){
                    d.set_value("join_table",hdr_data.join_table)
                }
                if (hdr_data.preset_filters){
                    d.set_value("preset_filters",hdr_data.preset_filters)
                }
                d.fields_dict['report_table'].grid.grid_rows.forEach((v) => {
                    var det_data = r.message.filter(r => r.label == v.doc.label)[0]
                    if (det_data){
                        v.doc.total = det_data.total                                    
                        v.doc.group = det_data.group
                        v.doc.sort = det_data.sort
                        v.doc.sort_by = det_data.sort_by
                        v.doc.pivot_area = det_data.pivot_area
                        v.doc.summary_type = det_data.summary_type 
                        v.doc.date_format = det_data.date_format
                        v.doc.pivot_unique_col = det_data.is_unique_pivot_col
                        v.doc.color = det_data.color
                        v.doc.expression_editor = det_data.expression_editor
                        if (det_data.ref_doctype){
                            v.doc.doctype = det_data.ref_doctype
                            v.doc.link_field = det_data.link_field
                        }                                    
                    }

                    v.refresh_field('total');
                    v.refresh_field('group');
                    v.refresh_field('sort');
                    v.refresh_field('sort_by');
                    v.refresh_field('pivot_area');
                    v.refresh_field('summary_type');
                    v.refresh_field('date_format');
                    v.refresh_field('doctype');
                    v.refresh_field('link_field');
                    v.refresh_field('pivot_unique_col');
                    v.refresh_field('color');
                    v.refresh_field('expression_editor');
                })
                d.header.find(".modal-title").css("padding-right","20px")
                d.header.find(".fill-width.flex.title-section").append(html_rep_choi)
                d.header.find(".fill-width.flex.title-section").append(html_rep_set)
            },
        });   
    }
}

function hns_report_field_hide(d) {
    if (d.fields_dict["report_mode"].value == "Pivot"){
        d.fields_dict.report_table.grid.update_docfield_property('precision', 'in_list_view', 0);
        d.fields_dict.report_table.grid.update_docfield_property('pivot_area', 'in_list_view', 1);
        d.fields_dict.report_table.grid.reset_grid()
    }
    else{
        d.fields_dict.report_table.grid.update_docfield_property('precision', 'in_list_view', 1);
        d.fields_dict.report_table.grid.update_docfield_property('pivot_area', 'in_list_view', 0);
        d.fields_dict.report_table.grid.reset_grid()
    }
}

window.open_report_setting = open_report_setting;