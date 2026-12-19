// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Tool to Update Field Within Self - HnsTools"] = {
	"filters": [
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

            on_change: function () {

                let doctype = frappe.query_report.get_filter_value("doctype_1");

                if (!doctype) return;

                frappe.model.with_doctype(doctype, () => {

                    let meta = frappe.get_meta(doctype);

                    // Load all visible fields
                    let fields = (meta.fields || [])
                        .filter(f => f.fieldname)
                        .sort((a, b) => (a.idx || 0) - (b.idx || 0))
                        .map(f => f.fieldname);

                    let field_filter = frappe.query_report.get_filter("doctype_1_fields");

                    field_filter.df.options = fields.join("\n");
                    field_filter.refresh();

                    // Reset dependent filters
                    frappe.query_report.set_filter_value("doctype_1_fields", "");
                    frappe.query_report.set_filter_value("old_value", "");
                });
            }
        },



        {
            fieldname: "doctype_1_fields",
            label: "Field To Update",
            fieldtype: "Select",
            options: "",
            reqd: 1,

            on_change: function () {

                let doctype = frappe.query_report.get_filter_value("doctype_1");
                let fieldname = frappe.query_report.get_filter_value("doctype_1_fields");

                if (!doctype || !fieldname) return;

                frappe.model.with_doctype(doctype, () => {

                    let meta = frappe.get_meta(doctype);

                    let field = meta.fields.find(
                        f => f.fieldname === fieldname
                    );

                    let new_value_existing_filter =
                        frappe.query_report.get_filter("new_value_existing");

                    // If Link field → only allow Yes
                    if (field && field.fieldtype === "Link") {

                        new_value_existing_filter.df.options = ["", "Yes"];

                    } else {

                        new_value_existing_filter.df.options = ["Yes", "No"];
                    }

                    new_value_existing_filter.refresh();
                });

                console.log("DOCTYPE:", doctype);
                console.log("FIELDNAME:", fieldname);

                // Fetch existing values
                frappe.db.get_list(doctype, {
                    fields: ["name", fieldname],
                    limit: 5000
                }).then(r => {

                    console.log("RESULT:", r);

                    let values = (r || [])
                        .map(d => d[fieldname])
                        .filter(v =>
                            v !== null &&
                            v !== undefined &&
                            v !== ""
                        );

                    let unique_values = [...new Set(values)]
                        .sort((a, b) => {

                            let na = Number(a);
                            let nb = Number(b);

                            if (!isNaN(na) && !isNaN(nb)) {
                                return na - nb;
                            }

                            return String(a)
                                .localeCompare(String(b));
                        });

                    let old_value_filter =
                        frappe.query_report.get_filter("old_value");

                    old_value_filter.df.options =
                        unique_values.join("\n");

                    old_value_filter.refresh();

                    console.log("UNIQUE VALUES:", unique_values);
//---
                    let new_value_filter =
                        frappe.query_report.get_filter("new_value");

                    new_value_filter.df.options =
                        unique_values.join("\n");

                    new_value_filter.refresh();

                    console.log("UNIQUE VALUES:", unique_values);
//===
                    
                    
                });
            }
        },



        {
            fieldname: "old_value",
            label: "Old Value",
            fieldtype: "Select",
            options: ""
        },
 
		{
            fieldname: "new_value_existing",
            label: "New value from Existing",
            fieldtype: "Select",
            options: ["","Yes","No"],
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
        {
            fieldname: "update_where_condition",
            label: "Update where condition",
            fieldtype: "SmallText",
            default: '',
            //depends_on: 'eval:doc.master_doctype_fields ' ,
        },   
        {
            fieldname: "filt_update",
            label: "To update",
            fieldtype: "Check",
            default: 0,
            //depends_on: 'eval:doc.new_value||doc.new_value_user_defined ' ,
        },        
        {
            fieldname: "filt_execute",
            label: "Execute Report",
            fieldtype: "Check",
            default: 0,
            reqd : 1,
            //depends_on: 'eval:doc.new_value||doc.new_value_user_defined ' ,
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
    	hns.report.add_marquee("ATTENTION : => Just Developped Report...It lists only those fields which are already used atleast in \
    	    one record of Doctype to Update...in case yet not used then add one record manually... then using this tool do auto for rermaining.   ")
    	
        const filters = [
            { fieldname: 'doctype_1', message: 'Doctype To Update' },
            { fieldname: 'doctype_1_fields', message: 'Field To Update' },
            { fieldname: 'old_value', message: 'Old Value' },
            { fieldname: 'new_value_existing', message: 'New value from Existing' },
            { fieldname: 'new_value', message: 'Select New Value'},
            { fieldname: 'new_value_user_defined', message: 'Set User Defined New Value'},
            { fieldname: 'update_where_condition', message: 'EXAMPLE: and posting_date>"2026/04/01" ' },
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

