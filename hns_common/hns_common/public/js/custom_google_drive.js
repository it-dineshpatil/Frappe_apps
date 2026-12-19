frappe.ui.form.on('Google Drive', {
    refresh: function(frm){
		if(frm.doc.enable && frm.doc.refresh_token){
			frm.add_custom_button(__('Weekly Backup'), () => {
				frappe.call({			
					method:"hns_common.custom_scheduler_job.weekly_backup_scheduler",
					callback:function(r){
						if (r.message){        					
							console.log(r.message)
						}
					},
				})
			})

			frm.add_custom_button(__('Monthly Backup'), () => {
				frappe.call({			
					method:"hns_common.custom_scheduler_job.monthly_backup_scheduler",
					callback:function(r){
						if (r.message){        					
							console.log(r.message)
						}
					},
				})
			})
		}
    }
});