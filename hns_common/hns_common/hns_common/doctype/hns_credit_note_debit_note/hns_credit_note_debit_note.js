// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Credit Note Debit Note", {
    onload:function(frm,cdt,cdn)
    {
        Invoice_Naming_Series(frm,cdt,cdn);
        Invoice_Filter(frm,cdt,cdn);

        // frm.get_field('items').grid.cannot_add_rows = true;
    },
    onload_post_render: function (frm) 
    {
        if(frm.is_new() && frm.doc.amended_from && frm.doc.allow_workflow == 1)
        {
            frm.set_value("allow_workflow",0);
        }
    },
    party_type:function(frm,cdt,cdn)
    {
        Invoice_Filter(frm,cdt,cdn);

        frm.set_value("party",'');
        frm.refresh_field("party");

        frm.set_value("invoice_series",'');
        frm.refresh_field("invoice_series");
    },
    party:function(frm,cdt,cdn)
    {
        Invoice_Naming_Series(frm,cdt,cdn);
        Invoice_Filter(frm,cdt,cdn);

        // frappe.model.clear_table(frm.doc,"accounts");
        // frm.refresh_field("accounts");

        // frappe.model.clear_table(frm.doc,"items");
        // frm.refresh_field("items");

        if(frm.doc.party)
        {
            if(frm.doc.party_type == "Customer")
            {
                frappe.db.get_value('Customer', frm.doc.party, 'customer_name')
                    .then(r => {
                    // console.log(r.message.customer_name) // Open
                    if(r.message.customer_name)
                    {
                        frm.set_value("party_name", r.message.customer_name);
                        frm.refresh_field("party_name");
                    }
                })
            }
        }
	},
    refresh: function(frm)
    {
        erpnext.hide_company(frm);

        frm.btn_hns("get_outstanding_invoices");
        
        if(frm.doc.items.length > 0)
        {
            frappe.call({
                method: "invoice_wise_detail",
                doc: frm.doc,
                freeze: true,
                async: true,
                callback: function(r) {
                    if(r.message) 
                    {
                        inv_html = `<table class="table" style="width: fit-content;">
                        <thead>
                            <tr style="background-color:#198bff; color:#ffffff;">
                                <th style="text-align: center;">Bill Amount</th>
                                <th style="text-align: right;">Outsatnding</th>
                                <th style="text-align: right;">Debit</th>
                                <th style="text-align: right;">Credit</th>
                                <th style="text-align: right;">TDS</th>
                                <th style="text-align: right;">Adjustment</th>
                                <th style="text-align: right;">Balance</th>
                            </tr>
                        </thead>
                        <tbody>`;
                        $.each(r.message, function(i, j){
                            let balance_amt = (parseFloat(j.outstanding_amt) || 0)
                                + (parseFloat(j.debit_amt) || 0)
                                - (parseFloat(j.credit_amt) || 0)
                                - (parseFloat(j.tds) || 0)
                                - (parseFloat(j.adjustment) || 0);
                            inv_html += `<tr style="background-color:#eff8ff;">
                                <td style="text-align: left;"> ${parseFloat(j.invoice_amt).toFixed(2)} </td>
                                <td style="text-align: right;"> ${parseFloat(j.outstanding_amt).toFixed(2)} </td>
                                <td style="text-align: right;"> ${parseFloat(j.debit_amt).toFixed(2)} </td>
                                <td style="text-align: right;"> ${parseFloat(j.credit_amt).toFixed(2)} </td>
                                <td style="text-align: right;"> ${parseFloat(j.tds).toFixed(2)} </td>
                                <td style="text-align: right;"> ${parseFloat(j.adjustment).toFixed(2)} </td>
                                <td style="text-align: right;"> ${parseFloat(balance_amt).toFixed(2)} </td>
                            </tr>`;
                        });
                        inv_html += `</tbody>
                        </table>
                        <style>
                            table{
                                padding:5px;
                                border-radius: 8px; 
                                border-style: hidden; 
                                box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; 
                                margin-bottom: 15px;
                            }
                            
                            table thead tr th{
                                padding:5px; 
                                border:1px solid #cfcfcf;
                                background-color: #007dfd;
                                color: #fff;
                                text-align: center;
                                font-weight: bold;
                            }

                            table tbody tr td{
                                padding:5px; 
                                border:1px solid #cfcfcf;
                            }

                            table thead th:first-child{
                                border-top-left-radius: 8px;
                            }

                            table thead th:last-child{
                                border-top-right-radius: 8px;
                            }
                        </style>`;
                        frm.fields_dict["invoice_detail"].html(inv_html);
                    }
                }
            });
        }

        if(frm.doc.items && frm.doc.docstatus == 0)
        {
            if(frappe.boot['Doctype~Hns Credit Note Debit Note~Auto Approve System']?.toLowerCase() == "false")
            {
                frappe.call({
                    method: "item_wise_approve_details",
                    doc: frm.doc,
                    freeze: true,
                    async: true,
                    callback: function(r) {
                        if (!r.message || r.message.length === 0) 
                        {
                            let approve_data = `<div style="
                                    padding:12px;
                                    background:#198bff;
                                    color:#ffffff;
                                    border-radius:8px;
                                    font-weight:bold;
                                    text-align:center;
                                    width:100%;
                                    font-size:18px;
                                ">
                                    No items available for approval.
                                </div>`;

                            frm.fields_dict["approve_details"].html(approve_data);
                            
                            return;
                        }
                       
                        approve_data = `<table class="table" style="width: fit-content;margin-left: 145px;">
                                        <thead>
                                            <tr style="background-color:#198bff; color:#ffffff;">
                                                <th style="text-align: center;">Item</th>
                                                <th style="text-align: right;">Amount</th>
                                                <th style="text-align: center;">Approve</th>
                                            </tr>
                                        </thead>
                                        <tbody>`;

                        $.each(r.message, function(i, j){

                            let row_data = (frm.doc.items || []).find(d => d.item_code === j.item_code);

                            let is_checked = row_data && row_data.approve ? "checked" : "";

                            approve_data += `<tr style="background-color:#eff8ff;">
                                <td style="text-align: left;"> ${j.item_code} </td>
                                <td style="text-align: right;"> ${parseFloat(j.net_amount).toFixed(2)} </td>
                                <td style="text-align: center;">
                                    <input type="checkbox" 
                                        class="approve-checkbox" 
                                        data-item="${j.item_code}" 
                                        data-amount="${j.net_amount}"
                                        ${is_checked}>
                                </td>
                            </tr>`;
                        });

                        approve_data += `</tbody></table>
                        <style>
                            table{
                                padding:5px;
                                border-radius: 8px; 
                                border-style: hidden; 
                                box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; 
                                margin-bottom: 15px;
                            }
                            
                            table thead tr th{
                                padding:5px; 
                                border:1px solid #cfcfcf;
                                background-color: #007dfd;
                                color: #fff;
                                text-align: center;
                                font-weight: bold;
                            }

                            table tbody tr td{
                                padding:5px; 
                                border:1px solid #cfcfcf;
                            }

                            table thead th:first-child{
                                border-top-left-radius: 8px;
                            }

                            table thead th:last-child{
                                border-top-right-radius: 8px;
                            }
                        </style>`; 
                        
                        frm.fields_dict["approve_details"].html(approve_data);
                        $(document).off("change", ".approve-checkbox").on("change", ".approve-checkbox", function() {
                            let item = $(this).data("item");
                            let checked = $(this).is(":checked");

                            (frm.doc.items || []).forEach(row => {
                                if (row.item_code === item) 
                                {
                                    frappe.model.set_value(row.doctype, row.name, "approve", checked ? 1 : 0);
                                }
                            });

                            frm.refresh_field("items");
                        });
                    }
                });
            }
        }
        setButtonColor(frm);

        if(frm.doc.docstatus == 1 || frm.doc.docstatus == 2)
        {
            frm.set_df_property("get_outstanding_invoices", "hidden", 1);
        }
    },
    bill_wise_tds_calculation:function(frm)
    {
        if(frm.doc.bill_wise_tds_calculation == 1)
        {
            frm.set_value("tds_amount", 0);
            frm.refresh_field("tds_amount");
        }
        else
        {
            frm.set_value("tds_rate", 0);
            frm.refresh_field("tds_rate");
        }
    },
    get_outstanding_invoices:function(frm)
    {
        if(frm.doc.party)
        {
            get_outstanding_invoices_dialog(frm);
        }
        else
        {
            frappe.throw(__('Please select Party first.'));
        }
    }
});

