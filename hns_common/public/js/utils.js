frappe.provide("hns");
frappe.provide("hns.report");
frappe.provide("hns.utils");
let custom_items_columns = [];
let columns_loaded = false;
$.extend(hns.report, {
	get_report_choice_options: function (mreport_name="") {        
        if (mreport_name == "" && frappe.query_report){
            if (frappe.query_report.report_doc.name){
                mreport_name = frappe.query_report.report_doc.name
            }
        }
        let options = [];
        frappe.call({
            method: 'hns_common.utils.utils.get_report_choice_names',
            args:{
                "mreport_name" : mreport_name
            },
            callback: function(r) {
                if(r.message){
                    result = r.message
                    // console.log("line 28",result)
                    result.forEach((row) => {
                        const ar_dict = {
                            "label": row.variant,
                            "value": row.variant
                        };
                        options.push(ar_dict);
                        if (row.report_list_separator){
                            const ar_dict = {
                                "label": "------------------------",
                                "value": ""
                            };
                            options.push(ar_dict);
                        }                    
                    });
                }
            }
        })
        return options;
	}
});


$.extend(hns.utils, {
	fy_start_date: function () {
        return erpnext.utils.get_fiscal_year(frappe.datetime.get_today(), true)[1];
	},
    fy_end_date: function () {
        return erpnext.utils.get_fiscal_year(frappe.datetime.get_today(), true)[2]
	},
    get_missing_lot: function(frm) {
        document.addEventListener('keyup', function(event) {
            if (event.ctrlKey && event.key === 'm') {
                event.preventDefault();

                var mShow_Dialog = true;
                if(frappe.ui.open_dialogs.length>0)
                {
                    if (frappe.ui.open_dialogs[0].title == "Get Missing Lot No")
                    {
                        mShow_Dialog = false;
                    }
                }
                
                if ('naming_series' in frm.fields_dict) {
                    var sOptions = frm.fields_dict.naming_series.df.options;
                    
                    if(mShow_Dialog)
                    {
                        let dialog = new frappe.ui.Dialog({
                            title: 'Get Missing Lot No',
                            fields: [
                                {
                                    fieldtype: 'Select',
                                    fieldname: 'naming_series',
                                    label: 'Series',
                                    reqd: 1,
                                    options:sOptions,
                                    onchange: () => {
                                        let series = dialog.get_value("naming_series");
                                        frappe.call({
                                            method: 'hns_common.utils.utils.get_missing_lot',
                                            args:{
                                                "doc" : frm.doc,
                                                "series" : series
                                            },
                                            callback: function(r) {
                                                if(r.message)
                                                {
                                                    // console.log(r.message);
                                                    dialog.get_field("display_info").$wrapper.html("<h3 style='margin-bottom:-10px;'>Missing Lot No</h3>" + r.message);
                                                }
                                            }
                                        });
                                    }
                                },
                                {
                                    fieldtype: 'HTML',
                                    fieldname: 'display_info'
                                }
                            ],
                            size: 'small',
                        });
                        dialog.show();
                    }
                }
            }
        });
    },   
    
});

