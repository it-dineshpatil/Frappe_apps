frappe.listview_settings["Hns AI Report Prompt"] = {
    onload: function (listview) {
        const btn = listview.page.add_inner_button(__("Download Extension"), function () {
            window.open("/api/method/hns_common.hns_ask_gemini_report.api.download_chrome_extension");
        });
    }
};

