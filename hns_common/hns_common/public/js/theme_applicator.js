// // theme_applicator.js

// const applyTheme = async () => {
//     try {
//         let themeSettings = null;

//         // Only apply after login, fetch user-specific theme
//         if (frappe.session.user && frappe.session.user !== 'Guest') {
//             // Doc name matches user due to autoname: "field:user"
//             themeSettings = await frappe.call('frappe.client.get', {
//                 doctype: 'My Theme',
//                 name: frappe.session.user
//             }).then(r => r.message);
//         }

//         // If no theme found, skip application (or use global defaults if you add them later)
//         if (!themeSettings) {
//             console.warn("No theme settings found for user. Skipping theme application.");
//             return;
//         }

//         const styleElementId = 'custom-theme-styles';
//         let styleElement = document.getElementById(styleElementId);

//         if (styleElement) {
//             styleElement.remove();
//         }

//         styleElement = document.createElement('style');
//         styleElement.id = styleElementId;

//         let css = `
//             :root {
//                 /* General */
//                 --border-radius: 6px;
//                 --box-shadow: 0 2px 8px rgba(0, 0, 0, 0.07);
//                 --transition: all 0.3s ease;
//                 --text-color: ${themeSettings.input_text_color || '#343a40'};
//                 --text-color-light: #6c757d;
//                 --border-color: ${themeSettings.input_border_color || '#E9ECEF'};
//                 --accent-color: ${themeSettings.accent_color || '#e67e22'};

//                 /* Body & Content */
//                 --background-color: ${themeSettings.body_background_color || '#F4F6F9'};
//                 --card-bg: ${themeSettings.main_body_content_box_background_color || '#FFFFFF'};

//                 /* Navbar */
//                 --navbar-footer-bg: ${themeSettings.navbar_color || '#51c6ea'};
//                 --navbar-text-color: ${themeSettings.navbar_text_color || '#FFFFFF'};

//                 /* Sidebar */
//                 --sidebar-bg: ${themeSettings.sidebar_background_color || '#FFFFFF'};
//                 --sidebar-text-color: ${themeSettings.sidebar_text_color || '#343a40'};

//                 /* Primary Button */
//                 --primary-color: ${themeSettings.button_background_color || '#51c6ea'};
//                 --primary: var(--primary-color);
//                 --button-text-color: ${themeSettings.button_text_color || '#FFFFFF'};
//                 --button-hover-bg: ${themeSettings.button_hover_background_color || '#e67e22'};
//                 --button-hover-text-color: ${themeSettings.button_hover_text_color || '#FFFFFF'};

//                 /* Secondary Button */
//                 --secondary-color: ${themeSettings.secondary_button_background_color || '#F8F9FA'};
//                 --secondary-text-color: ${themeSettings.secondary_button_text_color || '#343a40'};
//                 --secondary-button-hover-bg: ${themeSettings.secondary_button_hover_background_color || '#e67e22'};
//                 --secondary-button-hover-text-color: ${themeSettings.secondary_button_hover_text_color || '#FFFFFF'};

//                 /* Table */
//                 --table-header-bg: ${themeSettings.table_head_background_color || '#E9ECEF'};
//                 --table-head-text-color: ${themeSettings.table_head_text_color || '#343a40'};
//                 --table-body-bg: ${themeSettings.table_body_background_color || '#FFFFFF'};
//                 --table-body-text-color: ${themeSettings.table_body_text_color || '#343a40'};

//                 /* Input Fields */
//                 --input-background-color: ${themeSettings.input_background_color || '#F8F9FA'};
//                 --input-border-color: ${themeSettings.input_border_color || '#E9ECEF'};
//                 --input-text-color: ${themeSettings.input_text_color || '#343a40'};
//                 --input-label-color: ${themeSettings.input_label_color || '#343a40'};
//             }

