frappe.ui.form.on('Fiscal Year', {
    before_save:function(frm)
    {
        var sdate = frm.doc.year_start_date.substring(2,4);
        var edate = frm.doc.year_end_date.substring(2,4);
        // let sdate = new Date(frm.doc.year_start_date);
        // let edate = new Date(frm.doc.year_end_date);
        // var slastTwoDigi = sdate.getFullYear() % 100;
        // var elastTwoDigi = edate.getFullYear() % 100;
        var final = sdate+""+edate;
        frm.set_value("custom_hns_fiscal",final);
        frm.refresh_field("custom_hns_fiscal");
    }
});