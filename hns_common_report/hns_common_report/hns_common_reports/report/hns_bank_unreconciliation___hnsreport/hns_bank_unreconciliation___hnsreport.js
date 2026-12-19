// Copyright (c) 2026, HNS and contributors
// For license information, please see license.txt

frappe.query_reports["Hns Bank UnReconciliation - HnsReport"] = {
	"filters": [
	    {
			fieldname: "company",
			label: __("Company"),
			fieldtype: "Link",
			options: "Company",
			reqd: 1,
			default: frappe.defaults.get_user_default("Company"),
		},
		{
			fieldname: "frm_date",
			label: __("From Date"),
			fieldtype: "Date",
			default: frappe.datetime.get_today(),
			reqd: 1,
		},
		{
			fieldname: "report_date",
			label: __("Date"),
			fieldtype: "Date",
			default: frappe.datetime.get_today(),
			reqd: 1,
		},
		{
			fieldname: "account",
			label: __("Bank Account"),
			fieldtype: "Link",
			options: "Account",
			default: frappe.defaults.get_user_default("Company")
				? locals[":Company"][frappe.defaults.get_user_default("Company")]["default_bank_account"]
				: "",
			reqd: 1,
			get_query: function () {
				var company = frappe.query_report.get_filter_value("company");
				return {
					query: "erpnext.controllers.queries.get_account_list",
					filters: [
						["Account", "account_type", "in", "Bank, Cash"],
						["Account", "is_group", "=", 0],
						["Account", "disabled", "=", 0],
						["Account", "company", "=", company],
					],
				};
			},
		},
		{
			fieldname: "include_pos_transactions",
			label: __("Include POS Transactions"),
			fieldtype: "Check",
		},
        {
			"fieldname":"payment_type",
			"label": __("Payment Type"),
			"fieldtype": "Autocomplete",
			"width": "80",
			get_data: function(txt) {
				let payment_type = ["Receive","Pay","Internal Transfer"]
				let options = []
				for (let option of payment_type){
					options.push({
						"value": option,
						"label": __(option),
						"description": ""
					})
				}
				return options
		},
    	},
    	{
            fieldname: "filt_repo_type",
            label: "Select Report Type",
            fieldtype: "Autocomplete",
            options: hns.report.get_report_choice_options(),
            default: "Hns Bank UnReconciliation Report" //frappe.defaults.get_user_default("Select Report Type"),
        }
        
	],
	
	onload: function (report) {
    	hns.report.report_choice(report,"filt_repo_type")
    	hns.report.add_marquee("ATTENTION : 1] Always use Ctrl+F5 to refresh screen in case First time using report and facing error... ")
        const filters = [
            { fieldname: 'company', message: 'Company' },
            { fieldname: 'frm_date', message: 'From Date' },
            { fieldname: 'report_date', message: 'To date' },
            { fieldname: 'account', message: 'Account' }, 
			{ fieldname: 'payment_type', message: 'Payment Type' },    
			{ fieldname: 'filt_repo_type', message: 'Report Choice' },  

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
