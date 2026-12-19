set_tax_category("Address");

frappe.ui.form.on('Address', {
    refresh: function(frm) {
        // Set a filter on the "zip_code" field
        frm.set_query('zip_code', function() {
            return {
                filters: {
                    'city': frm.doc.town
                }
            };
        });
    },
    // city: function(frm) {
    //     if (frm.doc.city) {
    //         frm.set_value('town',frm.doc.city);
    //     }
    // },
	town: function(frm) {
        if (frm.doc.town) {
            let city = frm.doc.town;
			frappe.model.get_value("City Master",{"name":city},["name","city_name","state"],function(a){
			    let acity = a.city_name;
			    let astate = a.state;
                frm.set_value("city", acity);
                frm.set_value("state", astate);
            })
        }
    }
})