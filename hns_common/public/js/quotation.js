frappe.ui.form.on('Quotation', {
	onload_post_render: function (frm) {
		hns.master_search("customer_address", function () {
            return {
                filters: {
                    "link_doctype": ["=", frm.doc.quotation_to],
                    "link_name": ["=", frm.doc.party_name]
                }
            }
        });
        hns.master_search("shipping_address_name", function () {
            return {
                filters: {
                    "link_doctype": ["=", frm.doc.quotation_to],
                    "link_name": ["=", frm.doc.party_name]
                }
            }
        });		
	},
	quotation_to(frm) {
        hns.apply_master_search();
    },
    refresh: function(frm) {
        //##### 28-05-2025 : Get Items from Template Group #####
        if (frm.is_new()) {
            frm.add_custom_button('Hns Template', () => {
                get_items_from_template_group(frm);
            }, __("Get Items From"));
        }

        frm.set_query("custom_template_group", function () {
            return {
                filters: {
                    doc_type: frm.doc.doctype
                }
            };
        });
        //##### 28-05-2025 : Get Items from Template Group #####
    },
	
});

function get_items_from_template_group(frm)
{
	const table_fields = [
		{
			fieldtype: 'Link',
			fieldname: 'name',
			label: 'Name',
			options: 'Quotation',
			in_list_view: 1,
			read_only:1,
			columns:3
		},
		{
			fieldtype: 'Data',
			fieldname: 'party_name',
			label: 'Party Name',
			in_list_view: 1,
			read_only:1,
		},
		{
			fieldtype: 'Link',
			fieldname: 'template_group',
			label: 'Template Group',
			options: 'Hns Template Group Master',
			in_list_view: 1,
			read_only:1,
		},
	]

	var d = new frappe.ui.Dialog({ 
		title: 'Select Quotation',
		fields: [
			{
				fieldtype: 'Link',
				fieldname: 'name',
				label: 'Name',
				options: 'Quotation',
				get_query: function(doc, cdt, cdn) {
					return {
						filters: {
							docstatus : 1
						}
					};
				}
			},
			{
				fieldtype: 'Column Break',
				fieldname: 'column_break_1',
				label: null
			},
			{
				fieldtype: 'Link',
				fieldname: 'template_group',
				label: 'Template Group',
				options: 'Hns Template Group Master',
				default: frm.doc.custom_template_group || "",
				get_query: function(doc, cdt, cdn) {
					return {
						filters: {
							doc_type : frm.doctype
						}
					};
				}
			},
			{
				fieldtype: 'Section Break',
				fieldname: 'section_break_items',
				// label: "Items"
			},
			{
				fieldtype: 'Table',
				fieldname: 'items',
				cannot_add_rows: 1,
				cannot_delete_rows: 1,
				fields: table_fields,
				data : []
			},
		],
		size: 'large', // small, large, extra-large   
		primary_action: async function() {
			var selected_row = d.fields_dict.items.grid.get_selected_children();
			// console.log("Line no 102 : ", selected_row);
			if (!selected_row.length) {
				frappe.msgprint("Please select at least one Quotation.");
				return;
			}

			for (const row of selected_row) {
				await frappe.call({
					method: "hns_common.quotation.get_items_of_quotation",
					args: {
						source_name: row.name,
						target_doc: frm.doc
					},
					freeze: true,
					callback: function (r) {
						if (r.message) {
							frappe.model.sync(r.message);
							// frm.refresh_field("items");
							frm.refresh();
						}
					}
				});
			}

			d.hide();
		},
		primary_action_label: 'Get Items',
	});
	d.show();

	function update_table_data() {
		const quotation_name = d.get_value('name');
		const template_group = d.get_value('template_group');

		frappe.call({
			method: "hns_common.quotation.get_quotation_items",
			args: {
				company: frm.doc.company,
				name: quotation_name || null,
				template_group: template_group || null,
			},
			freeze: true,
			callback: function (r) {
				if (r.message && r.message.length > 0) {
					const filtered_data = r.message.map(item => ({
						name: item.name,
						party_name: item.party_name,
						template_group: item.custom_template_group
					}));
					d.set_df_property('items', 'data', filtered_data);
					d.fields_dict.items.grid.refresh();
				} else {
					d.set_df_property('items', 'data', []);
					d.fields_dict.items.grid.refresh();
				}
			}
		});
	}

	d.fields_dict.name.df.onchange = update_table_data;
	d.fields_dict.template_group.df.onchange = update_table_data;

	update_table_data();
}