$.extend(hns, {
    setup_def_email:function(single_doctype,field="default_email"){
        frappe.db.get_single_value(single_doctype, field).then((value) => {
            if (value) {
                frappe.boot.email_accounts = []
                frappe.boot.email_accounts.push({"email_account":single_doctype,"email_id":value,"enable_outgoing":1})
            }
            else
            {
                if (frappe.boot.email_accounts.length > 0){
                    const def_email = frappe.boot.email_accounts.filter((a) => {
                        return (
                            a.email_account.includes('Setting') &&
                            a.enable_outgoing
                        )
                    })                    
                    def_email.forEach((ae) => {
                        if (ae.email_account != single_doctype)
                        {                            
                            def_email.forEach((ae) =>{
                                if (ae.email_account != single_doctype){
                                    frappe.boot.email_accounts.pop(ae)
                                }
                            })
                        }
                    })               
                }                
            }
        })
    },
    gen_pdf_list: function(listview){
        listview.page.add_inner_button(__('<i style="font-size:17px;" class="fa">&#xf1c1;</i>Generate PDF'), function () {
            var doctype = listview.doctype
            var checked_items = listview.get_checked_items(true);

            table_data = checked_items.map((d) => {
                return {
                    doc_name: d
                };
            });


            if (checked_items.length > 0){              

                download_fafa = `<button class ="btn btn-default btn-download">\
                                <i class="fa" style="font-size:20px; padding-right:10px;">&#xf019;</i>\                                
                                Download All
                            </button>`
                
                print_fafa = `<button class ="btn btn-default btn-open">\
                            <i class="fa" style="font-size:20px; padding-right:10px;">&#xf06e;</i>\                                
                            Preview All
                        </button>`
                
    
                let d = new frappe.ui.Dialog({
                    fields: [
                        {
                            fieldtype: 'Check',
                            fieldname: 'is_single',
                            label: 'Is Single',
                            default: 1,
                            onchange: function () {
                                toggle_print_format_fields(d);
                            }
                        },
                        {
                            fieldtype: "Link",
                            fieldname: "print_format",
                            options: "Print Format",
                            label: __("Print Format"),
                            reqd: 1,
                            default: frappe.get_meta(doctype).default_print_format,
                            get_query: () => {
                                return {
                                    filters: {
                                        doc_type: doctype,
                                        disabled: 0
                                    }
                                };
                            },
                            onchange:() =>{
                                const html_table = get_html_print_table(doctype, checked_items, d.get_value("print_format"))
                                // d.get_field("html_table").$wrapper.html(html_table);
                                const wrapper = d.get_field("html_table").$wrapper;
                                wrapper.empty();   //clear old links
                                wrapper.html(html_table);
                            }
                        },
                        {
                            label: __('Multi Print Format'),
                            fieldname: 'multi_print_format',
                            fieldtype: 'MultiSelectPills',
                            reqd: 1,
                            hidden:1,
                            get_data: function (txt) {
                                return frappe.db.get_link_options("Print Format", txt, {
                                    doc_type: doctype,
                                    disabled: 0,
                                });
                            },   
                            onchange:() =>{
                                const formats = d.get_value("multi_print_format");
                                // console.log("Selected formats:", formats);
                                const html_table = get_html_print_table_multiple(
                                    doctype,
                                    checked_items,
                                    formats
                                );
                                // console.log("html_table",html_table)
                                const wrapper = d.get_field("html_table").$wrapper;
                                wrapper.empty();   // ✅ clear old links
                                wrapper.html(html_table);
                                // console.log("line 212",d.get_value("multi_print_format"))
                                // const html_table = get_html_print_table_multiple(doctype, checked_items, d.get_value("multi_print_format"))
                                // d.get_field("html_table").$wrapper.html(html_table);
                            }     
                        },       
                        {
                            fieldtype: 'Section Break',
                            fieldname: 'section_break_1',
                            label: null
                        },
                        {
                            label: __("Download All"),
                            fieldtype: 'HTML',
                            fieldname: 'download_all'                            
                        },
                        {
                            fieldtype: 'Column Break',
                            fieldname: 'column_break_1',
                            label: null
                        },
                        {
                            label: __("Preview All"),
                            fieldtype: 'HTML',
                            fieldname: 'preview_all',
                        },
                        {
                            fieldtype: 'Section Break',
                            fieldname: 'section_break_2',
                            label: null
                        },
                        {
                            label: null,
                            fieldtype: 'HTML',
                            fieldname: 'html_table'
                        }                        
                    ],
                    title: 'Print Preview & Download',
                    size: 'small', // small, large, extra-large 
                    primary_action_label: 'Close',
                    primary_action(v) {  
                        toggle_print_format_fields(d);                     
                        d.hide();
                    }
                })
                d.show();
                const DownloadAll = d.get_field("download_all");
                DownloadAll.$wrapper.html(download_fafa);

                const OpenAll = d.get_field("preview_all");
                // console.log("OpenAll",OpenAll)
                OpenAll.$wrapper.html(print_fafa);

                const print_format= d.get_value("print_format")
                const html_table = get_html_print_table(doctype, checked_items, print_format)
                // const html_table_multi = get_html_print_table(doctype, checked_items, multi_print_format)
                // console.log("html_table",html_table)
                const customHtmlField = d.get_field("html_table");
                customHtmlField.$wrapper.html(html_table);

                DownloadAll.$wrapper.on('click', function () {get_html_print_table_click(".hns-download")});
                OpenAll.$wrapper.on('click', function () {get_html_print_table_click(".hns-open")});
            }
            else{
                frappe.msgprint("Select Records to Generate PDF Print")
            }
        })
    },
    // komal --- 30-01-2026 --- start -- Bulk Mail System Function
    gen_bulk_mail: function(listview,doc_field,parent_field,status_field=null,status_field_value=1,party_field=null){
        listview.page.add_actions_menu_item(__('Bulk Mail'), function () {
            var doctype = listview.doctype
            const checked_items = listview.get_checked_items(true);
            const docnames = checked_items.map(d =>
                typeof d === "string" ? d : d.name
            );

            if (!docnames.length) {
                frappe.msgprint("Select Records For Bulk Mail");
                return;
            }

            let customers = [];
            let emails = [];

            let d = new frappe.ui.Dialog({
                title: 'Bulk Mail',
                size: 'large',
                fields: [
                    {
                        fieldtype: "Link",
                        fieldname: "from",
                        options: "Email Account",
                        label: __("From"),
                        reqd: 1
                    },
                    {
                        fieldtype: "Data",
                        fieldname: "subject",
                        label: __("Subject"),
                        reqd: 1,
                        description: __(`Example: ${listview.doctype} {{name}} {{customer}}`)
                    },
                    {
                        fieldtype: "Link",
                        fieldname: "email_template",
                        options: "Email Template",
                        label: __("Email Template"),
                        // get_query: function () {
                        //     return {
                        //         filters: {
                        //             reference_doctype: listview.doctype   
                        //         }
                        //     };
                        // }
                        // hidden: 1
                    },
                    {
                        fieldtype: "Text Editor",
                        fieldname: "content",
                        label: __("Message"),
                        // reqd: 1
                    },
                    { fieldtype: "Section Break" },
                    {
                        fieldtype: "Check",
                        fieldname: "is_single",
                        label: "Single Print Format",
                        default: 1,
                        onchange() {
                            toggle_print_format_fields(d);
                        }
                    },
                    {
                        fieldtype: "Check",
                        fieldname: "party_wise_mail",
                        label: "Party Wise Mail",
                        onchange() {
                            toggle_party_table(d, listview, docnames, doc_field, parent_field, party_field);
                        }
                    },
                    {
                        fieldtype: "Link",
                        fieldname: "print_format",
                        label: __("Print Format"),
                        options: "Print Format"
                    },
                    {
                        fieldtype: "MultiSelectPills",
                        fieldname: "multi_print_format",
                        label: __("Multiple Print Formats"),
                        hidden: 1,
                        get_data(txt) {
                            return frappe.db.get_link_options("Print Format", txt, {
                                doc_type: doctype,
                                disabled: 0
                            });
                        }
                    },
                    { fieldtype: "Section Break", fieldname: "party_section", hidden: 1 },
                    {
                        fieldtype: "HTML",
                        fieldname: "party_table_html",
                        label: __("Party Recipients"),
                        hidden: 1
                    }
                ],
                primary_action_label: __("Send Mail"),
                primary_action(values) {
                    if (values.is_single && !values.print_format) {
                        frappe.msgprint("Select Print Format");
                        return;
                    }
                    if (!values.is_single && !values.multi_print_format?.length) {
                        frappe.msgprint("Select at least one Print Format");
                        return;
                    }

                    frappe.db.get_value("Email Account", values.from, "email_id")
                        .then(r => {
                            frappe.call({
                                method: "hns_common.utils.hns_download_pdf.bulk_mail_sales_invoice",
                                args: {
                                    doctype: listview.doctype,  
                                    docs: docnames, 
                                    parent_field:parent_field,
                                    doc_field:doc_field,
                                    recipients: emails,
                                    sender: r.message.email_id,
                                    sender_full_name: frappe.user.full_name(),
                                    subject: values.subject,
                                    content: values.content,
                                    is_single: values.is_single,
                                    print_format: values.print_format,
                                    multi_print_format: values.multi_print_format || [],
                                    email_template: values.email_template,
                                    party_wise_mail: values.party_wise_mail,
                                    party_field:party_field,
                                    status_field :status_field,
                                    status_field_value :1,
                                },
                                freeze: true,
                                callback() {
                                    frappe.msgprint("Bulk mail sent successfully");
                                    d.hide();
                                }
                            });
                        });
                }
            });
            subject = __(`${listview.doctype} {{name}}`)
            d.set_value("subject", subject);
            d.show();
        }, "Actions");

    },    
    custom_global_web_search: function(frm,cdt,cdn,child_doctype, child_docfield, field_value){
        html_data = "<div></div>"
        let d = new frappe.ui.Dialog({
            title: 'Web Search',
            fields: [
                {
                    fieldtype: 'HTML',
                    fieldname: 'hyper_link',
                    label: 'Hyper Links',
                    read_only:1
                }
            ]
        })
        d.show();
        frappe.call({        
            method: "hns_common.hns_common.doctype.hns_global_web_search.hns_global_web_search.get_html_block",
            args:{
                'search_doctype': child_doctype,
                'search_docfield':child_docfield,
                'field_value': field_value,
            },
            callback: function(r){
                if (r.message){
                    const customHtmlField = d.get_field("hyper_link");
                    customHtmlField.$wrapper.html(r.message);
                    // customHtmlField.$wrapper.css({
                    //     backgroundColor: "#f4f5f6"
                    // });
                }
            }
        })
    },
    extend_listview_event: function(doctype, event, callback) {
        if (!frappe.listview_settings[doctype]) {
            frappe.listview_settings[doctype] = {};
        }
    
        const old_event = frappe.listview_settings[doctype][event];
        frappe.listview_settings[doctype][event] = function (listview) {
            if (old_event) {
                old_event(listview);
            }
            callback(listview);
        }
    },

    get_series(frm,cond=false) {
        // console.log("Line 82 : ",frm.doc.company);
        var company;
        if(frm.doc.company)
        {
            company = frm.doc.company;
        }
        frappe.call({        
            method: "hns_common.utils.utils.get_series",        
            args:{
                doctype:frm.doctype,
                company:company,
                doc:frm.doc,
                domain:frm.doc.hns_domain || frm.doc.custom_hns_domain || frappe.defaults.get_user_default("Hns Domain Master") || ""
            },
            callback: function(r){
                if (r.message.length >0){
                    if (r.message && Array.isArray(r.message)) {
                        const data = r.message.map(item => item.series).join("\n");
                        frm.set_df_property('naming_series', 'options', data);
                    }
                    const exitsrow = (r.message.find(item => item.default_series == '1'))
                    if (exitsrow){
                        frm.set_value("naming_series",exitsrow.series)
                        frm.refresh_field("naming_series")
                    }

                    if (r.message[0].warehouse_field && r.message[0].default_warehouse){
                        frm.set_value(r.message[0].warehouse_field,r.message[0].default_warehouse);
                        frm.refresh_field(r.message[0].warehouse_field);
                    }
                }
                // else{
                //     if (cond=true){
                //         frm.set_df_property('naming_series', 'options', []);
                //     }
                // }
            }
        
        });
    },

    get_doc_value: function (frm,set_field,doctype,field) {
        // 
        let options = [];
        let ret_field = field + " as field_value"

        frappe.db.get_list(doctype, { fields: [ret_field] }).then((res) => {
            res.forEach((row) => {
                if (row.field_value){
                    const ar_dict = {
                        "label": row.field_value,
                        "value": row.field_value
                    };                       
                    options.push(ar_dict);
                }
            });
            frm.set_df_property(set_field, 'options', options);
            frm.refresh_field(set_field);
        });
        return true;
    },

    set_def_session_list_view: function(hns_doctype){     
        
        frappe.model.with_doctype(hns_doctype, function () {
            if (frappe.meta.has_field(hns_doctype,"posting_date")) {
                frappe.route_options = {
                    "posting_date":["between",[frappe.boot.df_fy_start_date,frappe.boot.df_fy_end_date]]
                };
            }
            if (frappe.meta.has_field(hns_doctype,"transaction_date" )) {
                frappe.route_options = {
                    "transaction_date":["between",[frappe.boot.df_fy_start_date,frappe.boot.df_fy_end_date]]
                };
            }                
        });

        // frappe.model.get_value("Fiscal Year",{"name":frappe.defaults.get_user_default("Fiscal Year")},["year_start_date","year_end_date"],function(a){
        //     let fy_date =  a.year_start_date
        //     let ty_date =  a.year_end_date
    
        //     frappe.model.with_doctype(hns_doctype, function () {
        //         if (frappe.meta.has_field(hns_doctype,"posting_date")) {
        //             frappe.route_options = {
        //                 "posting_date":["between",[frappe.boot.df_fy_start_date,frappe.boot.df_fy_end_date]]
        //             };
        //         }
        //         if (frappe.meta.has_field(hns_doctype,"transaction_date" )) {
        //             frappe.route_options = {
        //                 "transaction_date":["between",[frappe.boot.df_fy_start_date,frappe.boot.df_fy_end_date]]
        //             };
        //         }                
        //     });
        
        //     // frappe.model.with_doctype(hns_doctype, function () {
        //     //     if (frappe.meta.has_field(hns_doctype,"transaction_date" )) {
        //     //         frappe.route_options = {
        //     //             "transaction_date":["between",[fy_date,ty_date]]
        //     //         };
        //     //     }
        //     // });   
        // });
    },
    show_parameter_dialog:function(doctype){
        let d = new frappe.ui.Dialog({
            title: `Hns Parameters - ${doctype}`,
            fields: [
                {
                    label: 'Doctype Name',
                    fieldname: 'first_name',
                    fieldtype: 'Data',
                    read_only: 1,
                    hidden:1,
                    default: doctype
                },
                {
                    label: 'Show Global Parameters',
                    fieldname: 'global_mode',
                    fieldtype: 'Check',
                    default: 0,
                    onchange:() =>{
                        let isChecked = d.get_value("global_mode");
                        hns_parameter_dialog_update(doctype, d, isChecked);
                    }
                },
                {
                    label: '',
                    fieldname: 'child_table',
                    fieldtype: 'Table',
                    cannot_add_rows: 1,
                    cannot_delete_rows: 1,
                    fields: [
                        {
                            label: 'Parameter Name',
                            fieldname: 'parameter_name',
                            fieldtype: 'Data',
                            read_only: 1,
                            in_list_view: 1
                        },
                        {
                            label: 'Parameter Value',
                            fieldname: 'parameter_value',
                            fieldtype: 'Data',
                            length: 1000,
                            in_list_view: 1
                        },
                        {
                            label: 'Description',
                            fieldname: 'description',
                            fieldtype: 'Data',
                            read_only: 1,
                            in_list_view: 1
                        },
                        {
                            label: 'Hns Parameters Name',
                            fieldname: 'hns_parameters_name',
                            fieldtype: 'Data',
                            read_only: 1,
                        },
                        {
                            label: 'child_id',
                            fieldname: 'name',
                            fieldtype: 'Data',
                            read_only: 1,                                                
                        }
                        
                    ],
                    data: [],
                }
            ],
            size: 'large',
            primary_action_label: 'Save',
            primary_action(values) {
                frappe.call({
                    method: "hns_common.utils.utils.save_hns_parameters",
                    args: {
                        child_tb: values.child_table
                    },
                    callback: function (saveResponse) {
                        // console.log("Save Response:", saveResponse);
                        if (!saveResponse.exc) {
                            frappe.msgprint(__('HNS Parameters updated successfully.'));
                        } else {
                            frappe.msgprint(__('Error updating HNS Parameters.'));
                        }
                        d.hide();
                    }
                })
                
            }
        });
        d.show();
        d.$wrapper.find('.row-check').css('display', 'none');
        hns_parameter_dialog_update(doctype,d)
    },
    // show_audit:function(frm)
    // {
    //     if (frm.doc.docstatus == 1) {
    // 		frm.add_custom_button(__("Audit"), function () {
    // 		    add_audit_detail(frm)
    // 	    });
    // 	    frm.btn_hns("Audit");
	//     }
    // }
    default_button1 : function(){ return 1},
    default_button2 : function(){ return 2},
    confirm:function (message, confirm_action, reject_action,btn=1) {
        var mprimary_label = btn == 1 ? "Yes" : "No"
        var msecondary_label = btn == 1 ? "No" : "Yes"
        var mprimary_action = btn == 1 ? confirm_action : reject_action
        var msecondary_action = btn == 1 ? reject_action : confirm_action
        
        var d = new frappe.ui.Dialog({
            title: __("Confirm", null, "Title of confirmation dialog"),
            primary_action_label: __(mprimary_label, null, "Dismiss confirmation dialog"),
            primary_action: () => {
                mprimary_action()
                d.hide();
            },
            secondary_action_label: __(msecondary_label, null, "Approve confirmation dialog"),
            // secondary_action: () => d.hide(),
            secondary_action: () => {
                msecondary_action()
                d.hide();
            },
        });

        d.$body.append(`<p class="frappe-confirm-message">${message}</p>`);
        d.show();

        // flag, used to bind "okay" on enter
        d.confirm_dialog = true;        

        return d;
    },
    hns_layout_print:function(frm,docname=""){
        if (!frm.is_new()) {
            frm.add_custom_button("Hns Layout Print", function() {
                let d = new frappe.ui.Dialog({
                    title: 'Generate Layout',
                    fields: [
                        {
                            label: 'Layout Name',
                            fieldname: 'layout_name',
                            fieldtype: 'Link',
                            options: 'Hns Layout Choice',
                            reqd: 1,
                            get_query: () => {
                                return {
                                    filters: {
                                        reference_doctype: frm.doc.doctype,
                                        disable:0
                                    }
                                };
                            }
                        }
                    ],
                    primary_action_label: 'Print',
                    primary_action(values) {
                        d.hide();                        
                        let w = window.open(
                            frappe.urllib.get_full_url("/api/method/hns_common_report.hns_common_reports.report.renderer_v2.download_pdf?" +                
                                "layout_name=" + encodeURIComponent(values.layout_name) +
                                "&docname=" + encodeURIComponent(docname || frm.doc.name)
                            )
                        );
                        if (!w) {
                            frappe.msgprint(__("Please enable pop-ups"));
                            return;
                        }
                    }
                });
                d.show();
            });
        }        
    },
    hns_layout_list_print:function(listview){
        const action = () => {
            let selected = listview.get_checked_items();
            if (!selected.length) {
                frappe.msgprint("Please select at least one document.");
                return;
            }
            let d = new frappe.ui.Dialog({
                title: 'Generate Layout',
                fields: [
                    {
                        label: 'Layout Name',
                        fieldname: 'layout_name',
                        fieldtype: 'Link',
                        options: 'Hns Layout Choice',
                        reqd: 1,
                        get_query: () => {
                            return {
                                filters: {
                                    reference_doctype: listview.doctype,
                                    disable:0
                                }
                            };
                        }
                    }
                ],
                primary_action_label: 'Print',
                primary_action(values) {
                    d.hide();
                    const docnames = selected.map(doc => doc.name).join(',');

                    let w = window.open(
                        frappe.urllib.get_full_url("/api/method/hns_common_report.hns_common_reports.report.renderer_v2.download_pdf?" +                
                            "layout_name=" + encodeURIComponent(values.layout_name) +
                            "&docname=" + encodeURIComponent(docnames)
                        )
                    );
                    if (!w) {
                        frappe.msgprint(__("Please enable pop-ups"));
                        return;
                    }
                }
            });

            d.show();
        };
        listview.page.add_actions_menu_item(__("Hns Layout Print"), action, false);
    },
    fetch_attachment_detail: function(frm)
    {
        if (frm.is_new())
        {
            filter = {doc_type: frm.doc.doctype, disable:0};
            if(frm.doc.naming_series)
            {
                filter['series'] = frm.doc.naming_series;
            }
            if(frm.doc.company)
            {
                filter['company'] = frm.doc.company;
            }
            
            frappe.db.get_value('Hns Attachment Master Items', filter, 'name'
            ).then(res => {
                if (res && res.message && res.message.name) 
                {
                    const masterItemName =  res.message.name;
                    frappe.db.get_doc('Hns Attachment Master Items', masterItemName).then(doc => {
                        frm.clear_table('attachment_details');
                        (doc.attachment_details || []).forEach(row => {  
                            let child = frm.add_child('attachment_details');
                            child.docname = row.docname;
                            child.description = row.description;
                            child.mandatory = row.mandatory;
                        });
                        frm.refresh_field('attachment_details');
                    });
                }
                else 
                {
                    frm.clear_table('attachment_details'); 
                    frm.refresh_field('attachment_details');
                }
            });
        }
    },
    fetch_template_detail:function(frm)
    {
        if (frm.doc.docstatus != 1)
        {
            frappe.db.get_doc('Hns Attachment Template', frm.doc.custom_attachment_template).then(doc => {
                let existing_headers = (frm.doc.attachment_details || []).map(row => row.attachment_header);
                doc.items.forEach(item => {
                    if (!existing_headers.includes(item.docname)) {
                        let row = frm.add_child('attachment_details');
                        row.attachment_header = item.docname;
                    }
                });
                frm.refresh_field('attachment_details');
            });
        }
    } ,
    // komal - 22-05-2026 - party wise print - start
    // party_wise_print: function (listview) {

    //     let doctype = listview.doctype;

    //     listview.page.add_actions_menu_item(__('Party Wise Print'), function () {

    //         let checked_items = listview.get_checked_items();

    //         if (!checked_items.length) {
    //             frappe.msgprint("Select Records to Generate PDF Print");
    //             return;
    //         }

    //         let d = new frappe.ui.Dialog({
    //             title: 'Party Wise Print Preview',
    //             size: 'large',
    //             fields: [
    //                 {
    //                     fieldtype: "Link",
    //                     fieldname: "print_format",
    //                     options: "Print Format",
    //                     label: __("Print Format"),
    //                     reqd: 1,
    //                     default: frappe.get_meta(doctype).default_print_format,
    //                     get_query: () => ({
    //                         filters: {
    //                             doc_type: doctype,
    //                             disabled: 0
    //                         }
    //                     }),
    //                     onchange: () => render_table()
    //                 },
    //                 { fieldtype: 'Section Break' },

    //                 { fieldtype: 'HTML', fieldname: 'download_all' },
    //                 { fieldtype: 'Column Break' },
    //                 { fieldtype: 'HTML', fieldname: 'preview_all' },

    //                 { fieldtype: 'Section Break' },
    //                 { fieldtype: 'HTML', fieldname: 'html_table' }
    //             ],
    //             primary_action_label: 'Close',
    //             primary_action() {
    //                 d.hide();
    //             }
    //         });

    //         d.show();

    //         d.get_field("download_all").$wrapper.html(`
    //             <button class="btn btn-default">
    //                 <i class="fa fa-download"></i> Download All
    //             </button>
    //         `);

    //         d.get_field("preview_all").$wrapper.html(`
    //             <button class="btn btn-default">
    //                 <i class="fa fa-eye"></i> Preview All
    //             </button>
    //         `);

    //         d.get_field("download_all").$wrapper.on('click', () => trigger_all(d, ".hns-download"));
    //         d.get_field("preview_all").$wrapper.on('click', () => trigger_all(d, ".hns-open"));

    //         render_table();

    //         function render_table() {
    //             let print_format = d.get_value("print_format");

    //             let html = get_party_wise_table(
    //                 doctype,
    //                 checked_items,
    //                 print_format
    //             );

    //             d.get_field("html_table").$wrapper.html(html);
    //         }

    //     });
    // }
    // komal - 22-05-2026 - party wise print - end
});