frappe.ui.form.on("Hns Credit Note Debit Note Accounts", {
    accounts_add: function(frm, cdt, cdn) 
    {
        let row = locals[cdt][cdn];

        if (!row) return;

        if (frm.doc.party_type === "Supplier") {
            frappe.model.set_value(cdt, cdn, "invoice_doc", "Purchase Invoice");
        } 
        else if (frm.doc.party_type === "Customer") {
            frappe.model.set_value(cdt, cdn, "invoice_doc", "Sales Invoice");
        }

        setButtonColor(frm);
    },
    invoice_no: async function(frm,cdt,cdn)
    {
        let child = locals[cdt][cdn];

        Item_Filter(frm,cdt,cdn);
        
        if(child.invoice_doc == "Sales Invoice")
        {
            let r = await frappe.db.get_value("Sales Invoice", child.invoice_no, ["customer","custom_hns_sub_transaction_mode","custom_billing_cycle_date"]);
            
            if (r && r.message) 
            {
                frappe.model.set_value(cdt, cdn, "party", r.message.customer);
                frappe.model.set_value(cdt, cdn, "billing_cycle_date", r.message.custom_billing_cycle_date);
                frappe.model.set_value(cdt, cdn, "subtransaction_mode", r.message.custom_hns_sub_transaction_mode);
            }
            frm.refresh_field('account');
        }
        else if(child.invoice_doc == "Purchase Invoice")
        {
            let r = await frappe.db.get_value("Purchase Invoice", child.invoice_no, ["supplier","custom_hns_sub_transaction_mode"]);

            if (r && r.message) 
            {
                frappe.model.set_value(cdt, cdn, "party", r.message.supplier);
                frappe.model.set_value(cdt, cdn, "subtransaction_mode", r.message.custom_hns_sub_transaction_mode);
            }
            frm.refresh_field('account');
        }
    },
    mode_1:function(frm,cdt,cdn)
    {
        Item_Filter(frm,cdt,cdn);
    },
    item_1:function(frm,cdt,cdn)
    {
        Default_Account(frm,cdt,cdn,"item_1");
        Get_Item_Detail(frm,cdt,cdn,"item_1");
	},
	amount_1:function(frm,cdt,cdn)
    {
        Total_Add_Less(frm,cdt,cdn);
	},
    accounts_remove:function(frm,cdt,cdn)
    {
        grid_item_set(frm,cdt,cdn);
	},
    add:async function(frm, cdt, cdn)
    {
        let child = locals[cdt][cdn];
        if(child.additional_discount <= 0)
        {
            if(Math.round(child.amount_1) <= 0)
            {
                frappe.throw("<b>Fill Rate First then ADD.</b>")
            }
        }
        
        if(Math.round(child.amount_1) > 0)
        {
            let total = Math.round(Math.round(child.amount_1) || 0) + Math.round(Math.round(child.additional_discount) || 0);
            if(Math.round(total) > Math.round(Math.round(child.outstanding_amount)))
            {
                frappe.throw(__("Total of Additional Discount and Credit/Debit Amount cannot be greater than the Outstanding Amount."));
            }
        }
        if(child.item_1)
        {
            if(frm.doc.items.length > 0)
            {
                $.each(frm.doc.items, function(i, d){
                    if(d.item_code == child.item_1 && d.mode == child.mode_1 && d.invoice_no == child.invoice_no)
                    {
                        frappe.throw( `<b>${d.invoice_no}</b> Invoice Item <b>${d.item_code}</b> with Mode <b>${d.mode}</b> already exists. Duplicate entry is not allowed.`);
                    }
                });
            }
            let has_batch = await frappe.db.get_value('Item', child.item_1, 'has_batch_no')
            
            if (has_batch.message.has_batch_no == 0)
            {
                let dics_per = 0;

                if(frm.doc.party_type == "Customer")
                {
                    let res = await frappe.db.get_value('Sales Invoice', child.invoice_no, 'additional_discount_percentage');
                    dics_per = res.message.additional_discount_percentage || 0;
                }
                else if(frm.doc.party_type == "Supplier")
                {
                    let res = await frappe.db.get_value('Purchase Invoice', child.invoice_no, 'additional_discount_percentage');
                    dics_per = res.message.additional_discount_percentage || 0;
                }

                let items = frm.add_child('items');
                let per = ((Math.round(child.amount_1) / Math.round(child.outstanding_amount)) * 100);

                let actual_rate = Math.round(child.amount_1) + (Math.round(child.additional_discount) || 0);

                frappe.model.set_value(items.doctype, items.name, {
                    "invoice_no": child.invoice_no,
                    "invoice_amount": Math.round(child.invoice_amount),
                    "outstanding_amount": Math.round(child.outstanding_amount),
                    "mode": child.mode_1,
                    "item_code": child.item_1,
                    "qty": child.qty_1,
                    "rate": Math.round(child.amount_1) ? Math.round(child.amount_1) : Math.round(child.additional_discount),
                    "actual_rate": Math.round(actual_rate),
                    "discount_percentage": dics_per,
                    "discount_amount": 0,
                    "additional_discount": Math.round(child.additional_discount),
                    "percentage": per,
                    "amount": Math.round(child.amount_1),
                    "link_to_account": child.idx,
                    // "approve": 1
                });
                frappe.model.set_value(cdt, cdn, {
                    "item_1": "",
                    "amount_1": ""
                });
                // frm.get_field(child.parentfield).grid.grid_rows_by_docname[cdn].remove();
                frm.refresh_field("items");
                frm.refresh_field(child.parentfield);
            } 
        }
        else
        {
            frappe.throw("<b>Fill Item First then ADD.</b>")
        }
    },
    form_render: function(frm, cdt, cdn) 
    {
        let grid_row = frm.fields_dict.accounts.grid.get_row(cdn);

        $(grid_row.wrapper)
            .find('button[data-fieldname="add"]')
            .css('background-color', 'black');
    },
    items_on_form_rendered: function(frm) 
    {
        $('[data-fieldname="print"].btn-default').css("background-color", "black");
        $('[data-fieldname="print"].btn-default').css("color", "white");
    },
});

