frappe.ui.form.on("Notification", {
    refresh:function(frm){
        set_system_notification_receivers(frm);
        frm.set_query("custom_hns_mutli_print_format",function(doc,cdt,cdn) {
            let child = locals[cdt][cdn]
            return {
                filters: {
                    disabled: 0,
                    doc_type: frm.doc.document_type
				}
			}
        })
		frm.trigger("cron_to_text")
		frm.fields_dict.custom_cron_display.$wrapper.css({"color":"red"})        
    },
    document_type(frm) {
        set_system_notification_receivers(frm);
    },

    channel(frm) {
        set_system_notification_receivers(frm);
    },
    custom_cron_format: function(frm) {
		frm.trigger("cron_to_text")
	},
    cron_to_text:function(frm){
		if(frm.doc.custom_cron_format){
			frappe.call({
				method: "hns_common.hns_common.overrides.custom_notification.cron_to_text",
				args: {
					cron: frm.doc.custom_cron_format
				},
				callback: function(r) {
					if(r.message) {
						frm.fields_dict.custom_cron_display.$wrapper.html(r.message);
					}
				}
			});
		}
	},
    event:function(frm){
		if (frm.doc.event == "Custom"){
			if(!frm.doc.custom_cron_format){
				frm.doc.custom_cron_format = "* * * * *";
				frm.refresh_field("custom_cron_format");
				frm.trigger("cron_to_text");
			}
		}
	},
})


function set_system_notification_receivers(frm) {

    if (!frm.doc.document_type) return;

    // run only for System Notification
    if (frm.doc.channel !== "System Notification") return;

    frappe.model.with_doctype(frm.doc.document_type, function () {

        let fields = frappe.get_doc("DocType", frm.doc.document_type).fields;

        let receiver_fields = [];

        const get_select_options = function (df, parent_field) {
            let select_value = parent_field ? df.fieldname + "," + parent_field : df.fieldname;

            return {
                value: select_value,
                label: df.fieldname + " (" + __(df.label, null, df.parent) + ")",
            };
        };

        receiver_fields = $.map(fields, function (d) {

            // child table fields
            if (frappe.model.table_fields.includes(d.fieldtype)) {

                let child_fields = frappe.get_doc("DocType", d.options).fields;

                return $.map(child_fields, function (df) {
                    return df.options == "Email" ||
                        (df.options == "User" && df.fieldtype == "Link")
                        ? get_select_options(df, d.fieldname)
                        : null;
                });

            }

            // parent fields
            else {
                return d.options == "Email" ||
                    (d.options == "User" && d.fieldtype == "Link")
                    ? get_select_options(d)
                    : null;
            }
        });

        frm.fields_dict.recipients.grid.update_docfield_property(
            "receiver_by_document_field",
            "options",
            [""].concat(["owner"]).concat(receiver_fields)
        );

        frm.refresh_field("recipients");

    });
}