function hns_parameter_dialog_update(doctype, dialog, global_mode = false) {
    if (doctype) {
        frappe.call({
            method: "hns_common.utils.utils.get_hns_parameters",
            args: {
                doctype_name: doctype,
                global_mode: global_mode ? "true" : "false"
            },
            callback: function (r) {
                if (r.message && Array.isArray(r.message)) {
                    let parameters = r.message;
                    if (dialog) {
                        let tableField = dialog.get_field("child_table");
                        tableField.grid.df.data = parameters;
                        tableField.grid.refresh();
                    }
                }else {
                    frappe.msgprint(__('No HNS Parameters document found for the current doctype'));
                }
            }
        });
    }
}

function get_html_print_table_click(mode){
    mevent = cur_dialog.fields_dict["html_table"].$wrapper.find(mode)
    for (let i = 0; i < mevent.length; i++) {
        setTimeout(function() {
            mevent[i].click()
        }, i * 1000);
    };
    return true
}

function get_html_print_table(base_doctype,selected_data,print_format){
    // console.log("print_format",print_format)
    if(selected_data.length > 0){
        var scroll = "";
        if(selected_data.length > 6)
        {
            scroll = 'style = "display: table; width:100%;"';
        }
        else
        {
            scroll = 'style="width:100%"';
        }
        var table = `
            <table class="table table-bordered" `+ scroll +`>
                <thead class="thead-light">
                    <tr>
                        <th>Document Number</th>
                        <th>Download</th>
                        <th>Preview</th>
                    </tr>
                </thead>
                <tbody>
            `;
        selected_data.forEach(function (record){
            let params = new URLSearchParams({
                doctype: base_doctype,
                name: record,
                format: print_format,                        
            });
            // console.log("params",params)
            const window = "/api/method/frappe.utils.print_format.download_pdf?" + params.toString()
            // console.log("window",window)
            table += `
                
                    <tr>
                        <td>${record}</td>
                        <td>
                            <a class = "hns-download" href= "${window}" download target="_blank">
                                <i style="font-size:20px; padding-left:2px;" class="fa">&#xf019;</i>
                            </a>
                        </td>
                        <td>
                            <a class = "hns-open" href= "${window}" target="_blank">
                                <i style="font-size:20px; padding-left:2px;" class="fa">&#xf06e;</i>
                            </a>
                        </td>
                    </tr>
                
            `;
        })

        table += `</tbody><table>`

        return table
    }
}

