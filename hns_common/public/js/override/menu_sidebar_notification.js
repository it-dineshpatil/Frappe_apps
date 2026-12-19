$(function () {
    let sidebar_categories = [
        { id: "notifications", label: __("Notifications", null, "Workspace Category") },
    ];
    setTimeout(() => {
        // make_sidebar(sidebar_categories)
    }, 1000);
    
})
    // let fy = $(`<button class="btn-reset dropdown-item" onclick="return show_df_session_dialog_box(false)" style="width: auto;color: #e03636;font-weight: bold; ">${frappe.boot.page_company_info} ${" - "} ${frappe.boot.df_fiscal_year}</button>`)
    // $(".standard-sidebar-section.nested-container").last().before(fy)
      


make_sidebar = function(sidebar_categories) {
    // if (this.sidebar.find(".standard-sidebar-section")[0]) {
    // 	this.sidebar.find(".standard-sidebar-section").remove();
    // }

    sidebar_categories.forEach((category) => {
        // root_pages = this.private_pages.filter(
        // 	(page) => page.parent_page == "" || page.parent_page == null
        // );

        // root_pages = root_pages.uniqBy((d) => d.title);
        // this.build_sidebar_section(category, root_pages);
        this.build_sidebar_section(category);
    });

    // Scroll sidebar to selected page if it is not in viewport.
    // this.sidebar.find(".selected").length &&
    // 	!frappe.dom.is_element_in_viewport(this.sidebar.find(".selected")) &&
    // 	this.sidebar.find(".selected")[0].scrollIntoView();

    // this.remove_sidebar_skeleton();
}



build_sidebar_section= function(category) {
    let sidebar_section = $(
        `<div class="standard-sidebar-section nested-container" data-title="${category.id}"></div>`
    );

    $title = $(`<div class="standard-sidebar-section nested-container" data-title="${category.id}"><button class="btn-reset standard-sidebar-label">
        <span>${frappe.utils.icon("es-line-down", "xs")}</span>
        <span class="section-title">${category.label}<span>
    </button></div>`)//.appendTo(sidebar_section);
    $title.attr({
        "aria-label": __("Toggle Section: {0}", [category.label]),
        "aria-expanded": "true",
    });
    $(".standard-sidebar-section.nested-container").last().before($title)

    // this.prepare_sidebar(root_pages, sidebar_section, this.sidebar);

    $title.on("click", (e) => {
        const $e = $(e.target);
        const href = $e.find("span use").attr("href");
        const isCollapsed = href === "#es-line-down";
        let icon = isCollapsed ? "#es-line-right-chevron" : "#es-line-down";
        $e.find("span use").attr("href", icon);
        $e.parent().find(".sidebar-item-container").toggleClass("hidden");
        $e.attr("aria-expanded", String(!isCollapsed));
    });

    // if (Object.keys(root_pages).length === 0) {
    // 	sidebar_section.addClass("hidden");
    // }

    // $(".item-anchor").on("click", () => {
    // 	$(".list-sidebar.hidden-xs.hidden-sm").removeClass("opened");
    // 	$(".close-sidebar").css("display", "none");
    // 	$("body").css("overflow", "auto");
    // });

    // if (
    // 	sidebar_section.find(".sidebar-item-container").length &&
    // 	sidebar_section.find("> [item-is-hidden='0']").length == 0
    // ) {
    // 	sidebar_section.addClass("hidden show-in-edit-mode");
    // }
}
