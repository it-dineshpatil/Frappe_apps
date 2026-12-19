frappe.ui.form.on("Hns AI Report Prompt", {
    refresh(frm) {
        frm.add_custom_button(__("Download Extension"), function () {
            window.open("/api/method/hns_common.hns_ask_gemini_report.api.download_chrome_extension");
        });
    }
});
