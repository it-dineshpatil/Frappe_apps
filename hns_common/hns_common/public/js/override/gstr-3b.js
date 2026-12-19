frappe.ui.form.on('Purchase Reconciliation Tool', {
    setup(frm){
        frappe.realtime.on("gstr_3b_update_date_failed_message", message => {
            frm.dashboard.hide();
            frappe.msgprint(message);
        });
        frappe.realtime.on("gstr_3b_update_date_message", message => {
            frm.dashboard.hide();
            frappe.msgprint(message);
        });
    },
	refresh(frm) {
	    if (frm.get_active_tab()?.df.fieldname == "invoice_tab") {
    		frm.add_custom_button(
                __("Update GSTR-3b Month"),
                () => hns_apply_action(frm, "Update GSTR-3b Month"),
                "Actions"
            )
            frm.reco_tool_actions.setup_actions();
	    }
	}
})

	
function hns_apply_action(frm, action, selected_rows) {
    const active_tab = frm.get_active_tab()?.df.fieldname;
    if (!active_tab) return;

    const tab = frm.reconciliation_tabs.tabs[active_tab];
    if (!selected_rows) selected_rows = tab.datatable.get_checked_items();

    // get affected rows
    const { filtered_data, data } = frm.reconciliation_tabs;
    let affected_rows =  selected_rows;

    if (!affected_rows.length)
        return frappe.show_alert({
            message: __("Please select rows to apply action"),
            indicator: "red",
    });

    
    
    var d = new frappe.ui.Dialog({
		title: 'GSTR-3B Month Update',
		fields: [
			{
                fieldname: "year",
                label: __("Year"),
                fieldtype: "Select",
                reqd: 1,
                default: get_default_option(),
                options: get_options(),
            },
            {
                fieldname: "month_or_quarter",
                label: __("Month or Quarter"),
                fieldtype: "Select",
                reqd: 1,
                default: india_compliance.last_month_name(),
                options: [
                    "Apr - Jun",
                    "Jul - Sep",
                    "Oct - Dec",
                    "Jan - Mar",
                    "January",
                    "February",
                    "March",
                    "April",
                    "May",
                    "June",
                    "July",
                    "August",
                    "September",
                    "October",
                    "November",
                    "December",
                ],
            },
		],
		primary_action: function() {  
            var mrow = affected_rows.map(item => item.purchase_invoice_name);
			frappe.call({
				method: "hns_common.utils.gstr-3b.update_gstr3b_month_or_year",
				args: {
					affected_rows:affected_rows,
					year:d.get_value('year'),
					month_or_quarter:d.get_value('month_or_quarter')
				},
				callback:function(r){
					if (r.message){    
						                  
					}
				}
			})
            d.hide();
        },                                            
        primary_action_label: 'Update',
		
	})
	d.show();
	
}

function get_default_option() {
    return india_compliance.get_options_for_year("Monthly").current_year;
}

function get_options() {
    return india_compliance.get_options_for_year("Monthly").options.slice(0, 3);
}