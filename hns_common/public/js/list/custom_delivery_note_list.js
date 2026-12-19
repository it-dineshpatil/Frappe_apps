hns.extend_listview_event("Delivery Note", "onload", function (listview) {
    // hns.set_def_session_list_view("Delivery Note")
    hns.gen_pdf_list(listview)
});