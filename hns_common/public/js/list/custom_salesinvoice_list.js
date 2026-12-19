hns.extend_listview_event("Sales Invoice", "onload", function (listview) {
    // hns.set_def_session_list_view("Sales Invoice")
    hns.gen_pdf_list(listview)
});