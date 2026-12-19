frappe.provide("frappe.help.help_links");

// frappe.call({
//     method: "hns_common.utils.utils.get_hns_help_link",
//     callback: function(response) {        
//         let data = response.message
//         // console.log("line 12:", data);
//         data.forEach(row => {
//             mhelp_link(row.link_doctypes,row.label,row.url)
//         })
//     }
// });



function mhelp_link(link_doctype,label,url){
    if (!frappe.help.help_links[`${link_doctype}`]) {
        frappe.help.help_links[`${link_doctype}`] = [];
    }

    frappe.help.help_links[`${link_doctype}`].push(
        {
        	label: label,
        	url: url,
        },
    );    
}
