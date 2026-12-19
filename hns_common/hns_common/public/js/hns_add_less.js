const TRANSACTION_DOCTYPES = [
    "Delivery Note",    
    "Purchase Receipt",
    "Purchase Invoice",    
    "Sales Invoice",
    "Purchase Order",
    "Sales Order",
    "Quotation",
];

for (const doctype of TRANSACTION_DOCTYPES) {
    setup_addless_actions(doctype);
}

function setup_addless_actions(DocType)
{
    frappe.ui.form.on(DocType, {
        onload_post_render: function (frm) 
        {
            hns.master_search("item_code","custom_hns_add_less_detail", function () {
                return {
                    filters: {
                        "disabled": 0,
                        "custom_is_freight":1
                    }
                }
            });
        },
        refresh: function(frm)
        {
            frm.set_query("item_code", "custom_hns_add_less_detail",function(){
                return{
                    filters: {
                        disabled: 0,
                        custom_is_freight:1
                    }
                }
            });

            frappe.ui.form.off("Hns Add Less Detail","item_code");

            if(frm.fields_dict["custom_hns_add_less_detail"].grid.get_field('item_code')) 
            {
                frm.set_query("item_tax_template", "custom_hns_add_less_detail", function(doc, cdt, cdn) 
                {
                    var item = frappe.get_doc(cdt, cdn);
                    if(!item.item_code) 
                    {
                        return doc.company ? {filters: {company: doc.company}} : {};
                    } 
                    else 
                    {
                        let filters = {
                            'item_code': item.item_code,
                            'valid_from': ["<=", doc.transaction_date || doc.bill_date || doc.posting_date]
                        };

                        if (doc.tax_category)
                            filters['tax_category'] = doc.tax_category;

                        if (doc.company)
                            filters['company'] = doc.company;

                        return {
                            query: "erpnext.controllers.queries.get_tax_template",
                            filters: filters
                        }
                    }
                });
            }
        },
        validate: function(frm)
        {
            if(frm.doc.custom_hns_add_less_detail)
            {
                for(let i=0; i<frm.doc.custom_hns_add_less_detail.length; i++)
                {
                    const child = frm.doc.custom_hns_add_less_detail[i];
                    // if(!child.item_tax_template)
                    // {
                        // console.log(child.item_code);
                        // console.log(frm.doc.tax_category);

                        let tax_temps = [];
                        if(frm.doc.items.length > 0)
                        {
                            let all_tax_temp = frm.doc.items.map(item => item.item_tax_template);
                            tax_temps = [...new Set(all_tax_temp)];
                            // console.log(tax_temps);
                        }
                        // console.log(tax_temps);
                        frappe.call({
                            method: 'hns_common.custom_gst_hsn_code.get_item_tax_template',
                            args:{
                                'company':frm.doc.company,
                                'item_code':child.item_code,
                                'tax_category':frm.doc.tax_category,
                                "taxes":tax_temps
                            },
                            callback: function (r) {
                                if(r.message){
                                    child.item_tax_template = r.message;
                                    frm.refresh_fields("custom_hns_add_less_detail");
                                }
                            }
                        });                       
                    // }
                }
            }
        },
        before_save: async function(frm)
        {
            if(frm.doc.custom_hns_add_less_detail.length > 0)
            {
                const total_qty = (await Promise.all(frm.doc.items.filter(d => d.item_code).map(d =>
                        frappe.db.get_value('Item', d.item_code, 'custom_is_freight').then(r => 
                            r.message.custom_is_freight == 0 ? d.qty : 0
                        )
                    ))).reduce((a, b) => a + b, 0);

                $.each(frm.doc.custom_hns_add_less_detail, function(i, d){
                    if(d.base == "Total Quantity")
                    {
                        frappe.model.set_value(d.doctype, d.name, "amount", (d.rate * total_qty));
                    }
                    else if(d.base == "Total Amount")
                    {
                        frappe.model.set_value(d.doctype, d.name, "amount", (frm.doc.total *((d.rate)/100)));
                    }
                    else if(d.base == "Lumpsum")
                    {
                        frappe.model.set_value(d.doctype, d.name, "amount", d.rate);
                    }
                    else if(d.base == "Quantity Base")
                    {
                        frappe.model.set_value(d.doctype, d.name, "amount", (d.qty * d.rate));
                    }
                });
                frm.refresh_field("custom_hns_add_less_detail");
            }

            frm.doc.custom_hns_add_less_detail.forEach(row => {
                delete row.stock_qty;
                delete row.stock_uom;
            });
            frm.refresh_field("custom_hns_add_less_detail");

            if(frm.doc.custom_hns_add_less_detail)
            {
                let actual_items = frm.doc.items;
                let ac_item_IDs = new Set(actual_items.map(item => item.item_code));

                for(let i=0; i<frm.doc.custom_hns_add_less_detail.length; i++)
                {
                    const child = frm.doc.custom_hns_add_less_detail[i];

                    if (!ac_item_IDs.has(child.item_code))
                    {
                        let income_account = null;
                    
                        let new_row = frm.add_child('items', {});
                        if (frm.doctype==='Sales Invoice' && child.item_code) {

                            frappe.call({
                                method: 'hns_common.custom_gst_hsn_code.get_item_income_account',
                                args:{
                                    'company':frm.doc.company,
                                    'item_code':child.item_code
                                },
                                callback: function (r) {
                                    if(r.message){
                                        income_account = r.message;
                                        frappe.model.set_value(new_row.doctype, new_row.name, 'income_account', income_account);
                                    }
                                }
                            });
                        }

                        let finalAmount;
                        if(child.is_rounded === 1)
                        {
                            finalAmount = Math.round(Math.abs(child.amount));
                        }
                        else
                        {
                            finalAmount = flt(Math.abs(child.amount), precision(frm.doc.items.amount));
                        }
                        // console.log("Line no 139 : ",finalAmount);
                        
                        // frm.doc.is_return == 0 ? finalAmount : finalAmount * -1
                        new_row.item_code = child.item_code;
                        new_row.item_name = child.item_name;
                        new_row.uom = child.uom;
                        new_row.stock_uom = child.uom;
                        new_row.conversion_factor = 1
                        new_row.qty = new_row.stock_qty = frm.doc.is_return == 1 ? -1 : 1;
                        new_row.price_list_rate = finalAmount;
                        new_row.base_price_list_rate = finalAmount;
                        new_row.rate = finalAmount;
                        new_row.base_rate = finalAmount;
                        new_row.net_rate = finalAmount;
                        new_row.item_tax_template = child.item_tax_template;       
                        setTimeout(() => {
                            let amount = finalAmount;

                            if ("is_return" in frm.doc && frm.doc.is_return == 1) {
                                amount = -finalAmount;
                                new_row.qty = new_row.stock_qty = -1;
                            }

                            new_row.amount = new_row.base_amount = amount;
                            // new_row.amount = new_row.base_amount = frm.doc.is_return == 0 ? finalAmount : finalAmount * -1;
                            frm.refresh_fields("items");
                        },500);                                        
                        
                        // console.log(frm.doc.items);
                        ac_item_IDs = new Set(actual_items.map(item => item.item_code));
                    }
                    else
                    {
                        let ExistingItem = actual_items.find(item => item.item_code === child.item_code);
                        let final_amount = 0;
                        frm.doc.custom_hns_add_less_detail.forEach(function(i) {
                            if(child.item_code == i.item_code)
                            {
                                final_amount = final_amount + i.amount;
                            }
                        });
                        
                        let finalQty;
                        if(child.is_rounded == 1)
                        {
                            finalQty = Math.round(Math.abs(final_amount));
                        }
                        else
                        {
                            finalQty = flt(Math.abs(final_amount), precision(frm.doc.items.amount));
                        }

                        var finalAmount = finalQty;
                        if(frm.doc.is_return == 1)
                        {
                            finalAmount = finalQty * -1
                        }
                        
                        frappe.model.set_value(ExistingItem.doctype, ExistingItem.name, 'qty', frm.doc.is_return == 1 ? -1 : 1);
                        frappe.model.set_value(ExistingItem.doctype, ExistingItem.name, 'price_list_rate', finalQty);
                        frappe.model.set_value(ExistingItem.doctype, ExistingItem.name, 'base_price_list_rate', finalQty);
                        frappe.model.set_value(ExistingItem.doctype, ExistingItem.name, 'margin_type', "");
                        frappe.model.set_value(ExistingItem.doctype, ExistingItem.name, 'margin_rate_or_amount', 0);
                        frappe.model.set_value(ExistingItem.doctype, ExistingItem.name, 'discount_percentage', 0);
                        frappe.model.set_value(ExistingItem.doctype, ExistingItem.name, 'discount_amount', 0);
                        frappe.model.set_value(ExistingItem.doctype, ExistingItem.name, 'rate', finalQty);
                        frappe.model.set_value(ExistingItem.doctype, ExistingItem.name, 'base_rate', finalQty);
                        frappe.model.set_value(ExistingItem.doctype, ExistingItem.name, 'net_rate', finalQty);
                        frappe.model.set_value(ExistingItem.doctype, ExistingItem.name, 'item_tax_template', child.item_tax_template);
                        setTimeout(() => {
                            ExistingItem.amount = finalAmount;
                            ExistingItem.base_amount = finalAmount;
                            frm.refresh_fields("items");
                            // frappe.model.set_value(ExistingItem.doctype, ExistingItem.name, 'amount', finalAmount);
                            // frappe.model.set_value(ExistingItem.doctype, ExistingItem.name, 'base_amount', finalAmount);
                        }, 500);
                        // frm.refresh_fields("items");
                    }
                }
            }
        }
    });

    frappe.ui.form.on('Hns Add Less Detail', {
        item_code: function(frm,cdt,cdn)
        {
            let child = locals[cdt][cdn];
            if(child.item_code && frm.doc.tax_category)
            {
                let tax_temps = [];
                if(frm.doc.items.length > 0)
                {
                    let all_tax_temp = frm.doc.items.map(item => item.item_tax_template);
                    tax_temps = [...new Set(all_tax_temp)];
                }
                frappe.call({
                    method: 'hns_common.custom_gst_hsn_code.get_item_tax_template',
                    args:{
                        'company':frm.doc.company,
                        'item_code':child.item_code,
                        'tax_category':frm.doc.tax_category,
                        "taxes":tax_temps
                    },
                    callback: function (r) {
                        // console.log(r.message);
                        if(r.message)
                        {
                            child.item_tax_template = r.message;
                            frm.refresh_fields("custom_hns_add_less_detail");
                        }
                    }
                });
            }
            delete child.stock_qty;
            delete child.stock_uom;

            if(frm.doc.is_return == 1)
            {
                frappe.model.set_value(child.doctype,child.name,"qty",-1);
            }
            else
            {
                frappe.model.set_value(child.doctype,child.name,"qty",1);
            }
            frm.refresh_field("custom_hns_add_less_detail");
        },
        rate: async function(frm,cdt,cdn)
        {
            let child = locals[cdt][cdn];
            final_amt = await Amount_Calculation(frm,child.rate,child.base,child.add_discount,child.qty);
            if(child.is_rounded === 1)
            {
                let finalAmount = parseFloat(final_amt).toFixed(2);
                child.amount = finalAmount;
            }
            else
            {
                child.amount = final_amt;
            }
            // console.log("Line no 313 : ", child.amount)
            frm.refresh_fields("custom_hns_add_less_detail");
        },
        base: function(frm,cdt,cdn)
        {
            let child = locals[cdt][cdn];
            final_amt = Amount_Calculation(frm,child.rate,child.base,child.add_discount,child.qty);
            if(child.is_rounded === 1)
            {
                let finalAmount = parseFloat(final_amt).toFixed(2);
                child.amount = finalAmount;
            }
            else
            {
                child.amount = final_amt;
            }
            frm.refresh_fields("custom_hns_add_less_detail");
        },
        qty: function(frm,cdt,cdn)
        {
            let child = locals[cdt][cdn];
            final_amt = Amount_Calculation(frm,child.rate,child.base,child.add_discount,child.qty);
            if(child.is_rounded === 1)
            {
                let finalAmount = parseFloat(final_amt).toFixed(2);
                child.amount = finalAmount;
            }
            else
            {
                child.amount = final_amt;
            }
            frm.refresh_fields("custom_hns_add_less_detail");
        },
        custom_hns_add_less_detail_add:function(frm,cdt,cdn)
        {
            let child = locals[cdt][cdn];
            let child_table_field = frm.fields_dict['custom_hns_add_less_detail'];
            let last_row_index = child_table_field.grid.grid_rows.length - 1;

            if(frm.doc.is_return == 1)
            {
                frappe.model.set_value(child.doctype,child.name,"qty",-1);
                frm.refresh_field("custom_hns_add_less_detail");
            }
            else
            {
                frappe.model.set_value(child.doctype,child.name,"qty",1);
                frm.refresh_field("custom_hns_add_less_detail");
            }

            if(frm.doc.custom_hns_add_less_detail.length == 1 && frm.doc.additional_discount_percentage)
            {
                frappe.model.set_value(child.doctype,child.name,"add_discount",frm.doc.additional_discount_percentage);
                frm.refresh_field("custom_hns_add_less_detail");
            }
            else if(frm.doc.custom_hns_add_less_detail.length == 1 && !frm.doc.additional_discount_percentage)
            {
                frappe.model.set_value(child.doctype,child.name,"add_discount",0);
                frm.refresh_field("custom_hns_add_less_detail");
            }
            else{
                let discount = child_table_field.doc.custom_hns_add_less_detail[last_row_index-1].add_discount;
                frappe.model.set_value(child.doctype,child.name,"add_discount",discount);
                frm.refresh_field("custom_hns_add_less_detail");
            }
        },
        is_rounded: function(frm, cdt, cdn)
        {
            var child = locals[cdt][cdn];
            if(child.is_rounded === 1 && child.amount)
            {
                let finalAmount = parseFloat(child.amount).toFixed(2);
                frappe.model.set_value(child.doctype,child.name,"amount",finalAmount);
                frm.refresh_fields("custom_hns_add_less_detail");
            }
        }
    });
}

async function Amount_Calculation(frm,rate,base,add_discount,qty) {
    let calculated_amt = 0;
    let calculation_field = calculated_amt;
    if(rate)
    {
        if(base == 'Total Quantity')
        {
            if(frm.doc.total_qty)
            {
                const total_qty = (await Promise.all(frm.doc.items.filter(d => d.item_code).map(d =>
                        frappe.db.get_value('Item', d.item_code, 'custom_is_freight').then(r => 
                            r.message.custom_is_freight == 0 ? d.qty : 0
                        )
                    ))).reduce((a, b) => a + b, 0);

                calculation_field = total_qty;
                calculated_amt = calculation_field * rate;
            }
        }
        else if(base == 'Total Amount')
        {
            if(frm.doc.total)
            {
                calculation_field = frm.doc.total;
                calculated_amt = calculation_field * ((rate)/100);
            }
        }
        else if(base == 'Lumpsum')
        {
            calculated_amt = rate;
        }
        else if(base == 'Quantity Base')
        {
            calculated_amt = (rate * qty);
        }
    }
    else
    {
        calculated_amt = calculated_amt*qty;
    }
    return calculated_amt
}