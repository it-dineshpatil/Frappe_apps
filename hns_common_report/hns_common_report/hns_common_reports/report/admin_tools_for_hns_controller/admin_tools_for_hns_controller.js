// Copyright (c) 2025, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Admin Tools For Hns Controller"] = {
    "filters": [
        {
            "fieldname": "fcheck",
            "label": __("Show Mode Filter"),
            "fieldtype": "Check",
            "default": 0,
            // "hidden": 1
        },
        {
            "fieldname": "mode",
            "label": __("Mode"),
            "fieldtype": "Select",
            "options": ["", "Enable Hns user", "Disable Hns User","Test Site Setup"],
            "default": "",
            "depends_on": "eval:doc.fcheck == 1",
            "mandatory_depends_on": "eval:doc.fcheck == 1",
        }
    ],
    onload: function () {
        // console.log("line 22",frappe.query_report.get_filter_value("fcheck"))
        // console.log("line 23",frappe.query_report.get_filter_value("mode"))
        frappe.query_report.set_filter_value("fcheck", 0);
        frappe.query_report.set_filter_value("mode", "");
        frappe.query_report.refresh();
        
        frappe.prompt([
            {
                fieldtype: "HTML",
                options: "<p style='font-size:16px; font-weight:bold;'>Who are you?</p>"
            },
            {
                label: 'Password',
                fieldname: 'password',
                fieldtype: 'Password',
                reqd: 1
            }
        ], (values) => {

            frappe.call({
                method: "hns_common_report.utils.utils.get_password",
                async: false,
                callback: function (r) {
                    if (r.message) {
                        console.log(r.message);
                        if (values.password === r.message) {
                            frappe.query_report.set_filter_value("fcheck", 1);
            
                        } else {
                            frappe.msgprint({
                                title: __(""),
                                message: __("Incorrect Password"),
                                indicator: "red"
                            });
                            
                            frappe.query_report.filters.forEach(filter => {
                                frappe.query_report.set_filter_value(filter.df.fieldname, null);
                            });
                            
                            frappe.query_report.refresh();
                        }
                    }
                }
            });
            // const pass = "terabap";
        }, __("Authentication Required"), __("Submit"));
    }
};