function get_html_print_table_multiple(base_doctype,selected_data,multi_print_format){
    // console.log("multi_print_format",multi_print_format)
    if (!selected_data.length || !multi_print_format?.length) return "";
    var scroll = "";
    if(selected_data.length > 6)
    {
        scroll = 'style = "display: table; width:100%;"';
    }
    else
    {
        scroll = 'style="width:100%"';
    }
    var table = `
        <table class="table table-bordered" `+ scroll +`>
            <thead class="thead-light">
                <tr>
                    <th>Document Number</th>
                    <th>Download</th>
                    <th>Preview</th>
                </tr>
            </thead>
            <tbody>
        `;
    selected_data.forEach(function (record){
        let params = new URLSearchParams({
            doctype: base_doctype,
            name: record,
            formats: JSON.stringify(multi_print_format),                        
        });
        // console.log("params",params)
        const window = "/api/method/hns_common.utils.hns_download_pdf.hns_download_pdf?" + params.toString()
        // console.log("window",window)
        table += `
            
                <tr>
                    <td>${record}</td>
                    <td>
                        <a class = "hns-download" href= "${window}" download target="_blank">
                            <i style="font-size:20px; padding-left:2px;" class="fa">&#xf019;</i>
                        </a>
                    </td>
                    <td>
                        <a class = "hns-open" href= "${window}" target="_blank">
                            <i style="font-size:20px; padding-left:2px;" class="fa">&#xf06e;</i>
                        </a>
                    </td>
                </tr>
            
        `;
    })

    table += `</tbody><table>`

    return table
}

