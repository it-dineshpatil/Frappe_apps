frappe.ui.form.on('Integration Request', {
	refresh(frm) {
	    if (!frm.is_new())
		{
			if (frm.doc.integration_request_service == "Hns Data Import")
			{
				frm.set_df_property('reference_doctype', 'label', "Import Document Type");
				frm.set_df_property('reference_docname', 'label', "Import Document Name");
			}

	        if (frm.doc.integration_request_service == "Hns Data Export" && frm.doc.status != "Completed")
			{
                frm.add_custom_button(__('Export'), () =>{
    			frappe.call({
    				"method":"hns_common.hns_common.hns_api.data_transfer_map_export",
    				args:{
    				  "name":frm.doc.name,
					  "re_export":true
    				},
					freeze: true,
					freeze_message: "Data Export...",
    				callback:function(r){
    					if (r.message.status.toLowerCase() == "true")
    					{
    						frappe.msgprint("Successfully Export")
    					}
    					else{
    					    frappe.msgprint(r.message.message)
    					}
    					frm.reload_doc();
    				}
        			});	
        		}).css({
        			'background-color': '#000','color': 'white',
        		});	 	            
	        }

	        if (frm.doc.integration_request_service == "Hns Data Import" && frm.doc.status != "Completed")
			{
                frm.add_custom_button(__('Import'), () =>{
    			frappe.call({
    				method:"hns_common.hns_common.doctype.hns_data_transfer_map.hns_data_transfer_map.import_map_data",
    				args:{
    				  "name":frm.doc.name,
					  "re_import":true
    				},
					freeze: true,
					freeze_message: "Data Import...",
    				callback:function(r){
						if (r.message.status && r.message.status.toLowerCase() == "false")
						{
							if (r.message.message){
								frappe.msgprint(r.message.message)
							}
							else
							{
								frappe.msgprint("Data Not Import")
							}
						}
						else{
							frappe.msgprint("Successfully Import")
						}
						frm.reload_doc();  
    				}
        			});	
        		}).css({
        			'background-color': '#000','color': 'white',
        		});	 	            
	        }
	        
            if (frm.doc.integration_request_service == "Hns Data Import" && frm.doc.status != "Completed" && frm.doc.output)
			{
				frm.add_custom_button(__('Doc Import'), () =>{
					// console.log(typeof(frm.doc.output));
					// console.log(frm.doc.output);
					var data = JSON.parse(frm.doc.output);
					frappe.model.sync(data);
					frappe.set_route("Form", data.doctype, data.name);
				});
			}   
	    }
		
	}
})