//             /* General Body & Page Background */
//             body {
//                 background-color: var(--background-color) !important;
//                 color: var(--text-color) !important;
//                 font-family: 'Inter', sans-serif;
//                 line-height: 1.6;
//             }
//             .content.page-container, .page-head {
//                 background-color: var(--background-color) !important;
//             }

//             /* Main Content & Cards */
//             .layout-main-section, .row.form-section.card-section.visible-section, .widget {
//                 background-color: var(--card-bg) !important;
//                 border-radius: var(--border-radius) !important;
//                 box-shadow: var(--box-shadow);
//                 padding: 1.5rem;
//                 border: 1px solid var(--border-color);
//             }
//             .page-form.flex {
//                 background-color: var(--card-bg) !important;
//                 border-radius: var(--border-radius);
//             }

//             /* Navbar */
//             .navbar {
//                 background-color: var(--navbar-footer-bg) !important;
//                 padding: 1rem 2rem;
//                 box-shadow: var(--box-shadow);
//             }
//             .navbar .navbar-brand, .navbar-nav svg, #navbar-breadcrumbs li a, .btn-reset.nav-link span, .btn-reset.nav-link span svg {
//                 color: var(--navbar-text-color) !important;
//                 fill: var(--navbar-text-color) !important;
//                 stroke: var(--navbar-text-color) !important;
//             }
//             #navbar-breadcrumbs li.disabled a {
//                 color: var(--navbar-text-color) !important;
//             }

//             /* Sidebar */
//             .body-sidebar {
//                 background-color: var(--sidebar-bg) !important;
//                 border-right: 1px solid var(--border-color) !important;
//             }
//             .standard-sidebar-item {
//                 border-radius: var(--border-radius);
//                 margin-bottom: 5px;
//             }
//             .standard-sidebar .standard-sidebar-item:not(.selected) a {
//                 color: var(--sidebar-text-color) !important;
//             }
//             .standard-sidebar-section {
//                 width: 100% !important;
//                 background-color: transparent !important;
//             }
//             .sidebar-item-label {
//                 color: var(--sidebar-text-color) !important;
//                 font-weight: 500 !important;
//                 font-size: 14px !important;
//             }
//             .standard-sidebar-item:not(.active):hover .item-anchor {
//                 background-color: #e7f3ff !important;
//             }
//             .standard-sidebar-item:not(.active):hover .sidebar-item-label {
//                 color: var(--primary-color) !important;
//             }
//             .standard-sidebar-item:not(.active):hover .sidebar-item-icon svg {
//                 stroke: var(--primary-color) !important;
//                 fill: none !important;
//             }
//             .standard-sidebar-item.active-sidebar {
//                 border: 2px solid var(--primary-color) !important;
//                 box-shadow: 0 0 10px rgba(81, 198, 234, 0.6) !important;
//                 background-color: var(--primary-color) !important;
//                 color: #FFFFFF !important;
//             }
//             .standard-sidebar-item.active-sidebar .sidebar-item-label {
//                 color: #FFFFFF !important;
//             }
//             .standard-sidebar-item.active-sidebar .sidebar-item-icon svg {
//                 stroke: #FFFFFF !important;
//                 fill: #FFFFFF !important;
//             }

//             /* Buttons */
//             .btn-primary, .btn-primary:active {
//                 background-color: var(--primary-color) !important;
//                 color: var(--button-text-color) !important;
//                 border-color: var(--primary-color) !important;
//                 border-radius: var(--border-radius);
//                 padding: 8px 16px;
//                 font-weight: 500;
//                 border: none;
//             }
//             .btn-primary:hover {
//                 background-color: var(--button-hover-bg) !important;
//                 color: var(--button-hover-text-color) !important;
//                 border-color: var(--button-hover-bg) !important;
//             }
//             .btn.btn-default, .btn-default:active, .btn.btn-secondary {
//                 background-color: var(--secondary-color) !important;
//                 color: var(--secondary-text-color) !important;
//                 border-radius: var(--border-radius);
//                 border: 1px solid var(--border-color);
//             }
//             .btn.btn-default svg, .btn.btn-secondary svg {
//                 fill: var(--secondary-text-color) !important;
//                 stroke: var(--secondary-text-color) !important;
//             }
//             .btn.btn-default:hover, .btn.btn-secondary:hover {
//                 background-color: var(--secondary-button-hover-bg) !important;
//                 color: var(--secondary-button-hover-text-color) !important;
//                 border-color: var(--secondary-button-hover-bg) !important;
//             }
//             .btn.btn-default:hover svg, .btn.btn-secondary:hover svg {
//                 fill: var(--secondary-button-hover-text-color) !important;
//                 stroke: var(--secondary-button-hover-text-color) !important;
//             }

