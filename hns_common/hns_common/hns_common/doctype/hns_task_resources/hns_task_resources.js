frappe.ui.form.on('Hns Task Resources', {
	refresh: function(frm) {
		//RESOURCE_TYPE
        frm.set_query('resource_type',  function () {
            return {
                filters: {
                    display_mode: "Field",
                    doc_type: frm.doc.doctype,
                    disable: 0,
                    fields: 'resource_type',
					is_child: 0,
					
                },
            };
        });
        
        let resource_type_field_1 = frm.get_docfield('resource_type');
        resource_type_field_1.get_route_options_for_new_doc = () => {
            return {
                display_mode: "Field",
                quick_fields: 'resource_type',
                doc_type: frm.doc.doctype,
				
				
            };
        };

		//UNIT
        frm.set_query('unit',  function () {
            return {
                filters: {
                    display_mode: "Field",
                    doc_type: frm.doc.doctype,
                    disable: 0,
                    fields: 'unit',
					is_child: 0,
					
                },
            };
        });
        
        let unit_field_2 = frm.get_docfield('unit');
        unit_field_2.get_route_options_for_new_doc = () => {
            return {
                display_mode: "Field",
                quick_fields: 'unit',
                doc_type: frm.doc.doctype,
				
				
            };
        };

		//RESOURCE
        frm.set_query('resource',  function () {
            return {
                filters: {
                    display_mode: "Field",
                    doc_type: frm.doc.doctype,
                    disable: 0,
                    fields: 'resource',
					is_child: 0,
					
                },
            };
        });
        
        let resource_field_3 = frm.get_docfield('resource');
        resource_field_3.get_route_options_for_new_doc = () => {
            return {
                display_mode: "Field",
                quick_fields: 'resource',
                doc_type: frm.doc.doctype,
				
				
            };
        };

		
	}
});
