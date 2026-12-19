// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Registration Form', {
    as_per_billing: function(frm) 
    {
        if (frm.doc.as_per_billing) 
        {
            frm.set_value('shipping_address_line_1', frm.doc.address_line_1);
            frm.set_value('shipping_address_line_2', frm.doc.address_line_2);
            frm.set_value('city', frm.doc.citytown);
            frm.set_value('state', frm.doc.stateprovince);
            frm.set_value('shipping_area', frm.doc.area);
            frm.set_value('shipping_country', frm.doc.country);
            frm.set_value('shipping_postal', frm.doc.postal_code);
            frm.set_value('shipping_email', frm.doc.email_address);
            frm.set_value('shipping_phone', frm.doc.phone);
        } 
        else 
        {
            frm.set_value('shipping_address_line_1', '');
            frm.set_value('shipping_address_line_2', '');
            frm.set_value('city', '');
            frm.set_value('state', '');
            frm.set_value('shipping_area', '');
            frm.set_value('shipping_country', '');
            frm.set_value('shipping_postal', '');
            frm.set_value('shipping_email', '');
            frm.set_value('shipping_phone', '');
        }
    },
    gstin_no: function(frm)
    {
        frappe.call({
            method: "get_gstin_info",
            doc: frm.doc,
            freeze: true,
            async: true,
            callback: function(r) {
                console.log(r.message)
                if(r.message) 
                {
                    let data = r.message;
                    frm.set_value("name_of_the_company", data.business_name);
                    frm.set_value("gst_category", data.gst_category);

                    frm.set_value("address_line_1", data.permanent_address['address_line1']);
                    frm.set_value("address_line_2", data.permanent_address['address_line2']);
                    frm.set_value("citytown", data.permanent_address['city']);
                    frm.set_value("stateprovince", data.permanent_address['state']);
                    frm.set_value("country", data.permanent_address['country']);
                    frm.set_value("postal_code", data.permanent_address['pincode']);
                    if(data.all_addresses.length > 0)
                    {
                        // frm.set_value("shipping_address_line_1", data.all_addresses[0]['address_line1']);
                        // frm.set_value("shipping_address_line_2", data.all_addresses[0]['address_line2']);
                        // frm.set_value("city", data.all_addresses[0]['city']);
                        // frm.set_value("state", data.all_addresses[0]['state']);
                        // frm.set_value("shipping_country", data.all_addresses[0]['country']);
                        // frm.set_value("shipping_postal", data.all_addresses[0]['pincode']);
                        frm.set_value("all_address", JSON.stringify(data.all_addresses));
                    }
                    
                }
            }
        });
    }
});

