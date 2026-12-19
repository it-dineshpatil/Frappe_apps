// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Tool for report name updater in ReportChoice - HnsTools"] = {
	"filters": [
        {
            fieldname: "select_newreport_name",
            label: "Select new report name (Blank for all) ",
            fieldtype: "MultiSelectList",
            options: "Report",
 			get_data: function(txt) {
				return frappe.db.get_link_options("Report", txt)
			}           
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
            fieldname: "data_update",
            label: "Update Data",
            fieldtype: "Check",
            default: 0,
            //reqd : 1,
            //depends_on: 'eval:doc.new_value||doc.new_value_user_defined ' ,
        },         
        
    ],    

}