//             /* Tables & List View */
//             .list-row-head {
//                 background-color: var(--table-header-bg) !important;
//                 color: var(--table-head-text-color) !important;
//                 border-radius: var(--border-radius) var(--border-radius) 0 0;
//             }
//             .list-header-subject {
//                 color: var(--table-head-text-color) !important;
//             }
//             .list-row {
//                 background-color: var(--table-body-bg) !important;
//                 color: var(--table-body-text-color) !important;
//                 border-bottom: 1px solid var(--border-color);
//             }
//             .list-row:hover {
//                 background-color: var(--secondary-color) !important;
//             }

//             /* Widgets */
//             .widget.number-widget-box {
//                 background-color: var(--card-bg) !important;
//                 border: 1px solid var(--border-color) !important;
//                 border-radius: var(--border-radius);
//                 padding: 1rem;
//                 box-shadow: var(--box-shadow);
//             }
//             .widget-head, .widget-label, .widget-title, .widget-body, .widget-content div.number {
//                 color: var(--text-color) !important;
//             }

//             /* Input Fields */
//             .form-control, select.form-control, textarea.form-control {
//                 background-color: var(--input-background-color) !important;
//                 border: 1px solid var(--input-border-color) !important;
//                 border-radius: var(--border-radius) !important;
//                 height: 38px;
//                 box-shadow: none !important;
//                 transition: var(--transition) !important;
//             }
//             label.control-label {
//                 color: var(--input-label-color) !important;
//             }
//             .form-control:focus, select.form-control:focus, textarea.form-control:focus {
//                 background-color: #FFFFFF !important;
//                 border: 1px solid var(--accent-color) !important;
//                 box-shadow: 0 0 10px rgba(81, 198, 234, 0.6) !important;
//             }
//             /* Specific styling for select dropdowns to look cleaner */
//             .frappe-control .form-control[data-fieldtype="Select"] {
//                 height: 36px; padding-top: 0; padding-bottom: 0;
//                 -webkit-appearance: none;
//                 -moz-appearance: none;
//                 appearance: none;
//                 background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round' class='feather feather-chevron-down'%3E%3Cpolyline points='6 9 12 15 18 9'%3E%3C/polyline%3E%3C/svg%3E");
//                 background-repeat: no-repeat;
//                 background-position: right 10px center;
//                 padding-right: 30px;
//             }
//             .frappe-control .control-input-wrapper { position: relative; }
//             .frappe-control .control-label {
//                 color: var(--input-label-color) !important;
//                 font-weight: 500; margin-bottom: 6px;
//             }
//             .control-label.reqd::after {
//                 content: " *";
//                 color: #E53E3E !important;
//                 font-weight: 600 !important;
//                 font-size: 1.1em;
//                 position: relative;
//                 top: 1px;
//             }

//             /* Form Tabs */
//             .form-tabs-list {
//                 border-bottom: 1px solid var(--border-color) !important;
//                 margin-bottom: 10px !important;
//             }
//             .form-tabs-list .nav-item {
//                 padding: 4px 0;
//                 margin-right: 28px;
//                 border-bottom: 2px solid transparent;
//                 margin-bottom: -1px;
//             }
//             .form-tabs-list .nav-item .nav-link.active {
//                 font-weight: 600;
//                 border-bottom: 2px solid var(--accent-color) !important;
//             }

