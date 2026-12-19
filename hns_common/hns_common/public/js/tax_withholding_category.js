frappe.ui.form.on('Tax Withholding Category', {
    refresh: function (frm) {
        frappe.model.with_doctype("Purchase Taxes and Charges", function () {
            let meta = frappe.get_meta("Purchase Taxes and Charges");
            let mrOptions = null;
    
            meta.fields.forEach(d => {
                if (d.fieldname === "charge_type") {
                    mrOptions = d.options;
                }
            });
    
            // console.log("Line no 11:", mrOptions);
            if(mrOptions)
            {
                frm.set_df_property("custom_calculation_type", "options", mrOptions);
                frm.refresh_field('custom_calculation_type');

                if(frm.is_new()) 
                {
                    frm.set_value('custom_calculation_type', 'Actual');
                }
            }
        });
    },
});