function add_audit_detail(frm) 
{
    let d = new frappe.ui.Dialog({
        title: `${frm.doctype} Audit`,
        fields: [
            {
                label: 'Type',
                fieldname: 'audit_type',
                fieldtype: 'Link',
                options: 'Hns Analytics Master',
                reqd: 1,
                get_query: function(doc) {
                    return {
                        filters: { 
                            display_mode: "Field",
                            doc_type: "Hns Audit System",
                            disable: 0,
                            fields: "audit_type",
                            is_child: 0,

                         }
                    }
                }
            },
            {
                label: 'Reference Doctype',
                fieldname: 'reference_doctype',
                fieldtype: 'Link',
                options: 'DocType',
                default: frm.doctype,
                read_only: 1,
                hidden: 1,
            },
            {
                label: 'Vno',
                fieldname: 'vno',
                fieldtype: 'Dynamic Link',
                options: 'reference_doctype',
                default: frm.docname,
                read_only: 1,
                hidden: 1,
            },
            {
                label: 'Status',
                fieldname: 'audit_status',
                fieldtype: 'Link',
                options: 'Hns Analytics Master',
                reqd: 1,
                get_query: function(doc) {
                    return {
                        filters: { 
                            display_mode: "Field",
                            doc_type: "Hns Audit System",
                            disable: 0,
                            fields: "audit_status",
                            is_child: 0,

                         }
                    }
                }
            },
            {
                label: 'Remark',
                fieldname: 'audit_remark',
                fieldtype: 'Small Text',
                reqd: 1
            },
            {
                label: 'Action Remark',
                fieldname: 'action_remark',
                fieldtype: 'Small Text',
                // reqd: 1
            },
        ],
        // size: 'large',
        primary_action_label: 'Submit',
        primary_action(values) {
            frappe.call({
                method: 'hns_common.utils.utils.audit_system_update',
                args: {
                    reference_doctype: values.reference_doctype,
                    vno: values.vno,
                    audit_type: values.audit_type,
                    audit_remark: values.audit_remark,
                    action_remark: values.action_remark,
                    audit_status: values.audit_status
                },
                callback: function (r) {
                    frappe.msgprint(__('Audit Entry Updated Successfully'));
                }
            });
            d.hide();
        }
    });
    d.show();
}



