// Copyright (c) 2023, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('HNS Info Display', {
	refresh: function(frm) 
	{
		frm.set_df_property("document_type", "read_only", frm.is_new() ? 0 : 1);
		frm.set_df_property("is_child", "read_only", frm.is_new() ? 0 : 1);
		frm.set_df_property("child_doctype", "read_only", frm.is_new() ? 0 : 1);
		frm.set_df_property("event_field", "read_only", frm.is_new() ? 0 : 1);
		frm.trigger('setup_fieldname_select');

		display_filed_options(frm);

		if(frm.doc.child_doctype)
		{
			frappe.model.with_doctype(frm.doc.document_type, function () {
				let fields = frappe.get_doc('DocType', frm.doc.document_type).fields;
				$.each(fields,  function(i,  d) {
					if(d.options == frm.doc.child_doctype)
					{
						// console.log(d.label)
						frm.set_value('child_field', d.fieldname);
						frm.refresh_field("child_field");
					}
				});
			});
		}

		var SAMPLE_HTML = Sample_Html(frm)
		frm.get_field("sample").html(SAMPLE_HTML);
	},
	mode: function(frm)
	{
		var SAMPLE_HTML = Sample_Html(frm)
		frm.get_field("sample").html(SAMPLE_HTML);
	},
	setup_fieldname_select: function (frm) 
	{
		// get the doctype to update fields
		if (!frm.doc.document_type) {
			return;
		}

		frappe.model.with_doctype(frm.doc.document_type, function () {
			let fields = frappe.get_doc('DocType', frm.doc.document_type).fields;
			let options;
			if(frm.doc.apply_to == "List")
			{
				options = $.map(fields, function (d) {
					// console.log(d);
					if(d.reqd == 1 || d.allow_in_quick_entry)
					{
						return d.fieldname;
					}
				});
			}
			else
			{
				options = $.map(fields, function (d) {
					return d.fieldname;
				});
			}
			frm.set_df_property('event_field', 'options', options);

			let minsert_after = [];			
			if(frm.doc.apply_to == "List")
			{
				insert_options = $.map(fields, function (d) {
					// console.log(d);
					if(d.reqd == 1 || d.allow_in_quick_entry)
					{
						minsert_after.push({
							"label" : d.label+" ("+d.fieldname+ ")",
							"value" : d.fieldname
						})
					}
				});
				// console.log("insert_after : ", minsert_after);
				frm.fields_dict.insert_after.set_data(minsert_after);
			}
			else
			{
				insert_options = $.map(fields, function (d) {
					minsert_after.push({
						"label" : d.label+" ("+d.fieldname+ ")",
						"value" : d.fieldname
					})
				});
				// console.log("insert_after : ", minsert_after);
				frm.fields_dict.insert_after.set_data(minsert_after);
			}
		});
		
		if (frm.doc.is_child === 1)
		{				
			frappe.call({
				method:"hns_common.custom_html_info.get_child_table",
				args:
				{				
					"document_type":frm.doc.document_type,
				},
				callback:function(r)
				{
					if(r.message)
					{
						// console.log(r.message);
						frm.set_query("child_doctype", function () {
							return {
								filters: {
									istable:1,
									name:["in",r.message]
								},
							};
						});
					}
				}
			})

			if (!frm.doc.child_doctype) {
				return;
			}

			frappe.model.with_doctype(frm.doc.child_doctype, function () {
				let fields = frappe.get_doc('DocType', frm.doc.child_doctype).fields;
				// console.log("Line 24",fields)			
				let options = $.map(fields, function (d) {
					return d.fieldname;
				});

				frm.set_df_property('event_field', 'options',options);				
			})			
		};	
		

	},
	setup:function(frm)
	{
		frm.set_df_property("document_type", "read_only", frm.is_new() ? 0 : 1);
		frm.set_df_property("is_child", "read_only", frm.is_new() ? 0 : 1);
		frm.set_df_property("child_doctype", "read_only", frm.is_new() ? 0 : 1);
		frm.set_df_property("event_field", "read_only", frm.is_new() ? 0 : 1);
		frm.trigger('setup_fieldname_select')
		frm.set_query("document_type", function () {
			return {
				filters: {
					istable:0
				},
			};
		});	

	},
	onload:function(frm)
	{
		frappe.model.get_value("Custom Field",{"dt":frm.doc.document_type,"fieldname":frm.doc.display_field,"fieldtype":"HTML"},["insert_after"],function(a)
		{
			if(a.insert_after)
			{
				var insrt_after = a.insert_after;
				frappe.model.with_doctype(frm.doc.document_type, function () {
					let fields = frappe.get_doc('DocType', frm.doc.document_type).fields;
					$.each(fields,  function(i,  d) {
						if(d.fieldname == insrt_after)
						{
							// console.log(d.label)
							frm.set_value('insert_after', d.fieldname);
							frm.refresh_field("insert_after");
							frm.save();
						}
					});
				});
			}
		});
		frm.trigger('setup_fieldname_select');
	},
	validate: function(frm)
	{
		if(frm.is_new() && frm.doc.display_field && !frm.doc.css)
		{
			set_css_info(frm);
		}
	},
	apply_to: function(frm)
	{
		frm.trigger('setup_fieldname_select');
		display_filed_options(frm);
	},
	event_field:function(frm)
	{
		code_string(frm);		
	},
	docevent:function(frm)
	{
		code_string(frm);		
	},
	document_type:function(frm)
	{
		code_string(frm);
		frm.trigger('setup_fieldname_select');		
		frm.set_value('child_doctype', "");
	},
	display_field:function(frm)
	{
		code_string(frm);
	},
	child_doctype:function(frm)
	{
		frm.trigger('setup_fieldname_select');
		frappe.model.with_doctype(frm.doc.document_type, function () {
			let fields = frappe.get_doc('DocType', frm.doc.document_type).fields;
			$.each(fields,  function(i,  d) {
				if(d.options == frm.doc.child_doctype)
				{
					// console.log(d.label)
					frm.set_value('child_field', d.fieldname);
					frm.refresh_field("child_field");
				}
			});
		});
	},
	is_child:function(frm)
	{
		frm.trigger('setup_fieldname_select');
	},
	before_save:function(frm)
	{
		frm.set_df_property("document_type", "read_only", frm.is_new() ? 0 : 1);
		frm.set_df_property("child_doctype", "read_only", frm.is_new() ? 0 : 1);
		frm.set_df_property("is_child", "read_only", frm.is_new() ? 0 : 1);
		frm.set_df_property("event_field", "read_only", frm.is_new() ? 0 : 1);
	}
});