//             /* Input Field & Search Bar Styling */
//             .input-group.search-bar.text-muted .form-control {
//                 background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='rgba(255,255,255,0.7)' stroke-width='2' stroke-linecap='round' stroke-linejoin='round' class='feather feather-search'%3E%3Ccircle cx='11' cy='11' r='8'%3E%3C/circle%3E%3Cline x1='21' y1='21' x2='16.65' y2='16.65'%3E%3C/line%3E%3C/svg%3E") !important;
//                 background-repeat: no-repeat !important;
//                 background-position: 12px center !important;
//                 padding-left: 40px !important;
//             }
//             .input-group.search-bar.text-muted .search-icon { display: none !important; }

//             /* Responsive Adjustments */
//             @media (max-width: 992px) {
//                 .navbar { padding: 1rem; }
//                 .layout-main-section { padding: 1rem; }
//             }
//             @media (max-width: 576px) {
//                 .navbar-brand { font-size: 1.2rem; }
//                 .btn-primary, .btn.btn-default { padding: 6px 12px; }
//             }
//         `;

//         styleElement.innerHTML = css;
//         document.head.appendChild(styleElement);

//     } catch (e) {
//         // console.error("Error applying custom theme:", e);
//     }
// };

// // --- Initialization Logic ---

// const initializeTheme = () => {
//     if (typeof frappe !== 'undefined' && frappe.db && frappe.db.get_doc) {
//         applyTheme();
//     } else {
//         setTimeout(initializeTheme, 100);
//     }
// };

// const targetNode = document.body;
// const config = { childList: true, subtree: true };

// const observer = new MutationObserver((mutationsList, obs) => {
//     if (document.body && document.body.classList.contains('frappe-ui') && typeof frappe !== 'undefined' && frappe.db) {
//         initializeTheme();
//         obs.disconnect();
//     }
// });

// observer.observe(targetNode, config);

// setTimeout(() => {
//     if (!document.getElementById('custom-theme-styles')) {
//         console.log("Attempting fallback theme application...");
//         initializeTheme();
//         observer.disconnect();
//     }
// }, 7000);


console.log(">>> theme_applicator.js script STARTING execution. <<<");
let themeApplied = false;