frappe.ui.form.on("Hns Credit Note Debit Note Item", {
    invoice_no: async function(frm, cdt, cdn)
    {
        let child = locals[cdt][cdn];

        let r = await frappe.db.get_value("Sales Invoice", child.invoice_no, [
            "posting_date", "due_date", "custom_billing_cycle_date"
        ]);

        let diff_calculation_date;

        if (frm.doc.credit_note_calculation_on === "Billing Cycle Date") 
        {
            diff_calculation_date = r.message.custom_billing_cycle_date;
        } 
        else if (frm.doc.credit_note_calculation_on === "Posting Date") 
        {
            diff_calculation_date = r.message.posting_date;
        } 
        else if (frm.doc.credit_note_calculation_on === "Due Date") 
        {
            diff_calculation_date = r.message.due_date;
        }

        if (!diff_calculation_date) {
            frappe.msgprint("Calculation date is not set.");
            return;
        }

        let diff_in_days = Math.abs(
            frappe.datetime.get_day_diff(frm.doc.payment_date, diff_calculation_date)
        );

        await frappe.model.set_value(cdt, cdn, "days", diff_in_days);
    }
});

function grid_item_set(frm,cdt,cdn) 
{
    let item = frm.doc.accounts;
    for(let c=1; c<=item.length; c++)
    {
        let To_remove = [];            
        $.each(frm.doc.items, function (i, d) {
            if(item[c-1].name === d.link_to_account)
            {
                To_remove.push(d);
            }
        });

        frm.doc.items = To_remove;

        for (let i = 0; i < frm.doc.items.length; i++) 
        {
            frm.doc.items[i].idx = i + 1;
        }
        refresh_field("items");
    }
}

function credit_debit_note_creation(frm,cdt,cdn) 
{
    let items = frm.doc.items;
    if(items.length > 0)
    {
        frappe.call({
            method: "credit_debit_note_creation",
            freeze: true,
            async: true,
            callback: function(r) {
                if(r.message) {
                    console.log("Line 17:",r.message);
                }
            }
        });
    }
}

