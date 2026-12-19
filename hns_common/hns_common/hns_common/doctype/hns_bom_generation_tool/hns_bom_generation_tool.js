// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on('Hns Bom Generation Tool', {
	refresh: function(frm) {
		if(frm.doc.sales_order)
		{
            frappe.db.get_doc('Sales Order', frm.doc.sales_order)
            .then(doc => {
                var items = [];
                $.each(doc.items,  function(i,  d) {
                    items.push(d.item_code);
                });
                frm.set_query("final_item", function () {
                    return {
                        filters: {
                            name: ['in', items]
                        },
                    };
                });
            });
		}
		frm.set_query("bom","finish_items",function(frm,cdt,cdn){
            var child=locals[cdt][cdn];            
            return{
                filters: {
					item: child.item
				}
            };            
        });
		if(frm.doc.docstatus == 1 && !frm.is_new())
		{
		    if(!frm.doc.auto_bom)
		    {
		        frm.add_custom_button(__('Generate BOM'), () =>{
    		        frappe.dom.freeze(__("Generate BOM Please Wait..."));
    		        frappe.call({
    					method:"generate_multi_bom",
    					doc:frm.doc,
    					callback:function(r){
    						frappe.dom.unfreeze();
    						if(r.message)
    						{
                                frm.reload_doc();
    						}
    					}
    				});
    		    })
    		    .css({
    				'background-color': '#000','color': 'white',
    			});   
		    }
		}
		if(frm.doc.docstatus == 1 && !frm.is_new())
		{
            if(frm.doc.auto_bom)
            {
                if(frm.doc.auto_bom.length > 0 && frm.doc.auto_bom !== "")
                {
                    frm.add_custom_button(__('Set Default BOM'), () =>{
                        frappe.call({
                            method:"set_default_bom",
                            doc:frm.doc,
                            callback:function(r){
                                // frappe.dom.unfreeze();                                
                            }
                        });
                    }).css({
                        'background-color': '#000','color': 'white',
                    });

                    frm.add_custom_button(__('Active Related BOM'), () =>{
                        frappe.call({
                            method:"set_bom_status",
                            doc:frm.doc,
                            args:{
                                'def_status' : "Activeted"
                            },
                            callback:function(r){
                                // frappe.dom.unfreeze();
                            }
                        });
                    },__("Set BOM Status"))

                    frm.add_custom_button(__('Deactivate Related BOM'), () =>{
                        frappe.call({
                            method:"set_bom_status",
                            doc:frm.doc,
                            args:{
                                'def_status' : "Deactiveted"
                            },
                            callback:function(r){
                                // frappe.dom.unfreeze();
                            }
                        });
                    },__("Set BOM Status"))
                }
            }
		}
		if(frm.doc.tna_planner)
        {
            frappe.model.get_value("TNA Planner",{"name":frm.doc.tna_planner},["tna_base_document_no","tna_base_document_item"],
            function(a){
                if(a.tna_base_document_no)
                {
                    frm.set_value('tna_base_document_no', a.tna_base_document_no);
                    frm.refresh_field("tna_base_document_no");
                }
                if(a.tna_base_document_item)
                {
                    frm.set_value('tna_base_document_item', a.tna_base_document_item);
                    frm.refresh_field("tna_base_document_item");
                }
            });

            frappe.call({
                method:"hns_tna.custom_bom.settask",
                args:
                {
                    "tna_planner":frm.doc.tna_planner
                },
                callback:function(r)
                {
                    if (r.message)
                    { 
                        frm.set_df_property('task', 'options', r.message);
                        frm.refresh_fields("task");
                    }
                    frm.refresh_fields("task");
                }
            });
        }
        set_color(frm);
	},
	sales_order: function(frm)
	{
        frappe.db.get_doc('Sales Order', frm.doc.sales_order)
        .then(doc => {
            var items = [];
            $.each(doc.items,  function(i,  d) {
                items.push(d.item_code);
            });
            frm.set_query("final_item", function () {
                return {
                    filters: {
                        name: ['in', items]
                    },
                };
            });
            if(doc.customer)
            {
                frm.set_value("customer", doc.customer);
                frm.refresh_field("customer");
            }
        });
	},
	final_item: function(frm){
        var item = frm.doc.final_item;
        frm.set_query("tna_planner", function () {
			return {
				filters: {
					tna_base_document_item:frm.doc.final_item
				},
			};
		});
    },
    tna_planner: function(frm){
        frappe.model.get_value("TNA Planner",{"name":frm.doc.tna_planner},["tna_base_document_no","tna_base_document_item"],
		function(a){
			if(a.tna_base_document_no)
			{
				frm.set_value('tna_base_document_no', a.tna_base_document_no);
				frm.refresh_field("tna_base_document_no");
			}
			if(a.tna_base_document_item)
			{
				frm.set_value('tna_base_document_item', a.tna_base_document_item);
				frm.refresh_field("tna_base_document_item");
			}
		});

        frappe.call({
			method:"hns_tna.custom_bom.settask",
			args:
            {
                "tna_planner":frm.doc.tna_planner
            },
			callback:function(r)
            {
				if (r.message){ 
					frm.set_df_property('task', 'options', r.message);
                    frm.refresh_fields("task");
                }
				frm.refresh_fields("task");
			}
		});
    },
    task: function(frm)
	{
		if(frm.doc.tna_planner && frm.doc.task)
		{
			frappe.call({
				method:"hns_tna.custom_bom.check_date",
				args:
				{
					"tna_planner":frm.doc.tna_planner,
					"task":frm.doc.task
				},
				callback:function(r)
				{
					if (r.message){ 
						var edate = r.message;
						frm.set_value('tna_end_date', edate);
				        frm.refresh_field("tna_end_date");
						var today_date = frappe.datetime.get_today();
						today_date = new Date(today_date);
						edate = new Date(edate);
						if(today_date > edate)
						{
							frm.toggle_display("delay_remark", true);
						}
						else
						{
							frm.toggle_display("delay_remark", false);
						}
					}
				}
			});
		}
	}
});

