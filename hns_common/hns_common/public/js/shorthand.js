frappe.provide("hns");
$.extend(hns, {   

    open_calculator_dialog:function(active_input){
        // store original value for ESC restore
        const original_value = normalizeNumber(active_input.val());
        let history = JSON.parse(localStorage.getItem("calc_history") || "[]");

        // create dialog
        const d = new frappe.ui.Dialog({
            title: "Calculator",
            fields: [
                { fieldname: "ui_history", fieldtype: "HTML" },
                { fieldname: "display", label: "Expression", fieldtype: "Data", default: original_value },
                { fieldname: "ui_html", fieldtype: "HTML" }
            ],
            primary_action_label: "OK",
            primary_action(values) {
                const expr = values.display || "";
                const res = safe_eval(expr);
                if (res === null) {
                    // frappe.msgprint("Invalid expression");
                    return;
                }
                active_input.val(res).trigger("change");
                d.hide();
            }
            
        });
        const ui_history_html = `
            <div style="display:flex;justify-content:flex-end;">
                <button id="history-btn" style="background:#ffffff;border:1px solid #e6e9ee;border-radius:30%;width:30px;height:30px;
                    display:flex;align-items:center;justify-content:center;cursor:pointer;box-shadow:0 2px 5px rgba(0,0,0,0.18);">
                    <i class="fa fa-history" style="font-size:18px;color:#333;"></i>
                </button>
            </div>
        `;

        d.get_field("ui_history").$wrapper.html(ui_history_html);
        
        function normalizeNumber(val) {
            if (!val) return "";
            return val.toString().replace(/,/g, "");
        }
        // --------------- helpers ---------------
        function sanitizeExpressionForDisplay(expr) {
            expr = (expr || "").toString();
            // expr = expr.replace(/\s+/g, "");
            // collapse multiple operators into the single last operator (e.g. "100++*-" -> "100-")
            expr = expr.replace(/([+\-*/%]){2,}/g, (m) => m.slice(-1));
            return expr;
        }

        function safe_eval(expr) {
            // console.log("safe_eval called with:", expr);
            if (!expr) return 0;
            const $sub  = d.get_field("ui_html").$wrapper.find("#calc-subtext");
            const $main = d.get_field("ui_html").$wrapper.find("#calc-main");
            // if (expr === "" || expr === null || expr === undefined) return 0;
            let cleaned = (expr || "").toString();
            // convert percent: 50% -> (50/100)
            // cleaned = cleaned.replace(/(\d+(\.\d+)?)%/g, "($1/100)");
            // // allow only digits, operators, parentheses, dot, percent and spaces
            // cleaned = cleaned.replace(/[^0-9+\-*/().% ]/g, "");
            cleaned = sanitizeExpressionForDisplay(cleaned);
            if (/[\+\-\*\/%]$/.test(cleaned)) {
                $main.text("");
                $sub.text(cleaned);
                calcErrorShown = true; 
                return null;
            }
            if (/[\+\-\*\/%]{2,}/.test(cleaned)) {
                $main.text("Invalid Syntax");
                $sub.text(cleaned);
                calcErrorShown = true;
                return null;
            }            
            // // reject trailing operator
            // if (/[\+\-\*\/%]$/.test(cleaned)) return null;
            // // reject internal repeated operators
            // if (/[\+\-\*\/%]{2,}/.test(cleaned)) return null;
            try {
                const result = Function('"use strict"; return (' + cleaned + ')')();
                // DIVIDE BY ZERO FIX 
                if (result === Infinity || result === -Infinity) {
                    $main.text("Cannot divide by zero").addClass("calc-msg-small");
                    $sub.text(cleaned);
                    calcErrorShown = true;     
                    return null;
                }
                if (typeof result === "number" && isFinite(result)) {
                    calcErrorShown = false;
                    return result;
                }
                return null;
            } catch (e) {
                $main.text("Error");
                $sub.text(cleaned);
                calcErrorShown = true;
                return null;
            }
        }

        function push_history(entry) {
            history.unshift(entry);
            localStorage.setItem("calc_history", JSON.stringify(history));
            render_history();
        }

        function clear_history() {
            history = [];
            localStorage.removeItem("calc_history");
            render_history();
        }

        function render_history() {
            const $body = d.get_field("ui_html").$wrapper.find(".calc-history-body");
            const $deleteBtn = d.$wrapper.find("#delete-all-history"); 
            if (!$body.length) return;
        
            if (history.length === 0) {
                $body.html(`<div style="padding:10px;color:#999;text-align:center;">There's No History Yet.</div>`);
                $deleteBtn.hide();
                return;
            }
            $deleteBtn.show();
        
            $body.html(history.map(h => `
                <div class="hist-item" 
                    style="padding:6px 8px;border-bottom:1px solid #eee;">
                    ${frappe.utils.escape_html(h)}
                </div>
            `).join(""));
        }

        d.$wrapper.on("click", "#delete-all-history", function () {
            clear_history();
        });
        // --------------- UI HTML ---------------
        const html = `
            <style>
                .win-calc { display:flex; gap:12px; align-items:flex-start; font-family: "Segoe UI", Roboto, Arial, sans-serif; }
                .panel { background:#fff; border-radius:8px; padding:12px; box-shadow:0 6px 18px rgba(3,10,27,0.08); }
                .left-panel { width:350px; }
                .display-box { background:#f5f7fa; border-radius:8px; padding:2px 2px; margin-bottom:10px; }
                .display-sub { font-size:12px; color:#6b7280; text-align:right; min-height:16px; }
                .display-main { font-size:34px; font-weight:600; text-align:right; color:#0f172a; min-height:38px; }
                .grid { display:grid; grid-template-columns: repeat(4, 1fr); gap:4px; }
                .calc-btn { background:#f3f4f6; border-radius:4px; padding:12px 16px !important; text-align:center; font-weight:600; cursor:pointer; user-select:none; border: 1px solid #e6e9ee; }
                .btn.op { color:black; border-radius:4px; }
                .btn.wide { grid-column: span 2; }
                .bottom-row { display:grid; grid-template-columns: 1fr 74px; gap:8px; margin-top:10px; align-items:center; }
                .back-btn { background:#efefef; border-radius:8px; padding:12px 16px; text-align:center; cursor:pointer; border:1px solid #e2e6ea; font-weight:600;width:140%;}
                .eq-btn { background:#3b82f6; color:white; border:none;border-radius:8px;cursor:pointer; padding:12px 16px;}
                .history-panel { width:260px; display:flex; flex-direction:column; }
                .history-header { display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;flex-wrap:wrap }
                .small-btn { background:#fff; border:1px solid #e6e9ee; padding:12px 16px; border-radius:6px; cursor:pointer; }
                .calc-history-body { max-height:320px; overflow:auto; border-top:1px solid #f1f5f9; padding-top:6px; }
                .hist-item { padding:10px 8px; border-bottom:1px dashed #f1f5f9; cursor:pointer; color:#111827; }
                .hist-item:hover { background:#fbfbfb; }
                .calc-msg-small {font-size: 26px !important;}
                /* responsive tweak */
                @media (max-width: 700px) {
                    .left-panel { width: 100%; }
                    .history-panel { width: 180px; }
                }
            </style>

            <div class="win-calc">
                <div class="panel left-panel">
                    <div class="display-box">
                        <div class="display-sub" id="calc-subtext">&nbsp;</div>
                        <div class="display-main" id="calc-main">0</div>
                    </div>

                    <div class="grid" id="calc-grid"></div>

                    <div class="bottom-row">
                        <div class="back-btn" id="calc-back">⌫ Backspace</div>
                    
                    </div>
                </div>

                <div class="panel history-panel">
                    <div class="history-header">                        
                        <i id="delete-all-history" 
                        class="fa fa-trash-o"
                        style="cursor:pointer;color:black;font-size:18px;margin-left:auto;"></i>
                    </div>
                    <div class="calc-history-body"></div>
                </div>
            </div>
        `;

        // inject UI and show dialog
        d.get_field("ui_html").$wrapper.html(html);
        d.show();
        setTimeout(() => {
            const $inp = d.get_field("display").$input;
            if (!$inp.length) return;
            const v = ($inp.val() || "").trim();
            const isZero = v === "" || v === "0" || /^0+(\.0+)?$/.test(v);
            if (!isZero) { $inp.focus(); return; }
                         
            const select = () => {
                $inp[0].focus();
                $inp[0].setSelectionRange(0, $inp.val().length);
            };
            select();
            const t = setInterval(select, 70);
            setTimeout(() => {
                clearInterval(t);
            }, 350);
        
        }, 250);
        d.$wrapper.find('.modal-header').css('padding', '6px 20px');
        d.footer.hide();
    
        // --- Resize Logic ---
        const $dialog_wrapper = d.$wrapper.find(".modal-dialog");
        const $history_panel = d.get_field("ui_html").$wrapper.find(".history-panel");
        
        // initial small look 
        $history_panel.hide();
        $dialog_wrapper.css("width", "350px");  
        
        // click history button 
        d.get_field("ui_history").$wrapper.on("click", "#history-btn", function () {
            if ($history_panel.is(":visible")) {
                // hide history
                $history_panel.hide();
                $dialog_wrapper.animate({ width: "350px" }, 200);
            } else {    // show history
                $history_panel.show();
                $dialog_wrapper.animate({ width: "850px" }, 200);
            }
        });

        // --------------- Buttons setup ---------------
        const buttons = [
            { t: '%', cls: 'op' }, { t: 'CE' }, { t: 'C' }, { t: '÷', cls: 'op' },
            { t: '7' }, { t: '8' }, { t: '9' },  { t: '×', cls: 'op' },
            { t: '4' }, { t: '5' }, { t: '6' },{ t: '-', cls: 'op' },
            { t: '1' }, { t: '2' }, { t: '3' }, { t: '+', cls: 'op' },
            { t: '±',cls: 'op' },{ t: '0'}, { t: '.' },{t: '=' ,cls:"eq-btn" ,id: "calc-eq" }
        ];

        const $grid = d.get_field("ui_html").$wrapper.find("#calc-grid");
        $grid.empty();
        buttons.forEach(b => {
            const $btn = $(`<div class="calc-btn ${b.cls || ''}"${b.id ? `id="${b.id}"` : ""}>${b.t}</div>`);
            if (b.wide) {
                $btn.addClass('wide');
                $btn.css({ gridColumn: 'span 2' });
            }
            $grid.append($btn);
        });

        // references
        const $sub = d.get_field("ui_html").$wrapper.find("#calc-subtext");
        const $main = d.get_field("ui_html").$wrapper.find("#calc-main");
        const $display_input = d.get_field("display").$input;
        
        function refresh_ui() {
            if (calcErrorShown) return;
            let val = ($display_input.val() || "").toString();
            // console.log("refresh_ui called, current value:", val);
            // $display_input.focus();
            // console.log('line 208',val)
            if (!val) { 
                $sub.text("\u00A0"); 
                $main.text("0"); 
                return; 
            }
            val = sanitizeExpressionForDisplay(val);
            let parts = val.split(/([+\-*/%])/).filter(Boolean);
            // console.log('line 216',parts)
            if (parts.length === 1) {
                $sub.text("\u00A0");
                $main.text(parts[0]);
                return;
            }
            let last = parts[parts.length - 1];
            let secondLast = parts[parts.length - 2];
        
            if (/[\+\-*/%]/.test(last)) {
                $main.text(secondLast);
                $sub.text(val);
            } else {
                $main.text(last);
                $sub.text(parts.slice(0, -1).join(" "));
            }
            }
            $display_input.on("input", function () {
                if (!programmaticUpdate) {
                    historyPushed = false;
                }
                programmaticUpdate = false;
                refresh_ui();
            });


        // map glyphs to JS operators or special behavior
        function glyphToOp(ch) {
            if (ch === '×') return '*';
            if (ch === '÷') return '/';
            if (ch === '±') return '±';
            return ch;
        }

        // append value with operator-validation
        function appendValue(v) {
            v = v.toString();
            // CE / C clear display
            if (v === 'CE' || v === 'C') {
                calcErrorShown = false; 
                $display_input.val("").trigger("input");
                refresh_ui()
                $display_input.focus();
                return
            }
            // ± toggle sign
            if (v === '±') {
                let cur = $display_input.val() || "";
                if (!cur) return;
                if (/^-/.test(cur)) cur = cur.slice(1); else cur = '-' + cur;
                $display_input.val(cur).trigger("input");
                refresh_ui();
                return;
            }
            if (v === '%') {
                let curr = ($display_input.val() || "").toString();
                let m = curr.match(/(\d+(\.\d+)?)$/);
                if (m) {
                    let num = parseFloat(m[1]);
                    // replace last number with number / 100
                    curr = curr.slice(0, -m[1].length) + (num / 100);
                    $display_input.val(curr).trigger("input");
                    refresh_ui();
                    return;
                } else {
                    v = '%'
                }
            }

            const mapped = glyphToOp(v);
            let curr = ($display_input.val() || "").toString();

            // if mapped is operator
            if (/^[+\-*/%]$/.test(mapped)) {
                // if last char is operator, replace it with the new one
                if (/[\+\-\*\/%]$/.test(curr)) {
                    curr = curr.slice(0, -1) + mapped;
                } else if (curr === "") {
                    // allow starting with '-' only
                    if (mapped === '-') curr = '-';
                } else {
                    curr = curr + mapped;
                }
            } else {
                // append digit or dot
                curr = curr + mapped;
            }

            curr = sanitizeExpressionForDisplay(curr);
            $display_input.val(curr).trigger("input");
            refresh_ui();
        }
        let numbersBlockedAfterEnter = false; 
        let historyPushed = false; 
        let programmaticUpdate = false; 
        $display_input.on("keydown", function(e) {
            const key = e.key;
            const ops = ['+', '-', '*', '/', '%'];
            if (key === "Enter") {
                e.preventDefault();
                if (historyPushed) return;
                const expr = $display_input.val() || "";
                const res = safe_eval(expr);
                if (res === null) {
                    // frappe.msgprint("Invalid expression");
                    return;
                }
                programmaticUpdate = true;
                $display_input.val(res).trigger("input");
                push_history(expr + " = " + res.toString());
                refresh_ui();
                historyPushed = true;
                numbersBlockedAfterEnter = true; 
                return;
            }
            $display_input.on("input", function () {
                if (!programmaticUpdate) {
                    historyPushed = false;
                }
                programmaticUpdate = false;
                refresh_ui();
            });
            if (ops.includes(key)) {
                e.preventDefault();
                appendValue(key);
                numbersBlockedAfterEnter = false; 
                return;
            }
            if ((key >= '0' && key <= '9') || key === '.') {
                if (numbersBlockedAfterEnter) {
                    e.preventDefault();
                }
                return; 
            }
            if (key === "Backspace") return; 
            if (key === "Escape") {
                d.get_primary_btn().click();
                return;
            }
        
            e.preventDefault(); 
        });
        
        // grid button clicks
        d.get_field("ui_html").$wrapper.on("click", ".calc-btn", function() {
            const text = $(this).text().trim();
            const ops = ['+', '-', '×', '÷', '%'];
            // if (text === "=") {
            //     d.get_field("ui_html").$wrapper.find("#calc-eq").click();
            //     return;
            // }
            if (!ops.includes(text)) {
                if (numbersBlockedAfterEnter) return;
            }
            appendValue(text);
            if (ops.includes(text)) {
                numbersBlockedAfterEnter = false; 
            }
        });

        // backspace
        d.get_field("ui_html").$wrapper.find("#calc-back").on("click", function () {
            let cur = ($display_input.val() || "").toString();
            cur = cur.slice(0, -1);
            $display_input.val(cur).trigger("input");
            refresh_ui();
        });

        // equals
        d.get_field("ui_html").$wrapper.find("#calc-eq").on("click", function () {
            if (historyPushed) return;
            const expr = ($display_input.val() || "").toString();
            // console.log("line 314",expr)
            const res = safe_eval(expr);
            // console.log("line 315",res)
            if (res === null) return;
            programmaticUpdate = true;
            $display_input.val(res).trigger("input");
        
            push_history(expr + " = " + res.toString()); 
            historyPushed = true;
            numbersBlockedAfterEnter = true;
        
            refresh_ui();
        });

        // history toggle + clear
        const $historyBody = d.get_field("ui_html").$wrapper.find(".calc-history-body");
        d.get_field("ui_html").$wrapper.find("#history-toggle").on("click", function () {
            const $btn = $(this);
            const visible = $historyBody.is(":visible");
            if (visible) {
                $historyBody.hide();
                $btn.text("Show");
            } else {
                $historyBody.show();
                $btn.text("Hide");
            }
        });
        d.get_field("ui_html").$wrapper.find("#history-clear").on("click", function () {
            clear_history();
        });

        // click history item loads its expression (left side before '=')
        d.get_field("ui_html").$wrapper.on("click", ".hist-item", function () {
            const txt = $(this).text().split(" = ")[0] || "";
            $display_input.val(txt).trigger("input");
            refresh_ui();
        });

        // Enter -> evaluate ; Escape -> restore original and close
        // $display_input.on("keydown", function (e) {
        //     if (e.key === "%") {
        //         e.preventDefault();
        //         appendValue("%");
        //         return;
        //     }
        //     if (e.key === "Enter") {
        //         e.preventDefault();
        //         d.get_field("ui_html").$wrapper.find("#calc-eq").click();
        //     } else if (e.key === "Escape") {
        //         d.get_primary_btn().click()
        //         // active_input.val(1000).trigger("change");
        //         // d.hide();
        //     }
            
        // });

        // ESC on dialog wrapper also restores
        d.$wrapper.on("keydown", function (e) {
            if (e.key === "Escape") {
                d.get_primary_btn().click()
                // active_input.val(original_value).trigger("change");
                // d.hide();
            }
        });

        // initial render of history
        render_history();

        // ensure the display input focus so user can type immediately
        d.$wrapper.on("shown.bs.modal", function () {
            let $inp = d.get_field("display").$input;
            setTimeout(() => {
                try { $inp.focus();
                    let t = $inp.val();
                    $inp.val("").val(t); 
                } catch (e) {}
            }, 50);
        });
    },
    open_hns_shorthand_dialog: function (active_input, code) {
        const d = new frappe.ui.Dialog({
            title: "HNS Shorthand",
            size: "small",
            fields: [
                {
                    fieldname: "short_code",
                    label: "Short Code",
                    fieldtype: "Data",
                    reqd: 1,
                    default: code
                },
                {
                    fieldname: "short_name",
                    label: "Short Name",
                    fieldtype: "Data",
                    reqd: 1
                },
                {
                    fieldname: "sh_list",
                    fieldtype: "HTML"
                }
            ],
            primary_action_label: "Submit",
            primary_action(values) {
                if (!values.short_code || !values.short_name) {
                    frappe.msgprint("Short Code and Short Name are required");
                    return;
                }

                const short_code = values.short_code.toUpperCase();

                frappe.db.get_list("Hns Shorthand", {
                    filters: { short_code },
                    limit: 1
                }).then(res => {
                    if (res && res.length) {
                        active_input.val(values.short_name).trigger("change");
                        frappe.show_alert("Shorthand already exists");
                        d.hide();
                        return;
                    }

                    frappe.db.insert({
                        doctype: "Hns Shorthand",
                        short_code,
                        short_name: values.short_name
                    }).then(() => {
                        active_input.val(values.short_name).trigger("change");
                        frappe.show_alert("New shorthand saved");
                        d.hide();
                    });
                });
            }
        });
        frappe.db.get_list("Hns Shorthand", {
            fields: ["short_code", "short_name"]
        }).then(res => {
            let html = `
                <table class="table table-bordered table-hover">
                    <thead>
                        <tr>
                            <th>
                                Short Code<br>
                                <input type="text" class="form-control form-control-sm hns-search" data-col="0" placeholder="Search">
                            </th>
                            <th>
                                Short Name<br>
                                <input type="text" class="form-control form-control-sm hns-search" data-col="1" placeholder="Search">
                            </th>
                        </tr>
                    </thead>
                    <tbody>
                        ${res.map(r => `
                            <tr class="hns-row"
                                data-code="${r.short_code}"
                                data-name="${r.short_name}">
                                <td>${r.short_code}</td>
                                <td>${r.short_name}</td>
                            </tr>
                        `).join("")}
                    </tbody>
                </table>
            `;
            d.fields_dict.sh_list.$wrapper.html(html);
        });
        // column-wise search
        d.$wrapper.on("keyup", ".hns-search", function () {
            const colIndex = $(this).data("col");
            const value = $(this).val().toLowerCase();

            d.$wrapper.find(".hns-row").each(function () {
                const cellText = $(this).find("td").eq(colIndex).text().toLowerCase();
                $(this).toggle(cellText.includes(value));
            });
        });
        d.$wrapper.on("click", ".hns-row", function () {
            d.set_value("short_code", $(this).data("code"));
            d.set_value("short_name", $(this).data("name"));
        });
        // Esc key
        d.$wrapper.on("keydown", function(e) {
            if (e.keyCode === 27) { 
                e.preventDefault();
                e.stopPropagation();

                const short_name = d.get_value("short_name");
                if (short_name) {
                    active_input.val(short_name).trigger("change");
                }
                d.hide();
            }
        });
        d.show();
    },
    shorthand:function(frm){
        $(frm.wrapper).on("keydown", function (e) {
            if (!(e.shiftKey && ["F8", "F7"].includes(e.key))) return;

            e.preventDefault();

            let active_input = $(':focus');
            if (!active_input.length) return;

            // detect numeric field by data-fieldtype
            let ft = (active_input.attr("data-fieldtype") || "").toLowerCase();
            let is_numeric = ["int", "float", "currency", "percent"].includes(ft);

            // 1) Numeric field -> open calculator
            if (is_numeric && e.shiftKey && e.key == "F7") {
                hns.open_calculator_dialog(active_input);
                return;
            }

            // 2) Text field -> shorthand logic with Shorthand doctype
            let current_value = (active_input.val() || "").trim();
            if (!current_value) return;

            let code = current_value.toUpperCase();

            frappe.db.get_list("Hns Shorthand", {
                filters: { short_code: code },
                fields: ["short_name"],
                limit: 1
            }).then(res => {
                if (res && res.length > 0) {
                    // Found -> replace directly
                    active_input.val(res[0].short_name).trigger("change");
                } else {
                    hns.open_hns_shorthand_dialog(active_input, code);
                }
            });
        });

    }
})

