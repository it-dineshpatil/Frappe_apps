// Copyright (c) 2024, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Machine Breakdown", {
	// refresh(frm) {

	// },
    start_time: function(frm)
    {
        set_total_hours(frm);
    },
    stop_time: function(frm)
    {
        set_total_hours(frm);
    }
});

function set_total_hours(frm)
{
    if(frm.doc.stop_time && frm.doc.start_time)
    {
        const startTime = new Date(`${frm.doc.date}T${frm.doc.stop_time}`);
        const endTime = new Date(`${frm.doc.date}T${frm.doc.start_time}`);

        const timeDiff = endTime - startTime;

        const diffHours = timeDiff / (1000 * 60 * 60);
        frm.set_value("total_hours", diffHours);
    }
}
