frappe.ui.form.on("Hns Gate Pass Scan", {
    refresh: function(frm) {
        frm.disable_save();
        frm.btn_hns("save")
    },

    scan: function(frm) {
        if (frm.doc.scan) {
            let scan_value = frm.doc.scan;
            let parts = scan_value.split("~");

            if (parts.length < 5) {
                frappe.msgprint(__('Invalid Scan format.'));
                frm.set_value("scan", "");
                return;
            }

            frm.set_value("ref_doctype", parts[0]);
            frm.set_value("ref_name", parts[1]);

            let child_field = parts[2];
            let item_field  = parts[3];
            let qty_field   = parts[4];


            frappe.db.get_doc(frm.doc.ref_doctype, frm.doc.ref_name).then(doc => {
                if (doc[child_field]) {
                    frm.clear_table('items');

                    let html = `
                        <table class="table table-bordered" style="border:2px solid black;">
                            <thead style="background-color:skyblue; border:2px solid black;">
                                <tr>
                                    <th style="border:2px solid black; padding:2px">Item</th>
                                    <th style="border:2px solid black; padding:2px">Qty</th>
                                </tr>
                            </thead>
                            <tbody style="border:2px solid black;">
                    `;


                    let promises = doc[child_field].map(row => {
                        return new Promise(resolve => {
                            let child = frm.add_child('items');
                            child.item = row[item_field];
                            child.qty = row[qty_field];

                            frappe.db.get_value("Item", row[item_field], "item_name")
                                .then(r => {
                                    let item_name = r.message.item_name 
                                    html += `
                                        <tr>
                                            <td style="border:2px solid black; padding:2px">${item_name}</td>
                                            <td style="border:2px solid black; padding:2px">${row[qty_field]}</td>
                                        </tr>
                                    `;
                                    resolve();
                                });
                        });
                    });

                    Promise.all(promises).then(() => {
                        html += `
                                </tbody>
                            </table>
                        `;

                        frm.refresh_field('items');
                        frm.fields_dict.html_table.$wrapper.html(html);
                    });
                }
                frm.set_value("scan", "");
            });
        }
    },


    save:function(frm){
        frappe.call({
            method: "check_gate_pass",
            doc: frm.doc,
            args: {
                ref_doctype: frm.doc.ref_doctype,
                ref_name: frm.doc.ref_name
            },
            callback: function(r) {
                if (r.message) {
                    frm.set_value("scan", "");
                    frm.fields_dict.html_table.$wrapper.empty();
                    frm.set_value("items", "");
                    frappe.throw(__('This Document is already scanned!'));
                } else {
                    frappe.db.insert({
                        doctype: "Hns Gate Pass Out Log",
                        ref_doctype: frm.doc.ref_doctype,
                        ref_name: frm.doc.ref_name,
                        status: "Out"
                    }).then(log => {
                        frm.set_value("items", "");
                        frm.fields_dict.html_table.$wrapper.empty();
                    });
                }
            }
        })
    }

});
