frappe.listview_settings['Hns Default Data'] = {
	onload: function(listview){
		// console.log("hiii");
        listview.page.add_inner_button(__("Generate Default Entry"), function () {
            var checked_items = cur_list.get_checked_items(true);
            // console.log(checked_items.length)
            if(checked_items.length > 0)
            {
                frappe.dom.freeze(__("Generate Default Record Please Wait..."));
                frappe.call({
                    method: 'hns_common.custom_default_entry.generate_default_entry',
                    args: {chk_list: checked_items},
                    callback: function(r) {
                        frappe.dom.unfreeze();
                        if(r.message)
                        {
                            listview.refresh();
                            frappe.msgprint(__(r.message));
                        }
                    }
                });
            }
            else
            {
                frappe.throw('Please Select Default Data List.');
            }
        }).css({
            'background-color': '#000','color': 'white',
        });
	}
}
