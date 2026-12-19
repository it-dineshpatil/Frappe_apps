// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Bulk Pricing Rule", {
    setup: function (frm) {
        frm.set_query("for_price_list", "items", function(doc, cdt, cdn) {
			return {
				filters: {
					selling: doc.selling,
					buying: doc.buying,
					currency: doc.currency,
				},
			};
		});
	},
    onload: function (frm) {
		if (frm.doc.__islocal && !frm.doc.applicable_for && (frm.doc.customer || frm.doc.supplier)) {
			if (frm.doc.customer) {
				frm.doc.applicable_for = "Customer";
				frm.doc.selling = 1;
			} else {
				frm.doc.applicable_for = "Supplier";
				frm.doc.buying = 1;
			}
		}
	},
    refresh: function(frm)
    {
		frm.events.set_options_for_applicable_for(frm);
		frm.trigger("toggle_reqd_apply_on");
        if(frm.doc.items.length > 0)
        {
            $.each(frm.doc.items, function(i, d){
                set_grid_field(frm, d);
            });
            frm.set_df_property("apply_on", "read_only", true);
        }
    },
    apply_on: function(frm)
    {
        frm.trigger("toggle_reqd_apply_on");
        var grid = frm.fields_dict['items'].grid;
        let value = {"fieldname": 'apply_discount_on',"columns": 1};
        if(frm.doc.apply_on == "Transaction")
        {
            frm.fields_dict['items'].grid.fields_map['apply_discount_on'].hidden = 0;
            
            grid.fields_map['apply_discount_on'].hidden = 0;
        }
        else
        {
            frm.fields_dict['items'].grid.fields_map['apply_discount_on'].hidden = 0;
            
            grid.fields_map['apply_discount_on'].hidden = 0;
        }
            
        grid.visible_columns = undefined;
        grid.setup_visible_columns();
        
        grid.header_row.wrapper.remove();
        delete grid.header_row;
        grid.make_head();

        frappe.model.user_settings.save(frm.doc.doctype, "GridView", value).then((r) => {
            frappe.model.user_settings[frm.doc.doctype] = r.message || r;
            grid.reset_grid();
        });
    },
    toggle_reqd_apply_on: function (frm) {
		const fields = {
			"Item Code": "items",
			"Item Group": "item_groups",
			Brand: "brands",
		};

		for (var key in fields) {
			frm.toggle_reqd(fields[key], frm.doc.apply_on === key ? 1 : 0);
		}
	},
    selling: function (frm) {
		frm.events.set_options_for_applicable_for(frm);
	},

	buying: function (frm) {
		frm.events.set_options_for_applicable_for(frm);
	},

	//Dynamically change the description based on type of margin
	margin_type: function (frm) {
		frm.set_df_property(
			"margin_rate_or_amount",
			"description",
			frm.doc.margin_type == "Percentage" ? "In Percentage %" : "In Amount"
		);
	},

	set_options_for_applicable_for: function (frm) {
		var options = [""];
		var applicable_for = frm.doc.applicable_for;

		if (frm.doc.selling) {
			options = $.merge(options, [
				"Customer",
				"Customer Group",
				"Territory",
				"Sales Partner",
				"Campaign",
			]);
		}
		if (frm.doc.buying) {
			$.merge(options, ["Supplier", "Supplier Group"]);
		}

		set_field_options("applicable_for", options.join("\n"));

		if (!in_list(options, applicable_for)) applicable_for = null;
		frm.set_value("applicable_for", applicable_for);
	},
});

