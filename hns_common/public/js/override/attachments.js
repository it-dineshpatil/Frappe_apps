
class Hns_Attachments extends frappe.ui.form.Attachments {
	refresh() {
		super.refresh();
		if (cur_frm){
			if (frappe.boot["Global~Attachment Remove Lock on Submit~attach_remove_lock"] && frappe.boot["Global~Attachment Remove Lock on Submit~attach_remove_lock"].toLowerCase() == "true"){
				// if (cur_frm.doc.docstatus == 1){
				// 	cur_frm.$wrapper.find('.attachment-row .remove-btn.cursor-pointer').css({'visibility':'hidden'})
				// }
                if (cur_frm.doc.docstatus == 1){
                    frappe.db.get_single_value("Hns System Parameter", "role_for_attachment_remove").then((value) => {
                        if(value){
                            const user_roles = frappe.user_roles;
                            // console.log("line 14",value)
                            let lock_param = value.split(",").map(r => r.trim());
                            let matched_roles = lock_param.filter(role => user_roles.includes(role));
                            // console.log("line 16",matched_roles)
                            if (matched_roles.length > 0) {
                                // console.log("line 17",matched_roles)
                                cur_frm.$wrapper.find('.attachment-row .remove-btn.cursor-pointer').css({'visibility':'visible'})
                            }
                            else{
                                // console.log("line 23",matched_roles)
                                cur_frm.$wrapper.find('.attachment-row .remove-btn.cursor-pointer').css({'visibility':'hidden'})
                            }
                        }
                        else{
                            // console.log("line 27")
                            cur_frm.$wrapper.find('.attachment-row .remove-btn.cursor-pointer').css({'visibility':'hidden'})
                        }
                    });
                }
			}
            // #---------------------- 22-08-2025 Rajeev Dev For Attachment Remove Role Permission Based ------------------------------#
            // const user_roles = frappe.user_roles;
            // let param = frappe.boot["Global~Attachment removal is controlled based on role permissions Parameter~attach_delete_lock"] || "";
            // let lock_param = param.split(",").map(r => r.trim());
            // // console.log("line 6", lock_param);
            // let matched_roles = lock_param.filter(role => user_roles.includes(role));
            // let delete_perm = 0;

            // if (matched_roles.length > 0) {
            //     frappe.db.get_list('Custom DocPerm', {
            //         filters: {
            //             parent: cur_frm.doctype,
            //             role: ['in', matched_roles]
            //         },
            //         fields: ['role', 'delete'],
            //     }).then(res => {
            //         // console.log("Delete Permissions", res);
            //         if (res.some(r => r.delete === 0)) {
            //             delete_perm = 0;
            //         } else {
            //             delete_perm = 1;
            //         }
            //         // console.log("Final delete_perm:", delete_perm);
            //     });
            // }

            // function can_delete() {
            //     if (matched_roles.length === 0) return true;
            //     return delete_perm === 1;
            // }

            // const me = cur_frm.attachments;

            // me.add_attachment = function (attachment) {
            //     var file_name = attachment.file_name;
            //     var file_url = this.get_file_url(attachment);
            //     var fileid = attachment.name;

            //     var remove_action = function (target_id) {
            //         if (can_delete()) {
            //             frappe.confirm(__("Are you sure you want to delete the attachment?"), function () {
            //                 me.get_attachments()
            //                     .filter(function (a) {
            //                         return a.name === target_id;
            //                     })
            //                     .forEach(function (a) {
            //                         me.remove_attachment(a.name);
            //                     });
            //             });
            //         } else {
            //             frappe.msgprint({
            //                 title: __("Permission Denied"),
            //                 message: __("You do not have permission to delete attachments."),
            //                 indicator: "red"
            //             });
            //         }
            //         return false;
            //     };

            //     var icon = '<a href="/app/file/' + fileid + '">' +
            //         frappe.utils.icon(attachment.is_private ? "es-line-lock" : "es-line-unlock", "sm ml-0") + '</a>';
            //     var label = '<a href="' + file_url + '" target="_blank" title="' +
            //         frappe.utils.escape_html(file_name) + '" class="ellipsis" style="max-width: calc(100% - 43px);"><span>' + file_name + '</span></a>';

            //     $('<li class="attachment-row">')
            //         .append(frappe.get_data_pill(label, fileid, remove_action, icon))
            //         .insertAfter(this.add_attachment_wrapper);
            // };

            // cur_frm.$wrapper.find('.attachment-row .remove-btn').off('click').on('click', function (e) {
            //     e.preventDefault();
            //     var fileid = $(this).closest('.attachment-row').data('name');
            //     if (can_delete()) {
            //         frappe.confirm(__("Are you sure you want to delete the attachment?"), function () {
            //             me.remove_attachment(fileid);
            //         });
            //     } else {
            //         frappe.msgprint({
            //             title: __("Permission Denied"),
            //             message: __("You do not have permission to delete attachments."),
            //             indicator: "red"
            //         });
            //     }
            //     return false;
            // });
            // #---------------------- 22-08-2025 Rajeev Dev For Attachment Remove Role Permission Based END ------------------------#
		}
		set_frame_icon(cur_frm);
	}

}


