// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Doctype Configuration', {
	// onload: function(frm) {
	
	// },
	setup_fieldname_select: function (frm) {
		// get the doctype to update fields
		if (!frm.doc.ref_doctype) {
			return;
		}

		// frappe.model.with_doctype(frm.doc.ref_doctype, function () {
		// 	let get_select_options = function (df, parent_field) {
		// 		// Append parent_field name along with fieldname for child table fields
		// 		let select_value = parent_field ? df.fieldname + ',' + parent_field : df.fieldname;

		// 		return {
		// 			value: select_value,
		// 			label: df.fieldname + ' (' + __(df.label) + ')'
		// 		};
		// 	};


		// 	let fields = frappe.get_doc('DocType', frm.doc.ref_doctype).fields;
		// 	console.log("Line 24",fields)			
		// 	let options = $.map(fields, function (d) {
		// 		return in_list(frappe.model.no_value_type, d.fieldtype)
		// 			? null : get_select_options(d);
		// 	});

		// 	// set value changed options
		// 	frm.set_df_property('fields', 'options', [''].concat(options));
		// 	// frm.set_df_property('mobile_no_field', 'options', [''].concat(options));

		// 	frappe.meta.get_docfield("Page Title Rule Condition", "field",
		// 		// set first option as blank to allow notification not to be defaulted to the owner
		// 		frm.doc.name).options = [""].concat(options);

		// 	frm.fields_dict.template_variable.grid.refresh();



		// });
	},

	onload: function (frm) {
		frm.set_query('ref_doctype', function () {
			return {
				filters: {
					istable: 0
				}
			};
		});

		frappe.model.get_value("DocType",{"name":frm.doc.ref_doctype},["search_fields","default_view"],function(a){
			if (a.search_fields){						
			frm.doc.search_fields=a.search_fields
			frm.doc.default_view=a.default_view
			//console.log("qtname: ",frm.doc.qt_customer_name)	
			frm.refresh_field("search_fields")
			frm.refresh_field("default_view")
			}
		})
	},

	ref_doctype: function (frm) {

		frappe.model.get_value("DocType",{"name":frm.doc.ref_doctype},["search_fields","default_view"],function(a){
			if (a.search_fields){						
			frm.doc.search_fields=a.search_fields
			frm.doc.default_view=a.default_view
			//console.log("qtname: ",frm.doc.qt_customer_name)	
			frm.refresh_field("search_fields")
			frm.refresh_field("default_view")
			}
		})

	},

	before_save:function(frm){

		{
            frappe.call({
                method:"new_field_save",
                doc:frm.doc,
                callback:function(r)
                {
                    // console.log(r.message);
                    if (r.message) {                       
    
                        frm.refresh_field('ref_doctype');
                    }
                }
            });
        }

	}

});
