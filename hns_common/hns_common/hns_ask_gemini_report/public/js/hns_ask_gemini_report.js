frappe.provide("hns_common.hns_ask_gemini_report");

hns_common.hns_ask_gemini_report.ReportPrompt = {
    prompt_cache: {},

    init: function () {
        this.setup_query_report_interceptor();
        this.bind_route_events();
    },

    setup_query_report_interceptor: function () {
        const me = this;
        if (frappe.views && frappe.views.QueryReport) {
            me.patch_query_report(frappe.views.QueryReport);
        }

        if (frappe.views) {
            let _qr = frappe.views.QueryReport;
            try {
                Object.defineProperty(frappe.views, "QueryReport", {
                    configurable: true,
                    enumerable: true,
                    get: function () {
                        return _qr;
                    },
                    set: function (val) {
                        _qr = val;
                        me.patch_query_report(val);
                    }
                });
            } catch (e) {
                // Ignore if property is non-configurable
            }
        }
    },

    patch_query_report: function (QueryReportClass) {
        if (!QueryReportClass || QueryReportClass._hns_report_prompt_patched) return;
        QueryReportClass._hns_report_prompt_patched = true;

        const original_load_report = QueryReportClass.prototype.load_report;
        const me = this;

        QueryReportClass.prototype.load_report = function (route_options) {
            const res = original_load_report.apply(this, arguments);
            const report_inst = this;
            if (res && res.then) {
                res.then(() => {
                    setTimeout(() => me.attach_button(report_inst), 100);
                });
            } else {
                setTimeout(() => me.attach_button(report_inst), 100);
            }
            return res;
        };

        const original_refresh = QueryReportClass.prototype.refresh;
        QueryReportClass.prototype.refresh = function () {
            const res = original_refresh.apply(this, arguments);
            const report_inst = this;
            if (res && res.then) {
                res.then(() => {
                    setTimeout(() => me.attach_button(report_inst), 50);
                });
            } else {
                setTimeout(() => me.attach_button(report_inst), 300);
            }
            return res;
        };

        const original_render_datatable = QueryReportClass.prototype.render_datatable;
        if (original_render_datatable) {
            QueryReportClass.prototype.render_datatable = function () {
                const res = original_render_datatable.apply(this, arguments);
                setTimeout(() => me.attach_button(this), 50);
                return res;
            };
        }

        const original_add_card = QueryReportClass.prototype.add_card_button_to_toolbar;
        if (original_add_card) {
            QueryReportClass.prototype.add_card_button_to_toolbar = function () {
                const res = original_add_card.apply(this, arguments);
                setTimeout(() => me.attach_button(this), 50);
                return res;
            };
        }
    },

    get_current_route: function () {
        const route = frappe.get_route ? frappe.get_route() : null;
        return Array.isArray(route) ? route : [];
    },

    bind_route_events: function () {
        const me = this;
        if (frappe.router && frappe.router.on) {
            frappe.router.on("change", () => {
                const route = me.get_current_route();
                if (route[0] === "query-report" || route[0] === "report") {
                    const r_name = route[1];
                    if (r_name && me.prompt_cache) {
                        delete me.prompt_cache[r_name];
                    }
                }
                setTimeout(() => me.check_and_attach(), 300);
                setTimeout(() => me.check_and_attach(), 800);
                setTimeout(() => me.check_and_attach(), 1500);
                setTimeout(() => me.check_and_attach(), 2500);
            });
        }

        let ajax_debounce = null;
        $(document).on("ajaxComplete", () => {
            const route = me.get_current_route();
            if (route[0] === "query-report" || route[0] === "report") {
                clearTimeout(ajax_debounce);
                ajax_debounce = setTimeout(() => me.check_and_attach(), 200);
            }
        });
    },

    check_and_attach: function () {
        const route = this.get_current_route();
        if (!route.length) return;

        if (route[0] === "query-report") {
            if (frappe.query_report) {
                this.attach_button(frappe.query_report);
            } else if (frappe.views && frappe.views.query_reports && frappe.views.query_reports[route[1]]) {
                this.attach_button(frappe.views.query_reports[route[1]]);
            }
        } else if (route[0] === "report" && window.cur_list && window.cur_list.page) {
            this.attach_button_to_page(window.cur_list.page, route[1]);
        }
    },

    attach_button: function (report_instance) {
        if (!report_instance || !report_instance.page || !report_instance.page.inner_toolbar) return;
        const report_name = report_instance.report_name || this.get_current_route()[1] || null;
        if (!report_name) return;
        this.attach_button_to_page(report_instance.page, report_name);
    },

    attach_button_to_page: function (page, report_name) {
        if (!page || !page.inner_toolbar || !report_name) return;

        const $toolbar = $(page.inner_toolbar);
        const existing_btn = $toolbar.find(".hns-report-prompt-btn");
        if (existing_btn.length && existing_btn.attr("data-report") === report_name) {
            return;
        }

        if (this.prompt_cache && this.prompt_cache[report_name] !== undefined) {
            this.render_toolbar_button($toolbar, report_name, this.prompt_cache[report_name]);
            return;
        }

        if ($toolbar.data("hns-loading-report") === report_name) {
            return;
        }

        $toolbar.data("hns-loading-report", report_name);

        frappe.call({
            method: "hns_common.hns_ask_gemini_report.api.get_report_prompts",
            args: { report_name: report_name },
            callback: (r) => {
                $toolbar.removeData("hns-loading-report");
                const prompts = r.message || [];
                if (!this.prompt_cache) this.prompt_cache = {};
                this.prompt_cache[report_name] = prompts;
                this.render_toolbar_button($toolbar, report_name, prompts);
            },
            error: () => {
                $toolbar.removeData("hns-loading-report");
            }
        });
    },

    has_report_data: function () {
        if (frappe.query_report && frappe.query_report.data && frappe.query_report.data.length > 0) {
            return true;
        }
        if (window.cur_list && window.cur_list.data && window.cur_list.data.length > 0) {
            return true;
        }
        return false;
    },

    notify_no_data: function () {
        frappe.msgprint({
            title: __("Data Not Available"),
            indicator: "orange",
            message: __("Data is not available. Please run the report first.")
        });
        frappe.show_alert({
            message: __("Data is not available. Please run the report first."),
            indicator: "orange"
        });
    },

    handle_add_prompt: function (report_name, parent_dialog, event) {
        if (event) event.preventDefault();
        if (this.prompt_cache) {
            delete this.prompt_cache[report_name];
        }
        if (event && (event.ctrlKey || event.metaKey)) {
            window.open(`/app/hns-ai-report-prompt/new?report=${encodeURIComponent(report_name)}`, "_blank");
            return;
        }

        if (parent_dialog) {
            let add_dialog_opened = false;
            const launch_add = () => {
                if (add_dialog_opened) return;
                add_dialog_opened = true;
                this.prompt_new_dialog(report_name, parent_dialog);
            };

            parent_dialog.$wrapper.one("hidden.bs.modal", launch_add);
            parent_dialog.hide();
            setTimeout(launch_add, 300);
        } else {
            this.prompt_new_dialog(report_name);
        }
    },

    handle_manage_prompts: function (report_name, event) {
        if (event) event.preventDefault();
        if (event && (event.ctrlKey || event.metaKey)) {
            window.open(`/app/hns-ai-report-prompt?report=${encodeURIComponent(report_name)}`, "_blank");
            return;
        }
        frappe.route_options = { report: report_name };
        if (frappe.get_route_str() === "List/Hns AI Report Prompt/List") {
            if (window.cur_list) {
                window.cur_list.filter_area.clear();
                window.cur_list.filter_area.add([["Hns AI Report Prompt", "report", "=", report_name]]);
            }
        } else {
            frappe.set_route("List", "Hns AI Report Prompt");
        }
    },

    render_toolbar_button: function ($toolbar, report_name, prompts) {
        $toolbar.find(".hns-report-toolbar-group, .hns-report-prompt-btn").remove();

        let $btn;
        if (prompts && prompts.length > 0) {
            $btn = $(`
                <button type="button" class="btn btn-default ellipsis hns-report-prompt-btn hns-free-ai-btn" data-report="${frappe.utils.escape_html(report_name)}" data-label="Ask Gemini" title="${__("Ask Gemini about {0}", [report_name])}">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#2563eb" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M12 2v4M12 18v4M4.93 4.93l2.83 2.83M16.24 16.24l2.83 2.83M2 12h4M18 12h4M4.93 19.07l2.83-2.83M16.24 7.76l2.83-2.83"/>
                    </svg>
                    <span>${__("Ask Gemini")}</span>
                </button>
            `);

            $btn.on("click", (e) => {
                e.preventDefault();
                if (!this.has_report_data()) {
                    this.notify_no_data();
                    return;
                }
                this.open_prompt_dialog(report_name);
            });
        } else {
            $btn = $(`
                <button type="button" class="btn btn-default ellipsis hns-report-prompt-btn hns-add-prompt-btn" data-report="${frappe.utils.escape_html(report_name)}" data-label="Add Prompt" title="${__("Add Prompt for {0}", [report_name])}">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#2563eb" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                        <line x1="12" y1="5" x2="12" y2="19"></line>
                        <line x1="5" y1="12" x2="19" y2="12"></line>
                    </svg>
                    <span>${__("Add Prompt")}</span>
                </button>
            `);

            $btn.on("click", (e) => {
                this.handle_add_prompt(report_name, null, e);
            });
        }

        const $actions = $toolbar.find('.inner-group-button[data-label="Actions"], .inner-group-button');
        if ($actions.length) {
            $btn.insertBefore($actions.first());
        } else {
            $toolbar.append($btn);
        }
        $toolbar.removeClass("hide");
    },

    open_prompt_dialog: function (report_name, selected_prompt_identifier) {
        if (!this.has_report_data()) {
            this.notify_no_data();
            return;
        }

        const handle_prompts = (prompts) => {
            if (frappe.query_report && frappe.query_report.page && frappe.query_report.page.inner_toolbar) {
                this.render_toolbar_button($(frappe.query_report.page.inner_toolbar), report_name, prompts);
            }
            this.render_dialog(report_name, prompts, selected_prompt_identifier);
        };

        if (this.prompt_cache && this.prompt_cache[report_name] !== undefined) {
            handle_prompts(this.prompt_cache[report_name]);
            return;
        }

        frappe.call({
            method: "hns_common.hns_ask_gemini_report.api.get_report_prompts",
            args: { report_name: report_name },
            freeze: true,
            freeze_message: __("Loading AI Prompts..."),
            callback: (r) => {
                const prompts = r.message || [];
                if (!this.prompt_cache) this.prompt_cache = {};
                this.prompt_cache[report_name] = prompts;
                handle_prompts(prompts);
            }
        });
    },

    render_dialog: function (report_name, prompts, selected_prompt_identifier) {
        let selected_idx = 0;
        if (selected_prompt_identifier && prompts && prompts.length > 0) {
            const found_idx = prompts.findIndex(p =>
                p.name === selected_prompt_identifier ||
                p.short_name === selected_prompt_identifier ||
                p.prompt === selected_prompt_identifier ||
                (typeof selected_prompt_identifier === "object" && p.name === selected_prompt_identifier.name)
            );
            if (found_idx !== -1) {
                selected_idx = found_idx;
            } else {
                selected_idx = prompts.length - 1;
            }
        }

        let selected_prompt_text = (prompts.length > 0 && prompts[selected_idx]) ? prompts[selected_idx].prompt : "";

        let prompt_cards_html = "";
        if (prompts.length > 0) {
            prompt_cards_html = `
                <div style="font-size: 12px; font-weight: 600; color: #4b5563; margin-bottom: 6px; text-transform: uppercase; letter-spacing: 0.5px;">
                    ${__("Available Prompts ({0})", [prompts.length])}
                </div>
                <div class="hns-prompt-list">
                    ${prompts.map((p, idx) => {
                        const display_text = (p.short_name && p.short_name.trim()) ? p.short_name.trim() : p.prompt;

                        return `
                            <div class="hns-prompt-card ${idx === selected_idx ? 'selected' : ''}" data-idx="${idx}">
                                <div class="hns-prompt-radio"></div>
                                <div style="flex: 1; min-width: 0;">
                                    <div style="display: flex; align-items: flex-start; justify-content: space-between; gap: 8px;">
                                        <div class="hns-prompt-text-preview" style="font-size: 13px; line-height: 1.45; word-break: break-word;">
                                            ${frappe.utils.escape_html(display_text)}
                                        </div>
                                        <div class="hns-prompt-card-actions" style="display: inline-flex; align-items: center; gap: 4px; flex-shrink: 0; margin-left: 8px;">
                                            <button type="button" class="btn btn-xs btn-default hns-edit-prompt-btn" data-idx="${idx}" title="${__("Edit Prompt")}" style="padding: 2px 6px; font-size: 11px; display: inline-flex; align-items: center; border-radius: 4px;">
                                                <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                                    <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path>
                                                    <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>
                                                </svg>
                                            </button>
                                            <button type="button" class="btn btn-xs btn-default hns-delete-prompt-btn" data-idx="${idx}" title="${__("Delete Prompt")}" style="padding: 2px 6px; font-size: 11px; display: inline-flex; align-items: center; border-radius: 4px;">
                                                <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="#ef4444" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                                                    <polyline points="3 6 5 6 21 6"></polyline>
                                                    <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                                                </svg>
                                            </button>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        `;
                    }).join("")}
                </div>
            `;
        } else {
            prompt_cards_html = `
                <div style="padding: 16px; background: #f9fafb; border: 1px dashed #d1d5db; border-radius: 8px; text-align: center;">
                    <div style="font-size: 13px; color: #6b7280; margin-bottom: 8px;">
                        ${__("No prompts configured for report: <b>{0}</b>", [report_name])}
                    </div>
                    <button type="button" class="btn btn-xs btn-default hns-empty-add-prompt-btn" style="display: inline-flex; align-items: center; gap: 4px;">
                        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="5" x2="12" y2="19"></line><line x1="5" y1="12" x2="19" y2="12"></line></svg>
                        <span>${__("Add New Prompt for this Report")}</span>
                    </button>
                </div>
            `;
        }

        const dialog_html = `
            <div class="hns-prompt-dialog-body">
                ${prompt_cards_html}

                <div>
                    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px;">
                        <label style="font-size: 12px; font-weight: 600; color: #4b5563; text-transform: uppercase; letter-spacing: 0.5px; margin: 0;">
                            ${__("Prompt to Ask (Editable)")}
                        </label>
                        <span style="font-size: 11px; color: #9ca3af;">${__("You can modify the prompt before submitting")}</span>
                    </div>
                    <textarea class="hns-prompt-textarea" id="hns-prompt-editor" placeholder="${__("Type or select a prompt...")}">${frappe.utils.escape_html(selected_prompt_text)}</textarea>
                </div>
            </div>
        `;

        const dialog = new frappe.ui.Dialog({
            title: `<div style="display:flex; align-items:center; gap:8px;">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#2563eb" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M12 2v4M12 18v4M4.93 4.93l2.83 2.83M16.24 16.24l2.83 2.83M2 12h4M18 12h4M4.93 19.07l2.83-2.83M16.24 7.76l2.83-2.83"/>
                </svg>
                <span>${__("Ask Gemini - {0}", [report_name])}</span>
            </div>`,
            size: "large",
            fields: [
                {
                    fieldtype: "HTML",
                    fieldname: "prompt_html",
                    options: dialog_html
                }
            ],
            primary_action_label: __("✨ Ask Gemini (with Screen Data)"),
            primary_action: () => {
                if (!this.has_report_data()) {
                    this.notify_no_data();
                    return;
                }

                const prompt_val = dialog.$wrapper.find("#hns-prompt-editor").val().trim();
                if (!prompt_val) {
                    frappe.show_alert({ message: __("Please select or enter a prompt."), indicator: "orange" });
                    return;
                }

                let short_name_val = "";
                const $selected_card = dialog.$wrapper.find(".hns-prompt-card.selected");
                if ($selected_card.length) {
                    const card_idx = parseInt($selected_card.data("idx"), 10);
                    if (prompts && prompts[card_idx]) {
                        short_name_val = (prompts[card_idx].short_name || "").trim();
                    }
                }
                if (!short_name_val) {
                    short_name_val = prompt_val.substring(0, 50);
                }

                dialog.hide();
                this.trigger_desktop_gemini(prompt_val, report_name, short_name_val);
            }
        });

        dialog.add_custom_action(__("Copy Only"), () => {
            if (!this.has_report_data()) {
                this.notify_no_data();
                return;
            }

            const prompt_val = dialog.$wrapper.find("#hns-prompt-editor").val().trim();
            if (prompt_val) {
                const full_prompt = this.build_full_prompt(prompt_val, report_name);
                this.copy_to_clipboard(full_prompt);
                frappe.show_alert({ message: __("Prompt + Report Screen Data copied!"), indicator: "green" });
                dialog.hide();
            }
        });

        dialog.show();

        const $modal_actions = dialog.$wrapper.find(".modal-header .modal-actions");
        if ($modal_actions.length) {
            $modal_actions.css({
                "display": "flex",
                "align-items": "center",
                "gap": "6px"
            });
        }

        const $add_prompt_btn = $(`
            <button type="button" class="btn btn-xs hns-add-prompt-btn hns-dialog-add-prompt-btn" style="margin-right: 4px;" title="${__("Add Prompt for {0}", [report_name])}">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#2563eb" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                    <line x1="12" y1="5" x2="12" y2="19"></line>
                    <line x1="5" y1="12" x2="19" y2="12"></line>
                </svg>
                <span>${__("Add Prompt")}</span>
            </button>
        `);

        const $manage_prompt_btn = $(`
            <button type="button" class="btn btn-xs hns-manage-prompt-btn hns-dialog-manage-prompt-btn" style="margin-right: 4px;" title="${__("Manage Prompts for {0}", [report_name])}">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#4b5563" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <line x1="8" y1="6" x2="21" y2="6"></line>
                    <line x1="8" y1="12" x2="21" y2="12"></line>
                    <line x1="8" y1="18" x2="21" y2="18"></line>
                    <line x1="3" y1="6" x2="3.01" y2="6"></line>
                    <line x1="3" y1="12" x2="3.01" y2="12"></line>
                    <line x1="3" y1="18" x2="3.01" y2="18"></line>
                </svg>
                <span>${__("Manage Prompt")}</span>
            </button>
        `);

        const $close_btn = dialog.$wrapper.find(".modal-header .btn-modal-close, .modal-header [data-dismiss='modal']");
        if ($close_btn.length) {
            $close_btn.before($add_prompt_btn);
            $close_btn.before($manage_prompt_btn);
        } else if ($modal_actions.length) {
            $modal_actions.append($add_prompt_btn);
            $modal_actions.append($manage_prompt_btn);
        } else {
            dialog.$wrapper.find(".modal-header").append($add_prompt_btn).append($manage_prompt_btn);
        }

        $add_prompt_btn.on("click", (e) => this.handle_add_prompt(report_name, dialog, e));
        $manage_prompt_btn.on("click", (e) => {
            dialog.hide();
            this.handle_manage_prompts(report_name, e);
        });
        dialog.$wrapper.find(".hns-empty-add-prompt-btn").on("click", (e) => this.handle_add_prompt(report_name, dialog, e));

        dialog.$wrapper.find(".hns-prompt-card").on("click", function (e) {
            if ($(e.target).closest(".hns-edit-prompt-btn, .hns-delete-prompt-btn").length) {
                return;
            }
            dialog.$wrapper.find(".hns-prompt-card").removeClass("selected");
            $(this).addClass("selected");
            const idx = parseInt($(this).attr("data-idx"), 10);
            if (prompts[idx]) {
                dialog.$wrapper.find("#hns-prompt-editor").val(prompts[idx].prompt);
            }
        });

        dialog.$wrapper.find(".hns-edit-prompt-btn").on("click", (e) => {
            e.preventDefault();
            e.stopPropagation();
            const idx = parseInt($(e.currentTarget).attr("data-idx"), 10);
            const prompt_doc = prompts[idx];
            if (!prompt_doc) return;

            if (e.ctrlKey || e.metaKey) {
                delete this.prompt_cache[report_name];
                window.open(`/app/hns-ai-report-prompt/${encodeURIComponent(prompt_doc.name)}`, "_blank");
                return;
            }

            let edit_dialog_opened = false;
            const launch_edit = () => {
                if (edit_dialog_opened) return;
                edit_dialog_opened = true;
                this.prompt_edit_dialog(report_name, prompt_doc, dialog);
            };

            dialog.$wrapper.one("hidden.bs.modal", launch_edit);
            dialog.hide();
            setTimeout(launch_edit, 300);
        });

        dialog.$wrapper.find(".hns-delete-prompt-btn").on("click", (e) => {
            e.preventDefault();
            e.stopPropagation();
            const idx = parseInt($(e.currentTarget).attr("data-idx"), 10);
            const prompt_doc = prompts[idx];
            if (!prompt_doc) return;

            frappe.confirm(__("Are you sure you want to delete this prompt?"), () => {
                frappe.call({
                    method: "hns_common.hns_ask_gemini_report.api.delete_report_prompt",
                    args: { prompt_name: prompt_doc.name },
                    freeze: true,
                    freeze_message: __("Deleting Prompt..."),
                    callback: (r) => {
                        if (!r.exc) {
                            frappe.show_alert({ message: __("Prompt deleted successfully!"), indicator: "orange" });
                            this.log_report_query(report_name, prompt_doc.prompt, prompt_doc.short_name, "Delete");
                            if (this.prompt_cache) {
                                delete this.prompt_cache[report_name];
                            }
                            if (dialog && dialog.$wrapper) {
                                dialog.$wrapper.remove();
                            }
                            this.open_prompt_dialog(report_name);
                        }
                    }
                });
            });
        });

        if (selected_idx > 0) {
            const $selected_card = dialog.$wrapper.find(`.hns-prompt-card[data-idx="${selected_idx}"]`);
            if ($selected_card.length) {
                setTimeout(() => {
                    $selected_card[0].scrollIntoView({ block: "nearest", behavior: "smooth" });
                }, 100);
            }
        }
    },

    bind_required_field_validation: function (dialog, fieldname, empty_message) {
        const field = dialog.fields_dict[fieldname];
        const $wrapper = field.$wrapper;
        const $input = $wrapper.find("input, textarea").first();

        if (!$wrapper.find("label.control-label .text-danger, label.control-label .reqd").length) {
            $wrapper.find("label.control-label").append(' <span class="text-danger">*</span>');
        }

        const clear_error = () => {
            $wrapper.find(".hns-dialog-error-msg").remove();
            $input.css({
                "border-color": "",
                "box-shadow": ""
            });
        };

        const show_error = (msg) => {
            clear_error();
            $input.css({
                "border-color": "#ef4444",
                "box-shadow": "0 0 0 1px #ef4444"
            });
            $wrapper.append(`
                <div class="hns-dialog-error-msg" style="color: #ef4444; font-size: 12px; margin-top: 6px; display: flex; align-items: center; gap: 4px;">
                    <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#ef4444" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                        <circle cx="12" cy="12" r="10"></circle>
                        <line x1="12" y1="8" x2="12" y2="12"></line>
                        <line x1="12" y1="16" x2="12.01" y2="16"></line>
                    </svg>
                    <span>${frappe.utils.escape_html(msg)}</span>
                </div>
            `);
            $input.focus();
        };

        $input.on("input keyup change", clear_error);

        return {
            $input,
            validate: () => {
                const value = (field ? field.get_value() : "").trim();
                if (!value) {
                    show_error(empty_message);
                    return null;
                }
                clear_error();
                return value;
            }
        };
    },

    prompt_new_dialog: function (report_name, parent_dialog) {
        let prompt_saved = false;
        let short_name_validator;
        let prompt_validator;

        const d = new frappe.ui.Dialog({
            title: `<div style="display:flex; align-items:center; gap:8px;">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#2563eb" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                    <line x1="12" y1="5" x2="12" y2="19"></line>
                    <line x1="5" y1="12" x2="19" y2="12"></line>
                </svg>
                <span>${__("Add Prompt - {0}", [report_name])}</span>
            </div>`,
            fields: [
                {
                    fieldname: "short_name",
                    fieldtype: "Data",
                    label: __("Short Name"),
                    description: __("Enter a short name for this prompt.")
                },
                {
                    fieldname: "prompt",
                    fieldtype: "Small Text",
                    label: __("Prompt"),
                    description: __("Enter the reusable AI analysis prompt for this report.")
                }
            ],
            primary_action_label: __("Save Prompt"),
            primary_action: () => {
                const short_name = short_name_validator.validate();
                if (!short_name) return;

                const prompt_text = prompt_validator.validate();
                if (!prompt_text) return;

                frappe.call({
                    method: "hns_common.hns_ask_gemini_report.api.add_report_prompt",
                    args: {
                        report_name: report_name,
                        short_name: short_name,
                        prompt: prompt_text
                    },
                    freeze: true,
                    freeze_message: __("Saving Prompt..."),
                    callback: (r) => {
                        if (!r.exc) {
                            frappe.show_alert({ message: __("Prompt added successfully!"), indicator: "green" });
                            prompt_saved = true;
                            this.log_report_query(report_name, prompt_text, short_name, "Add");
                            if (this.prompt_cache) {
                                delete this.prompt_cache[report_name];
                            }
                            if (parent_dialog && parent_dialog.$wrapper) {
                                parent_dialog.$wrapper.remove();
                            }
                            const new_prompt_doc = r.message;

                            let reopened = false;
                            const reopen_parent = () => {
                                if (reopened) return;
                                reopened = true;
                                this.open_prompt_dialog(report_name, new_prompt_doc ? (new_prompt_doc.name || new_prompt_doc.short_name) : prompt_text);
                            };

                            d.$wrapper.one("hidden.bs.modal", reopen_parent);
                            d.hide();
                            setTimeout(reopen_parent, 300);
                        }
                    }
                });
            }
        });

        d.$wrapper.on("hidden.bs.modal", () => {
            if (!prompt_saved && parent_dialog) {
                parent_dialog.show();
            }
        });

        short_name_validator = this.bind_required_field_validation(
            d,
            "short_name",
            __("Short Name is required. Please enter a short name.")
        );
        prompt_validator = this.bind_required_field_validation(
            d,
            "prompt",
            __("Prompt is required. Please enter a prompt.")
        );

        d.show();
        setTimeout(() => {
            short_name_validator.$input.focus();
        }, 150);
    },

    prompt_edit_dialog: function (report_name, prompt_doc, parent_dialog) {
        let prompt_saved = false;
        let short_name_validator;
        let prompt_validator;

        const d = new frappe.ui.Dialog({
            title: `<div style="display:flex; align-items:center; gap:8px;">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#2563eb" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path>
                    <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path>
                </svg>
                <span>${__("Edit Prompt - {0}", [prompt_doc.short_name || report_name])}</span>
            </div>`,
            fields: [
                {
                    fieldname: "short_name",
                    fieldtype: "Data",
                    label: __("Short Name"),
                    default: prompt_doc.short_name || "",
                    description: __("Enter a short name for this prompt.")
                },
                {
                    fieldname: "prompt",
                    fieldtype: "Small Text",
                    label: __("Prompt"),
                    default: prompt_doc.prompt || "",
                    description: __("Enter the reusable AI analysis prompt for this report.")
                }
            ],
            primary_action_label: __("Update Prompt"),
            primary_action: () => {
                const short_name = short_name_validator.validate();
                if (!short_name) return;

                const prompt_text = prompt_validator.validate();
                if (!prompt_text) return;

                frappe.call({
                    method: "hns_common.hns_ask_gemini_report.api.update_report_prompt",
                    args: {
                        prompt_name: prompt_doc.name,
                        short_name: short_name,
                        prompt: prompt_text
                    },
                    freeze: true,
                    freeze_message: __("Updating Prompt..."),
                    callback: (r) => {
                        if (!r.exc) {
                            frappe.show_alert({ message: __("Prompt updated successfully!"), indicator: "green" });
                            prompt_saved = true;
                            this.log_report_query(report_name, prompt_text, short_name, "Edit");
                            if (this.prompt_cache) {
                                delete this.prompt_cache[report_name];
                            }
                            if (parent_dialog && parent_dialog.$wrapper) {
                                parent_dialog.$wrapper.remove();
                            }
                            let reopened = false;
                            const reopen_parent = () => {
                                if (reopened) return;
                                reopened = true;
                                this.open_prompt_dialog(report_name, prompt_doc.name);
                            };
                            d.$wrapper.one("hidden.bs.modal", reopen_parent);
                            d.hide();
                            setTimeout(reopen_parent, 300);
                        }
                    }
                });
            }
        });

        d.$wrapper.on("hidden.bs.modal", () => {
            if (!prompt_saved && parent_dialog) {
                parent_dialog.show();
            }
        });

        short_name_validator = this.bind_required_field_validation(
            d,
            "short_name",
            __("Short Name is required. Please enter a short name.")
        );
        prompt_validator = this.bind_required_field_validation(
            d,
            "prompt",
            __("Prompt is required. Please enter a prompt.")
        );

        d.show();
        setTimeout(() => {
            short_name_validator.$input.focus();
        }, 150);
    },

    build_full_prompt: function (prompt_val, report_name) {
        const context = this.get_report_screen_context(report_name);
        return context ? `${prompt_val}\n\n${context}` : prompt_val;
    },

    get_report_screen_context: function (report_name) {
        try {
            if (!frappe.query_report) return "";
            const qr = frappe.query_report;
            if (!qr.data || !qr.data.length) return "";

            const filters = qr.get_filter_values ? qr.get_filter_values() : {};
            const filter_entries = Object.entries(filters)
                .filter(([k, v]) => v !== null && v !== undefined && v !== "" && v !== false)
                .map(([k, v]) => `${k}: ${v}`);

            const all_cols = qr.columns || [];
            const cols = all_cols
                .map((c, original_idx) => {
                    let label = "";
                    let fieldname = "";
                    if (typeof c === "string") {
                        const parts = c.split(":");
                        label = parts[0];
                        fieldname = parts[0];
                    } else if (typeof c === "object" && c !== null) {
                        label = c.label || c.fieldname || "";
                        fieldname = c.fieldname || c.label || "";
                    }
                    return { label, fieldname, idx: original_idx };
                })
                .filter(c => c.label && !c.label.startsWith("_") && c.fieldname !== "_user_tags")
                .slice(0, 8);

            if (!cols.length) return "";

            const header_row = "| " + cols.map(c => c.label).join(" | ") + " |";
            const separator_row = "| " + cols.map(() => "---").join(" | ") + " |";

            const data_rows = [];

            for (let i = 0; i < qr.data.length; i++) {
                const row = qr.data[i];
                if (!row) continue;

                const cells = cols.map(c => {
                    let val = "";
                    if (Array.isArray(row)) {
                        val = row[c.idx] !== undefined && row[c.idx] !== null ? row[c.idx] : "";
                    } else if (typeof row === "object" && row !== null) {
                        val = row[c.fieldname] !== undefined ? row[c.fieldname] : (row[c.label] !== undefined ? row[c.label] : "");
                    }
                    if (val === null || val === undefined) val = "";
                    if (typeof val === "number") val = Number(val).toLocaleString();
                    val = String(val).replace(/\|/g, "/").replace(/[\r\n]+/g, " ").trim();
                    return val.length > 30 ? val.substring(0, 27) + "..." : val;
                });
                data_rows.push("| " + cells.join(" | ") + " |");
            }

            let context_md = `--- 📊 REPORT SCREEN DATA (${qr.data.length} total rows) ---\n`;
            context_md += `Report: ${report_name || qr.report_name || "Query Report"}\n`;
            if (filter_entries.length) {
                context_md += `Active Filters: ${filter_entries.join(", ")}\n`;
            }
            context_md += `\n${header_row}\n${separator_row}\n${data_rows.join("\n")}\n`;
            context_md += `--------------------------------------------------`;
            return context_md;
        } catch (e) {
            console.warn("Failed to extract report context:", e);
            return "";
        }
    },

    get_report_csv_data: function (report_name) {
        try {
            if (!frappe.query_report || !frappe.query_report.data || !frappe.query_report.data.length) return "";
            const qr = frappe.query_report;
            const cols = (qr.columns || []).map((c, idx) => {
                let label = "";
                let fieldname = "";
                if (typeof c === "string") {
                    label = c.split(":")[0];
                    fieldname = label;
                } else if (typeof c === "object" && c !== null) {
                    label = c.label || c.fieldname || "";
                    fieldname = c.fieldname || c.label || "";
                }
                return { label, fieldname, idx };
            }).filter(c => c.label && !c.label.startsWith("_") && c.fieldname !== "_user_tags");

            if (!cols.length) return "";

            const escape_csv_cell = (val) => {
                if (val === null || val === undefined) return '""';
                let str = String(val).replace(/"/g, '""');
                return `"${str}"`;
            };

            const header_line = cols.map(c => escape_csv_cell(c.label)).join(",");
            const rows = [];
            for (let i = 0; i < qr.data.length; i++) {
                const row = qr.data[i];
                if (!row) continue;
                const line = cols.map(c => {
                    let val = "";
                    if (Array.isArray(row)) {
                        val = row[c.idx] !== undefined && row[c.idx] !== null ? row[c.idx] : "";
                    } else if (typeof row === "object" && row !== null) {
                        val = row[c.fieldname] !== undefined ? row[c.fieldname] : (row[c.label] !== undefined ? row[c.label] : "");
                    }
                    return escape_csv_cell(val);
                }).join(",");
                rows.push(line);
            }
            return [header_line, ...rows].join("\r\n");
        } catch (e) {
            console.warn("Failed to generate CSV data:", e);
            return "";
        }
    },

    log_report_query: function (report_name, prompt_val, short_name_val, action) {
        if (!report_name || !prompt_val) return;

        frappe.call({
            method: "hns_common.hns_ask_gemini_report.api.log_report_query",
            args: {
                report_name: report_name,
                prompt: prompt_val,
                short_name: short_name_val || "",
                action: action || "Ask Gemini"
            }
        });
    },

    trigger_desktop_gemini: function (prompt_val, report_name, short_name_val) {
        if (!this.has_report_data()) {
            this.notify_no_data();
            return;
        }

        this.log_report_query(report_name, prompt_val, short_name_val, "Ask Gemini");

        const is_extension_installed = document.documentElement.getAttribute("data-gemini-sidepanel-installed") === "true";
        if (!is_extension_installed) {
            frappe.msgprint({
                title: __("Extension Not Installed"),
                indicator: "orange",
                message: __("Please install the 'Ask Gemini' Chrome Extension to open the side panel and auto-post report data.")
            });
            return;
        }

        const me = this;
        const full_prompt = this.build_full_prompt(prompt_val, report_name);
        const csv_data = this.get_report_csv_data(report_name);

        me.copy_to_clipboard(full_prompt);

        window.postMessage({
            type: "HNS_OPEN_GEMINI_SIDEPANEL",
            prompt: full_prompt,
            report_name: report_name,
            attachment: csv_data ? {
                filename: `${(report_name || "Report").replace(/[^a-zA-Z0-9_-]/g, "_")}.csv`,
                content: csv_data,
                mime_type: "text/csv"
            } : null
        }, "*");

        frappe.show_alert({
            message: __("✨ Gemini Side Panel opened with report data!"),
            indicator: "green"
        }, 4);
    },

    copy_to_clipboard: function (text) {
        if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(text).catch(() => {
                this.fallback_copy(text);
            });
        } else {
            this.fallback_copy(text);
        }
    },

    fallback_copy: function (text) {
        const ta = document.createElement("textarea");
        ta.value = text;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        try {
            document.execCommand("copy");
        } catch (e) {
            // ignore
        }
        document.body.removeChild(ta);
    }
};

$(document).ready(function () {
    hns_common.hns_ask_gemini_report.ReportPrompt.init();
});