function display_filed_options(frm)
{
	if(frm.doc.apply_to == "List")
	{
		var options = ['custom_list_display_1','custom_list_display_2','custom_list_display_3','custom_list_display_4','custom_list_display_5']
		frm.set_df_property('display_field', 'options', options);
	}
	else if(frm.doc.apply_to == "Form")
	{
		var options = ['custom_html_display_1','custom_html_display_2','custom_html_display_3','custom_html_display_4','custom_html_display_5','custom_html_display_6','custom_html_display_7','custom_html_display_8','custom_html_display_9','custom_html_display_10','custom_html_display_11','custom_html_display_12','custom_html_display_13','custom_html_display_14','custom_html_display_15','custom_html_display_16','custom_html_display_17','custom_html_display_18','custom_html_display_19','custom_html_display_20']
		frm.set_df_property('display_field', 'options', options);
	}
}

function code_string(frm){
	if(frm.doc.mode == "Information Display")
	{
		if (frm.doc.document_type && frm.doc.event_field && frm.doc.apply_to && frm.doc.display_field) {
			// frm.doc.code = frm.doc.document_type + "-" + frm.doc.event_field
			frm.set_value('code', (frm.doc.document_type + "-" + frm.doc.apply_to + "-" + frm.doc.event_field + "-" + frm.doc.display_field));	
		}
		else {
			frm.set_value('code', "");		
		}	
	}
	else
	{
		if (frm.doc.document_type && frm.doc.docevent) {
			// frm.doc.code = frm.doc.document_type + "-" + frm.doc.docevent
			frm.set_value('code', (frm.doc.document_type + "-" + frm.doc.docevent));
		}		
		else {
			frm.set_value('code', "");		
		}
	}
}

