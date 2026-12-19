frappe.ui.form.on('Hns Dashboard Master', {
	onload(frm) {
	    hns_generate_select_options(frm,"theme","Hns CSS Master","distinct theme_category")
	    hns_generate_select_options(frm,"color_depth_number","Hns CSS Master","distinct color_depth_number")
	},
	set_color(frm){
	    frappe.db.get_list("Hns CSS Master", { filters:{"theme_category":frm.doc.theme,"color_depth_number":frm.doc.color_depth_number},fields: ["name","css_text"],order_by:"sort_order" }).then((r) => {
	        let msr = 0;
            $.each(frm.doc.details,  function(i,  d) {
	            frappe.model.set_value(d.doctype,d.name,"css",r[msr].name);
	            msr += 1;
	            if (r.length == msr){
	               // frappe.model.set_value(d.doctype,d.name,"css",r[msr].name);
                    return false;
	            }
	        })
	    })
	},
    set_icon(frm){
        var s_icon = frappe.meta.docfield_map['Hns Dashboard Master Details'].favicon.options.split("\n")
        let msr = 0;
        $.each(frm.doc.details,  function(i,  d) {
            frappe.model.set_value(d.doctype,d.name,"favicon",s_icon[msr]);
            msr += 1;
            if (s_icon.length == msr){
                return false;
            }
        })        
	},
    // refresh(frm){
    //     frm.add_custom_button(__('Job Execute'), () =>{
    //         frappe.call({
    //             method:"hns_common_report.hns_common_reports.doctype.hns_dashboard_master.hns_dashboard_master.gen_dashboard_at_1min",
    //             args:{
    //                 frequency:"1 Minute"
    //             },
    //             callback:function(r){
    //                 console.log(r.message)
    //             }
    //         });	
    //     });
    // }
	
});
frappe.ui.form.on('Hns Dashboard Master Details', {
    css_link(frm,cdt,cdn){
        var child = locals[cdt][cdn];
        frappe.model.get_value("Hns CSS Master",{"name":child.css_link},["css_text"],function(a){
            if(a.css_text)
            {
                frappe.model.set_value(child.doctype,child.name,"css_text",a.css_text);
            }
        });        
    }
});

function hns_generate_select_options (frm,target_field,source_doctype,source_field) {
        // to generate select values as distinct values from existing records in any doctype
        // eg. hns_generate_select_options(frm,"theme","Hns CSS Master","distinct theme_category")
        let options = [];
        let ret_field = source_field + " as field_value"
        frappe.db.get_list(source_doctype, { fields: [ret_field] }).then((res) => {
            res.forEach((row) => {
                if (row.field_value){
                    const ar_dict = {
                        "label": row.field_value,
                        "value": row.field_value
                    };                       
                    options.push(ar_dict);
                }
            });
            frm.set_df_property(target_field, 'options', options);
            frm.refresh_field(target_field);
        });
        return true;
}