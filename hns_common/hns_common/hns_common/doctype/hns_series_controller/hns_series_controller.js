// Copyright (c) 2024, HNS and contributors
// For license information, please see license.txt


frappe.ui.form.on("Hns Series Controller", {
    onload(frm) {
        if(frm.is_new()){
            frm.set_df_property('series', 'read_only', false)
        }
        else{
            frm.set_df_property('doctype_name', 'read_only', true)
        }
    },
	refresh(frm) {
    
        frm.trigger("setup_transaction_autocomplete");

        if (frm.doc.doctype_name){
            get_Naming_Series(frm);
            if(!frm.is_new()){
                frm.set_df_property('series', 'read_only', 1)
            }
        }
        else{
            frm.set_df_property('series', 'read_only', 0)            
        }

        frm.set_query("print_format", function () {
			return {
				filters: {
					doc_type: frm.doc.doctype_name
				}
			}
		});
        
        get_warehouse_field(frm);
        get_doctype_field(frm);
	},

    setup_transaction_autocomplete: function (frm) {
		frappe.call({
			method: "get_transactions",
			doc: frm.doc,
			callback: function (r) {
				frm.fields_dict.doctype_name.set_data(r.message);
			},
		});
	},
    doctype_name: (frm) => {
        get_Naming_Series(frm);
        get_warehouse_field(frm);
        get_doctype_field(frm);
		
	},
});

frappe.ui.form.on('Hns Series Controller User',{
	user:function(frm,cdt,cdn){
		let child=locals[cdt][cdn]
		if (child.user){
            // console.log("line32",child.user)
			child.doctype_name = frm.doc.doctype_name
            child.series = frm.doc.series
            frm.refresh_field("user")
        }
	}
})

function get_Naming_Series(frm) 
{
    if (frm.doc.doctype_name)
    {
        frappe.call({
            method: "get_naming_series",
            doc:frm.doc,
            callback: function(r){
                if(r.message) 
                {
                    var iseries = frappe.meta.get_docfield("Hns Series Controller","series", cur_frm.doc.name);
                    // console.log("Line 77:",r.message)
                    iseries.options = r.message;
                    frm.refresh_field("series")
                }   
            }
        });
    }
}

function get_warehouse_field(frm)
{
    frappe.call({
        method: "get_warehouse_field",
        doc: frm.doc,
        callback: function(r) {
            if (r.message) {
                var data = r.message;
                var final = [];
    
                data.forEach(item => {
                    final.push({
                        "label": item.label,
                        "value": item.fieldname
                    });
                });
    
                // console.log("items:", final);
    
                frm.fields_dict['user'].grid.update_docfield_property('warehouse_field', 'options', final);
                frappe.meta.get_docfield('Hns Series Lock User', 'warehouse_field').options = final;
            }
        }
    });    
}

function get_doctype_field(frm)
{    
    if (frm.doc.doctype_name) {
        frappe.model.with_doctype(frm.doc.doctype_name, () => {
            let mno_value_type = frappe.model.no_value_type.concat(frappe.model.html_fieldtypes)
            let aField = frappe.get_meta(frm.doc.doctype_name).fields
            let mr_field = []
            aField.forEach((e) => {
                if (e.hiiden || e.read_only || mno_value_type.includes(e.fieldtype)){
                    mr_field.push(e.fieldname)
                }
            })
            let fieldnames = frappe
                .get_meta(frm.doc.doctype_name)
                .fields.filter((d) => {                    
                    return mr_field.indexOf(d.fieldname) === -1;
                })
                .map((d) => {
                    return { label: `${d.label} (${d.fieldname})`, value: d.fieldname };
                });
            frm.fields_dict.conditions.grid.update_docfield_property(
                "field",
                "options",
                fieldnames
            );
        });
    }
}