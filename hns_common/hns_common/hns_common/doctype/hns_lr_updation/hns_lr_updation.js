// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

this.default_print_format = "";			
today=frappe.datetime.get_today();
frappe.ui.form.on("Hns Lr Updation", {
    
	onload(frm){        
        clear_fields(frm)
     }
    ,after_save(frm){
        clear_fields(frm)
    }
    ,refresh(frm) {
        frm.set_df_property('items','cannot_add_rows', true);
        frm.set_query("transporter","items",function(){
            return{
                filters:{
                    "is_transporter":1
                }
            }
        })
        frm.add_custom_button(__("Print"), function () {
            // if (frm.is_dirty()) frappe.throw(__("Please save before proceeding."));   
            const print_settings = frappe.model.get_doc(":Print Settings", "Print Settings");            
            const letterheads = get_letterhead_options();            
            let doctype="Sales Invoice"
            let d = new frappe.ui.Dialog({
            title: 'Print',
            fields: [
                {
					fieldtype: "Select",
					label: __("Letter Head"),
					fieldname: "letter_sel",
					options: letterheads,
					default: letterheads[0],
				},
                {
				fieldtype: "Link",
                    fieldname: "print_format",
                    options: "Print Format",
                    label: __("Print Format"),
                    get_query: () => {
                        return { filters: { doc_type: doctype } };
                    }                                      
                },
                {
					fieldtype: "Select",
					label: __("Page Size"),
					fieldname: "page_size",
					options: frappe.meta.get_print_sizes(),
					default: print_settings.pdf_page_size,
				},

            ],
            size: 'small', // small, large, extra-large 
            primary_action_label: 'Print',
            primary_action(v) {                         
                let inv_list=[]
                for(let i=0;i<frm.doc.items.length;i++){
                    if (frm.doc.lr_updated && frm.doc.bulk_print){
                        inv_list.push(frm.doc.items[i].bill_no); // all rows -- for krupali 
                    }else if(frm.doc.items[i].is_edit){                    
                        inv_list.push(frm.doc.items[i].bill_no)
                    }
                }
                let inv_name= inv_list
                
                const json_string =JSON.stringify(inv_name);
                // console.log("line 69",json_string)
                let print_format= d.get_value("print_format")
                // console.log("line 71",print_format)
                let with_letterhead= 1                
                let letterhead=d.get_value("letter_sel")
                // console.log("line 72",letterhead)
                let pdf_options;           
                pdf_options = JSON.stringify({ "page-size": d.get_value("page_size") });
                // console.log("line 75",pdf_options)
                const w = window.open(
                    "/api/method/frappe.utils.print_format.download_multi_pdf?" +
                        "doctype=" +
                        encodeURIComponent(doctype) +
                        "&name=" +
                        encodeURIComponent(json_string) +
                        "&format=" +
                        encodeURIComponent(print_format) +
                        "&no_letterhead=" +
                        (with_letterhead ? "0" : "1") +
                        "&letterhead=" +
                        encodeURIComponent(letterhead) +
                        "&options=" +
                        encodeURIComponent(pdf_options)
                );

                if (!w) {
                    frappe.msgprint(__("Please enable pop-ups"));
                } 
                d.hide();
            }
        });	
        d.show(); 	
        })
        frm.custom_buttons['Print'].removeClass('btn btn-default ellipsis')
        frm.custom_buttons['Print'].addClass('btn btn-primary')
        // frm.fields_dict.generate_grey_inward.$input.removeClass("btn btn-xs btn-default");
        // frm.fields_dict.generate_grey_inward.$input.addClass("btn btn-primary");
        // .css({
		// 	'background-color':'#3498DB','color':'white',
		// });
	},
    
    btnok: function(frm) {
        const grid = frm.fields_dict['items'].grid;

        // function enableFilters() {
        //     setTimeout(() => {
        //         if (grid) {
        //             grid.show_filter = true;
        //             grid.setup_filter();
        //             $('.grid-heading-row.with-filter').show();
        //         }
        //     }, 300);
        // }

        if (frm.doc.lr_pending || frm.doc.lr_updated) {
            grid.toggle_display('lr_no', 1);
            grid.toggle_display('lr_date', 1);
            grid.toggle_display('no_of_parcel', 0);
            grid.reset_grid();
        } else if (frm.doc.update_transport) {
            grid.toggle_display('no_of_parcel', 1);
            grid.toggle_display('transporter', 1);
            grid.toggle_display('lr_no', 0);
            grid.toggle_display('lr_date', 0);
            grid.reset_grid();
        }

        if (frm.doc.lr_pending || frm.doc.update_transport || frm.doc.lr_updated) {
            // frm.set_value("items", []);            
            frappe.model.clear_table(frm.doc, 'items');

            frappe.call({
                method: "get_data",
                doc: frm.doc,
                callback: function(r) {
                    frm.refresh_field("items");
                    // enableFilters(); 
                }
            });
        } else {
            frappe.msgprint("Select Atleast one Mode");
        }

        if (frm.fields_dict['bill_no'] && frm.fields_dict['bill_no'].grid) {
            frm.fields_dict['bill_no'].grid.datatable.options.inlineFilters = true;
            frm.fields_dict['bill_no'].grid.refresh();
        }
    }

    ,lr_pending:function(frm){
        if (frm.doc.lr_pending==1){
            frm.set_value("update_transport",0)
            frm.set_df_property("update_transport","read_only",1)
            frm.set_value("lr_updated",0)
            frm.set_df_property("lr_updated","read_only",1)            
        }
        else{            
            frm.set_df_property("update_transport","read_only",0)        
            frm.set_df_property("lr_updated","read_only",0)

        }
        
    }
    ,update_transport:function(frm){
        if (frm.doc.update_transport==1){
            frm.set_value("lr_pending",0)
            frm.set_df_property("lr_pending","read_only",1)
            frm.set_value("lr_updated",0)
            frm.set_df_property("lr_updated","read_only",1)
        }
        else{            
            frm.set_df_property("lr_pending","read_only",0)        
            frm.set_df_property("lr_updated","read_only",0)
        }
    }
    ,lr_updated:function(frm){
        if (frm.doc.lr_updated==1){
            frm.set_value("lr_pending",0)
            frm.set_df_property("lr_pending","read_only",1)
            frm.set_value("update_transport",0)
            frm.set_df_property("update_transport","read_only",1)
        }
        else{            
            frm.set_df_property("lr_pending","read_only",0)        
            frm.set_df_property("update_transport","read_only",0)
        }
    }

});
frappe.ui.form.on("Hns Lr Updation Details",{
    lr_no:function(frm,cdt,cdn){
        set_is_edit(frm,cdt,cdn)
    }
    ,lr_date:function(frm,cdt,cdn){
        set_is_edit(frm,cdt,cdn)
    }
    ,transporter:function(frm,cdt,cdn){
        set_is_edit(frm,cdt,cdn)       
    }
    ,no_of_parcel:function(frm,cdt,cdn){
        set_is_edit(frm,cdt,cdn)     
    }
    ,weight:function(frm,cdt,cdn){
        set_is_edit(frm,cdt,cdn)     
    }
    ,freight:function(frm,cdt,cdn){
        set_is_edit(frm,cdt,cdn)     
    }
    ,actual_weight:function(frm,cdt,cdn){
        set_is_edit(frm,cdt,cdn)     
    }
});