function Validate_GST(DocType) {    
    frappe.ui.form.on(DocType, {
        before_submit:function(frm){
            if(frm.doc.company_gstin != frm.doc.billing_address_gstin && frm.doc.gst_category && frm.doc.gst_category.match("Registered Regular","Unregistered","Registered Composition","Deemed Export")){
                frm.doc.items.forEach(function(item) {
                    if (item.rate){
                        if(item.item_tax_template && (!item.igst_rate && !item.cgst_rate && !item.sgst_rate )){
                            frappe.model.get_value("Item Tax Template",{"name":item.item_tax_template},["name","gst_rate"],function(a){
                                if(a.gst_rate){
                                    frappe.throw(__("<b>Row {0} :</b> Tax Details Missing For Item : <b>{1}</b>",[item.idx,item.item_code]));
                                }
                            })
                        }
                        else if(!item.item_tax_template){
                            frappe.throw(__("<b>Row {0} :</b> Tax Template Missing For Item : <b>{1}</b>",[item.idx,item.item_code]));
                        }    
                    }
                })
            }            
            else if((frm.doc.gst_category === "SEZ" || frm.doc.gst_category === "Overseas") && frm.doc.is_export_with_gst){
                frm.doc.items.forEach(function(item) {
                    if (item.rate){
                        if(item.item_tax_template && (!item.igst_rate && !item.cgst_rate && !item.sgst_rate)){
                            frappe.model.get_value("Item Tax Template",{"name":item.item_tax_template},["name","gst_rate"],function(a){
                                if(a.gst_rate){
                                    frappe.throw(__("<b>Row {0} :</b> Tax Details Missing For Item : <b>{1}</b>",[item.idx,item.item_code]));
                                }
                            })
                        }
                        else if(!item.item_tax_template){
                            frappe.throw(__("<b>Row {0} :</b> Tax Template Missing For Item : <b>{1}</b>",[item.idx,item.item_code]));
                        }    
                    }
                })
            }
        }
    })
}

function set_tax_category(DocType) {    
    frappe.ui.form.on(DocType, {
        // before_save:function(frm){
        //     if(!frm.doc.tax_category){
        //         get_tax_category(frm)
        //     }
        // },
        gstin:function(frm){
            frm.set_value("tax_category",'')
            frm.refresh_field("tax_category")
            get_tax_category(frm)
        },
        gst_category:function(frm){
            frm.set_value("tax_category",'')
            frm.refresh_field("tax_category")
            get_tax_category(frm)
        },
        is_reverse_charge_applicable:function(frm){
            get_tax_category(frm)
        }        
    })
}

