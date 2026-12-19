frappe.require("gstr1.beta.js").then(() => {
    //Refresh filter options
    const original_refresh_filter_options = GSTR1.prototype.refresh_filter_options;

    GSTR1.prototype.refresh_filter_options = function (...args) {
        // call original
        original_refresh_filter_options.apply(this, args);

        // custom logic: refresh download button state
        if (this.tabs["books_tab"] && this.tabs["books_tab"].tabmanager) {
            this.tabs["books_tab"].tabmanager.refresh_download_button();
        }

        if (this.tabs["filed_tab"] && this.tabs["filed_tab"].tabmanager) {
            this.tabs["filed_tab"].tabmanager.refresh_download_button();
        }
    };
    //Refresh filter options End

    //Disable download button if no category selected in BooksTab
    BooksTab.prototype.refresh_download_button = function () {
        // console.log("Line No 16 : ", this.instance.filter_category)
        if (this.download_btn) {
            this.download_btn.prop("disabled", !this.instance.filter_category);
        }
    };
    //Disable download button if no category selected in BooksTab End

    //Back button clears filter and re-disables button in BooksTab
    const original_setup_actions = BooksTab.prototype.setup_actions;

    BooksTab.prototype.setup_actions = function (...args) {
        // call original setup
        original_setup_actions.apply(this, args);

        // disable download button initially
        this.refresh_download_button();

        // bind back button
        const $back = $("#gstr-1-beta-books_tab .tab-back-button");
        if ($back.length) {
            $back.off("click.custom").on("click.custom", () => {
                // console.log("Back button clicked");
                
                // Clear filter category
                this.instance.filter_category = "";

                // Refresh button
                this.refresh_download_button();

                // Show summary
                this.instance.show_summary_view();
            });
        }
    };
    //Back button clears filter and re-disables button in BooksTab End

    //Override Excel download in BooksTab
    const original_download_excel = BooksTab.prototype.download_books_as_excel;

    BooksTab.prototype.download_books_as_excel = function (...args) {
        let category = this.instance.filter_category || "";
        // console.log("Line No 34 : ", category)
        if (category) {
            const url = "india_compliance.gst_india.doctype.gstr_1_beta.gstr_1_export.download_books_as_excel";

            open_url_post(`/api/method/${url}`, {
                company_gstin: this.instance.frm.doc.company_gstin,
                month_or_quarter: this.instance.frm.doc.month_or_quarter,
                year: this.instance.frm.doc.year,
                category: category
            });
        }
        else
        {
            original_download_excel.apply(this, args);
        }  
    };
    //Override Excel download in BooksTab End


    //Disable download button if no category selected in FiledTab
    FiledTab.prototype.refresh_download_button = function () {
        // console.log("Line No 16 : ", this.instance.filter_category)
        if (this.download_btn) {
            this.download_btn.prop("disabled", !this.instance.filter_category);
        }
    };
    //Disable download button if no category selected in FiledTab End


    //Back button clears filter and re-disables button in FiledTab
    const original_filed_setup_actions = FiledTab.prototype.setup_actions;

    FiledTab.prototype.setup_actions = function (...args) {
        // call original setup
        original_filed_setup_actions.apply(this, args);

        // disable download button initially
        this.refresh_download_button();

        // bind back button
        const $back = $("#gstr-1-beta-filed_tab .tab-back-button");
        if ($back.length) {
            $back.off("click.custom").on("click.custom", () => {
                // console.log("Back button clicked");
                
                // Clear filter category
                this.instance.filter_category = "";

                // Refresh button
                this.refresh_download_button();

                // Show summary
                this.instance.show_summary_view();
            });
        }
    };
    //Back button clears filter and re-disables button in FiledTab End

    //Override Excel download in FiledTab
    const original_field_download_excel = FiledTab.prototype.download_filed_as_excel;

    FiledTab.prototype.download_filed_as_excel = function (...args) {
        let category = this.instance.filter_category || "";
        // console.log("Line No 114 : ", category)
        if (category) {
            const url = "india_compliance.gst_india.doctype.gstr_1_beta.gstr_1_export.download_filed_as_excel";

            open_url_post(`/api/method/${url}`, {
                company_gstin: this.instance.frm.doc.company_gstin,
                month_or_quarter: this.instance.frm.doc.month_or_quarter,
                year: this.instance.frm.doc.year,
                category: category
            });
        }
        else
        {
            original_field_download_excel.apply(this, args);
        }  
    };
    //Override Excel download in FiledTab End
});

