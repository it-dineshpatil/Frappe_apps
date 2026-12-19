// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns TDS Payment", {
	onload_post_render: function(frm)
	{
		if(!frm.is_new())
			frm.fields_dict['items'].grid.reset_grid();
		
		frm.fields_dict['items'].grid.wrapper.off('focus', 'input[data-fieldname="tds_amt"]');
		frm.fields_dict['items'].grid.wrapper.on('focus', 'input[data-fieldname="tds_amt"]', function (e) {
			var $field = $(this);
			let row = $field.closest('.grid-row');
			let doc = row.data('doc');
			if(doc.parent === frm.doc.name)
				if(doc.manual_tds == 0)
				{
					frm.fields_dict['items'].grid.grid_rows[doc.idx - 1].columns['tds_amt'].field.$input.prop('readonly',true);
					frm.fields_dict['items'].grid.grid_rows[doc.idx - 1].refresh_field("tds_amt");
				}
				else
				{
					frm.fields_dict['items'].grid.grid_rows[doc.idx - 1].columns['tds_amt'].field.$input.prop('readonly',false);
					frm.fields_dict['items'].grid.grid_rows[doc.idx - 1].refresh_field("tds_amt");
				}
		});
	},
	onload:function(frm)
	{
        frappe.call({
			method: "get_naming_series_section",
			doc:frm.doc,
			callback: function(r){
				if(r.message) {
					frm.set_df_property("je_series", "options", r.message.naming_series_options);
					// frm.set_df_property("tds_section", "options", r.message.tds_section);
					frm.set_df_property("tds_entity", "options", r.message.tds_entity);
					frm.set_df_property("account_type", "options", r.message.acc_type);
					
					if (r.message.acc_type && r.message.acc_type.includes("Bank")) {
                    	frm.set_value("account_type", "Bank");
                	}
				}
			}
		});
    },
	setup: async function(frm) {
        // frm.set_query("tds_section", () => ({
        //     query: "india_compliance.income_tax_india.overrides.tax_withholding_category.search_tds_sections",
        // }));
		let tds_options = await frappe.db.get_value(
			"Custom Field",
			{
				dt: "Tax Withholding Category",
				fieldname: "tds_section"
			},
			"options"
		);

		let options_array = [];

		try {
			options_array = JSON.parse(tds_options.message?.options || "[]");
		} catch (e) {
			console.error("Invalid TDS options JSON:", e);
		}

		if (options_array.length) {
			frm.fields_dict.tds_section.set_data(options_array);
		}
    },
    refresh(frm) 
	{
		frm.set_df_property("items",'cannot_add_rows',1);

		frappe.model.get_value("Custom Field",{"dt":'Tax Withholding Category',"fieldname":'tds_section'},["options"],function(a)
		{
			if(a.options){
				console.log("line 52",a.options)
				frm.set_df_property("tds_section",'options',a.options);
			}
		});

        //erpnext.hide_company(frm)
		// if(frm.doc.docstatus == 1)
		// {
		// 	frm.add_custom_button(__('Challan Updation'), function() {
		// 		frappe.call({
		// 			method: "get_tds_challan",
		// 			doc: frm.doc,
		// 			callback: function (r) {
		// 				if (r.message) {
		// 					console.log(r.message)
		// 					var data = r.message;
		// 					console.log("Line no 28 : ",data.tds_payment_no)
		// 					frappe.model.sync(data);
		// 					frappe.set_route("Form", data.doctype, data.name);
		// 				}
		// 			}
		// 		});
		// 	});
		// }
		if (frm.doc.account_type)
		{			
			frappe.call({
				method: "acc_filter",
				doc:frm.doc,
				callback: function(r){
					if (r.message && Array.isArray(r.message)) {
                        // console.log("101", r.message);

                        frm.set_query("bank", function() {
							return {
								filters: {
									name: ["in", r.message]
								}
							}
                        });
						frm.refresh_field("bank");
					}
				}
			});
		}		
	},
	multi_tds: async function(frm)
	{
		let tds_options = await frappe.db.get_value(
			"Custom Field",
			{ dt: 'Tax Withholding Category', fieldname: 'tds_section' },
			"options"
		);

		// let options_array = tds_options.message.options
		// 	.split('\n')
		// 	.map(opt => opt.trim())
		// 	.filter(opt => opt !== ''); 
		try {
			options_array = JSON.parse(tds_options.message?.options || "[]");
		} catch (e) {
			console.error("Invalid TDS options JSON:", e);
		}
		let d = new frappe.ui.Dialog({
			title: 'Select TDS Section',
			fields: [
				{
					label: 'TDS Section',
					fieldname: 'tds_section',
					fieldtype: "MultiSelectPills",
					reqd: 1,
					options: options_array,
					// get_query: () => {
					// 	return {
					// 		query: "india_compliance.income_tax_india.overrides.tax_withholding_category.search_tds_sections"
					// 	};
					// }
				}
			],
			size: 'small', // small, large, extra-large 
			primary_action_label: 'Submit',
			primary_action(values) {
				if(values)
				{
					let tds_sections = d.get_value("tds_section");
					let final_tds = tds_sections.join(",");
					frm.set_value("tds_sections", final_tds);
					frm.refresh_field("tds_sections");
				}
				d.hide();
			}
		});

		d.show();

	},
    btnok:function(frm)
	{
		if (frm.doc.docstatus==0)
		{
			if(frm.doc.tds_sections && frm.doc.multiselect_tds_section == 1)
			{
				console.log("line 188")
				frm.set_value('tds_section', '');
				frm.refresh_field('tds_section');
			}
			else
			{
				frm.set_value('tds_sections', '');
				frm.refresh_field('tds_sections');
			}

			if(frm.doc.tds_section || frm.doc.tds_sections)
			{
				frappe.call({
					method: "add_items",
					doc:frm.doc,
					callback: function(r){
						frm.refresh_fields("items")
					}
				});
			}
			else
			{
				frappe.msgprint("Please Select TDS Section");
				// frm.scroll_to_field("tds_section");			
				// frm.scroll_set = true;	
			}
		}        
	},
	tds_section:function(frm)
	{
		frm.set_value("account","");
		if (frm.doc.tds_section)
		{			
			frappe.call({
				method: "set_account_filter",
				doc:frm.doc,
				callback: function(r){
					if(r.message) {																										
						frm.set_query("account", function () {
							return {
								filters: {								
									name:["in",r.message]
								},
							};
						});
						frm.set_value("account",r.message[0])
					}
				}
			});
		}		
	},
	before_save: function (frm) 
	{
		let total_tds_amt = frm.doc.items.reduce((total, item) => total + (item.tds_amt || 0), 0); 
		let total_actual_tds_amt = frm.doc.items.reduce((total, item) => total + (item.actual_tds || 0), 0); 
		frm.set_value("total_tds_amt", total_tds_amt); 
		frm.refresh_field("total_tds_amt");
		frm.set_value("total_actual_tds_amount", total_actual_tds_amt); 
		frm.refresh_field("total_actual_tds_amount");
	},
	account_type:function(frm)
	{			
		frappe.call({
			method: "acc_filter",
			doc:frm.doc,
			args: {
				account_type: frm.doc.account_type
			},
			callback: function(r){
				if (r.message && Array.isArray(r.message)) {
					// console.log("101", r.message);

					frm.set_query("bank", function() {
						return {
							filters: {
								name: ["in", r.message]
							}
						}
					});
				}
			}
		});
		frm.set_value("bank",'')
	}
});

frappe.ui.form.on("Hns TDS Payment Item", {
	before_items_remove:function(frm,cdt,cdn)
	{
		let child=locals[cdt][cdn]
		frm.set_value("total_tds_amt",frm.doc.total_tds_amt-child.tds_amt)
	},
	manual_tds:function(frm,cdt,cdn)
	{
		let child = locals[cdt][cdn];
        toggle_tds_amt(frm, child);
	}
});

function toggle_tds_amt(frm, child) 
{
    let readonly = child.manual_tds ? 0 : 1;
    // console.log("line 151", readonly);
	// // frm.fields_dict["items"].grid.toggle_enable("tds_amt", child.idx, !readonly);
    // let row = frm.fields_dict['items'].grid.grid_rows[child.idx - 1];
    // row.columns['tds_amt'].field.$input.prop('readonly', readonly);
    // row.refresh_field("tds_amt");
	frm.fields_dict['items'].grid.update_docfield_property('tds_amt', 'read_only', readonly);
	frm.fields_dict['items'].grid.refresh();  
}


