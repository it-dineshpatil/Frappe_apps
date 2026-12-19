// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Audit System', {
	refresh: function(frm) {
		//AUDIT_TYPE
        frm.set_query('audit_type',  function () {
            return {
                filters: {
                    display_mode: "Field",
                    doc_type: frm.doc.doctype,
                    disable: 0,
                    fields: 'audit_type',
					is_child: 0,
					
                },
            };
        });
        
        let audit_type_field_1 = frm.get_docfield('audit_type');
        audit_type_field_1.get_route_options_for_new_doc = () => {
            return {
                display_mode: "Field",
                quick_fields: 'audit_type',
                doc_type: frm.doc.doctype,
				
				
            };
        };

		//CATEGORY
        frm.set_query('category',  function () {
            return {
                filters: {
                    display_mode: "Field",
                    doc_type: frm.doc.doctype,
                    disable: 0,
                    fields: 'category',
					is_child: 0,
					
                },
            };
        });
        
        let category_field_2 = frm.get_docfield('category');
        category_field_2.get_route_options_for_new_doc = () => {
            return {
                display_mode: "Field",
                quick_fields: 'category',
                doc_type: frm.doc.doctype,
				
				
            };
        };

		
	}
});