frappe.ui.form.on('Hns Bom Item', {
    items_add: function(frm)
    {
        set_color(frm);
    },
	item_code: function(frm, cdt, cdn)
	{
		var child = locals[cdt][cdn];
		frappe.model.get_value("Item",{"name":child.item_code},["stock_uom","over_bom_allowance","custom_operation","custom_workstation_type","item_name"],
    		function(a){
                if(a.item_name)
                {
                    frappe.model.set_value(child.doctype, child.name, "item_name", a.item_name);
                }
    		    if(a.stock_uom)
    		    {
    		        frappe.model.set_value(child.doctype, child.name, "uom", a.stock_uom);
    		    }
    			if(a.over_bom_allowance)
    			{
    				frappe.model.set_value(child.doctype, child.name, "bom_allowance", a.over_bom_allowance);
    			}
    			if(a.custom_operation)
    			{
    			    frappe.model.set_value(child.doctype, child.name, "operation", a.custom_operation);
    			}
    			if(a.custom_workstation_type)
    			{
    			    frappe.model.set_value(child.doctype, child.name, "workstation_type", a.custom_workstation_type);
    			}
		});
        set_color(frm);
		frm.refresh_fields("items");
	},
	actual_qty: function(frm, cdt, cdn)
	{
	    var child = locals[cdt][cdn];
        var item_qty = child.actual_qty;
        var total = item_qty*child.bom_allowance/100;
        var final_qty = item_qty+total;
        frappe.model.set_value(child.doctype, child.name, "qty", final_qty);
        frm.refresh_field("items");
	},
	bom_allowance: function(frm, cdt, cdn)
	{
	    var child = locals[cdt][cdn];
        var item_qty = child.actual_qty;
        var total = item_qty*child.bom_allowance/100;
        var final_qty = item_qty+total;
        frappe.model.set_value(child.doctype, child.name, "qty", final_qty);
        frm.refresh_field("items");
	}
});

frappe.ui.form.on('Hns Bom Finish Item', {
    finish_items_add: function(frm)
    {
        set_color(frm);
    },
	item: function(frm, cdt, cdn)
	{
	    var child = locals[cdt][cdn];
		frappe.model.get_value("Item",{"name":child.item_code},["default_bom"],
    		function(a){
    			if(a.default_bom)
    			{
    			    frappe.model.set_value(child.doctype, child.name, "bom", a.default_bom);
    			}
		});
        set_color(frm);
	},
	bom: function(frm, cdt, cdn)
	{
	    var child = locals[cdt][cdn];
	    let promises = [];
	    frappe.db.get_doc('BOM', child.bom)
            .then(doc => {
                let promises = [];

                $.each(doc.items, function(i, d) {
                    let new_row = frm.add_child('hns_bom_item');
                    new_row.item_code = d.item_code;
                    new_row.uom = d.uom;
                    new_row.qty = d.qty;
                    new_row.manufacture_item = child.item;
                    new_row.actual_qty = d.actual_qty;

                    promises.push(
                        new Promise((resolve, reject) => {
                            frappe.model.get_value("Item", {"name": d.item_code}, ["over_bom_allowance", "custom_operation", "custom_workstation_type", "item_name"], (a) => {
                                if(a) {
                                    if(a.item_name) {
                                        new_row.item_name = a.item_name;
                                    }
                                    if(d.bom_allowance)
                                    {
                                        new_row.bom_allowance = d.bom_allowance;
                                    }
                                    else
                                    {
                                        if(a.over_bom_allowance) 
                                            new_row.bom_allowance = a.over_bom_allowance;
                                    }

                                    if(a.custom_operation) {
                                        new_row.operation = a.custom_operation;
                                    }

                                    if(a.custom_workstation_type) {
                                        new_row.workstation_type = a.custom_workstation_type;
                                    }
                                }
                                resolve();
                            });
                        })
                    );
                });

                Promise.all(promises).then(() => {
                    frm.refresh_field("hns_bom_item");
                    set_color(frm);
                });
            })
	},
    mfg_item_qty: function(frm, cdt, cdn)
	{
        let child = locals[cdt][cdn]
        if(frm.doc.hns_bom_item.length && child.mfg_item_qty){
            $.each(frm.doc.hns_bom_item, function(b, n) {
                if(n.manufacture_item === child.item){
                    n.mfg_item_qty = child.mfg_item_qty
                    frm.refresh_field("hns_bom_item");
                }
            })
        }
    }
});

function set_color(frm)
{
    if(frm.doc.finish_items.length > 0)
    {
        $.each(frm.doc.finish_items, function(i, n) {
            if(frm.doc.hns_bom_item.length > 0)
            {
                $.each(frm.doc.hns_bom_item, function(j, v) {
                    j += 1;
                    if(n.item == v.item_code)
                    {
                        document.querySelectorAll("[data-fieldname='item_code']")[j].style.backgroundColor = "#3ccf00";
                    }
                });
            }
        });
    }
}