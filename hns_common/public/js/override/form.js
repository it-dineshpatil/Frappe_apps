
class Hns_Form extends frappe.ui.form.Form {  
    // refresh() {
    //     super.refresh();
    //     hns.shorthand(cur_frm);
    // }
    setup() {
        super.setup();
        // frappe.flags.hns_default_print_format = "";
        hns.shorthand(cur_frm);
        frappe.ui.keys.add_shortcut({
			shortcut: "shift+F8",
			action: () => hns.shorthand(cur_frm),
			description: __("Expand shorthand code."),
            page: this.page,
			// ignore_inputs: true,
		});

        frappe.ui.keys.add_shortcut({
			shortcut: "shift+F7",
			action: () => hns.shorthand(cur_frm),
			description: __("Open calculator."),
            page: this.page,
			// ignore_inputs: true,
		});

        cur_frm.doc.hns_default_print_format = "";
        frappe.ui.keys.add_shortcut({
			shortcut: "shift+ctrl+p",
			action: () => hns.show_parameter_dialog(cur_frm.doctype),
			page: this.page,
			description: __("Show Parameter Dialog"),
			ignore_inputs: true,
		});
        frappe.boot.hns_apply_link = true;
        
    }   
    onload_post_render(){
        super.onload_post_render();        
        if (cur_frm.doc.doctype == "Payment Reconciliation"){
            frappe.boot["Doctype~Fiscal Year~from_to_date_validate_check"] = false
        }
        else{
            frappe.boot["Doctype~Fiscal Year~from_to_date_validate_check"] = frappe.boot["Default~from_to_date_validate_check"]
        }

        if (frappe.boot["Global~scan_enabled~scan_enabled"] && frappe.boot["Global~scan_enabled~scan_enabled"].toLowerCase() == "false"){
            Object.values(cur_frm.fields_dict).forEach(field => {
                const df = field.df;

                // identify scan fields
                if (df.fieldtype !== "Data") return;
                if (df.options !== "Barcode") return;
                if (!field.$input) return;

                // // block manual typing
                // field.$input
                //     .attr("readonly", true)
                //     .css("cursor", "pointer");

                // // fully block keyboard & paste
                // field.$input.on("keydown paste", e => e.preventDefault());

                field.$input.attr("inputmode", "none");
            
                let lastTime = 0;

                field.$input.off("keydown.scan").on("keydown.scan", function (e) {
                    const now = Date.now();
                    const gap = now - lastTime;
                    lastTime = now;

                    // always allow scanner suffix keys
                    if (e.key === "Enter" || e.key === "Tab") return;

                    // block human typing
                    if (gap > 90) {
                        e.preventDefault();
                        return false;
                    }
                });

                // block paste completely
                field.$input.off("paste.scan").on("paste.scan", e => {
                    e.preventDefault();
                });
            });
        }

        // let mText_Transform = frappe.boot["Global~Apply Text Transform in Form~Text Transform"]?.toLowerCase()
        // let mApply_Transform_Doctype = frappe.boot["Global~Apply Text Transform in Form~Apply Doctype"]
        // let mApply_Doctype = [];
        // if (mApply_Transform_Doctype) {
        //     mApply_Doctype = mApply_Transform_Doctype.split(",")
        // }
        // if (mText_Transform && mApply_Doctype && mText_Transform.toString().length > 0 && mApply_Doctype.length > 0)  {
        //     if (mApply_Doctype.includes(this.doctype)){
        //         if (["uppercase","lowercase","capitalize"].includes(mText_Transform)){
        //             $("form>.frappe-control input").css("text-transform", mText_Transform);
        //             $("form>.frappe-control textarea").css("text-transform", mText_Transform);
        //         }    
        //     }
        // }
        //    or_filters: [
        //         ['allow_user_list', 'like', '%' + frappe.session.user + '%'],
        //         ['allow_user_list', 'is', 'not set']
        //     ]
        if (frappe.boot["hns_ui_template_list"] && frappe.boot["hns_ui_template_list"].includes(cur_frm.doctype)){
            if (cur_frm.fields_dict["custom_ui_template"]._label){                
                cur_frm.set_query("custom_ui_template", function () {
                    return {
                        query: "hns_common.hns_common.doctype.hns_ui_template_masters.hns_ui_template_masters.get_ui_template_filter",
                        filters: {
                            reference_doctype: cur_frm.doctype
                        }
                    };
                });
            }
        } 
        if (frappe.boot["hns_layout_list"] && frappe.boot["hns_layout_list"].includes(cur_frm.doc.doctype)){
            hns.hns_layout_print(cur_frm)
        } 

        hns.apply_master_search();
        
        // let apply_doctype = frappe.boot['Global~Apply Text Transform in Form~Apply Doctype']
        //     ?.split(',')
        //     .map(d => d.trim());

        // apply_doctype?.forEach(dt => {
        //     if (dt === cur_frm.doctype) {
        //         apply_text_transform(cur_frm);
        //     }
        // });
        
        // frappe.call({
        //     method: "hns_common.hns_common.doctype.hns_site_controller.hns_site_controller.get_client_details_list",
        //     args: {
        //         site_url: frappe.urllib.get_base_url()
        //     },
        //     callback: function(r) {
        //         if (r.message && Array.isArray(r.message.message)) {
        //             let details = r.message.message[0]; 
        //             let massage = details.current_message

        //             if(massage != null){
        //                 if (details.color === "red") {
        //                     massage = `<div style="font-weight:bold; font-size:15px; color: red;">${massage}</div>`;
        //                 }
        //                 else if(details.color === "blue"){
        //                    massage = `<div style="font-weight:bold; font-size:15px; color: blue;">${massage}</div>`;
        //                 }
        //                 else{
        //                     massage = `<div style="font-weight:bold; font-size:15px; color:#cf690e;">${massage}</div>`;
        //                 }
        //                 frappe.msgprint({ indicator: details.color,message: massage});
        //             }
        //         }
        //     }
        // });

        
    }

    
    btn_hns(btn_name) {
        if (btn_name){
            if (cur_frm.custom_buttons[btn_name]){
                cur_frm.custom_buttons[btn_name].addClass("btn-hns")
            }
            else{
                if (cur_frm.fields_dict[btn_name]){
                    cur_frm.fields_dict[btn_name].$input.addClass("btn-hns")
                }
            }
        }
        return true
    }
    

    text_transform_hns(field,mtext_transform,input_tag=""){
        if (["uppercase","lowercase","capitalize"].includes(mtext_transform)){
            if (input_tag.length == 0){
                cur_frm.fields_dict[field].$wrapper.find("input").css("text-transform", mtext_transform);
                cur_frm.fields_dict[field].$wrapper.find("textarea").css("text-transform", mtext_transform);
            }
            else{
                cur_frm.fields_dict[field].$wrapper.find(input_tag).css("text-transform", mtext_transform);                
            }
        }
    }

    print_format_pdf_save(print_format="",letter_head=""){
        frappe.model.with_doctype(cur_frm.doc.doctype, () => {
            let meta = frappe.get_meta(cur_frm.doc.doctype);            
            frappe.call({            
                method: "hns_common.utils.utils.print_format_attach_on_save",
                args: {
                    doctype:cur_frm.doc.doctype,
                    docname:cur_frm.doc.name,
                    print_format:print_format || meta.default_print_format,
                    letter_head:letter_head
                },
                freeze: true,
                async: true,
                callback: function(r) {
                    if(r.message) {
                        // frappe.msgprint(__('Message'));
                    }
                }
            });
        });
      
    }
}

frappe.ui.form.Form = Hns_Form;

