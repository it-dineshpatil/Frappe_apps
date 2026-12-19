frappe.provide('hns.df_session');
frappe.provide('hns.utils');

hns.df_session = class {
    constructor() {                
        let fy = $(`<button class="btn-reset dropdown-item" onclick="return hns.df_session.show_df_session_dialog_box(false)" style="width: auto;color: #e03636;font-weight: bold; ">${frappe.boot.page_company_info} ${" - "} ${frappe.boot.df_fiscal_year}</button>`)
        if (!frappe.is_mobile()){
            $('header.navbar > .container > .navbar-collapse > ul')
            .prepend(fy)
        }        
    }
}

hns.df_session.load = class {
    constructor() {
        this.def_fiscal_year();
        this.def_domain();  
        this.def_comp();
        this.show_tooltip();
        this.workspace_refresh();
        this.attachment_lock_on_sumbit();
        this.set_notification_icon();
        
    }

    set_notification_icon() {
        let notificationEl = document.querySelector(".navbar span.notifications-unseen");
        if (notificationEl) {
            // remove svg tag
            var notify_svg = document.querySelector(".navbar span.notifications-unseen svg");
            notificationEl.removeChild(notify_svg);
        
            // Create a new icon tag
            let faIcon = document.createElement("i");
            faIcon.classList.add("fa", "fa-bell-o", "bell"); // Adding the bell icon class and custom bell class
            notificationEl.appendChild(faIcon); // Append the new icon
        
            // console.log("Unseen notifications detected:", faIcon);
        }
    }

    def_fiscal_year()  {
        hns.utils.set_user_default_doc_name("Fiscal Year","custom_hns_fiscal","year_start_date","df_fiscal_year")
    }
    
    def_domain()  {
        hns.utils.set_user_default_doc_name("Hns Domain Master");
    }

    def_comp()  {
        hns.utils.set_user_default_doc_name("Company","custom_short_name","creation","page_company_info");
    }

    show_tooltip = async function (){
        const data = await frappe.xcall("frappe.core.doctype.session_default_settings.session_default_settings.get_session_default_values");       	
        let fields = JSON.parse(data);
        let msg_tooltip = ""
        fields.forEach(field => {               
            msg_tooltip = msg_tooltip + `${field.options}: ${field.default}\n`;
        });		
        frappe.defaults.set_user_default_local("hns_hdr_tooltip",msg_tooltip)
        $('header.navbar > .container > .navbar-collapse > ul > .dropdown-item').attr("title", __(frappe.defaults.get_user_default("hns_hdr_tooltip"))).tooltip({ delay: { show: 600, hide: 100 }, trigger: "hover" });
    }

    workspace_refresh = async function (){
        var min = parseFloat(frappe.boot["Global~Workspace Auto Refresh~Workspace_Auto_Refresh"])
        if (min>0){
            const interval = min * 60 * 1000;
            if  (cur_page.page.page.btn_primary[0].classList.value === "btn btn-primary btn-sm primary-action hide" || cur_page.page.page.btn_primary[0].classList.value === "btn btn-primary btn-sm hide primary-action"){
                if (frappe.pages.Workspaces.page.title) {
                    cur_page.page.page.wrapper.find(".layout-side-section").toggle();                                
                }
            }
            setInterval(() => {
                if  (cur_page.page.label === "Workspaces"){
                    if  (cur_page.page.page.btn_primary[0].classList.value === "btn btn-primary btn-sm primary-action hide" || cur_page.page.page.btn_primary[0].classList.value === "btn btn-primary btn-sm hide primary-action"){
                        if (frappe.pages.Workspaces.page.title) {
                            frappe.ui.toolbar.clear_cache()
                        }
                    }
                }
            }, interval);
        }
    }

    attachment_lock_on_sumbit = function(){
        if  (cur_frm){
            if  (cur_frm.doc.docstatus == 1){
                cur_frm.$wrapper.find('.attachment-row .remove-btn.cursor-pointer').css({'visibility':'hidden'})
            }
        }
    }

    show_goole_drive_storage(){
        let para = frappe.boot['Global~Check Google Drive Remaining Storage~Check Google Drive Remaining Storage']
        // console.log("line 28",para)
        let limit = 0
        if(para < 2){
            limit = 2
        }
        else{
            limit = para
        }
        
        let storage = frappe.boot["google_drive_storage"]

        if (storage) {
            let [value, unit] = storage.split(" ");
            value = parseFloat(value);

            if (value < limit) {
                let all_msgs = "";

                if(storage){
                    storage = `<span style="font-size:15px; color:#df0000;">${storage}</span>`;
                }

                all_msgs += "Google Drive Remaining Storage Is: " + storage;

                let custom_html = `
                <div class="banner form-message p-2 m-0"
                    style="position: relative; z-index: -1; border-radius: 0; background-color: var(--bg-blue); color:#f92222;">
                    <div class="container flex justify-between align-center mx-auto">
                        <marquee style = "width:1235px;">${all_msgs}</marquee>
                        <div class="close-message" style="cursor:pointer;padding-right: 50px;">
                            <svg class="icon icon-sm" aria-hidden="true">
                                <use href="#icon-close"></use>
                            </svg>
                        </div>
                    </div>
                </div>`;

                $(".sticky-top").append(custom_html);

                $(document).on("click", ".close-message", function() {  
                    $(this).closest(".banner").remove();
                });
            }
        }
    }
}