const applyTheme = async (themeSettings) => {
    console.log("--- applyTheme called! ---");
    if (!themeSettings) {
        console.warn("No theme settings provided. Skipping theme application.");
        console.log("--- applyTheme finished (skipped). ---");
        return;
    }

    try {
        const styleElementId = 'custom-theme-styles';
        let styleElement = document.getElementById(styleElementId);

        if (styleElement) {
            console.log("Removing existing style element.");
            styleElement.remove();
        }

        styleElement = document.createElement('style');
        styleElement.id = styleElementId;
        console.log("Creating new style element.");

        let css = `
            :root {
                /* General */
                --border-radius: 6px;
                --box-shadow: 0 2px 8px rgba(0, 0, 0, 0.07);
                --transition: all 0.3s ease;
                --text-color: ${themeSettings.input_text_color || '#343a40'};
                --text-color-light: #6c757d;
                --border-color: ${themeSettings.input_border_color || '#E9ECEF'};
                --accent-color: ${themeSettings.accent_color || '#e67e22'};

                /* Body & Content */
                --background-color: ${themeSettings.body_background_color || '#F4F6F9'};
                --card-bg: ${themeSettings.main_body_content_box_background_color || '#FFFFFF'};

                /* Navbar */
                --navbar-footer-bg: ${themeSettings.navbar_color || '#51c6ea'};
                --navbar-text-color: ${themeSettings.navbar_text_color || '#FFFFFF'};

                /* Sidebar */
                --sidebar-bg: ${themeSettings.sidebar_background_color || '#FFFFFF'};
                --sidebar-text-color: ${themeSettings.sidebar_text_color || '#343a40'};

                /* Primary Button */
                --primary-color: ${themeSettings.button_background_color || '#51c6ea'};
                --primary: var(--primary-color);
                --button-text-color: ${themeSettings.button_text_color || '#FFFFFF'};
                --button-hover-bg: ${themeSettings.button_hover_background_color || '#e67e22'};
                --button-hover-text-color: ${themeSettings.button_hover_text_color || '#FFFFFF'};

                /* Secondary Button */
                --secondary-color: ${themeSettings.secondary_button_background_color || '#F8F9FA'};
                --secondary-text-color: ${themeSettings.secondary_button_text_color || '#343a40'};
                --secondary-button-hover-bg: ${themeSettings.secondary_button_hover_background_color || '#e67e22'};
                --secondary-button-hover-text-color: ${themeSettings.secondary_button_hover_text_color || '#FFFFFF'};

                /* Table */
                --table-header-bg: ${themeSettings.table_head_background_color || '#E9ECEF'};
                --table-head-text-color: ${themeSettings.table_head_text_color || '#343a40'};
                --table-body-bg: ${themeSettings.table_body_background_color || '#FFFFFF'};
                --table-body-text-color: ${themeSettings.table_body_text_color || '#343a40'};

                /* Input Fields */
                --input-background-color: ${themeSettings.input_background_color || '#F8F9FA'};
                --input-border-color: ${themeSettings.input_border_color || '#E9ECEF'};
                --input-text-color: ${themeSettings.input_text_color || '#343a40'};
                --input-label-color: ${themeSettings.input_label_color || '#343a40'};
            }

            /* General Body & Page Background */
            body {
                background-color: var(--background-color) !important;
                color: var(--text-color) !important;
                font-family: 'Inter', sans-serif;
                line-height: 1.6;
            }
            .content.page-container, .page-head {
                background-color: var(--background-color) !important;
            }

            /* Main Content & Cards */
            .layout-main-section, .row.form-section.card-section.visible-section, .widget {
                background-color: var(--card-bg) !important;
                border-radius: var(--border-radius) !important;
                box-shadow: var(--box-shadow);
                padding: 1.5rem;
                border: 1px solid var(--border-color);
            }
            .page-form.flex {
                background-color: var(--card-bg) !important;
                border-radius: var(--border-radius);
            }

            /* Navbar */
            .navbar {
                background-color: var(--navbar-footer-bg) !important;
                padding: 1rem 2rem;
                box-shadow: var(--box-shadow);
            }
            .navbar .navbar-brand, .navbar-nav svg, #navbar-breadcrumbs li a, .btn-reset.nav-link span, .btn-reset.nav-link span svg {
                color: var(--navbar-text-color) !important;
                fill: var(--navbar-text-color) !important;
                stroke: var(--navbar-text-color) !important;
            }
            #navbar-breadcrumbs li.disabled a {
                color: var(--navbar-text-color) !important;
            }

            /* Sidebar */
            .body-sidebar {
                background-color: var(--sidebar-bg) !important;
                border-right: 1px solid var(--border-color) !important;
            }
            .standard-sidebar-item {
                border-radius: var(--border-radius);
                margin-bottom: 5px;
            }
            .standard-sidebar .standard-sidebar-item:not(.selected) a {
                color: var(--sidebar-text-color) !important;
            }
            .standard-sidebar-section {
                width: 100% !important;
                background-color: transparent !important;
            }
            .sidebar-item-label {
                color: var(--sidebar-text-color) !important;
                font-weight: 500 !important;
                font-size: 14px !important;
            }
            .standard-sidebar-item:not(.active):hover .item-anchor {
                background-color: #e7f3ff !important;
            }
            .standard-sidebar-item:not(.active):hover .sidebar-item-label {
                color: var(--primary-color) !important;
            }
            .standard-sidebar-item:not(.active):hover .sidebar-item-icon svg {
                stroke: var(--primary-color) !important;
                fill: none !important;
            }
            .standard-sidebar-item.active-sidebar {
                border: 2px solid var(--primary-color) !important;
                box-shadow: 0 0 10px rgba(81, 198, 234, 0.6) !important;
                background-color: var(--primary-color) !important;
                color: #FFFFFF !important;
            }
            .standard-sidebar-item.active-sidebar .sidebar-item-label {
                color: #FFFFFF !important;
            }
            .standard-sidebar-item.active-sidebar .sidebar-item-icon svg {
                stroke: #FFFFFF !important;
                fill: #FFFFFF !important;
            }

            /* Buttons */
            .btn-primary, .btn-primary:active {
                background-color: var(--primary-color) !important;
                color: var(--button-text-color) !important;
                border-color: var(--primary-color) !important;
                border-radius: var(--border-radius);
                padding: 8px 16px;
                font-weight: 500;
                border: none;
            }
            .btn-primary:hover {
                background-color: var(--button-hover-bg) !important;
                color: var(--button-hover-text-color) !important;
                border-color: var(--button-hover-bg) !important;
            }
            .btn.btn-default, .btn-default:active, .btn.btn-secondary {
                background-color: var(--secondary-color) !important;
                color: var(--secondary-text-color) !important;
                border-radius: var(--border-radius);
                border: 1px solid var(--border-color);
            }
            .btn.btn-default svg, .btn.btn-secondary svg {
                fill: var(--secondary-text-color) !important;
                stroke: var(--secondary-text-color) !important;
            }
            .btn.btn-default:hover, .btn.btn-secondary:hover {
                background-color: var(--secondary-button-hover-bg) !important;
                color: var(--secondary-button-hover-text-color) !important;
                border-color: var(--secondary-button-hover-bg) !important;
            }
            .btn.btn-default:hover svg, .btn.btn-secondary:hover svg {
                fill: var(--secondary-button-hover-text-color) !important;
                stroke: var(--secondary-button-hover-text-color) !important;
            }

            /* Tables & List View */
            .list-row-head {
                background-color: var(--table-header-bg) !important;
                color: var(--table-head-text-color) !important;
                border-radius: var(--border-radius) var(--border-radius) 0 0;
            }
            .list-header-subject {
                color: var(--table-head-text-color) !important;
            }
            .list-row {
                background-color: var(--table-body-bg) !important;
                color: var(--table-body-text-color) !important;
                border-bottom: 1px solid var(--border-color);
            }
            .list-row:hover {
                background-color: var(--secondary-color) !important;
            }

            /* Widgets */
            .widget.number-widget-box {
                background-color: var(--card-bg) !important;
                border: 1px solid var(--border-color) !important;
                border-radius: var(--border-radius);
                padding: 1rem;
                box-shadow: var(--box-shadow);
            }
            .widget-head, .widget-label, .widget-title, .widget-body, .widget-content div.number {
                color: var(--text-color) !important;
            }

            /* Input Fields */
            .form-control, select.form-control, textarea.form-control {
                background-color: var(--input-background-color) !important;
                border: 1px solid var(--input-border-color) !important;
                border-radius: var(--border-radius) !important;
                height: 38px;
                box-shadow: none !important;
                transition: var(--transition) !important;
            }
            label.control-label {
                color: var(--input-label-color) !important;
            }
            .form-control:focus, select.form-control:focus, textarea.form-control:focus {
                background-color: #FFFFFF !important;
                border: 1px solid var(--accent-color) !important;
                box-shadow: 0 0 10px rgba(81, 198, 234, 0.6) !important;
            }
            /* Specific styling for select dropdowns to look cleaner */
            .frappe-control .form-control[data-fieldtype="Select"] {
                height: 36px; padding-top: 0; padding-bottom: 0;
                -webkit-appearance: none;
                -moz-appearance: none;
                appearance: none;
                background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round' class='feather feather-chevron-down'%3E%3Cpolyline points='6 9 12 15 18 9'%3E%3C/polyline%3E%3C/svg%3E");
                background-repeat: no-repeat;
                background-position: right 10px center;
                padding-right: 30px;
            }
            .frappe-control .control-input-wrapper { position: relative; }
            .frappe-control .control-label {
                color: var(--input-label-color) !important;
                font-weight: 500; margin-bottom: 6px;
            }
            .control-label.reqd::after {
                content: " *";
                color: #E53E3E !important;
                font-weight: 600 !important;
                font-size: 1.1em;
                position: relative;
                top: 1px;
            }

            /* Form Tabs */
            .form-tabs-list {
                border-bottom: 1px solid var(--border-color) !important;
                margin-bottom: 10px !important;
            }
            .form-tabs-list .nav-item {
                padding: 4px 0;
                margin-right: 28px;
                border-bottom: 2px solid transparent;
                margin-bottom: -1px;
            }
            .form-tabs-list .nav-item .nav-link.active {
                font-weight: 600;
                border-bottom: 2px solid var(--accent-color) !important;
            }

            /* Input Field & Search Bar Styling */
            .input-group.search-bar.text-muted .form-control {
                background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='rgba(255,255,255,0.7)' stroke-width='2' stroke-linecap='round' stroke-linejoin='round' class='feather feather-search'%3E%3Ccircle cx='11' cy='11' r='8'%3E%3C/circle%3E%3Cline x1='21' y1='21' x2='16.65' y2='16.65'%3E%3C/line%3E%3C/svg%3E") !important;
                background-repeat: no-repeat !important;
                background-position: 12px center !important;
                padding-left: 40px !important;
            }
            .input-group.search-bar.text-muted .search-icon { display: none !important; }

            /* Responsive Adjustments */
            @media (max-width: 992px) {
                .navbar { padding: 1rem; }
                .layout-main-section { padding: 1rem; }
            }
            @media (max-width: 576px) {
                .navbar-brand { font-size: 1.2rem; }
                .btn-primary, .btn.btn-default { padding: 6px 12px; }
            }
        `;

        styleElement.innerHTML = css;
        document.head.appendChild(styleElement);
        console.log("Custom theme styles applied successfully.");
        console.log("--- applyTheme finished successfully. ---");
    } catch (e) {
        console.error("Error applying theme:", e);
        console.log("--- applyTheme finished with error. ---");
    }
};