function Invoice_Filter(frm,cdt,cdn) 
{
    if (frm.doc.party)
    {
        if(frm.doc.party_type === 'Customer')
        {
            frm.set_query('invoice_no', 'accounts', function(doc, cdt, cdn) {
                return{
                    filters:{
                        customer:doc.party,
                        docstatus:1,
                        is_return:0,
                        outstanding_amount:[">",0],
                        company:doc.company
                    }
                };
            });

            frm.set_query('tds_bill', function() {
                return{
                    filters:{
                        customer:frm.doc.party,
                        docstatus:1,
                        is_return:0,
                        outstanding_amount:[">",0],
                        company:frm.doc.company,
                        custom_is_credit_debit:0
                    }
                };
            });
        }

        if(frm.doc.party_type === 'Supplier')
        {
            frm.set_query('invoice_no', 'accounts', function(doc, cdt, cdn) {
                return{
                    filters:{
                        supplier:doc.party,
                        docstatus:1,
                        is_return:0,
                        outstanding_amount:[">",0],
                        company:doc.company
                    }
                };
            });
        }
    }
}

function Item_Filter(frm,cdt,cdn) 
{
    frm.set_query('item_1', 'accounts', function(doc, cdt, cdn) {
        return{
            filters:{
                custom_include_item_in_hns_crdr_item:1
            }
        }
    })
    frm.fields_dict['accounts'].grid.reset_grid();
}

function Get_Warehouse1(frm,cdt,cdn) 
{
    let child=locals[cdt][cdn];
    frappe.call({
        method: "get_warehouse1",
        freeze: true,
        async: true,
        callback: function(r) {
            if(r.message) 
            {
                frappe.model.set_value(child.doctype, child.name, "remark_1", r.message);
                frm.refresh_field("accounts");
            }
        }
    });
}

function Default_Account(frm,cdt,cdn,field_str)
{
    let child=locals[cdt][cdn];
    if(field_str==='item_1')
    {
        item = child.item_1;       
        frappe.call({
            method: "default_account",
            doc:frm.doc,
            args:{
                item_code:item
            },
            freeze: true,
            async: true,
            callback: function(r) {
                if(r.message) 
                {
                    frappe.model.set_value(child.doctype, child.name, "account_1", r.message);
                    frm.refresh_field("accounts");
                }
            }
        });
    }
}

function Total_Add_Less(frm,cdt,cdn) 
{
    let child = locals[cdt][cdn];
    let total_add_less = Math.round(child.amount_1);
    
    Math.round.apply(child.total_add_less) = total_add_less;
    if(child.mode1 != 'DNote' && Math.round(child.outstanding_amount) < total_add_less)
    {
        frappe.model.set_value(child.doctype, child.name, "amount_1", 0.00);
        frappe.throw(__("Total Add/Less Amount More Than Invoice's Outstanding Amount"));
    }
    frm.refresh_field("accounts");
}

function Invoice_Link(frm,cdt,cdn) 
{
    if(frm.doc.party_type === 'Customer')
    {
        frm.fields_dict['accounts'].grid.update_docfield_property('invoice_no', 'options', 'Sales Invoice');
        frappe.meta.get_docfield('Hns Credit Note Debit Note Accounts', 'invoice_no').options = 'Sales Invoice';

        frm.fields_dict['items'].grid.update_docfield_property('invoice_no', 'options', 'Sales Invoice');
        frappe.meta.get_docfield('Hns Credit Note Debit Note Item', 'invoice_no').options = 'Sales Invoice';
    }
    else if(frm.doc.party_type === 'Supplier')
    {
        frm.fields_dict['accounts'].grid.update_docfield_property('invoice_no', 'options', 'Purchase Invoice');
        frappe.meta.get_docfield('Hns Credit Note Debit Note Accounts', 'invoice_no').options = 'Purchase Invoice';

        frm.fields_dict['items'].grid.update_docfield_property('invoice_no', 'options', 'Purchase Invoice');
        frappe.meta.get_docfield('Hns Credit Note Debit Note Item', 'invoice_no').options = 'Purchase Invoice';
    }
}

function Invoice_Naming_Series(frm,cdt,cdn) 
{
    frappe.call({
        method: "get_naming_series",
        doc:frm.doc,
        freeze: true,
        async: true,
        callback: function(r){
            // console.log(r.message)
            if(r.message) 
            {
                var iseries = frappe.meta.get_docfield("Hns Credit Note Debit Note","invoice_series", cur_frm.doc.name);
                iseries.options = r.message;
                frm.refresh_field("invoice_series");

                frm.fields_dict['accounts'].grid.update_docfield_property('invoice_1_series', 'options', r.message);
                frappe.meta.get_docfield('Hns Credit Note Debit Note Accounts', 'invoice_1_series').options = r.message;
            }
        }
    });
}

function Get_Item_Detail(frm,cdt,cdn,field_str) 
{
    let child=locals[cdt][cdn];
    if (field_str==='item_1')
    {
        item = child.item_1;
        mode = child.mode_1;
        rate = "amount_1";
        warehouse = "warehouse_1";
    }
}

