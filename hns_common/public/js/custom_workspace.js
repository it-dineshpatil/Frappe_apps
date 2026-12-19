
frappe.ui.form.on("Workspace", {	
    onload:function(frm){
        setup_pages()
    },
    
    refresh: function(frm)
    {
        let indicator_colors = [
			"green",
			"cyan",
			"blue",
			"orange",
			"yellow",
			"gray",
			"grey",
			"red",
			"pink",
			"darkgrey",
			"purple",
			"light-blue",
		];       
        
        
        frm.add_custom_button(__('Clone'), () => {
            let reqd = 0
            // if(frm.doc.public){
            //     reqd = 1
            // }
            let parent_pages = "\n"+frm.doc.title;            
            let d = new frappe.ui.Dialog({
                title: 'Clone Workspace',
                fields: [
                    {
                        label: __("Title"),
                        fieldtype: "Data",
                        fieldname: "title",
                        reqd: 1,
                    },
                    {
                        label: __("Parent"),
                        fieldtype: "Select",
                        fieldname: "parent",
                        options: parent_pages,
                        default: frm.doc.parent_page,
                    },
                    {
                        label: __("Public"),
                        fieldtype: "Check",
                        fieldname: "is_public",                        
                        default: frm.doc.public,
                        onchange: function () {
                            d.set_df_property(
                                "parent",
                                "options",                                
                                this.get_value() ? frappe.boot["hns_public_parent_pages"] : frappe.boot["hns_private_parent_pages"]
                            );
                            d.set_df_property("icon", "hidden", this.get_value() ? 0 : 1);
                            d.set_df_property("for_user", "hidden", this.get_value() ? 1 : 0);
                            d.set_df_property("indicator_color", "hidden", this.get_value() ? 1 : 0);
                        },
                    },                   
                    {
                        fieldtype: "Column Break",
                    },
                    {
                        label: __("Icon"),
                        fieldtype: "Icon",
                        fieldname: "icon",
                        default: frm.doc.public && frm.doc.icon,
                        hidden: !frm.doc.public,
                    },
                    {
                        label: __("Indicator color"),
                        fieldtype: "Select",
                        fieldname: "indicator_color",
                        options: indicator_colors,
                        hidden: frm.doc.public,
                        default: !frm.doc.public && frm.doc.indicator_color,
                    },
                    {
                        label: 'For User',
                        fieldname: 'for_user',
                        fieldtype: 'Link',
                        options: 'User',
                        default: frappe.session.user,
                        reqd: reqd,
                        get_query: function() {
                            return {
                                filters: {
                                    enabled: 1
                                }
                            };
                        }
                    },
                ],                
              
                size: 'small', // small, large, extra-large 
                primary_action_label: 'Submit',
                primary_action(values) {
                    console.log(values);
                    frappe.call({
                        method: 'hns_common.custom_workspace.clone_workspace',
                        args: {                            
                            page_name:frm.doc.name,                            
                            new_page: values,
                        },
                        callback: function(r) {
                            if (r.message){
                                // let new_workspace = (new_label.toLowerCase()).replace(/ /g,"-")
                                // frappe.set_route("private", new_workspace);
                                frappe.msgprint(__("Workspance Clone as <b>{0}</b>", [r.message]));
                            }
                        }
                    });
                    d.hide();
                }
            });
            d.show();
        }).css({
            'background-color':'#000000','color':'white',
        });
    }
});

function get_pages() {
    return frappe.xcall("frappe.desk.desktop.get_workspace_sidebar_items");
}
async function setup_pages() {
    let sidebar_pages =  await get_pages();
    let all_pages = sidebar_pages.pages;
    let public_pages = all_pages.filter((page) => page.public);
    let private_pages =all_pages.filter((page) => !page.public);    
    let p_page = [        
        public_pages.filter((p) => !p.parent_page).map((p) => p.title),
    ];
    let pr_page = [
        private_pages.filter((p) => !p.parent_page).map((p) => p.title),
    ];
    frappe.boot["hns_public_parent_pages"] = [""].concat(p_page[0])
    frappe.boot["hns_private_parent_pages"] = [""].concat(pr_page[0])

    return true
}
