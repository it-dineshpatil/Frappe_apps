// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Print Format Setting', {
	refresh: function(frm){
		if (frm.is_new()){
		}
		else{
			// frappe.call({
			// 	method: 'get_multi_field',
			// 	doc:frm.doc,
			// 	args: {
			// 		doctype: 'HNS MultiField2',
			// 		child_table: frm.doc.child_table
			// 	},
			// 	callback:function(r){
			// 		if (r.message) {
			// 			// Redirect or perform additional actions if needed
			// 		}
			// 	}
			// });
			// frm.refresh_field('show_field');
			
			// frappe.call({
			// 	method: 'getInMultifieldAgain',
			// 	doc:frm.doc,
			// 	args: {
			// 		doctype: 'HNS MultiField2',
			// 		show_field_string: frm.doc.show_field_string
			// 	},
			// 	callback:function(r){
			// 		if (r.message) {
			// 			console.log(r.message)
			// 			frm.set_value('show_field',r.message);
			// 			frm.refresh_field('show_field');
			// 		}
			// 	}
			// });
		}
		// console.log("t");
		if (frm.doc.child_table) {
			// console.log("you got me");
			frappe.model.with_doctype(frm.doc.child_table, function () {
				let fields = frappe.get_doc('DocType', frm.doc.child_table).fields;
				// console.log("Line 24",fields)			
				let options = $.map(fields, function (d) {
					return d.fieldname;
				});
	
				let insert_options = $.map(fields, function (v) {
					return v.label;
				});
				frm.set_df_property('seprate_fill', 'options',['idx'].concat(options));		
				frm.set_df_property('group_field', 'options',['','idx'].concat(options));
				frm.set_df_property('show_field', 'options',['','idx'].concat(options));				
			})
		}
		frm.trigger('setup_fieldname_select');

	},
	validate: function(frm)
	{
		if(frm.doc.seprate_tp === 1)
		{
			var show_field = frm.doc.show_field_string;
			var seprate_field = frm.doc.seprate_fill;
			if (!show_field.includes(seprate_field))
			{
				var message = "<b>" + seprate_field + "</b> Seprate Field not found in Show Field String.";
				frappe.throw(message);
			}
		}
		const splitResult = frm.doc.show_field_string.split(",");
		if(splitResult.length-1 > 10)
		{
			frappe.throw("More Than 10 Field not Allow in Show Field String.");
		}
	},
	print_format: function(frm)
	{
		frm.trigger('setup_fieldname_select');		
	},
	// before_save: function(frm){
		// var show_field_str = '';
		// var select_field = frm.doc.show_field;
		// for (let key in select_field) {
		// 	show_field_str+=select_field[key]['field']+','
		// }
		// frm.set_value('show_field_string',show_field_str);
		// console.log('val',frm.doc.show_field);
		// frm.set_value('show_field','');
	// },
	click_button:function(frm){
		console.log('fd',typeof frm.group_field != undefined);
		if(frm.doc.seprate_tp === 1)
		{
			var show_field = frm.doc.show_field_string;
			var seprate_field = frm.doc.seprate_fill;
			if (!show_field.includes(seprate_field))
			{
				var message = "<b>" + seprate_field + "</b> Seprate Field not found in Show Field String";
				frappe.throw(message);
			}
		}
		const splitResult = frm.doc.show_field_string.split(",");
		if(splitResult.length-1 > 10)
		{
			frappe.throw("More Than 10 Field not Allow in Show Field String.");
		}

		if (frm.doc.show_field_string){

		}
		else
		{
			// var show_field_str = '';
			// var select_field = frm.doc.show_field;
			// var showdata = [];
			// for (let key in select_field) 
			// {
			// 	showdata.push(select_field[key]['field'])
			// }
			// show_field_str = showdata.join(",");
			// frm.set_value('show_field_string',show_field_str);	
			
			var show_field_str = '';
			var select_field = frm.doc.show_field;
			for (let key in select_field) {
				show_field_str+=select_field[key]['field']+','
			}
			frm.set_value('show_field_string',show_field_str);
		}
		if (frm.doc.seprate_tp && frm.doc.group_field)
		{
			frappe.call({
				method: 'create_new_print_format',
				doc:frm.doc,
				args: {
					'seprate_tp': frm.doc.seprate_tp,
					'group_field': frm.doc.group_field,
					'doctype': frm.doc.doc_type,
					'print_format':frm.doc.print_format,
					'child_table': frm.doc.child_table,
					'show_field_string':frm.doc.show_field_string,
					'voucher':frm.doc.voucher,
					'maxcol':frm.doc.max_column,
					'maxrow':frm.doc.max_row,
					'sepfil':frm.doc.seprate_fill,
					'sepchar':frm.doc.seprate_char,
					'conditions':frm.doc.conditions || "1=1"
				},
				callback:function(r){
					if (r.message) {
						// Redirect or perform additional actions if needed
					}
				}
			});
		}
		else if(frm.doc.seprate_tp || frm.doc.group_field)
		{
			if (frm.doc.seprate_tp != 0){
				// console.log("in if");
				frappe.call({
					method: 'create_new_print_format',
					doc:frm.doc,
					args: {
						'seprate_tp': frm.doc.seprate_tp,
						'group_field': '',
						'doctype': frm.doc.doc_type,
						'print_format':frm.doc.print_format,
						'child_table': frm.doc.child_table,
						'show_field_string':frm.doc.show_field_string,
						'voucher':frm.doc.voucher,
						'maxcol':frm.doc.max_column,
						'maxrow':frm.doc.max_row,
						'sepfil':frm.doc.seprate_fill,
						'sepchar':frm.doc.seprate_char,
						'conditions':frm.doc.conditions || "1=1"
					},
					callback:function(r){
						if (r.message) {
							// Redirect or perform additional actions if needed
						}
					}
				});
			}
			else
			{
				console.log("in else",frm.doc.group_field);
				frappe.call({
					method: 'create_new_print_format',
					doc:frm.doc,
					args: {
						'seprate_tp': frm.doc.seprate_tp,
						'group_field': frm.doc.group_field,
						'doctype': frm.doc.doc_type,
						'print_format':frm.doc.print_format,
						'child_table': frm.doc.child_table,
						'show_field_string':frm.doc.show_field_string,
						'voucher':frm.doc.voucher,
						'maxcol':frm.doc.max_column,
						'maxrow':frm.doc.max_row,
						'sepfil':'',
						'sepchar':'',
						'conditions':frm.doc.conditions || "1=1"
					},
					callback:function(r){
						if (r.message) {
							// Redirect or perform additional actions if needed
						}
					}
				});
			}
		}
		else
		{
			frappe.call({
				method: 'create_new_print_format',
				doc:frm.doc,
				args: {
					'seprate_tp': frm.doc.seprate_tp,
					'group_field': '',
					'doctype': frm.doc.doc_type,
					'print_format':frm.doc.print_format,
					'child_table': frm.doc.child_table,
					'show_field_string':frm.doc.show_field_string,
					'voucher':frm.doc.voucher,
					'maxcol':frm.doc.max_column,
					'maxrow':frm.doc.max_row,
					'sepfil':'',
					'sepchar':'',
					'conditions':frm.doc.conditions || "1=1"
				},
				callback:function(r){
					if (r.message) {
						// Redirect or perform additional actions if needed
					}
				}
			});
		}
	},

	// on_load: function (frm) {
	// 	console.log('yougome');	
	// 	frappe.model.with_doctype(frm.doc.child_table, function () {
	// 		let fields = frappe.get_doc('DocType', frm.doc.child_table).fields;
	// 		// console.log("Line 24",fields)			
	// 		let options = $.map(fields, function (d) {
	// 			return d.fieldname;
	// 		});

	// 		let insert_options = $.map(fields, function (v) {
	// 			return v.label;
	// 		});
	// 		frm.set_df_property('seprate_fill', 'options',options);		
	// 		frm.set_df_property('group_field', 'options',options);				
	// 	})	

	// },
	// refresh: function(frm) {
	setup_fieldname_select: function (frm) {
		// get the doctype to update fields
		if (!frm.doc.doc_type) {
			return;
		}

		// console.log("inme", frm.doc.doc_type);

		frappe.call({
			method: "hns_common.custom_html_info.get_child_table",
			args:
			{
				"document_type": frm.doc.doc_type,
			},
			callback: function (r) {
				if (r.message) {
					console.log(r.message);
					frm.set_query("child_table", function () {
						return {
							filters: {
								istable: 1,
								// name:["in",["Sales Order Item","Sales Team","Pricing Rule Detail","Sales Taxes and Charges","Payment Schedule","Packed Item"]]
								name: ["in", r.message]
							},
						};
					});
				}
			}
		})


		var options = [];
		frappe.model.with_doctype(frm.doc.doc_type, function () {
			let meta = frappe.get_meta(frm.doc.doc_type);
			let options = $.map(meta.fields, function (d) {
				if (!["Section Break", "Column Break"].includes(d.fieldtype)) {
					return d.fieldname;
				}
			});
			// console.log(options);
			frm.set_df_property("fields", "options", [''].concat(options));
		});
		// console.log("inme");
	},
	doc_type: function (frm) {
		frm.trigger('setup_fieldname_select');
		// frm.set_value('child_table', "");
	},
	show_field: function(frm){
		var show_field_str = '';
		var select_field = frm.doc.show_field;
		var showdata = [];
		var isEventListenerAttached = false;

		$(document).on('keyup', '[data-fieldname="show_field"]', function(e) {
			setTimeout(function() {
				if (e.ctrlKey && e.key === 'c') {
					if(frm.doc.show_field){
						frappe.utils.copy_to_clipboard(frm.doc.show_field);
						frm.doc.show_field_string = frm.doc.show_field_string + frm.doc.show_field + ","
						refresh_field("show_field_string")
						frm.doc.show_field = ''
						refresh_field("show_field")
					}
				}
			},1)
		})
		// if (select_field.length > 0)
		// {
		// 	if(select_field.length > 10)
		// 	{
		// 		frappe.throw("More Than 10 Field not Allow in Show Field String.");
		// 	}
		// 	else
		// 	{
		// 		if (select_field.length > 0)
		// 		{
		// 			// console.log("select_field:",select_field.length);
		// 			for (let key in select_field) 
		// 			{
		// 				// showdata.push(select_field[key]['field'])
		// 				show_field_str+=select_field[key]['field']+','
		// 			}
		// 			// show_field_str = showdata.join(",");					
		// 			frm.set_value('show_field_string',show_field_str);											
					
		// 		}
		// 	}
		// }
		
	},
	child_table: function (frm) {
		frappe.model.with_doctype(frm.doc.child_table, function () {
			let fields = frappe.get_doc('DocType', frm.doc.child_table).fields;
			
			let options = $.map(fields, function (d) {
				return d.fieldname;
			});
			options.push("idx", "")

			let insert_options = $.map(fields, function (v) {
				return v.label;
			});
			frm.set_df_property('seprate_fill', 'options',options);		
			frm.set_df_property('group_field', 'options',options);				
			frm.set_df_property('show_field', 'options',['','idx'].concat(options));
		});
		frappe.model.with_doctype(frm.doc.child_table, function () {
			let fields = frappe.get_doc('DocType', frm.doc.child_table).fields;
			
			let options = $.map(fields, function (d) {
				return d.fieldname;
			});
			options.push("idx", "")					

			let insert_options = $.map(fields, function (v) {
				return v.label;
			});
			frm.set_df_property('seprate_fill', 'options',options);		
			frm.set_df_property('group_field', 'options',options);				
		})
		// console.log("agiain in me");
		// frappe.call({
		// 	method: 'get_multi_field',
		// 	doc:frm.doc,
		// 	args: {
		// 		doctype: 'HNS MultiField2',
		// 		child_table: frm.doc.child_table
		// 	},
		// 	callback:function(r){
		// 		if (r.message) {
		// 			// Redirect or perform additional actions if needed
		// 		}
		// 	}
		// });
		// frm.refresh_field('show_field');
		
	},
	seprate_tp: function(frm){
		frappe.model.with_doctype(frm.doc.child_table, function () {
			let fields = frappe.get_doc('DocType', frm.doc.child_table).fields;
			// console.log("Line 24",fields)			
			let options = $.map(fields, function (d) {
				return d.fieldname;
			});

			let insert_options = $.map(fields, function (v) {
				return v.label;
			});
			frm.set_df_property('seprate_fill', 'options',options);				
		})	
		// frm.toggle_display(['seprate_fill', 'seprate_char'], frm.doc.seprate_tp);
	},
	seprate_char: function(frm) {
        // Your function to be called when the user types in the data field
        let text = frm.doc.seprate_char;
		let newText = "";
		Array.from(text).forEach(function(char) {
			var asciiValue = char.charCodeAt(0);
			if  (asciiValue >= 48 && asciiValue<=57 || asciiValue >=65 && asciiValue <=90 || asciiValue >=97 && asciiValue<=122){

			}
			else{
				newText+=char;
			}
		});
		frm.set_value('seprate_char', newText);
    }
});
