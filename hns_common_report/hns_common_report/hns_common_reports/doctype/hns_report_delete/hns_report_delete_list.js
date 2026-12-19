hns.extend_listview_event("Hns Report Delete", "onload", function (listview) {    
     listview.page.add_inner_button(__("Delete Report"), function () {
            var checked_items = cur_list.get_checked_items(true);
            // console.log("line 4",checked_items)
            if(checked_items.length > 0)
            {
                let report_list = checked_items.join(",");
                frappe.dom.freeze(__("Delete Report Please Wait..."));
                frappe.call({
                    method: 'hns_common_report.hns_common_reports.doctype.hns_report_delete.hns_report_delete.bulk_report_delete',
                    args: {report_list: report_list},
                    callback: function(r) {
                        frappe.dom.unfreeze();
                        if(r.message)
                        {
                            listview.refresh();
                        }
                    }
                });
            }
            else
            {
                frappe.throw('Please Select Report Delete List.');
            }
        }).css({
            'background-color': '#000','color': 'white',
        });
})