// 21-04-2025 Rajeev Dev For Down Arrow Key In LR No
 
let isFocusing = false;  // Flag to prevent multiple focus actions

$(document).off('keydown', '.grid-row [data-fieldname="lr_no"]').on('keydown', '.grid-row [data-fieldname="lr_no"]', function(e) {
    if (e.which === 40) {  // Check if Down Arrow key is pressed
        e.preventDefault();
        
        // Check if a focus operation is already in progress
        if (isFocusing) {
            return;  // Exit if focusing is in progress
        }
        isFocusing = true;  // Set the flag to true

        var $field = $(this);
        var taka_detail = $field.val();

        // If the input has a value, trigger the change event
        if (taka_detail) {
            // Trigger 'change' event manually
            $field.trigger('change');
        }

        // Move to the next row
        var $currentRow = $field.closest('.grid-row');
        var $nextRow = $currentRow.next('.grid-row');

        // Focus on the next row's input if it exists
        if ($nextRow.length > 0) {
            var $nextTakaDetailField = $nextRow.find('[data-fieldname="lr_no"]');
            $nextTakaDetailField.attr('tabindex', '1');

            // Focus on the next input field
            $nextTakaDetailField.focus();
            $nextTakaDetailField.click();
        }

        // Reset the focusing flag after a short delay
        setTimeout(() => {
            isFocusing = false;  // Allow focus operation again
        }, 10);  // Adjust the delay as necessary
    }
});



function get_letterhead_options() {
    const letterhead_options = [__("No Letterhead")];
    frappe.call({
        method: "frappe.client.get_list",
        args: {
            doctype: "Letter Head",
            fields: ["name", "is_default"],
            filters: { disabled: 0 },
            limit_page_length: 0,
        },
        async: false,
        callback(r) {
            if (r.message) {
                r.message.forEach((letterhead) => {
                    if (letterhead.is_default) {
                        letterhead_options.unshift(letterhead.name);
                    } else {
                        letterhead_options.push(letterhead.name);
                    }
                });
            }
        },
    });
    return letterhead_options;
}
function clear_fields(frm){
    frm.set_value("from_date",frappe.datetime.month_start(today))        
    frm.set_value("to_date",today)
    frm.set_value("customer","")
    frm.set_value("items","")
}
function set_is_edit(frm,cdt,cdn){
    let child=locals[cdt][cdn]
    child.is_edit=1
    frm.refresh_fields("items")
}