function get_tax_category(frm) {
    let default_company = frappe.defaults.get_user_default("Company")
    let gst_no = frm.doc.gst_state_number
    if(!frm.doc.gst_state_number && frm.doc.gstin){
        gst_no = frm.doc.gstin.slice(0, 2);
    }
    frappe.call({
        method: 'hns_common.custom_address.Get_Default_Address',
        args:{
            'company':default_company
        },
        callback: function (r) {
            if(r.message){
                let company_address = r.message
                if(frm.doc.gstin){
                    if(company_address.gst_state_no == gst_no && !frm.doc.is_reverse_charge_applicable){

                        if(frm.doc.gst_category === "Deemed Export"){
                            frappe.model.get_value("Tax Category",
                                {
                                    "is_inter_state":0,
                                    "disabled":0,"is_reverse_charge":0,
                                    "name":["like","Deemed Export In%"]
                                },
                                ["name"],function(category){
                                    frm.set_value("tax_category",category.name)
                                    frm.refresh_field("tax_category")
                                }
                            )
                        }
                        else{
                            frappe.model.get_value("Tax Category",
                                {
                                    "is_inter_state":0,
                                    "disabled":0,"is_reverse_charge":0,
                                    "name":["like","In%"]
                                },
                                ["name"],function(category){
                                    frm.set_value("tax_category",category.name)
                                    frm.refresh_field("tax_category")
                                }
                            )
                        }
                    }
                    else if(company_address.gst_state_no == gst_no && frm.doc.is_reverse_charge_applicable){
                        frappe.model.get_value("Tax Category",
                            {
                                "is_inter_state":0,
                                "disabled":0,"is_reverse_charge":1,
                                "name":["like","%In%"]
                            },
                            ["name"],function(category){
                                frm.set_value("tax_category",category.name)
                                frm.refresh_field("tax_category")
                            }
                        )
                    }
                    else if(company_address.gst_state_no != gst_no && frm.doc.is_reverse_charge_applicable){
                        frappe.model.get_value("Tax Category",
                            {
                                "is_inter_state":1,
                                "disabled":0,"is_reverse_charge":1,
                                "name":["like","%Out%"]
                            },
                            ["name"],function(category){
                                frm.set_value("tax_category",category.name)
                                frm.refresh_field("tax_category")
                            }
                        )
                    }
                    else{
                        if(frm.doc.gst_category === "Deemed Export"){
                            frappe.model.get_value("Tax Category",
                                {
                                    "is_inter_state":1,
                                    "disabled":0,"is_reverse_charge":0,
                                    "name":["like","Deemed Export Out%"]
                                },
                                ["name"],function(category){
                                    frm.set_value("tax_category",category.name)
                                    frm.refresh_field("tax_category")
                                }
                            )
                        }
                        else{
                            frappe.model.get_value("Tax Category",
                                {
                                    "is_inter_state":1,
                                    "disabled":0,"is_reverse_charge":0,
                                    "name":["like","Out%"]
                                },
                                ["name"],function(category){
                                    frm.set_value("tax_category",category.name)
                                    frm.refresh_field("tax_category")
                                }
                            )
                        }
                    }
                }
                else if(gst_no === company_address.gst_state_no){
                    frappe.model.get_value("Tax Category",
                        {
                            "is_inter_state":0,
                            "disabled":0,"is_reverse_charge":0,
                            "name":["like","In%"]
                        },
                        ["name"],function(category){
                            frm.set_value("tax_category",category.name)
                            frm.refresh_field("tax_category")
                        }
                    )
                }
                else if(gst_no != company_address.gst_state_no){
                    frappe.model.get_value("Tax Category",
                        {
                            "is_inter_state":0,
                            "disabled":0,"is_reverse_charge":0,
                            "name":["like","Out%"]
                        },
                        ["name"],function(category){
                            frm.set_value("tax_category",category.name)
                            frm.refresh_field("tax_category")
                        }
                    )
                }
            }
        }
    })
}

hns.class = class {
    constructor(opts) {

		this.make();
	}
}

function toggle_print_format_fields(d) {
    const is_single = d.get_value("is_single");

    d.set_df_property("print_format", "hidden", !is_single);
    d.set_df_property("multi_print_format", "hidden", is_single);

    if (is_single) {
        d.set_value("multi_print_format", []);
    } else {
        d.set_value("print_format", null);
    }
}
function toggle_party_table(d, listview, docnames, doc_field, parent_field, party_field) {
    const is_checked = d.get_value("party_wise_mail");

    d.set_df_property("party_section", "hidden", is_checked ? 0 : 1);
    d.set_df_property("party_table_html", "hidden", is_checked ? 0 : 1);

    if (!is_checked) {
        d.fields_dict["party_table_html"].$wrapper.html("");
        return;
    }

    d.fields_dict["party_table_html"].$wrapper.html(`
        <div style="padding:12px; color:var(--text-muted); font-size:13px;">
            <i class="fa fa-spinner fa-spin"></i> Loading party emails...
        </div>
    `);

    frappe.call({
        method: "hns_common.utils.hns_download_pdf.get_party_email_details",
        args: {
            doctype: listview.doctype,
            docs: docnames,
            doc_field: doc_field,
            parent_field: parent_field || "",
            party_field: party_field || ""
        },
        callback(r) {
            if (!r.message) {
                d.fields_dict["party_table_html"].$wrapper.html(
                    `<div style="padding:12px; color:var(--text-muted); font-size:13px;">No data found.</div>`
                );
                return;
            }

            const results = r.message;
            const found = results.filter(row => row.email).length;
            const missing = results.length - found;

            let summary = `
                <div style="display:flex; gap:12px; margin-bottom:8px; font-size:12px;">
                    <span style="color:var(--text-muted);">
                        Total: <strong>${results.length}</strong>
                    </span>
                    <span style="color:#155724;">
                        ✔ Email found: <strong>${found}</strong>
                    </span>
                    ${missing ? `<span style="color:#721c24;">✘ No email: <strong>${missing}</strong></span>` : ""}
                </div>
            `;

            let table_html = `
                ${summary}
                <div style="border:1px solid var(--border-color); border-radius:6px;
                            overflow:hidden; margin-top:4px;">
                    <div style="padding:8px 12px; background:var(--control-bg); font-size:12px;
                                font-weight:500; color:var(--text-muted);
                                border-bottom:1px solid var(--border-color);">
                        Party wise recipients — ${results.length} document(s) selected
                    </div>
                    <div style="max-height:260px; overflow-y:auto;">
                        <table style="width:100%; border-collapse:collapse; font-size:12px;">
                            <thead>
                                <tr style="background:var(--subtle-accent); position:sticky; top:0; z-index:1;">
                                    <th style="padding:7px 12px; text-align:left; color:var(--text-muted);
                                            font-weight:500; border-bottom:1px solid var(--border-color);">No.</th>
                                    <th style="padding:7px 12px; text-align:left; color:var(--text-muted);
                                            font-weight:500; border-bottom:1px solid var(--border-color);">Document</th>
                                    <th style="padding:7px 12px; text-align:left; color:var(--text-muted);
                                            font-weight:500; border-bottom:1px solid var(--border-color);">Customer</th>
                                    <th style="padding:7px 12px; text-align:left; color:var(--text-muted);
                                            font-weight:500; border-bottom:1px solid var(--border-color);">Email</th>
                                    <th style="padding:7px 12px; text-align:left; color:var(--text-muted);
                                            font-weight:500; border-bottom:1px solid var(--border-color);">Status</th>
                                </tr>
                            </thead>
                            <tbody>
            `;

            results.forEach((row, i) => {
                const has_email = !!row.email;
                const badge = has_email
                    ? `<span style="padding:2px 8px; border-radius:10px;
                                    background:#d4edda; color:#155724; font-size:11px;">Found</span>`
                    : `<span style="padding:2px 8px; border-radius:10px;
                                    background:#f8d7da; color:#721c24; font-size:11px;">No email</span>`;

                const row_bg = has_email ? "" : "background:#fff8f8;";

                table_html += `
                    <tr style="border-bottom:1px solid var(--border-color); ${row_bg}">
                        <td style="padding:7px 12px; color:var(--text-muted);">${i + 1}</td>
                        <td style="padding:7px 12px;">${row.docname}</td>
                        <td style="padding:7px 12px;">${row.customer || "—"}</td>
                        <td style="padding:7px 12px;">${row.email || "—"}</td>
                        <td style="padding:7px 12px;">${badge}</td>
                    </tr>
                `;
            });

            table_html += `</tbody></table></div></div>`;
            d.fields_dict["party_table_html"].$wrapper.html(table_html);
        }
    });
}

