frappe.pages['hns-sqo'].on_page_load = function(wrapper) {
    let me = {};

    me.page = frappe.ui.make_app_page({
        parent: wrapper,
        title: 'Hns Supplier Quotation Comparison',
        single_column: true
    });

    $(frappe.render_template("hns_sqo")).appendTo(me.page.body);

    // Add Logo Start
    let company_name = frappe.defaults.get_default("company");
    frappe.db.get_value("Company", company_name, "logo_for_printing")
    .then(res => {
        // console.log("line 15", res.message.logo_for_printing);
        let logo_path = res.message.logo_for_printing;

        let $titleArea = $(me.page.wrapper).find('.page-head .page-head-content');

        $titleArea.css('position', 'relative');

        let $logo = $(`
            <div class="page-logo" style="position: absolute;top: 0;right: 0;text-align: center;">
                <img src="${logo_path}" height="40px" width="100px" style="display:block; margin:10px 0px 0px 54px;">
                <span><b>${company_name}</b></span>
            </div>
        `);

        $titleArea.append($logo);

        $printBtn.on('click', function() {
        
        let tableClone = $('#quotation_table').clone();
        let tableHTML = tableClone.prop('outerHTML');
        let html = `
        <html>
            <head>
                <title>Quotation Comparison</title>
                <style>
                    table { 
                        width: 100%; 
                        border-collapse: collapse; 
                        table-layout: fixed; 
                    }
                    th, td { 
                        border: 1px solid #000; 
                        padding: 5px; 
                        font-size: 12px; 
                        word-wrap: break-word;
                    }
                    th { background-color: #f8f9fa; font-weight: bold; }
                    
                    th, td {
                        position: static !important;
                    }
                    
                    .footer, .with-tax, .with-gst {
                        background-color: #e0f7e0 !important;
                        font-weight: bold;
                    }
        
                    .hide-on-print { display: none !important; }

                    .print-only {
                        display: table-row !important;
                    }
                </style>
            </head>
            <body>
                <div class="page-logo" style="position: absolute;top: 0;right: 0;text-align: center;">
                    <img src="${logo_path}" height="40px" width="100px" style="display:block; margin:10px 0px 0px 54px;">
                    <span><b>${company_name}</b></span>
                </div><br><br><br><br>
                ${tableHTML}
            </body>
        </html>
    `;
        printFullHTML(html);
    })
    });

    // Add Logo End
    
    

    let quotation_field = me.page.add_field({
        label: 'Quotation',
        fieldtype: 'Link',
        options: 'Request for Quotation',
        fieldname: 'quotation',
        placeholder: __('Select Quotation'),
        only_select: true,
        get_query: () => { 
            return {
                query: "hns_common.hns_common.page.hns_sqo.hns_sqo.get_rfq_with_received_status"
            };
        },
        change: function() {
            me.quotation = "";
            if (quotation_field.get_value()) {
                me.quotation = quotation_field.get_value();

                 frappe.call({
                    method: "hns_common.hns_common.page.hns_sqo.hns_sqo.get_quotation_date",
                    args: {
                        quotation: me.quotation
                    },
                    callback: function(res) {
                        if (res.message && res.message.date) {
                            date_field.set_value(res.message.date);
                        }
                    }
                });

                frappe.set_route("hns-sqo", me.quotation);
                me.load_table();
            }
        }
    });

    let date_field = me.page.add_field({
        label: 'Quotation Date',
        fieldtype: 'Date',
        fieldname: 'date',
    });

    // start -- komal -- 29-10-2025 -- ADD Send Mail Button 
    let $field_area = $(me.page.wrapper).find('.page-form');
    $field_area.css('position', 'relative');
    let $sendMailBtn = $(`
        <button class="btn btn-primary" id="send-mail-btn" style="
            height: 33px;
            margin-top: -4px;
            margin-left: 8px;
            background-color: #000000 ;
            border: 1px solid #d1d8dd;
            color: #FFFFFF;
            border-radius: 6px;
            font-weight: 500;
        ">
            Send Mail
        </button>
    `);

    let $printBtn = $(`
        <button class="btn btn-primary" id="send-mail-btn" style="
            height: 33px;
            margin-top: -4px;
            margin-left: 8px;
            background-color: #000000 ;
            border: 1px solid #d1d8dd;
            color: #FFFFFF;
            border-radius: 6px;
            font-weight: 500;
        ">
            Print
        </button>
    `);

    $field_area.append($sendMailBtn);
    $field_area.append($printBtn);

    $sendMailBtn.on('click', function() {
        if (!me.quotation) {
            frappe.msgprint("Please select a Quotation first.");
            return;
        }

        let d = new frappe.ui.Dialog({
            title: "Send Comparison Mail",
            fields: [
                {
                    label: "Select Users",
                    fieldname: "users",
                    fieldtype: "MultiSelectList",
                    reqd: 1,
                    get_data: function(txt) {
                        return frappe.db.get_link_options("User", txt, { enabled: 1 });
                    }
                }
            ],
            primary_action_label: "Send",
            primary_action(values) {
                let users = values.users || [];
                if (!users.length) {
                    frappe.msgprint("Please select at least one user.");
                    return;
                }

                let user_list = users.map(u => (typeof u === "object" ? u.value : u));

                let base_url = window.location.origin + "/app/hns-sqo/" + me.quotation;

                frappe.call({
                    method: "hns_common.hns_common.page.hns_sqo.hns_sqo.send_comparison_mail",
                    args: {
                        users: user_list,
                        quotation: me.quotation,
                        sender: frappe.session.user,
                        url: base_url,
                    },
                    freeze: true,
                    freeze_message: __("Sending mail..."),
                    callback: function(r) {
                        if (r.message.status === "send") {
                            frappe.msgprint(`Mail sent successfully to <b>${user_list.join(", ")}</b>`);
                        }
                        d.hide();
                    }
                });
            }
        });
        d.show();
    });
    // end -- komal -- 29-10-2025 -- ADD Send Mail Button 

    quotation_field.refresh();
    $(`[data-fieldname="quotation"]`).trigger("change");
    
    let route = frappe.get_route();
    if (route.length === 2 && route[0] === "hns-sqo") {
        let quotation_field_id = decodeURIComponent(route[1]);
        quotation_field.set_value(quotation_field_id);
    }

    me.load_table = function() {
        frappe.call({
            method: "hns_common.hns_common.page.hns_sqo.hns_sqo.get_data",
            args: { quotation: me.quotation || "" },
            callback: function(r) {
                let supplier_map = r.message.supplier_map || {};
                let suppliers = r.message.suppliers || [];
                let rows_data = r.message.rows || [];
                let payment_terms_map = r.message.payment_terms || {};
                let delivery_terms_detail = r.message.delivery_terms_detail || {};

                let approved_suppliers = r.message.approved_suppliers || {};
                let any_approved = Object.keys(approved_suppliers).length > 0;

                // console.log("line 72",rows_data)

                if (!suppliers.length || !rows_data.length) {
                    $('#quotation_table').hide();
                    $('#quotation_table thead').empty();
                    $('#quotation_table tbody').empty();
                    return;
                }

                $('#quotation_table').show();

                let subject_text = rows_data[0].subject || "";

                // ---------------- TABLE HEADER ----------------
                let header_html = `
                    <tr>
                        <th colspan="${5 + suppliers.length * 3}" 
                            style="text-align:center; font-size:16px; font-weight:bold; background-color:#f8f9fa;">
                            ${subject_text}
                        </th>
                    </tr>
                    <tr>
                        <th rowspan="2" style="width: 40px;position: sticky;left: 0px;z-index: 3;">Sr No</th>
                        <th rowspan="2" style="width: 150px;position: sticky;left: 40px;z-index: 3;">Material Description <br> (As per costing)</th>
                        <th rowspan="2" style="width: 60px;position: sticky;left: 190px;z-index: 3;">UOM</th>
                        <th rowspan="2" style="width: 60px;position: sticky;left: 250px;z-index: 3;">Qty</th>
                        <th rowspan="2" style="width: 60px;position: sticky;left: 310px;z-index: 3;">Stock Qty</th>`

                suppliers.forEach(supp => {
                    let quotation_name = supplier_map[supp] || "";
                    let approveImgId  = `approve-${quotation_name}`;
                    let isApproved = approved_suppliers[supp];
                    header_html += `
                        <th colspan="3" style="width:200px;">
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <a href="/app/supplier-quotation/${quotation_name}" target="_blank" style="flex-grow:1;font-size:12px;">${supp}</a>
                                <img 
                                    src="${isApproved ? '/assets/hns_common/images/approve (3).png' : '/assets/hns_common/images/approve.png'}"
                                    id="${approveImgId}" 
                                    class="approve-img"
                                    data-supplier="${supp}"
                                    data-sq="${quotation_name}"
                                    style="width:40px;height:40px;cursor:pointer;margin-left:5px; ${any_approved && !isApproved ? 'display:none;' : ''}"
                                />
                            </div>
                        </th>`;
                });

                header_html += `</tr><tr>`;
                suppliers.forEach(() => {
                    header_html += `
                        <th style="width:80px;">Initial <br>Rates<br>(INR)</th>
                        <th style="width:80px;">Negotiated <br>Rates<br>(INR)</th>
                        <th style="width:80px;">Amount (INR)</th>`;
                });
                header_html += `</tr>`;

                // ---------------- TABLE BODY ----------------
                let body_html = '';
                let count = 0;
                let totals = {};
                suppliers.forEach(supp => totals[supp] = 0);

                rows_data.forEach(row => {
                    count++;
                    body_html += `<tr>
                        <td style="font-size:12px;position: sticky;left: 0px;z-index: 3;background-color: #f1f1f1;">
                            ${count}
                        </td>
                        <td style="font-size:12px;text-align:left;position: sticky;left: 40px;z-index: 3;background-color: #f1f1f1;">
                            ${row.item_code}
                        </td>
                        <td style="position: sticky;left: 190px;z-index: 3;background-color: #f1f1f1;">
                            ${row.uom}
                        </td>
                        <td style="text-align:right;position: sticky;left: 250px;z-index: 3;background-color: #f1f1f1;">
                            ${(row.qty || 0).toFixed(2)}
                        </td>
                        <td style="text-align:right;position: sticky;left: 310px;z-index: 3;background-color: #f1f1f1;">
                            ${(row.stock_qty || 0).toFixed(2)}
                        </td>`;

                    suppliers.forEach(supp => {
                        let negotiated_rate = row[supp]?.custom_negotiated_rate || 0;
                        let rate = row[supp]?.rate || 0;
                        // let amount = row[supp]?.amount || 0;

                        let amountNum = parseFloat(negotiated_rate * row.qty) || 0;
                        totals[supp] += amountNum;

                        body_html += `
                            <td style="text-align:right;">${rate}</td>
                            <td style="text-align:right;">${negotiated_rate}</td>
                            <td style="text-align:right;">${negotiated_rate * row.qty}</td>`;
                    });

                    body_html += `</tr>`;
                });

                // ---------------- FOOTER TOTAL ----------------
                let footer_html = `
                    <tr>
                        <td colspan="5" style = "position: sticky;left: 0px;z-index: 3;background-color: #f1f1f1;">
                            <b>Total value in INR</b>
                        </td>`;
                suppliers.forEach(supp => {
                    footer_html += `
                        <td></td>
                        <td></td>
                        <td style="text-align:right; background-color: #90ee9085;"><b>${totals[supp].toFixed(2)}</b></td>`;
                });
                footer_html += `</tr>`;

                // ---------------- TAXES SECTION ----------------
                let taxes_detail = r.message.taxes_detail || {};
                let all_tax_types = new Set();
                let taxes_html = "";

                Object.values(taxes_detail).forEach(taxList => {
                    taxList.forEach(tax => {
                        if (tax.tax_type) {
                            all_tax_types.add(tax.tax_type);
                        }
                    });
                });

                [...all_tax_types].forEach(tax_type => {
                    taxes_html += `<tr>
                        <td colspan="5" style="text-align:center;position: sticky;left: 0px;z-index: 3;background-color: #f1f1f1;">
                            <b>${tax_type}</b>
                        </td>`;

                    suppliers.forEach(supp => {
                        let tax_list = taxes_detail[supp] || [];
                        let matching = tax_list.find(t => t.tax_type === tax_type);
                        taxes_html += `
                            <td colspan="2" style="text-align:right;">${matching ? `${matching.percentage}%` : 0}</td>
                            <td style="text-align:right;">${matching ? matching.amount.toFixed(2) : 0.00}</td>`;
                    });

                    taxes_html += `</tr>`;
                });

                // ---------------- Total For FOOTER TOTAL and TAXES Total ----------------
                let total_with_tax = {};
                suppliers.forEach(supp => total_with_tax[supp] = totals[supp]); 

                Object.entries(taxes_detail).forEach(([supp, tax_list]) => {
                    tax_list.forEach(tax => {
                        let amt = parseFloat(tax.amount || 0);
                        total_with_tax[supp] += amt;
                    });
                });

                let with_tax_html = `
                    <tr>
                        <td colspan="5" style = "position: sticky;left: 0px;z-index: 3;background-color: yellow;">
                            <b>Total Cost to ${company_name}</b>
                        </td>`;
                suppliers.forEach(supp => {
                    with_tax_html += `
                        <td style = "background-color: yellow;"></td>
                        <td style = "background-color: yellow;"></td>
                        <td style="text-align:right;background-color: yellow;"><b>${total_with_tax[supp].toFixed(2)}</b></td>`;
                });
                with_tax_html += `</tr>`;

                // ---------------- GST Details ------------------
                let gst_detail = r.message.gst_detail || {};
                let all_gst_types = new Set();
                let gst_html = "";

                Object.values(gst_detail).forEach(gstList => {
                    gstList.forEach(gst => {
                        if (gst.gst_tax_type) {
                            all_gst_types.add(gst.gst_tax_type);
                        }
                    });
                });

                [...all_gst_types].forEach(gst_type => {
                    gst_html += `<tr>
                        <td colspan="5" style="text-align:center;position: sticky;left: 0px;z-index: 3;background-color: #f1f1f1;">
                            <b>${gst_type}</b>
                        </td>`;

                    suppliers.forEach(supp => {
                        let gst_list = gst_detail[supp] || [];
                        // console.log("line 224",gst_list)
                        let matching = gst_list.find(g => g.gst_tax_type == gst_type);
                        gst_html += `
                            <td></td>
                            <td style="text-align:right;"></td>
                            <td style="text-align:right;">${matching ? matching.tax_amount.toFixed(2) : 0.00}</td>`;
                    });

                    gst_html += `</tr>`;
                });

                // ---------------- TAX AND GST TOTAL ----------------

                let total_with_gst = {};
                suppliers.forEach(supp => total_with_gst[supp] = total_with_tax[supp]); 

                Object.entries(gst_detail).forEach(([supp, gst_list]) => {
                    gst_list.forEach(gst => {
                        let amt = parseFloat(gst.tax_amount || 0);
                        total_with_gst[supp] += amt;
                    });
                });

                let with_gst_html = `
                    <tr>
                        <td colspan="5" style = "position: sticky;left: 0px;z-index: 3;background-color: #f1f1f1;">
                            <b>Total PO Value</b>
                        </td>`;
                suppliers.forEach(supp => {
                    with_gst_html += `
                        <td colspan = 2></td>
                        <td style="text-align:right; background-color: #90ee9085;"><b>${total_with_gst[supp].toFixed(2)}</b></td>`;
                });
                with_gst_html += `</tr>`;

                // ---------------- PAYMENT TERMS ----------------
                let payment_html = `
                    <tr><td colspan="5" style="position: sticky;left: 0px;z-index: 3;background-color: #f1f1f1;">
                        <b>Payment Terms </b>
                    </td>`;
                suppliers.forEach(supp => {
                    let pt = payment_terms_map[supp] || "";
                    payment_html += `<td colspan="3" style="text-align:center;"><b>${pt}</b></td>`;
                });
                payment_html += `</tr>`;

                // ---------------- DELIVERY TERMS ----------------
                let delivery_html = ``
                
                let all_terms = [];
                let seen = new Set();

                suppliers.forEach(supp => {
                    let list = delivery_terms_detail[supp] || [];
                    list.forEach(term => {
                        if (!seen.has(term.terms_type)) {
                            seen.add(term.terms_type);
                            all_terms.push(term.terms_type); 
                        }
                    });
                });

                all_terms.forEach(term_type => {
                    delivery_html += `<tr>
                        <td colspan="5" style="text-align:right;position: sticky;left: 0px;z-index: 3;background-color: #f1f1f1;">
                            <b>${term_type}</b>
                        </td>`;
                    suppliers.forEach(supp => {
                        let details = delivery_terms_detail[supp] || [];
                        let matched = details.find(d => d.terms_type === term_type);
                        delivery_html += `<td colspan="3" style="text-align:center;"><b>${matched?.terms_description || ''}</b></td>`;
                    });
                    delivery_html += `</tr>`;
                });

                // ---------------- Note DETAILS ----------------
                let note_text = r.message.note || rows_data[0].note || ""; 
                let note_html = "";

                if (note_text) {
                    note_html = `
                        <tr>
                            <td colspan = 2 style="text-align:center;position: sticky;left: 0px;z-index: 3;background-color: #f1f1f1;"><b>Note</b></td>
                            <td colspan="${3 + suppliers.length * 3}" 
                                style="text-align:center; font-size:14px; font-weight:bold; background-color:#f8f9fa; padding:8px;">
                                ${note_text}
                            </td>
                        </tr>`

                        if (any_approved) {
                            let approved_supplier = Object.keys(approved_suppliers)[0];
                            let approved_sq = supplier_map[approved_supplier];

                            if (approved_sq) {
                                frappe.db.get_value("Supplier Quotation", approved_sq, "modified_by", (r) => {
                                    // console.log("line 347",r.modified_by)
                                    if (r && r.modified_by) {
                                        frappe.db.get_value("User", r.modified_by, "full_name", (res) => {
                                            // console.log("line 350",res)
                                            let approvedBy = res && res.full_name ? res.full_name : r.modified_by;
                                            window.approvedByUser = approvedBy;
                                            $('#approved-by-cell').text(approvedBy);
                                            let approved_html = `
                                            <tr class="hide-on-print">
                                                <td colspan="${Math.floor((5 + suppliers.length * 3 - 2) / 2)}"></td>
                                                <td style="text-align:center; font-weight:bold; width:100px; background-color:#f1f1f1;">
                                                    Approved By :
                                                </td>
                                                <td style="text-align:center; background-color:#f8f9fa; font-weight:bold; width:100px;">
                                                    ${approvedBy}
                                                </td>
                                                <td colspan="${Math.ceil((5 + suppliers.length * 3 - 2) / 2)}"></td>
                                            </tr>`;

                                            $('#quotation_table tbody').append(approved_html);

                                            });
                                        }
                                    });
                                }
                        }
                    }


                let total_cols = 3 * suppliers.length;   
                let parts = 4;                    
                let base = Math.floor(total_cols / parts);
                let remainder = total_cols % parts;

                let colspans = [];
                for (let i = 0; i < parts; i++) {
                    colspans.push(base + (i < remainder ? 1 : 0));  
                }

                let leftColspan = suppliers.length === 1 ? 4 : 5;

                let signature_html = `
                <tr class="print-only" style="display: none;">
                    <td colspan="${leftColspan}" style="background-color:#f1f1f1;"></td>

                    <td colspan="${colspans[0]}" style="text-align:center; background-color:#f8f9fa; font-weight:bold;">
                        Prepared By
                    </td>

                    <td colspan="${colspans[1]}" style="text-align:center; background-color:#f8f9fa; font-weight:bold;">
                        Checked By
                    </td>

                    <td colspan="${colspans[2]}" style="text-align:center; background-color:#f8f9fa; font-weight:bold;">
                        Verified By
                    </td>

                    <td colspan="${colspans[3]}" style="text-align:center; background-color:#f8f9fa; font-weight:bold;">
                        Approved By
                    </td>
                </tr>

                <tr class="print-only" style="display: none;">
                    <td colspan="${leftColspan}" style="background-color:#f1f1f1;text-align:right">Name :</td>
                    <td colspan="${colspans[0]}" style="text-align:center; background-color:#f8f9fa; font-weight:bold;"></td>
                    <td colspan="${colspans[1]}" style="text-align:center; background-color:#f8f9fa; font-weight:bold;"></td>
                    <td colspan="${colspans[2]}" style="text-align:center; background-color:#f8f9fa; font-weight:bold;"></td>
                    <td colspan="${colspans[3]}" id="approved-by-cell" style="text-align:center; background-color:#f8f9fa; font-weight:bold;"></td>
                
                </tr>

                <tr class="print-only" style="display: none;">
                    <td colspan="${leftColspan}" style="background-color:#f1f1f1;text-align:right">Sign :</td>
                    <td colspan="${colspans[0]}" style="text-align:center; background-color:#f8f9fa; font-weight:bold;"></td>
                    <td colspan="${colspans[1]}" style="text-align:center; background-color:#f8f9fa; font-weight:bold;"></td>
                    <td colspan="${colspans[2]}" style="text-align:center; background-color:#f8f9fa; font-weight:bold;"></td>
                    <td colspan="${colspans[3]}" style="text-align:center; background-color:#f8f9fa; font-weight:bold;"></td>
                </tr>

                <tr class="print-only" style="display: none;">
                    <td colspan="${leftColspan}" style="background-color:#f1f1f1;text-align:right">Date :</td>
                    <td colspan="${colspans[0]}" style="text-align:center; background-color:#f8f9fa; font-weight:bold;"></td>
                    <td colspan="${colspans[1]}" style="text-align:center; background-color:#f8f9fa; font-weight:bold;"></td>
                    <td colspan="${colspans[2]}" style="text-align:center; background-color:#f8f9fa; font-weight:bold;"></td>
                    <td colspan="${colspans[3]}" style="text-align:center; background-color:#f8f9fa; font-weight:bold;"></td>
                </tr>
                `;


                $('#quotation_table thead').html(header_html);
                $('#quotation_table tbody').html(
                    body_html + footer_html + taxes_html + with_tax_html + gst_html + with_gst_html + payment_html + delivery_html + note_html + signature_html
                );


                // ---------------- APPROVE BUTTON EVENTS ----------------

                $('.approve-img').each(function () {
                    const img = $(this);
                    const supplierQuotation = img.data('sq');
                    const supplier = img.data('supplier');

                    if (any_approved) {
                        img.off('click');
                        return;
                    }
                    let base_url = window.location.origin + "/app/hns-sqo/" + me.quotation; // komal -- 29-10 -- for set url
                    img.on('click', function () {
                        frappe.call({
                            method: "hns_common.hns_common.page.hns_sqo.hns_sqo.set_custom_is_approve",
                            args: { supplier_quotation: supplierQuotation , base_url : base_url}, // komal -- 29-10 -- for set url-add base_url
                            callback: function (res) {
                                if (res.message.status === "updated") {
                                    frappe.msgprint("Supplier Quotation approved.");
                                    img.attr('src', '/assets/hns_common/images/approve (3).png');
                                    $('.approve-img').not(img).hide();
                                     setTimeout(() => {
                                        location.reload();
                                    }, 800); 
                                } else {
                                    frappe.msgprint("Already Approved This Supplier Quotation.");
                                }
                            }
                        });
                    });
                });
            }
        });
    };

    me.load_table();
};

function printFullHTML(html) {
    let printWindow = window.open("", "", "width=900,height=650");

    printWindow.document.open();
    printWindow.document.write(html);
    printWindow.document.close();

    printWindow.focus();
    printWindow.print();
}