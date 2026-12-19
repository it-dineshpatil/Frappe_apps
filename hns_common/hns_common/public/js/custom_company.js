frappe.ui.form.on('Company', {
    refresh(frm) {
        MSME_Filter(frm)
    }
})

frappe.ui.form.on('Supplier', {
    refresh(frm) {
        MSME_Filter(frm)
    }
})

function MSME_Filter(frm){
    frappe.model.get_value("Hns Misc Master",{"misc_master_name":"MSME Type"},["name"],function(a){
        frm.set_query("custom_msme_type",function(){
            return{
                filters:[
                    ['Hns Misc Master Details', 'misc_master_name', "=" , a.name ]
                ]
            }
        });
    })
}