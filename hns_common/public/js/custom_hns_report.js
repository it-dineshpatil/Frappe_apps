// my_module/public/js/custom_script.js

frappe.provide('hns_common');

get_document = function(amt) {
    frappe.call({
        method: 'hns_common.hns_common.custom_hns_report.get_document',
        args: {
            'amt': amt,
            'currency': "INR"
        },
        callback: function(r) {
            if (r) {
                callback(r.message);
            }
        }
    });
};