// method: "frappe.core.doctype.session_default_settings.session_default_settings.get_session_default_values",            
// callback: function (data) {
//     let fields = JSON.parse(data.message);
//     let msg_tooltip = ""
//     fields.forEach(field => {               
//         msg_tooltip = msg_tooltip + `${field.options}: ${field.default}\n`;
//     });		
//     frappe.defaults.set_user_default_local("hns_hdr_tooltip",msg_tooltip)
// }

// frappe.ui.toolbar.setup_session_defaults()

$(function () {       
    new hns.df_session.load();
    if  (!frappe.defaults.get_user_default("Fiscal Year") && frappe.boot.setup_complete){
		hns.df_session.show_df_session_dialog_box(true)
    }
    new hns.df_session();
});


hns.df_session.show_df_session_dialog_box = async function (hide=false,focus_fiscal=false){
    if  (!frappe.defaults.get_user_default("Fiscal Year") || hide ==false){
        await frappe.call({
            method: "frappe.core.doctype.session_default_settings.session_default_settings.get_session_default_values",
            callback: function (data) {
                let fields = JSON.parse(data.message);

                fields.forEach(field => {               

                    if (field.fieldname === 'company') {
                        field.default = frappe.defaults.get_user_default("Company");
                        field.reqd = 1;
                    } else if (field.fieldname === 'fiscal_year') {
                        field.default = frappe.defaults.get_user_default("Fiscal Year");
                        field.reqd = 1;
                    } else if (field.fieldname === 'hns_domain_master') {
                        field.default = frappe.defaults.get_user_default("Hns Domain Master");
                        field.reqd = 1;
                    }
                });

                // console.log(fields)
                let d = new frappe.ui.Dialog({
                    title: 'Session Defaults',
                    fields: fields,
                    size: 'small', // small, large, extra-large 
                    primary_action_label: 'Save',
                    primary_action(d) {
                        // d.forEach(field => {
                        //     console.log(field)
                        // });
                        if (d){
                            let msg_tooltip = ""                    
                            for (const property in d) {
                                msg_tooltip = msg_tooltip + `${property}: ${d[property]}\n`;
                            }
                            console.log(msg_tooltip)
                            // frappe.boot["hns_hdr_tooltip"] = msg_tooltip
                            frappe.defaults.set_user_default_local("hns_hdr_tooltip",msg_tooltip)
        
                            frappe.call({
                                method: "frappe.core.doctype.session_default_settings.session_default_settings.set_session_default_values",
                                args: {
                                    default_values: d,
                                },
                                callback: function (data) {
                                    if (data.message == "success") {                                
                                        frappe.show_alert({
                                            message: __("Session Defaults Saved"),
                                            indicator: "green",
                                        });
                                        frappe.ui.toolbar.clear_cache();
                                        frappe.defaults.set_user_default_local("hns_hdr_tooltip",msg_tooltip)
                                        d.hide();
                                    } else {
                                        frappe.show_alert({
                                            message: __("An error occurred while setting Session Defaults"),
                                            indicator: "red",
                                        });
                                    }
                                },                        
                            });
                        }
                                    
                    }
                });
                d.show();
                if  (hide == true){
                    setTimeout(function() {
                        // frappe.ui.toolbar.clear_cache();
                        d.hide()
                        // d.primary_action();
                    },500);
                }
                if (focus_fiscal){
                    setTimeout(function() {
                        d.fields_dict.fiscal_year.$input.focus()
                    },500);
                }
                document.addEventListener('keydown', function(e) {
                    if (e.key === "Escape") {
                        e.stopPropagation();
                    }
                }, true);
                d.header[0].children[1].children[1].classList.value = "btn btn-modal-close btn-link hide";
            }
        });
    }        
	
}

hns.utils.set_user_default_doc_name = async function(doctype,field="",order_field = "creation",boot_name=""){
    // let mfield = field;
    let mfield = ["name"];
    if (field){
        mfield.push(field)
    }
    let morder_field = order_field;
    if  (!frappe.defaults.get_user_default(doctype))
    {
        ///// 25-05-2026 : Nisha : Fiscal Year Not Set : Solve : Update code - Start
        await frappe.xcall("hns_common.utils.utils.get_hns_list", {
            "doctype": doctype,
            "fields": mfield,
            "order_by": morder_field + " desc"
        }).then((result) => {
            if (result && result.length > 0) {
                // console.log("Line no 216 : ", result);
                frappe.defaults.set_user_default_local(doctype, result[0]["name"]);

                const value = field ? result[0][field] : result[0].name;
                const key = boot_name || doctype;

                frappe.boot[key] = value || result[0].name;

                return true;
            }
        });
        ///// 25-05-2026 : Nisha : Fiscal Year Not Set : Solve : Update code - End
        
		// await frappe.xcall("hns_common.utils.utils.get_hns_list",{"doctype":doctype,"fields":mfield,"order_by":morder_field + " desc"}).then((result) => {
		// 	if (result){
        //         console.log("Line no 216 : ", result)
        //         if (result.length > 0) {
        //             frappe.defaults.set_user_default_local(doctype,result[0]["name"])
        //             if (result[0][mfield]){                    
        //                 if (boot_name){
        //                     frappe.boot[boot_name] = result[0][mfield]
        //                 }
        //                 else
        //                 {
        //                     frappe.boot[doctype] = result[0][mfield]
        //                 }
        //             }
        //             else
        //             {                    
        //                 if (boot_name){
        //                     frappe.boot[boot_name] = result[0].name
        //                 }
        //                 else
        //                 {
        //                     frappe.boot[doctype] = result[0].name  
        //                 }                    
        //             }                
        //             return true
        //         }
		// 	}	
		// });                
    }    
    
}