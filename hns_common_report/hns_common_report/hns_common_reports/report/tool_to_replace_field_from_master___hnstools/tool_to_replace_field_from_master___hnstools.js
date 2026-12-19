// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

if (!window.location.hash.includes('#reloaded')) {
  window.location.hash = 'reloaded';
  location.reload();
}

frappe.query_reports["Tool to Replace Field from Master - HnsTools"] = {
	"filters": [
//Doctype listing and selection. then based on doctype list of fields created here and send to next filter i.e. doctype_1_fields

        {
            fieldname: "filt_pass",
            label: "Password",
            fieldtype: "Password",
            //options: "",
            //default: frappe.datetime.get_today(),
        },

        {
            fieldname: "doctype_1",
            label: "Doctype To Update",
            fieldtype: "Link",
            options: "DocType",
            reqd: 1,
            default: "",
            on_change: function () {
                let doctype = frappe.query_report.get_filter_value("doctype_1");
                if (!doctype) return;
        
                frappe.model.with_doctype(doctype, () => {
                    let meta = frappe.get_meta(doctype);
        
                    let fields = (meta.fields || [])
                        .filter(f =>
                            f.fieldname &&
                            !f.hidden
                        )
                        .sort((a, b) => (a.idx || 0) - (b.idx || 0))   // ✅ ERPNext-native order
                        .map(f => f.fieldname);
        
                    let field_filter = frappe.query_report.get_filter("doctype_1_fields");
        
                    field_filter.df.options = fields.join("\n");
                    field_filter.refresh();

                    let field_filter1 = frappe.query_report.get_filter("doctype_2_fields");
        
                    field_filter1.df.options = fields.join("\n");
                    field_filter1.refresh();                    
                    
                });
            }
        },

//Field selected then based on selected field all values are listed for next filter i.e. old_value
        {
            fieldname: "doctype_1_fields",
            label: "Field To Update",
            fieldtype: "Select",
            options: "",
            reqd : 1,
            on_change: function () {
        
                let doctype = frappe.query_report.get_filter_value("doctype_1");
                let fieldname = frappe.query_report.get_filter_value("doctype_1_fields");
        
                if (!doctype || !fieldname) return;
        
                frappe.call({
                    method: "frappe.client.get_list",
                    args: {
                        doctype: doctype,
                        fields: [fieldname],
                        limit_page_length: 1000
                    }
                }).then(r => {
        
                    let values = (r.message || [])
                        .map(d => d[fieldname])
                        .filter(v => v !== null && v !== undefined && v !== "");
        
                    // ✅ unique + sorted
                    let unique_values = [...new Set(values)].sort((a, b) => {
                        // numeric-safe sort
                        let na = Number(a), nb = Number(b);
                        if (!isNaN(na) && !isNaN(nb)) return na - nb;
        
                        return String(a).localeCompare(String(b));
                    });
        
                    let old_value_filter = frappe.query_report.get_filter("old_value");
        
                    old_value_filter.df.options = unique_values.join("\n");
                    old_value_filter.refresh();
                });
            }
        },
        
//List of fields 
        {
            fieldname: "doctype_2_fields",
            label: "Linked Field",
            fieldtype: "Select",
            options: "",
            reqd : 1,
            on_change: function () {
        
                let doctype = frappe.query_report.get_filter_value("doctype_1");
                let fieldname = frappe.query_report.get_filter_value("doctype_1_fields");
        
                if (!doctype || !fieldname) return;
        
                frappe.call({
                    method: "frappe.client.get_list",
                    args: {
                        doctype: doctype,
                        fields: [fieldname],
                        limit_page_length: 1000
                    }
                }).then(r => {
        
                    let values = (r.message || [])
                        .map(d => d[fieldname])
                        .filter(v => v !== null && v !== undefined && v !== "");
        
                    // ✅ unique + sorted
                    let unique_values = [...new Set(values)].sort((a, b) => {
                        // numeric-safe sort
                        let na = Number(a), nb = Number(b);
                        if (!isNaN(na) && !isNaN(nb)) return na - nb;
        
                        return String(a).localeCompare(String(b));
                    });
        
                    let old_value_filter = frappe.query_report.get_filter("old_value");
        
                    old_value_filter.df.options = unique_values.join("\n");
                    old_value_filter.refresh();
                });
            }
        },
        

//Doctype listing and selection. then based on doctype list of fields created here and send to next filter i.e. doctype_1_fields
        {
            fieldname: "master_doctype",
            label: "Master Doctype",
            fieldtype: "Link",
            options: "DocType",
            reqd: 1,
            default: "",
            on_change: function () {
                let doctype = frappe.query_report.get_filter_value("master_doctype");
                if (!doctype) return;
        
                frappe.model.with_doctype(doctype, () => {
                    let meta = frappe.get_meta(doctype);
        
                    let fields = (meta.fields || [])
                        .filter(f =>
                            f.fieldname &&
                            !f.hidden
                        )
                        .sort((a, b) => (a.idx || 0) - (b.idx || 0))   // ✅ ERPNext-native order
                        .map(f => f.fieldname);
        
                    let master_field_filter = frappe.query_report.get_filter("master_doctype_fields");
        
                    master_field_filter.df.options = fields.join("\n");
                    master_field_filter.refresh();
                });
            }
        },

//Field selected then based on selected field all values are listed for next filter i.e. old_value
        {
            fieldname: "master_doctype_fields",
            label: "Master Field",
            fieldtype: "Select",
            options: "",
            reqd : 1,
        },


//-----------------------------------------------------------------------------------------------------
        {
            fieldname: "over_write_existing",
            label: "Over Write Existing",
            fieldtype: "Check",
            default: 0,
            depends_on: 'eval:doc.master_doctype_fields ' ,
        }, 
        {
            fieldname: "update_where_condition",
            label: "Update where condition",
            fieldtype: "SmallText",
            default: '',
            depends_on: 'eval:doc.master_doctype_fields ' ,
        },        
        {
            fieldname: "filt_update",
            label: "Update Data",
            fieldtype: "Check",
            default: 0,
            depends_on: 'eval:doc.master_doctype_fields ' ,
        },         

        {
            fieldname: "btn_execute",
            label: "<b>Execute</b>",
            fieldtype: "Button",
            click: async function() {
                frappe.query_report.refresh();
            },
            hidden : frappe.query_report.report_doc.prepared_report,
        },         
//=====================================================================================================
        
        
        
/*
//It uses the list provided by above (previous) filter .        
        {
            fieldname: "old_value",
            label: "Old Value",
            fieldtype: "Select",
            reqd: 1,
            options: ""   // dynamically filled
        },
//Always to define the listing at previous filter e.g. We have to provide Field values in the list which we already generated earlier but again here we need to provide.
        {
            fieldname: "new_value_existing",
            label: "New value from Existing",
            fieldtype: "Select",
            options: ["Yes","No"],
            reqd: 1,
            on_change: function () {
                let choice = frappe.query_report.get_filter_value("new_value_existing");
        
                if (choice === "Yes") {
                    let old_options = frappe.query_report.get_filter("old_value").df.options;
        
                    let new_value_filter = frappe.query_report.get_filter("new_value");
                    new_value_filter.df.options = old_options || "";
                    new_value_filter.refresh();
                }
            }
        },

        {
            fieldname: "new_value",
            label: "Select New Value",
            fieldtype: "Select",
            options: "" ,  // dynamically filled,
            depends_on: 'eval:doc.new_value_existing=="Yes" ' ,
        },
        {
            fieldname: "new_value_user_defined",
            label: "Set User Defined New Value",
            fieldtype: "Data",
            depends_on: 'eval:doc.new_value_existing=="No" ' ,
        },        
 

*/       
        
	],
	
	
	
	onload: function (report) {


        // =====================================================
        // DO NOT AUTO-REFRESH REPORT WHEN ANY FILTER CHANGES
        // =====================================================
        report.filters.forEach(function (filter) {
            if (filter.fieldname != "btn_execute"){
                filter.on_change = function () {
                    // Intentionally blank.
                    // Filter changes do NOT execute the report.
                };
            }            
        });

        // =====================================================
        // EXISTING CODE...
        // ===================================================== 


    	hns.report.report_choice(report,"filt_repo_choice")
    	hns.report.add_marquee("ATTENTION : => Just Developped Report...  ")
    	
        const filters = [
            { fieldname: 'doctype_1', message: 'Transaction Doctype To Update [Alias <b>A</b>]' },
            { fieldname: 'doctype_1_fields', message: 'Field To Update' },
            { fieldname: 'doctype_2_fields', message: 'Link field' },
            { fieldname: 'master_doctype', message: 'Master Doc Type  [Alias <b>B</b>]' },
            { fieldname: 'master_doctype_fields', message: 'Master Field'},
            { fieldname: 'update_where_condition', message: 'Where Condition'},
            //{ fieldname: 'doctype_linkfield', message: 'Link Fields' },
            //{ fieldname: 'select_cmp_trbal', message: 'Select Compare Trial Balance' },
            
        ];
        
        filters.forEach(filter => {
            let f = report.get_filter(filter.fieldname);
            if (f && f.$wrapper) {
                f.$wrapper.find('.custom-label').remove();
                $('<div class="custom-label" style="font-size:11px;">' + filter.message + '</div>').appendTo(f.$wrapper);
            }
        });
    },
    formatter:function(value, row, column, data, default_formatter){
        return hns.report.default_formatter(value, row, column, data, default_formatter);
    }

};
