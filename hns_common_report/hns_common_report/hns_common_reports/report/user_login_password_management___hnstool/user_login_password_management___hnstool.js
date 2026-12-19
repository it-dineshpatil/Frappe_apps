// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["User Login Password Management - HnsTool"] = {
	"filters": [
        {
            fieldname: "filt_company",
            label: "Filter Company",
            fieldtype: "Link",
            options: "Company",
            "default": frappe.defaults.get_user_default("Company"),
        },


        {
            fieldname: "filt_chart_group_by",
            label: "Select Type",
            fieldtype: "Select",
            options: ["Company Users",
                    "___________________________________",
                    
                    "Hns Users"],
            default: ""
        },
        
        {
            fieldname: "save_data",
            label: "Update Password of User",
            fieldtype: "Check",
            default: 0,
        },
        {
            fieldname: "hns_user_email",
            label: "EMaile HNS Password to Hns User ?",
            fieldtype: "Check",
            default: 0,
        },        
  
    ],    

}


function ar_option() {
	let options = [];
	frappe.db
		.get_list("Hns Report Choice Details", { filters:{"report_name":frappe.query_report.report_doc.name} , fields: ["report_name","report_choice"] })
		.then((result) => {
			result.forEach((row) => {
				options.push(row.report_choice);
			});
		});
	console.log(options)
	return options;
}

