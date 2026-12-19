// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Site wise Report Comparison - HnsTools"] = {
	"filters": [

        // =====================================================
        // SOURCE SITE
        // =====================================================

        {
            fieldname: "source_site",
            label: __("Source Site URL"),
            fieldtype: "Data",
            reqd: 1,
            description: __(
                "Example: http://103.98.6.130:96 or https://erp.example.com"
            )
        },

        {
            fieldname: "source_api_key",
            label: __("Source API Key"),
            fieldtype: "Data",
            reqd: 1
        },

        {
            fieldname: "source_api_secret",
            label: __("Source API Secret"),
            fieldtype: "Password",
            reqd: 1
        },

        // =====================================================
        // TARGET SITE
        // =====================================================

        {
            fieldname: "target_site",
            label: __("Target Site URL"),
            fieldtype: "Data",
            reqd: 1,
            description: __(
                "Example: http://103.98.6.130:95 or https://erp.example.com"
            )
        },

        {
            fieldname: "target_api_key",
            label: __("Target API Key"),
            fieldtype: "Data",
            reqd: 1
        },

        {
            fieldname: "target_api_secret",
            label: __("Target API Secret"),
            fieldtype: "Password",
            reqd: 1
        },

        // =====================================================
        // SHOW EXISTING
        // =====================================================

        {
            fieldname: "show_existing",
            label: __("Show SAME Reports"),
            fieldtype: "Check",
            default: 0
        }
    ]
};

