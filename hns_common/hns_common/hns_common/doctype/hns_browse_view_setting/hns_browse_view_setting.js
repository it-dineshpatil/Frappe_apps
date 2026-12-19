// Copyright (c) 2026, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Browse View Setting", {
	view: function(frm) {
        if(frm.doc.view)
        {
            frappe.call({
                method: "get_view_detail",
                doc: frm.doc,
                freeze: true,
                async: true,
                callback: function(r) {
                    if(r.message) 
                    {
                        let data = r.message;
                        let fields = data.map(item => item.Field);
                        frm.set_df_property('primary_field', 'options', fields.join("\n"));
                        data.forEach(row => {
                            let child = frm.add_child('detail', {});
                            frappe.model.set_value(child.doctype, child.name, {
                                "field_name": row.Field,
                                "field_type": get_fieldtype(row.Type)
                            });
                        });
                        frm.refresh_field('detail');
                    }
                }
            });
        }
	},
});

function get_fieldtype(type) {
    return ({
        varchar: "Data",
        char: "Data",
        decimal: "Float",
        float: "Float",
        double: "Float",
        int: "Int",
        bigint: "Int",
        date: "Date",
        datetime: "Datetime",
        timestamp: "Datetime",
        time: "Time",
        text: "Small Text",
        tinytext: "Small Text",
        mediumtext: "Long Text",
        longtext: "Long Text"
    })[type.toLowerCase().replace(/\(.*/, "")] || "Data";
}