async function get_outstanding_invoices_dialog(frm)
{
    const today = frappe.datetime.get_today();
    let payment_unallocated = 0;
    let vcolumns = 2;

    await frappe.xcall("frappe.core.doctype.module_def.module_def.get_installed_apps").then((r) => {
        // console.log("Line No 499 : ", r);
        if (r.includes("textile_process")) {
            vcolumns = 1;
        }
    });

    let table_fields =  [];

    table_fields.push(
        {
            fieldname: "invoice",
            label: "Invoice",
            fieldtype: "Link",
            options: "Sales Invoice",
            in_list_view: 1,
            read_only: 1,
            columns: 2
        },
        {
            fieldname: "invoice_amt",
            label: "Invoice Amount",
            fieldtype: "Float",
            in_list_view: 1,
            read_only: 1,
            hidden: 1,
        },
        {
            fieldname: "outstanding_amt",
            label: "Outstanding",
            fieldtype: "Float",
            in_list_view: 1,
            read_only: 1,
            columns: 2
        },
        {
            fieldname: "credit_amt",
            label: "Credit",
            fieldtype: "Float",
            in_list_view: 1,
            columns: vcolumns,
        },
        {
            fieldname: "debit_amt",
            label: "Debit",
            fieldtype: "Float",
            in_list_view: 1,
            columns: vcolumns
        },
        {
            fieldname: "tds_amt",
            label: "TDS",
            fieldtype: "Float",
            in_list_view: 1,
            columns: 1
        },
        {
            fieldname: "allocate_amt",
            label: "Allocate Amount",
            fieldtype: "Float",
            in_list_view: 1,
            columns: vcolumns
        },
        {
            fieldname: "days",
            label: "Days",
            fieldtype: "Int",
            read_only: 1,
            in_list_view: 1,
            columns:1
        },
        {
            fieldname: "percentage",
            label: "Percentage(%)",
            fieldtype: "Float",
            read_only: 1,
            in_list_view: 1,
            columns:1
        },
    );

    await frappe.xcall("frappe.core.doctype.module_def.module_def.get_installed_apps").then((r) => {
        if (r.includes("textile_process")) {
            table_fields.push(
                {
                    fieldname: "additional_discount",
                    label: "Additional Discount",
                    fieldtype: "Float",
                    read_only: 1,
                }
            );
        }
    });

    let d = await new frappe.ui.Dialog({
        title: "Outstanding Invoices",
        size: "large",
        fields: [
            { fieldtype: "Section Break", label: __("Posting Date") },
            {
                label: "From Date",
                fieldname: "from_posting_date",
                fieldtype: "Date",
                default: frappe.datetime.add_days(today, -30),
            },
            { fieldtype: "Column Break" },
            {
                label: "To Date",
                fieldname: "to_posting_date",
                fieldtype: "Date",
                default: today
            },
            // { fieldtype: "Section Break", label: __("Due Date") },
            // {
            //     label: "From Date",
            //     fieldname: "from_due_date",
            //     fieldtype: "Date",
            // },
            // { fieldtype: "Column Break" },
            // {
            //     label: "To Date",
            //     fieldname: "to_due_date",
            //     fieldtype: "Date"
            // },
            // { fieldtype: "Section Break", label: __("Outstanding Amount") },
            // {
            //     fieldtype: "Float",
            //     label: __("Greater Than Amount"),
            //     fieldname: "outstanding_amt_greater_than",
            //     default: 0,
            // },
            // { fieldtype: "Column Break" },
            // { 
            //     fieldtype: "Float", 
            //     label: __("Less Than Amount"), 
            //     fieldname: "outstanding_amt_less_than" 
            // },
            { fieldtype: "Section Break"},
            // {
            //     label: "Cost Center",
            //     fieldname: "cost_center",
            //     fieldtype: "Link",
            //     options: "Cost Center"
            // },
            {
                label: "Default Credit Item",
                fieldname: "d_cr_item",
                fieldtype: "Link",
                options: "Item",
                get_query: () => {
                    return {
                        filters: {
                            custom_include_item_in_hns_crdr_item: 1
                        }
                    }
                },
            },
            { fieldtype: "Column Break" },
            {
                label: "Default Debit Item",
                fieldname: "d_dr_item",
                fieldtype: "Link",
                options: "Item",
                get_query: () => {
                    return {
                        filters: {
                            custom_include_item_in_hns_crdr_item: 1
                        }
                    }
                },
            },
            { fieldtype: "Column Break" },
            {
                label: "On Account Payment",
                fieldname: "on_account",
                fieldtype: "Link",
                options: "Payment Entry",
                get_query: () => {
                    let used_pe = {};
                    (frm.doc.items || []).forEach(item => {
                        if (item.payment_entry) {
                            used_pe[item.payment_entry] = (used_pe[item.payment_entry] || 0) + flt(Math.round(item.net_amount));
                        }
                    });

                    let excluded = Object.keys(used_pe);

                    let filters = {
                        unallocated_amount: [">", 0],
                        docstatus: 1,
                        party: frm.doc.party
                    };

                    if (excluded.length > 0) {
                        filters["name"] = ["not in", excluded];
                    }

                    return { filters };
                },
                change: function () {

                    let pe = d.get_value("on_account");

                    if (pe) {

                        frappe.db.get_value("Payment Entry", pe, "unallocated_amount")
                        .then(r => {

                            payment_unallocated = flt(Math.round(r.message.unallocated_amount));

                            d.set_value("unallocated", payment_unallocated);
                            d.set_value("advance", payment_unallocated);
                            d.$wrapper.find(".custom-actions input[id='a_advance']")[0].value = payment_unallocated;
                            d.$wrapper.find(".custom-actions input[id='a_unallocate']")[0].value = payment_unallocated;
                        });
                    }

                }
            },
            
            { fieldtype: "Section Break"},
            {
                label: "Fill",
                fieldname: "fill",
                fieldtype: "Button",
            },
            {
                label: "Invoices",
                fieldname: "invoice_table",
                fieldtype: "Table",
                cannot_add_rows: true,
                fields: table_fields
            },
            {
                fieldtype: "Section Break",
                hidden: 1
            },
            {
                label: "Advance",
                fieldname: "advance",
                fieldtype: "Float",
                read_only: 1,
                hidden: 1
            },
            { fieldtype: "Column Break", hidden: 1 },
            {
                label: "Total Allocated",
                fieldname: "total_allocated",
                fieldtype: "Float",
                read_only: 1,
                hidden: 1
            },
            { fieldtype: "Column Break", hidden: 1 },
            {
                label: "Unallocated",
                fieldname: "unallocated",
                fieldtype: "Float",
                read_only: 1,
                hidden: 1
            }
        ],
        primary_action_label: "Submit",
        primary_action: async function(values) 
        {
            let unallocated = flt(d.get_value("unallocated"));

            if (unallocated < 0 && d.get_value("on_account")) {
                frappe.throw("Unallocated Amount cannot be negative.");
                return;
            }

            let selected_rows = d.fields_dict.invoice_table.grid.get_selected_children();
            // console.log("Line no 661 : ", selected_rows);
            if (!selected_rows.length) {
                frappe.msgprint("Please select rows");
                return;
            }

            let approve_status = 1;
            if(frappe.boot['Doctype~Hns Credit Note Debit Note~Auto Approve System']?.toLowerCase() == "false")
            {
                approve_status = 0;
            }

            if(d.get_value('d_cr_item'))
            {
                let rcd = await frappe.db.get_value("Item", d.get_value('d_cr_item'), "custom_is_cash_discount");
                
                if (rcd.message.custom_is_cash_discount == 1) 
                {
                    approve_status = 1;
                }
            }

            for (const row of selected_rows) {

                if (Math.round(row.credit_amt) > 0 && row.select == 1) 
                {
                    if(!values.d_cr_item)
                    {
                        frappe.throw("Credit Item are required.");
                        return;
                    }

                    let child = frm.add_child("items");

                    frappe.model.set_value(child.doctype, child.name, "mode", "CNote");
                    frappe.model.set_value(child.doctype, child.name, "approve", approve_status);
                    frappe.model.set_value(child.doctype, child.name, "invoice_no", row.invoice);
                    frappe.model.set_value(child.doctype, child.name, "invoice_type", "Sales Invoice");
                    frappe.model.set_value(child.doctype, child.name, "item_code", values.d_cr_item);
                    frappe.model.set_value(child.doctype, child.name, "invoice_amount", flt(Math.round(row.invoice_amt)));
                    frappe.model.set_value(child.doctype, child.name, "outstanding_amount", flt(Math.round(row.outstanding_amt)));
                    frappe.model.set_value(child.doctype, child.name, "net_amount", flt(Math.round(row.credit_amt)));
                    frappe.model.set_value(child.doctype, child.name, "actual_rate", flt(Math.round(row.credit_amt)));
                    frappe.model.set_value(child.doctype, child.name, "rate", flt(Math.round(row.credit_amt)));
                    frappe.model.set_value(child.doctype, child.name, "qty", 1);
                    frappe.model.set_value(child.doctype, child.name, "days", row.days || 0);
                    frappe.model.set_value(child.doctype, child.name, "percentage", row.percentage || 0);
                }
                if (Math.round(row.debit_amt) > 0 && row.select == 1) 
                {

                    if(!values.d_dr_item)
                    {
                        frappe.throw("Debit Item are required.");
                        return;
                    }

                    let child = frm.add_child("items");
                    
                    frappe.model.set_value(child.doctype, child.name, "mode", "DNote");
                    frappe.model.set_value(child.doctype, child.name, "approve", approve_status);
                    frappe.model.set_value(child.doctype, child.name, "invoice_no", row.invoice);
                    frappe.model.set_value(child.doctype, child.name, "invoice_type", "Sales Invoice");
                    frappe.model.set_value(child.doctype, child.name, "item_code", values.d_dr_item);
                    frappe.model.set_value(child.doctype, child.name, "invoice_amount", flt(Math.round(row.invoice_amt)));
                    frappe.model.set_value(child.doctype, child.name, "outstanding_amount", flt(Math.round(row.outstanding_amt)));
                    frappe.model.set_value(child.doctype, child.name, "net_amount", flt(Math.round(row.debit_amt)));
                    frappe.model.set_value(child.doctype, child.name, "actual_rate", flt(Math.round(row.debit_amt)));
                    frappe.model.set_value(child.doctype, child.name, "rate", flt(Math.round(row.debit_amt)));
                    frappe.model.set_value(child.doctype, child.name, "qty", 1);
                }
                if (Math.round(row.allocate_amt) > 0 && d.get_value("on_account") && row.select == 1) {

                    let child = frm.add_child("items");

                    frappe.model.set_value(child.doctype, child.name, "mode", "Adjustment");
                    frappe.model.set_value(child.doctype, child.name, "approve", 1);
                    frappe.model.set_value(child.doctype, child.name, "invoice_no", row.invoice);
                    frappe.model.set_value(child.doctype, child.name, "invoice_type", "Sales Invoice");
                    frappe.model.set_value(child.doctype, child.name, "invoice_amount", flt(Math.round(row.invoice_amt)));
                    frappe.model.set_value(child.doctype, child.name, "outstanding_amount", flt(Math.round(row.outstanding_amt)));
                    frappe.model.set_value(child.doctype, child.name, "net_amount", flt(Math.round(row.allocate_amt)));
                    frappe.model.set_value(child.doctype, child.name, "actual_rate", flt(Math.round(row.allocate_amt)));
                    frappe.model.set_value(child.doctype, child.name, "rate", flt(Math.round(row.allocate_amt)));
                    frappe.model.set_value(child.doctype, child.name, "qty", 1);
                    frappe.model.set_value(child.doctype, child.name, "payment_entry", values.on_account);
                }
            }

            frm.refresh_field("items");

            d.hide();
        }
    });

    d.show();

    c_pcs_mts = $(`<div class="frappe-control input-max-width" style="display:flex">
        <div class="form-group" style="padding-left:10px; width: 30%;">
            <div class="clearfix">
                <label class="control-label">Advance</label>
                <span class="help"></span>
            </div>
            <div class="control-input-wrapper">
                <div class="control-input"><input type="number"  value=0 id='a_advance' autocomplete="off" text-align:right" class="input-with-feedback form-control" data-fieldtype="Float" data-fieldname="a_advance" placeholder="" readonly ></div>
                <div class="control-value like-disabled-input" style="display: none;">1</div>
                <p class="help-box small text-muted"></p>
            </div>
        </div>
        <div class="form-group" style="padding-left:10px; width: 30%;">
            <div class="clearfix">
                <label class="control-label">Total Allocated</label>
                <span class="help"></span>
            </div>
            <div class="control-input-wrapper">
                <div class="control-input"><input type="number"  value=0 id='a_allocate' autocomplete="off" text-align:right" class="input-with-feedback form-control" data-fieldtype="Float" data-fieldname="a_allocate" placeholder="" readonly ></div>
                <div class="control-value like-disabled-input" style="display: none;">1</div>
                <p class="help-box small text-muted"></p>
            </div>
        </div>
        <div class="form-group" style="padding-left:10px; width: 30%;">
            <div class="clearfix">
                <label class="control-label">Unallocated</label>
                <span class="help"></span>
            </div>
            <div class="control-input-wrapper">
                <div class="control-input"><input type="number" value=0 id='a_unallocate' autocomplete="off" text-align:right" class="input-with-feedback form-control" data-fieldtype="Int" data-fieldname="a_unallocate" placeholder="" readonly ></div>
                <div class="control-value like-disabled-input" style="display: none;">1</div>
                <p class="help-box small text-muted"></p>
            </div>
        </div>
    </div>`)        
    
    d.$wrapper.find(".modal-footer").find(".custom-actions").css('width', '70%');
    d.$wrapper.find(".modal-footer").find(".custom-actions").get(0).append(c_pcs_mts[0])

    d.fields_dict['invoice_table'].grid.wrapper.on('change', '.grid-row-check', function() {
        const isChecked = $(this).is(':checked');
        const $checkbox = $(this);
        
        const $row = $(this).closest('.grid-row');
        const rowIndex = $row.attr('data-idx') - 1;
        const row = d.fields_dict['invoice_table'].grid.grid_rows[rowIndex];

        // console.log("Line 470 : ", isChecked);
        if (row) {
            row.doc.select = isChecked ? 1 : 0;
            row.refresh_field('select');
            
            if(isChecked == true)
            {
                let oamount = flt(Math.round(row.doc.outstanding_amt));
                let credit = flt(Math.round(row.doc.credit_amt));
                let tdsamt = flt(Math.round(row.doc.tds_amt));
                if(!Math.round(row.doc.allocate_amt))
                {
                    let unallocate = d.get_value("unallocated");
                    let allocate = oamount - credit - tdsamt;
                    if(d.get_value("on_account"))
                    {
                        if(unallocate > allocate)
                        {
                            row.doc.allocate_amt = allocate;
                            row.refresh_field('allocate_amt');
                        }
                        else
                        {
                            if(unallocate < allocate)
                            {
                                row.doc.allocate_amt = unallocate;
                                row.refresh_field('allocate_amt');
                            }
                            else
                            {
                                row.doc.select = 0;
                                row.refresh_field('select');

                                $checkbox.prop('checked', false);
                                frappe.msgprint("Unallocated amount is Zero.");
                                return;
                            }
                        }
                    }
                }
            }
            else
            {
                row.doc.allocate_amt = 0;
                row.refresh_field('allocate_amt');
            }
        }

        let total = 0;
        let data = d.fields_dict.invoice_table.grid.get_data();
        data.forEach(row => {
            if(Math.round(row.allocate_amt) && row.select == 1)
                total += flt(Math.round(row.allocate_amt));
        });
        d.set_value("total_allocated", total);
        let remaining = Math.round(payment_unallocated) - Math.round(total);
        d.set_value("unallocated", remaining);

        d.$wrapper.find(".custom-actions input[id='a_allocate']")[0].value = total;
        d.$wrapper.find(".custom-actions input[id='a_unallocate']")[0].value = remaining;
    });

    d.fields_dict['invoice_table'].grid.wrapper.on('change', '.grid-heading-row .grid-row-check', function() {
        const isChecked = $(this).is(':checked');
        
        let total = 0;
        d.fields_dict['invoice_table'].grid.grid_rows.forEach((row) => {
            row.doc.select = isChecked ? 1 : 0;
            row.refresh_field('select');
    
            if(isChecked == true)
            {
                let oamount = flt(Math.round(row.doc.outstanding_amt));
                let credit = flt(Math.round(row.doc.credit_amt));
                let tdsamt = flt(Math.round(row.doc.tds_amt));
                let allocate = Math.round(oamount) - Math.round(credit) - Math.round(tdsamt);
                if(!Math.round(row.doc.allocate_amt))
                {
                    row.doc.allocate_amt = allocate;
                    row.refresh_field('allocate_amt');
                }
                total += flt(Math.round(allocate));
            }
            else
            {
                row.doc.allocate_amt = 0;
                row.refresh_field('allocate_amt');
            }
        });
        d.set_value("total_allocated", total);
        let remaining = Math.round(payment_unallocated) - Math.round(total);
        d.set_value("unallocated", remaining);

        d.$wrapper.find(".custom-actions input[id='a_allocate']")[0].value = total;
        d.$wrapper.find(".custom-actions input[id='a_unallocate']")[0].value = remaining;
    });

    d.fields_dict['invoice_table'].grid.wrapper.on('keydown', 'input[data-fieldname="allocate_amt"]', function (e) {
        if (e.which === 13) 
        {
            e.preventDefault();

            var $field = $(this);
            var val = flt($field.val());

            var $currentRow = $field.closest('.grid-row');
            var grid_row = $currentRow.data('grid_row');
            if (!grid_row) return;

            var row = grid_row.doc;

            if (val > (flt(Math.round(row.outstanding_amt)) - flt(Math.round(row.credit_amt)))) {
                $field.val("");
                frappe.msgprint("Amount too large");
                return;
            }

            row.allocate_amt = Math.round(val);
            row.select = 1;
            row.__checked = 1;

            $currentRow.find('.grid-row-check').prop('checked', true);

            $field.trigger('change');

            var $nextRow = $currentRow.next('.grid-row');

            if ($nextRow.length === 0) 
            {
                d.get_primary_btn().focus();

            } 
            else 
            {
                var $nextField = $nextRow.find('[data-fieldname="allocate_amt"]');

                $nextField.attr('tabindex', '1');

                setTimeout(function () {
                    $nextField.focus();
                    $nextField.click();
                }, 50);
            }
        }
    });

    $(document).on('change', '[data-fieldname="allocate_amt"] input', function () {
        let total = 0;
        let grid = d.fields_dict.invoice_table.grid;

        grid.grid_rows.forEach(gr => {
            let r = gr.doc;
            if ((r.select || r.__checked) && r.allocate_amt) {
                total += flt(Math.round(r.allocate_amt));
            }
        });

        d.set_value("total_allocated", total);
        d.set_value("unallocated", Math.round(payment_unallocated) - Math.round(total));

        d.$wrapper.find("#a_allocate").val(total);
        d.$wrapper.find("#a_unallocate").val(Math.round(payment_unallocated) - Math.round(total));
    });

    d.fields_dict.fill.$input.click(function ()
    {
        let values = d.get_values();
        frappe.call({
            method: "hns_common.hns_common.doctype.hns_credit_note_debit_note.hns_credit_note_debit_note.get_outstanding_invoices",
            args: {
                doc: frm.doc,
                filters: values
            },
            freeze: true,
            async: true,
            callback: async function(r) {
                if(r.message) {

                    d.set_df_property('invoice_table', 'data', '');

                    let res = r.message.filter(inv => flt(inv.outstanding_amount) > 0);
                    let grid = d.fields_dict.invoice_table.grid;

                    grid.df.data = [];
                    grid.grid_rows = [];
                    grid.refresh();

                    let customer = await frappe.db.get_doc("Customer", frm.doc.party);
                            
                    let posting_date = frappe.datetime.str_to_obj(frm.doc.payment_date);

                    for (let inv of res)
                    {
                        if (frm.doc.items.length > 0)
                        {
                            let exists = frm.doc.items.some(item => item.invoice_no === inv.name);
                            if (exists) continue;
                        }

                        let r = await frappe.db.get_value("Sales Invoice", inv.name, [
                            "posting_date", "due_date", "custom_billing_cycle_date"
                        ]);

                        let diff_calculation_date;

                        if (frm.doc.credit_note_calculation_on === "Billing Cycle Date") 
                        {
                            diff_calculation_date = r.message.custom_billing_cycle_date;
                        } 
                        else if (frm.doc.credit_note_calculation_on === "Posting Date") 
                        {
                            diff_calculation_date = r.message.posting_date;
                        } 
                        else if (frm.doc.credit_note_calculation_on === "Due Date") 
                        {
                            diff_calculation_date = r.message.due_date;
                        }

                        let diff_in_days = await Math.abs(
                            frappe.datetime.get_day_diff(posting_date, diff_calculation_date)
                        );
                        
                        let slab = null;
                        if (customer.custom_discount_detail?.length) {
                            slab = await customer.custom_discount_detail.find(dis =>
                                diff_in_days >= flt(dis.from_day) &&
                                diff_in_days <= flt(dis.to_day)
                            );
                        }

                        let discount_amt = await slab
                            ? flt(Math.round(inv.outstanding_amount)) * flt(Math.round(slab.discount)) / 100
                            : 0;
                        
                        let per = ((Math.round(discount_amt) / Math.round(inv.outstanding_amount)) * 100);

                        let tds = 0;
                        if(frm.doc.bill_wise_tds_calculation == 1)
                        {
                            tds = (inv.total * frm.doc.tds_rate)/100;
                        }

                        grid.df.data.push({
                            invoice: inv.name,
                            invoice_amt: Math.round(inv.rounded_total),
                            outstanding_amt: Math.round(inv.outstanding_amount),
                            credit_amt: Math.round(discount_amt) || 0,
                            debit_amt: 0,
                            tds_amt: Math.round(tds),
                            allocate_amt: 0,
                            days: diff_in_days,
                            percentage: Math.round(per)
                        });
                    }

                    grid.refresh();
                }
            }
        });
    });
}

function setButtonColor(frm)
{
    frm.fields_dict.accounts.grid.wrapper.on('click', '.grid-row', function(event) {
        $('[data-fieldname="add"].input-sm').css("background-color", "black");
        $('[data-fieldname="add"].input-sm').css("color", "white");
    });
}