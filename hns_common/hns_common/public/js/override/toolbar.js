frappe.provide("hns");

$.extend(hns, {
    apply_site_controller: async function (url=frappe.urllib.get_base_url()) {
        await frappe.call({
            method: "hns_common.hns_common.doctype.hns_site_controller.hns_site_controller.get_client_details_list",
            args: {
                site_url: url
            },
            callback: function(r) {
                if(r.message.message.length) {
                    let all_msgs = "";
                    r.message.message.forEach(function(i) {
                        let msg = i.current_message;
                        let color = i.color;

                        frappe.boot["site_action_mode"] = "";
                        if (i.action_mode === "Block") {
                            frappe.boot["site_action_mode"] = i.action_mode
                            frappe.boot["site_action_msg"] = `<span style="font-weight:bold; font-size:15px; color: red;">${i.current_message}</span>`
                        }
                        
                        if(msg != null){
                            if (color === "red") {
                                msg = `<span style="font-weight:bold; font-size:15px; color: red;">${msg}</span>`;
                            }
                            else if(color === "blue"){
                                msg = `<span style="font-weight:bold; font-size:15px; color: blue;">${msg}</span>`;
                            }
                            else{
                                msg = `<span style="font-weight:bold; font-size:15px; color:#cf690e;">${msg}</span>`;
                            }
                            all_msgs += msg + "<br>";

                            if(all_msgs){
                                let custom_html = `
                                    <div class="banner form-message p-2 m-0"
                                        style="position: relative; z-index: -1; border-radius: 0; background-color: var(--bg-blue);">
                                        <div class="container flex justify-between align-center mx-auto">
                                            <marquee style = "width:1235px;">${all_msgs}</marquee>
                                            <div class="close-message" style="cursor:pointer;padding-right: 50px;">
                                                <svg class="icon icon-sm" aria-hidden="true">
                                                    <use href="#icon-close"></use>
                                                </svg>
                                            </div>
                                        </div>
                                    </div>`;

                                $(".sticky-top .banner").remove();

                                $(".sticky-top").append(custom_html);
                                
                                $(document).on("click", ".close-message", function() {  
                                    $(this).closest(".banner").remove();
                                });
                            }
                        }
                    })
                }
            }
        });
    }

});

// frappe.ui.toolbar.Toolbar = class toolbar_ar extends frappe.ui.toolbar.Toolbar {
// 	startup() {
// 		super.startup();
//         hns.apply_site_controller();
// 	}
// }