frappe.ui.form.on("Hns Category Pricing Rule", {
    items_add: function(frm, cdt, cdn)
    {
        var child = locals[cdt][cdn];
        if(frm.doc.apply_on == "Item Code")
        {
            frappe.model.set_value(cdt, cdn, 'documnet_type', 'Item');
        }
        else if(frm.doc.apply_on == "Item Group")
        {
            frappe.model.set_value(cdt, cdn, 'documnet_type', 'Item Group');
        }
        else if(frm.doc.apply_on == "Brand")
        {
            frappe.model.set_value(cdt, cdn, 'documnet_type', 'Brand');
        }
        else if(frm.doc.apply_on == "Hns Item Group")
        {
            frappe.model.set_value(cdt, cdn, 'documnet_type', 'Hns Item Group');
        }
        else if(frm.doc.apply_on == "Hns Category")
        {
            frappe.model.set_value(cdt, cdn, 'documnet_type', 'Hns Item Category');
        }
        // console.log(child.documnet_type);
        set_grid_field(frm, child);
        frm.refresh_fields("items");
        // frm.fields_dict['items'].grid.reset_grid();
    },
    rate_or_discount: function(frm, cdt, cdn)
    {
        var child = locals[cdt][cdn];
        set_grid_field(frm, child);
    },
    items_remove: function(frm, cdt, cdn)
    {
        var child = locals[cdt][cdn];
        if(frm.doc.items.length == 0)
            frm.set_df_property("apply_on", "read_only", false);
    }
});

function set_grid_field(frm, child)
{
    var grid = frm.fields_dict['items'].grid;
    let value = {};
    if(child.rate_or_discount == "Rate")
    {
        frm.fields_dict['items'].grid.fields_map['rate'].hidden = 0;
        frm.fields_dict['items'].grid.fields_map['discount_percentage'].hidden = 1;
        frm.fields_dict['items'].grid.fields_map['discount_amount'].hidden = 1;
        frm.fields_dict['items'].grid.fields_map['for_price_list'].hidden = 1;

        grid.fields_map['rate'].hidden = 0;
        grid.fields_map['discount_percentage'].hidden = 1;
        grid.fields_map['discount_amount'].hidden = 1;
        grid.fields_map['for_price_list'].hidden = 1;
    }
    else if(child.rate_or_discount == "Discount Percentage")
    {
        frm.fields_dict['items'].grid.fields_map['rate'].hidden = 1;
        frm.fields_dict['items'].grid.fields_map['discount_percentage'].hidden = 0;
        frm.fields_dict['items'].grid.fields_map['discount_amount'].hidden = 1;
        frm.fields_dict['items'].grid.fields_map['for_price_list'].hidden = 0;

        grid.fields_map['rate'].hidden = 1;
        grid.fields_map['discount_percentage'].hidden = 0;
        grid.fields_map['discount_amount'].hidden = 1;
        grid.fields_map['for_price_list'].hidden = 0;
    }
    else if(child.rate_or_discount == "Discount Amount")
    {
        frm.fields_dict['items'].grid.fields_map['rate'].hidden = 1;
        frm.fields_dict['items'].grid.fields_map['discount_percentage'].hidden = 1;
        frm.fields_dict['items'].grid.fields_map['discount_amount'].hidden = 0;
        frm.fields_dict['items'].grid.fields_map['for_price_list'].hidden = 0;

        grid.fields_map['rate'].hidden = 1;
        grid.fields_map['discount_percentage'].hidden = 1;
        grid.fields_map['discount_amount'].hidden = 0;
        grid.fields_map['for_price_list'].hidden = 0;
    }
    else
    {
        frm.fields_dict['items'].grid.fields_map['rate'].hidden = 1;
        frm.fields_dict['items'].grid.fields_map['discount_percentage'].hidden = 1;
        frm.fields_dict['items'].grid.fields_map['discount_amount'].hidden = 1;
        frm.fields_dict['items'].grid.fields_map['for_price_list'].hidden = 0;

        grid.fields_map['rate'].hidden = 1;
        grid.fields_map['discount_percentage'].hidden = 1;
        grid.fields_map['discount_amount'].hidden = 1;
        grid.fields_map['for_price_list'].hidden = 0;
    }
    grid.visible_columns = undefined;
    grid.setup_visible_columns();
    
    grid.header_row.wrapper.remove();
    delete grid.header_row;
    grid.make_head();

    frappe.model.user_settings.save(frm.doc.doctype, "GridView", value).then((r) => {
        frappe.model.user_settings[frm.doc.doctype] = r.message || r;
        grid.reset_grid();
    });
    frm.fields_dict['items'].grid.reset_grid();
}