function set_css_info(frm)
{
	if(frm.doc.display_field)
	{
		let str_input = frm.doc.display_field;
		let parts = str_input.split('_');
		let dNumber = parseInt(parts[parts.length - 1], 10);
		var fCss = `:root {
  --info-color: #fff;
}

.hns-info-${dNumber} table{
    padding:5px;
    border-radius: 8px; 
    border-style: hidden; 
    box-shadow: 0 4px 8px 0 #cfcfcf, 0 6px 20px 0 #cfcfcf; 
    margin-bottom: 15px;
}

.hns-info-${dNumber} table thead tr th{
    padding:5px; 
    border:1px solid #cfcfcf;
    background-color: #007dfd;
    color: var(--info-color);
    text-align: center;
    font-weight: bold;
}

.ficon{
    padding-left:5px;
    color:var(--info-color);
}

.hns-info-${dNumber} table tbody tr td{
    padding:5px; 
    border:1px solid #cfcfcf;
}

.hns-info-${dNumber} table tr:hover {background-color: #fff;}

.hns-info-${dNumber} table thead th:first-child{
    border-top-left-radius: 8px;
}

.hns-info-${dNumber} table thead th:last-child{
    border-top-right-radius: 8px;
}
	
.showicon{
    display:none;
}

.hns-info-${dNumber} :hover .showicon{
    display:block;
}`
		frm.set_value("css", fCss);
	}
}

function Sample_Html(frm)
{
	if(frm.doc.mode == "Information Display")
	{
		mdoc = "Purchase Order (Header DocType)"
		mrow = "Purchase Order Item (Child DocType)"
		// if (frm.doc.document_type){
		// 	mdoc = frm.doc.document_type 
		// }
		// if (frm.doc.child_doctype){
		// 	mrow = frm.doc.child_doctype 
		// }
		return `<h3>Parameter Base Query Help</h3>
		<pre><code>
		<h6 style= "color:green">doc = ${mdoc}</h6><br><h6 style= "color:#252ea1">row = ${mrow}</h6>	

		<h5>// here some query exmaple  how to use </h5>
		select r.transaction_date as Date,r.base_rate Rate,r.supplier as Code,r.supplier_name as Party_Name,r.item_code Item_Code,r.item_name as Item_Name
		from 
		(
			select a.* from
		(
		select
		row_number()  over(partition by t.supplier_name,d.item_name order by t.supplier_name,d.item_name,t.transaction_date desc) as Xsrno,d.base_rate,t.supplier,t.supplier_name,d.item_code,d.item_name,t.transaction_date
		From 'tabPurchase Order Item' d
		left join 'tabPurchase Order' t on t.name=d.parent
		where d.item_code = '<b style= "color:#252ea1">{item_code}</b>'
		and t.supplier = '<b style= "color:green">{supplier}</b>'
		) a
		Where a.xsrno = 1
		) r
		where r.base_rate>0
		Order by r.base_rate 
		limit 5


		<h5>// add in Parameter Text Box</h5>
		{
		<b style= "color:#252ea1">"item_code":row.item_code,</b>
		<b style= "color:green">"supplier":doc.supplier</b>
		}


		</code></pre>`;
	}
	else
	{
		return `<h3>Block/Show with Message Query Help</h3>
		<pre><code>
		<h6 style= "color:green">self = Header Doctype</h6>	

		<h5>// here some query exmaple  how to use </h5>
			SELECT customer_name, customer_group 
			FROM 'tabCustomer'
			WHERE customer_name = '{self.customer_name}'(Header Fieldname)

		<h6 style= "color:#252ea1">items = Child Table Fieldname</h6>

		<h5>// here some query exmaple  how to use </h5>
			select r.transaction_date as Date,r.base_rate Rate,r.supplier as Code,r.supplier_name as Party_Name,r.item_code Item_Code,r.item_name as Item_Name
			from 
			(
			select a.* from
			(
			select
			row_number()  over(partition by t.supplier_name,d.item_name order by t.supplier_name,d.item_name,t.transaction_date desc) as Xsrno,d.base_rate,t.supplier,t.supplier_name,d.item_code,d.item_name,t.transaction_date
			From 'tabPurchase Order Item' d
			left join 'tabPurchase Order' t on t.name=d.parent
			where d.item_code = '{items.item_code}'(Child Table Filedname.Child Fieldname)
			) a
			Where a.xsrno = 1
			) r
			where r.base_rate>0
			Order by r.base_rate
			Limit 5
		</code></pre>`;
	}
}