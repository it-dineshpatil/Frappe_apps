// Copyright (c) 2025, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Salary JE Posting", {
    setup: function(frm){
        // ,".xls", ".xlsx"
        frm.get_field("attach").df.options = {
			restrictions: {
				allowed_file_types: [".csv"],
			},
		};
    },
    onload:function(frm){
        frappe.call({
            method:"get_series",
            doc:frm.doc,
            callback:function(r){
                frm.set_df_property("je_series","options",r.message)
            }
        })
        frm.set_query("employee_gl_account",function(){
            return{
                filters:{
                    "company":frm.doc.company
                }
            }
        })
    },
    generate_data:function(frm){
        frappe.call({
            method:"get_salary_from_excel",
            doc:frm.doc,
            callback:function(r){
                frm.refresh_fields("items")
            }
        })
    },
    refresh: function (frm) {
        frm.add_custom_button(__('Download Template'), function () {
            frappe.call({
                method: "download_csv_template",
                doc:frm.doc,
                callback: function (r) {
                    if (r.message) {
                        window.open(r.message);
                    }
                }
            });
        });
        frm.custom_buttons['Download Template'].removeClass('btn btn-default ellipsis')
        frm.custom_buttons['Download Template'].addClass('btn btn-primary')

       // #--------------- 30-05-2025 Rajeev Dev Filter Apply Account Type is Bank --------------- #
        frm.set_query('bank_account', function () {
            return {
                filters: {
                    account_type: 'Bank',
                }
            };
        });
        // #--------------- Rajeev Dev END --------------- #   
    }
});