function item_tex_temp_from_gst_hsn(frm,cdt,cdn){    
    let child = locals[cdt][cdn];
    // console.log(child.gst_hsn_code);
    if(child.gst_hsn_code){
        frappe.db.exists('GST HSN Code', child.gst_hsn_code)
        .then(exists => {
            if(exists){
                if(frm.doc.tax_category){
                    frappe.call({
                        method: 'hns_common.custom_gst_hsn_code.fetch_item_tax_template',
                        args:{
                            'company':frm.doc.company,
                            'gst_hsn_code':child.gst_hsn_code,
                            'tax_category':frm.doc.tax_category
                        },
                        callback: function (r) {
                            // console.log("Line 365:",r.message)
                            if(r.message){
                                child.item_tax_template = r.message
                                frm.refresh_field("items")
                            }
                            else{
                                child.item_tax_template = ""
                                frm.refresh_field("items")
                            }
                        }
                    })
                }
            }
            else{
                frappe.model.get_value("Item",{"name":child.item_code},["name","gst_hsn_code"],function(a){
                    child.gst_hsn_code = a.gst_hsn_code
                    frappe.call({
                        method: 'hns_common.custom_gst_hsn_code.fetch_item_tax_template',
                        args:{
                            'company':frm.doc.company,
                            'gst_hsn_code':a.gst_hsn_code,
                            'tax_category':frm.doc.tax_category
                        },
                        callback: function (r) {
                            // console.log("Line 389")
                            if(r.message){
                                child.item_tax_template = r.message
                                frm.refresh_field("items")
                            }
                            else{
                                child.item_tax_template = ""
                                frm.refresh_field("items")
                            }
                        }
                    })
                })
                frappe.throw(
                    {message:__("GST HSN Code : <b>{0}</b> does not Exists",[child.gst_hsn_code]),title: __("Not Exists")}
                )
            }
        })
    }
}

$(document).on("app_ready", function () {
	if (frappe.boot["ext_field_list"]) {
        for (const doctype in frappe.boot["ext_field_list"]) {        
            frappe.ui.form.on(doctype, "refresh", function (frm) {
                let ext_field = frappe.boot["ext_field_list"][doctype]
                if (ext_field){
                    ext_field.forEach(function(f){
                        cur_frm.set_df_property(f, "is_virtual", 0);
                    })
                }					
			});
        }	
	}
    hns.apply_site_controller();
});
// // komal -helper function for party wise print - start - 22-05-2026 
// function get_party_field(doctype) {
//     const map = {
//         "Sales Invoice": "customer",
//         "Delivery Note": "customer",
//         "Quotation": "party_name",
//         "Sales Order": "customer",
//         "Purchase Order": "supplier",
//         "Purchase Invoice": "supplier",
//         "Purchase Receipt": "supplier",
//     };
//     return map[doctype] || "party";
// }

// function group_by_party(data, doctype) {
//     let party_map = {};
//     let party_field = get_party_field(doctype);

//     data.forEach(d => {
//         let party = d[party_field] || "Unknown";

//         if (!party_map[party]) {
//             party_map[party] = [];
//         }

//         party_map[party].push(d.name);
//     });

//     return party_map;
// }

// function get_party_wise_table(doctype, selected_data, print_format) {

//     let grouped = group_by_party(selected_data, doctype);

//     let table = `
//         <table class="table table-bordered">
//             <thead>
//                 <tr>
//                     <th>Party</th>
//                     <th>Documents</th>
//                     <th>Download</th>
//                     <th>Preview</th>
//                 </tr>
//             </thead>
//             <tbody>
//     `;

//     Object.keys(grouped).forEach(party => {

//         let docs = grouped[party];

//         let base = "/api/method/hns_common.utils.hns_download_pdf.download_party_wise_pdf" +
//             "?doctype=" + doctype +
//             "&names=" + encodeURIComponent(JSON.stringify(docs)) +
//             "&format=" + print_format;

//         table += `
//             <tr>
//                 <td>${party}</td>
//                 <td>${docs.join(", ")}</td>

//                 <td>
//                     <a class="hns-download" href="${base}&preview=0" target="_blank">
//                         <i class="fa fa-download"></i>
//                     </a>
//                 </td>

//                 <td>
//                     <a class="hns-open" href="${base}&preview=1" target="_blank">
//                         <i class="fa fa-eye"></i>
//                     </a>
//                 </td>
//             </tr>
//         `;
//     });

//     table += `</tbody></table>`;

//     return table;
// }

// function trigger_all(dialog, selector) {
//     let elements = dialog.fields_dict["html_table"].$wrapper.find(selector);

//     for (let i = 0; i < elements.length; i++) {
//         setTimeout(() => {
//             elements[i].click();
//         }, i * 1000);
//     }
// }
// // komal -helper function for party wise print - end - 22-05-2026
