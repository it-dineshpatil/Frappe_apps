// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Master Sanitisation Tool"] = {
	"filters": [
        {
            fieldname: "filt_mst_type",
            label: "Master Type",
            fieldtype: "Select",
            options: ["Account","Supplier",'Customer'],
            default: "Account"
        },

        {
            fieldname: "filt_company",
            label: "Filter Company",
            fieldtype: "Link",
            options: "Company",
            default: ""
        },
        {
            fieldname: "filt_action_mode",
            label: "Select Action",
            fieldtype: "Select",
            options: ["Display",""],    
            default: "Display",
        },
        //{
        //    fieldname: "filt_action_button",
        //    label: "Update",
        //    fieldtype: "Button",
        //    options: "" ,    
        //    default: "",
        //},
        {
            fieldname: "filt_repo_type",
            label: "Select Report Type",
            fieldtype: "Select",
            options: ["Detailed",
                    ],
            default: "Detailed"
        },
    ]
}
