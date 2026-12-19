// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Tool to Search Text in any Field - HnsTool"] = {
	"filters": [
        {
            fieldname: "select_doctype",
            label: "Doctype ? e.g. Report ",
            fieldtype: "Link",
            reqd:1,
            options: "DocType",
            //"default": "Report",
        },
        {
            fieldname: "select_field",
            label: "Field ? e.g. report_script",
            fieldtype: "Data",
            reqd:1,
            options: "filters.fieldnames",
            //"default": "report_script",
        },

        {
            fieldname: "select_text",
            label: "Text To find e.g. hns_numeric",
            fieldtype: "Data",
            reqd:1,
            options: "",
            //"default": "",
        },  
    ],    

}

//=================================================================================
        frappe.ui.form.on('Report', {
            refresh: function(frm) {
                var fields = frappe.meta.get_docfields('Report');
                if (fields) {
                    var fieldnames = fields.map(field => field.fieldname);
                    console.log(fieldnames);
                    // Use fieldnames array as needed
                }
            }
});
//=================================================================================



