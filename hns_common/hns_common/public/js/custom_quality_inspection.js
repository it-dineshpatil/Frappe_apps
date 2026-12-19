// frappe.ui.form.on("Quality Inspection", {
//     setup: function(frm)
//     {
// 		frm.set_query("reference_name", function () {
// 			return {
// 				filters: {
// 					docstatus:1
// 				},
// 			};
// 		});

// 		frm.set_query("item_code", function(doc) {
// 			let doctype = doc.reference_type;

// 			if (doc.reference_type !== "Job Card") {
// 				doctype = (doc.reference_type == "Stock Entry") ?
// 					"Stock Entry Detail" : doc.reference_type + " Item";
// 			}

// 			if (doc.reference_type && doc.reference_name) {
// 				let filters = {
// 					"from": doctype,
// 					"inspection_type": doc.inspection_type
// 				};

// 				if (doc.reference_type == doctype)
// 					filters["reference_name"] = doc.reference_name;
// 				else
// 					filters["parent"] = doc.reference_name;

// 				return {
// 					query: "hns_common.custom_quality_inspection.item_query",
// 					filters: filters
// 				};
// 			}
// 		});
//     },
// 	item_code: function(frm)
// 	{
// 		frappe.call({
// 			method:"hns_common.custom_quality_inspection.setbatch",
// 			args:
// 			{
// 				"ref_type":frm.doc.reference_type,
// 				"ref_no":frm.doc.reference_name,
// 				"item":frm.doc.item_code
// 			},
// 			callback:function(r){
// 				// console.log(r.message)
// 				if(r.message)
// 				{
// 					if (r.message.length!=0){ 
// 						var data = r.message;
// 						var batch = [];
// 						for (const item of data) {
// 							if(item['batch_no'])
// 							{
// 								batch.push(item['batch_no'])
// 							}
// 						} 
// 						// console.log("batch:",batch)
// 						if (batch.includes('')) {
// 							frappe.call({
// 								method:"hns_common.custom_quality_inspection.getqty",
// 								args:
// 								{
// 									"ref_type":frm.doc.reference_type,
// 									"ref_no":frm.doc.reference_name,
// 									"item":frm.doc.item_code,
// 									"batch":batch
// 								},
// 								callback:function(r){
// 									// console.log("result:",r.message)
// 									if(r.message)
// 									{
// 										if (r.message.length!=0){ 
// 											var data = r.message;
// 											frm.set_value('custom_qty', data);
// 											frm.refresh_fields("custom_qty");
// 										}
// 									}
// 								}
// 							});
// 						}
// 						else
// 						{
// 							// console.log(batch)            															
// 							frm.set_query("batch_no", function () {
// 								return {
// 									filters: {								
// 										name:["in",batch]
// 									},							
// 								};
// 							});
// 						}
						
// 					}
// 				}
// 			}
// 		});

// 		frappe.call({
// 			method:"hns_common.custom_quality_inspection.setserialno",
// 			args:
// 			{
// 				"ref_type":frm.doc.reference_type,
// 				"ref_no":frm.doc.reference_name,
// 				"item":frm.doc.item_code
// 			},
// 			callback:function(r){
// 				// console.log(r.message)
// 				var final_data = r.message;
// 				if (r.message.length==1)
// 				{   
// 					var data = r.message[0];
// 					var serial = [];
// 					const splitResult = data['serial_no'].split("\n");  
// 					for (const item of splitResult) {
// 						serial.push(item)
// 					}
// 					// console.log(serial);
// 					frm.set_query("item_serial_no", function () {
// 						return {
// 							filters: {								
// 								name:["in",serial]
// 							},							
// 						};
// 					});
// 				}
// 				else
// 				{
// 					let final = $.map(final_data, function (d) {
// 						return d.serial_no;
// 					});

// 					frm.set_query("item_serial_no", function () {
// 						return {
// 							filters: {								
// 								name:["in",final]
// 							},							
// 						};
// 					});
// 				}
// 			}
// 		});
// 	},
// 	batch_no: function(frm)
// 	{
// 		if(frm.doc.batch_no)
// 		{
// 			frappe.call({
// 				method:"hns_common.custom_quality_inspection.getqty",
// 				args:
// 				{
// 					"ref_type":frm.doc.reference_type,
// 					"ref_no":frm.doc.reference_name,
// 					"item":frm.doc.item_code,
// 					"batch":frm.doc.batch_no
// 				},
// 				callback:function(r){
// 					// console.log(r.message)
// 					if(r.message)
// 					{
// 						if (r.message.length!=0){ 
// 							var data = r.message;
// 							frm.set_value('custom_qty', data);
// 							frm.refresh_fields("custom_qty");
// 						}
// 					}
// 				}
// 			});
// 		}
// 	}
// });