function set_frame_icon(cur_frm)
{
    let formAttachments = document.querySelector('.list-unstyled.sidebar-menu.form-attachments');

    if (formAttachments) 
    {
        let attachmentRows = formAttachments.querySelectorAll('.attachment-row');

        attachmentRows.forEach(row => {
            let unlockUse = row.querySelector('use[href="#es-line-unlock"]');
            let lockUse = row.querySelector('use[href="#es-line-lock"]');

            if (unlockUse || lockUse) {
                // Create Eye Icon
                let eyeSvg = document.createElement("i");
                eyeSvg.classList.add("fa", "fa-eye");
                eyeSvg.style.color = "black";
                eyeSvg.style.fontSize = "large";

                // Find the attachment link
                let attachmentLink = row.querySelector('a');
                let fileUrl = attachmentLink?.getAttribute('href') || "";
                // console.log("Line 33",fileUrl)
                let fileName = "";

                if (fileUrl) 
                {
                    let parts = fileUrl.split('/');
                    fileName = parts[parts.length - 1];
                }

                if (!fileName) return; // if filename not found, skip

                // Insert the Eye icon
                let targetDiv = row.querySelector('.flex.align-center.ellipsis');
                if (targetDiv) {
                    let wrapper = targetDiv.parentNode;
                    wrapper.style.display = "flex";
                    wrapper.style.alignItems = "center";
                    wrapper.insertBefore(eyeSvg, targetDiv);
                    let spaceSpan = document.createElement('span');
                    spaceSpan.style.marginLeft = '5px';
                    wrapper.insertBefore(spaceSpan, targetDiv);
                }

                // Eye click event
                eyeSvg.addEventListener('click', async function () {
                    const records = await frappe.db.get_list('File', {
                        fields: ['file_type', 'file_name', 'is_private', 'file_url', 'attached_to_name'],
                            filters: {
                                attached_to_name: cur_frm.doc.name,
                                name: fileName
                            }
                        });

                        if (!records.length) {
                            frappe.msgprint(__('File not found!'));
                            return;
                        }

                        let row = records[0]; // only one file will match
                        let content_html = "";
                        let base_url = frappe.urllib.get_base_url();
                        let full_url = `${base_url}${row.file_url}`;

                        if (row.file_url.includes("11zamedia.11za.in")){
                            full_url = `${row.file_url}`;
                        }
                        if (row.file_url.includes("drive.google.com")) {
                            let drivePreviewUrl = row.file_url.replace('/view', '/preview');
                            content_html = `<div><iframe width="100%" height="500" src="${drivePreviewUrl}" frameborder="0" allowfullscreen></iframe></div>`;
                        }
                        else if (row.file_url.includes("hns_common.drive_access.file?fid")) {
                            let drivePreviewUrl = row.file_url;

                            let isImage = /\.(jpg|jpeg|png|gif|webp|bmp|svg)(\?.*)?$/i.test(row.file_name || "");

                            if (isImage) {

                                content_html = `
                                    <div style="width: 100%; height: 500px; display: flex; justify-content: center; align-items: center; overflow: auto; background: #f5f5f5;">
                                        <img src="${drivePreviewUrl}" style=" max-width: 100%; max-height: 480px; width: auto; height: auto; object-fit: contain;"/>
                                    </div>
                                `;

                            } else {
                                content_html = `<div><iframe width="100%" height="500" src="${drivePreviewUrl}" frameborder="0" allowfullscreen></iframe></div>`;
                            }
                        }
                        else if (row.file_url.includes("youtube.com") || ["MP4", "3GPP"].includes(row.file_type)) {
                            content_html = `<div><iframe width="100%" height="500" src="${row.file_url}" frameborder="0" allowfullscreen></iframe></div>`;
                        }
                        else if (row.file_type === "PDF") {
                            content_html = `<div><iframe src="${full_url}" width="100%" height="500px" style="border:none;"></iframe></div>`;
                        }
                        else if (["JPG", "JPEG", "PNG"].includes(row.file_type)) {
                            content_html = `<div><img src="${full_url}" style="max-width:100%; height:auto;" /></div>`;
                        }
                        else if (["MP3", "OGA", "OGG","AMR","AAC"].includes(row.file_type)) {
                            content_html = `
                                <div>
                                    <audio controls style="width: 100%; height: 40px;">
                                        <source src="${full_url}" type="audio/mpeg">
                                    </audio>
                                </div>`;
                        }
                        else {
                            return;
                        }

                        if (content_html) {
                            const dialog = new frappe.ui.Dialog({
                                title: 'Preview',
                                fields: [
                                    {
                                        fieldname: 'preview_html',
                                        fieldtype: 'HTML',
                                        options: content_html
                                    }
                                ],
                                size: 'large'
                            });
                            dialog.show();

                            // Clear content to stop media when dialog is hidden
                            dialog.onhide = () => {
                                const wrapper = dialog.fields_dict.preview_html.$wrapper;
                                wrapper.empty();  // This removes iframe/audio from DOM
                            };

                            dialog.$wrapper.find('.modal-header').css('padding', '0 20px');
                            dialog.$wrapper.find('.modal-body').css('padding', '2px');
                            dialog.$wrapper.find('.modal-actions').css('top', '0px');
                        }
                });
            }
        });
    }
}


frappe.ui.form.Attachments = Hns_Attachments;

