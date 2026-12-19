frappe.ui.form.on('Task', {
    custom_task_resource: function(frm) {
        update_amount(frm);
    },
    subject: function(frm){
        task_name_set_value(frm);
    },
    onload: function(frm){
        update_amount(frm);
    }
});

frappe.ui.form.on('Task Resource', {
    resource: function(frm, cdt, cdn) {
        update_amount(frm);
        fetch_task_resource(frm,cdt,cdn)
    },
    qty: function(frm, cdt, cdn) {
        update_amount(frm);
    },
    rate: function(frm, cdt, cdn) {
        update_amount(frm);
    },
    fix_amount: function(frm, cdt, cdn) {
        update_amount(frm);
    },
    custom_task_resource_add: function(frm){
        task_name_set_value(frm);
    },
    amount: function(frm){
        update_total_amt(frm);
    },
    custom_task_resource_delete: function(frm){
        update_total_amt(frm);
    }
});
// Amount Update 
function update_amount(frm) {
    frm.doc.custom_task_resource.forEach(row => {
        if (row) {
            let rate = row.rate || 0;
            let qty = row.qty || 0;
            let fix_amount = row.fix_amount || 0;

            let amount = (rate * qty) + fix_amount;
            frappe.model.set_value(row.doctype, row.name, 'amount', amount);
        }
    });
    frm.refresh_field('custom_task_resource');
}
//Subject Fetch in Child Table Task Name Field
function task_name_set_value(frm) {
    if (frm.doc.subject) {
        frm.doc.custom_task_resource.forEach((row) => {    
            frappe.model.set_value(row.doctype, row.name, 'task_name', frm.doc.subject);
        });
    }
    frm.refresh_field('custom_task_resource');
}
//Total Amount Update
function update_total_amt(frm) {
    let total_amt = 0;
    frm.doc.custom_task_resource.forEach(row => {
        total_amt += row.amount;
    });
    frm.set_value('custom_total_amount', total_amt);
    frm.refresh_field("custom_total_amount");
}
//Fetch Hns Task Resources Value in Task Resource
function fetch_task_resource(frm, cdt, cdn) {
    let row = locals[cdt][cdn];
    if (row.resource) {
        frappe.db.get_value('Hns Task Resources', {'name': row.resource}, ['unit', 'rate', 'amount'])
            .then(r => {
                if (r.message) {
                    frappe.model.set_value(cdt, cdn, 'unit', r.message.unit || '');
                    frappe.model.set_value(cdt, cdn, 'rate', r.message.rate || 0);
                    frappe.model.set_value(cdt, cdn, 'fix_amount', r.message.amount || 0);
                }
            });
            frm.refresh_field('row.resource');
    }
}

