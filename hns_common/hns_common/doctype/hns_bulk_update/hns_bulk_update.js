// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt


frappe.ui.form.on("Hns Bulk Update", {
	refresh: function (frm) {
		frm.disable_save();
		frm.set_query("document_type", function () {
			return {
				filters: [
					["DocType", "issingle", "=", 0],
					["DocType", "name", "not in", frappe.model.core_doctypes_list],
				],
			};
		});

		if (frappe.user.has_role("System Manager")) {			
			frm.page.set_primary_action(__("Execute"), function () {
				frm.trigger("upd_entries")
			})
		}

		set_preview(frm);
	},

	upd_entries: function (frm) {
		if (!frm.doc.from_field || !frm.doc.field || !frm.doc.condition) {
			frappe.throw(__('Field "value" is mandatory. Please specify value to be updated'));
		} else {
			frm.call("bulk_update").then((r) => {
				let failed = r.message;
				if (!failed) failed = [];
	
				if (failed.length && !r._server_messages) {
					frappe.throw(
						__("Cannot update {0}", [
							failed.map((f) => (f.bold ? f.bold() : f)).join(", "),
						])
					);
				} else {
					frappe.msgprint({
						title: __("Success"),
						message: __("Updated Successfully"),
						indicator: "green",
					});
				}
			});
		}
	},

	document_type: function (frm) {
		// set field options
		if (!frm.doc.document_type) return;

		frappe.model.with_doctype(frm.doc.document_type, function () {
			var options = $.map(frappe.get_meta(frm.doc.document_type).fields, function (d) {
				if (d.fieldname && frappe.model.no_value_type.indexOf(d.fieldtype) === -1) {
					return d.fieldname;
				}
				return null;
			});
			frm.set_df_property("field", "options", options);
		});
        frappe.model.with_doctype(frm.doc.document_type, function () {
			var options = $.map(frappe.get_meta(frm.doc.document_type).fields, function (d) {
				if (d.fieldname && frappe.model.no_value_type.indexOf(d.fieldtype) === -1) {
					return d.fieldname;
				}
				return null;
			});
			frm.set_df_property("from_field", "options", options);
		});

		set_preview(frm);
	},
	from_field: function(frm)
	{
		set_preview(frm);
	},
	field: function(frm)
	{
		set_preview(frm);
	},
	condition: function(frm)
	{
		set_preview(frm);
	}
});

function set_preview(frm)
{
	var HTMLpreview = "<h4><b>Preview</b></h4>";
	if(frm.doc.document_type)
	{
		HTMLpreview += "UPDATE `tab"+frm.doc.document_type+"`\nSET ";
		if(frm.doc.from_field)
		{
			HTMLpreview += frm.doc.from_field;
		}
		if(frm.doc.field)
		{
			HTMLpreview += "="+frm.doc.field;
		}
		if(frm.doc.condition)
		{
			HTMLpreview += "\nWHERE "+frm.doc.condition;
		}
	}
	const HtmlField = frm.get_field('preview');
	HtmlField.$wrapper.html(HTMLpreview);
	HtmlField.$wrapper.css({
		backgroundColor: "#f4f5f6",
		padding: "10px",
		borderRadius: "5px"
	});
}