// --- Initialization Logic ---

const initializeTheme = async () => {
    console.log("initializeTheme called. Checking themeApplied flag...");
    if (themeApplied) {
        console.log("Theme already applied. Skipping initializeTheme.");
        return;
    }

    if (typeof frappe !== 'undefined' && frappe.db && frappe.db.get_doc) {
        console.log("Frappe is ready. Checking for user theme...");
        try {
            const response = await frappe.call('hns_common.hns_common.doctype.my_theme.my_theme.get_user_theme', {
                user: frappe.session.user
            });
            const themeSettings = response.message;

            if (themeSettings) {
                console.log("User theme found. Calling applyTheme.");
                await applyTheme(themeSettings);
                themeApplied = true;
                console.log("Set themeApplied to true.");
            } else {
                console.log("No theme settings found for user. Skipping theme application.");
            }
        } catch (e) {
            console.error("Error checking theme existence:", e);
            console.log("Skipping theme application due to configuration issue.");
        }
    } else {
        console.log("Frappe not ready. Waiting for observer or fallback.");
    }
};

const targetNode = document.body;
const config = { childList: true, subtree: true };

const observer = new MutationObserver((mutationsList, obs) => {
    console.log("MutationObserver triggered. Checking conditions...");
    if (document.body && document.body.classList.contains('frappe-ui') && typeof frappe !== 'undefined' && frappe.db) {
        console.log("Observer conditions met. Initializing theme.");
        initializeTheme();
        obs.disconnect();
    }
});

observer.observe(targetNode, config);

setTimeout(() => {
    if (!themeApplied) {
        console.log("Attempting fallback theme application...");
        initializeTheme();
        observer.disconnect();
    }
}, 7000);