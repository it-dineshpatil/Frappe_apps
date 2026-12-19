frappe.provide("hns_common.utils");

set_tax_category("Customer");
dynamic_info("Customer");

frappe.ui.form.on('Customer', {
    onload:function(frm)
    {
        frm.set_query("custom_hns_party_group",function(){
            return{
                filters: {
					disable: 0,
                    is_customer: 1
				}
            }            
        });

        frm.set_query("custom_hns_market_segment",function(){
            return{
                filters: {
					disable: 0
				}
            }            
        });

        frm.set_query("custom_hns_party_since",function(){
            return{
                filters: {
					disable: 0
				}
            }            
        });

        frm.set_query("custom_hns_activity_status",function(){
            return{
                filters: {
					disable: 0
				}
            }            
        });

        frm.set_query("custom_hns_industry",function(){
            return{
                filters: {
					disable: 0
				}
            }            
        });

        frm.set_query("custom_hns_priority_rating",function(){
            return{
                filters: {
					disable: 0
				}
            }            
        });

        frm.set_query("custom_hns_party_size",function(){
            return{
                filters: {
					disable: 0
				}
            }            
        });

        frm.set_query("custom_hns_account_size",function(){
            return{
                filters: {
					disable: 0
				}
            }            
        });
    },
    customer_name: function(frm)
	{
	    if(frm.is_new())
	    {
	        var regex = /[\'\"]/;
            if (regex.test(frm.doc.customer_name)) {
                frm.set_value("customer_name","");
                frm.refresh_field("customer_name");
                frappe.throw(__("Please enter valid name single and double quoat not allow."));
                return;
            }
	    }
	}
});

frappe.ui.form.on('Customer Discount Detail', {
	custom_discount_detail_add: function(frm, cdt, cdn)
    {
        var child = locals[cdt][cdn];
        var child_table_field = frm.fields_dict['custom_discount_detail'];
        var last_row_index = child_table_field.grid.grid_rows.length - 1;

        if(frm.doc.custom_discount_detail.length == 1)
        {
            frappe.model.set_value(child.doctype,child.name,"from_day",0);
            frm.refresh_fields("custom_discount_detail");
        }
        else
        {
            let to_day = parseInt(child_table_field.doc.custom_discount_detail[last_row_index-1].to_day) + 1;
            frappe.model.set_value(child.doctype,child.name,"from_day",to_day);
            frm.refresh_fields("custom_discount_detail");
        }
    }
});