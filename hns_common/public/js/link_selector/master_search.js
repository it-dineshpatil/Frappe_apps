frappe.provide("hns");
$.extend(hns, {
    apply_master_search:function(){
        cur_frm.meta.fields
            .filter(df => (df.fieldtype === "Link" && frappe.boot.hns_info_popup_list && frappe.boot.hns_info_popup_list.includes(df.options)) || df.fieldtype === "Dynamic Link")
            .forEach(
                (a) => {
                    hns.master_search(a.fieldname);
                }
            )
        cur_frm.meta.fields
            .filter(df => df.fieldtype === "Table")
            .map(df => ({
                fieldname:df.fieldname,
                options:df.options
            }))
            .forEach(
                (a) => {
                    frappe.get_meta(a.options)
                        .fields.filter(df => (df.fieldtype === "Link" && frappe.boot.hns_info_popup_list && frappe.boot.hns_info_popup_list.includes(df.options)) || df.fieldtype === "Dynamic Link")
                        .forEach((df) => {
                            hns.master_search(df.fieldname,a.fieldname);
                        })
                }
            )
    },
    
    master_search:function(fieldname,opt1,opt2){        

        // if (!cur_frm) return;
        // let _apply_in_child = apply_in_child(opt1, opt2);

        // if (_apply_in_child) {
        //     if (!cur_frm.fields_dict[opt1]) return;        }
        // else{
        //     if (!cur_frm.fields_dict[fieldname]) return;            
        // }

        // fld_meta = get_field_meta(fieldname, opt1, opt2); 
        
        let link_type = is_master_search_allowed(fieldname, opt1, opt2) || null;

        // if (fld_meta && fld_meta.options && ((fld_meta.fieldtype === "Link" && frappe.boot.hns_info_popup_list && frappe.boot.hns_info_popup_list.includes(fld_meta.options)))){
            if (link_type === "child") {
            // if (_apply_in_child) {
                cur_frm.fields_dict[opt1].grid?.wrapper?.off('focus.item_dialog')                    
                    .on('focus.item_dialog', 'input[data-fieldname='+fieldname+']', function (e) {
                        e.preventDefault();
                        e.stopImmediatePropagation();
                        
                        const row = $(this).closest('.grid-row');

                        if (frappe.boot.hns_apply_link == true){
                            apply_master_search(fieldname, opt1, opt2, row);
                        }
                    });             
            }
            else if (link_type === "header") {
            // else{
                cur_frm.fields_dict[fieldname]?.$wrapper?.off("focus.link_selector",'input[data-fieldname='+fieldname+']').on("focus.link_selector", 'input[data-fieldname='+fieldname+']', function (e) {
                    e.preventDefault();
                    apply_master_search(fieldname, opt1, opt2);
                });
            }
        // }
    }
})

function is_master_search_allowed(fieldname,opt1,opt2) {

    if (!cur_frm) return null;
    fld_meta = get_field_meta(fieldname, opt1, opt2); 
    if (!fld_meta) return null;

    let doctype = null;
    let _apply_in_child = apply_in_child(opt1, opt2);

    doctype = fld_meta.fieldtype === "Dynamic Link"
    ? (_apply_in_child ? cur_frm.doc[opt1]?.[0]?.[fld_meta.options] || null: cur_frm.doc[fld_meta.options])
    : (fld_meta.fieldtype === "Link" ? fld_meta.options : null);

    if (!doctype) return null;

    if (
        doctype &&
        frappe.boot.hns_info_popup_list &&
        frappe.boot.hns_info_popup_list.includes(doctype)
    ){
        return _apply_in_child ? "child" : "header";
    }

    if (_apply_in_child) {
        // cur_frm.fields_dict[opt1]?.grid?.wrapper?.off('focus.item_dialog');
        cur_frm.fields_dict[opt1]?.grid?.wrapper?.off('focus.item_dialog', 'input[data-fieldname='+fieldname+']');
    } else {
        cur_frm.fields_dict[fieldname]?.$wrapper?.off("focus.link_selector",'input[data-fieldname='+fieldname+']');
    }

    return null;
}

function apply_master_search(fieldname, opt1, opt2,row = null) {
    fld_meta = get_field_meta(fieldname, opt1, opt2);

    let args = {}
    let cdt, cdn = null;
    let mst_doctype = null;
    if (row){
        const row_idx = row.attr('data-idx');
        cdt = fld_meta.parent;
        cdn = cur_frm.doc[opt1][row_idx - 1].name;
        mst_doctype = fld_meta.fieldtype === "Dynamic Link" ? cur_frm.doc[opt1][row_idx - 1][fld_meta.options] : fld_meta.options;
    }
    else{
        mst_doctype = fld_meta.fieldtype === "Dynamic Link" ? cur_frm.doc[fld_meta.options] : fld_meta.options;
    }

   
    if (typeof opt2 === "function"){        
        args = set_args(opt2)
    }
    else if (typeof opt1 === "function"){
        args = set_args(opt1)
    }
    openLinkSelector({
        mst_doctype: mst_doctype,
        fieldname: fieldname,
        title: `Select ${fld_meta.label || fieldname}`,
        search_method: args.query ? args.query : "hns_common.hns_common.doctype.hns_info_popup.hns_info_popup.customer_search",
        columns: args.columns ? args.columns : [],
        filters:args.filters ? args.filters : {},
        table_field:row ? opt1 : "",
        cdt,
        cdn
    });
}

function openLinkSelector(options) {
    const {
        mst_doctype,
        fieldname,
        title,
        search_method,
        columns,
        filters,
        table_field,
        cdt,
        cdn,
        debounce = 300,
    } = options;

    if (!cur_frm || !fieldname) return;

    const guard_key = `__link_dialog_${fieldname}`;
    if (cur_frm[guard_key]) return;
    cur_frm[guard_key] = true;

    let table = null;
    let current_row = -1;
    let key_handler = null;

    /* ---------------- Create Dailog ---------------- */

    const dialog = new frappe.ui.Dialog({
        title,
        size: "large",
        fields: [
            {
                fieldname: "search",
                fieldtype: "Data",
                label: __("Search"),
            },
            { fieldtype: "Section Break" },
            {
                fieldname: "table_html",
                fieldtype: "HTML",
            },
        ],
        primary_action() {
            select_and_return();
        },
        onhide() {
            cur_frm[guard_key] = false;
            table?.destroy();
            document.removeEventListener("keydown", key_handler, true);
        },
    });

    /* ---------------- keyboard handling ---------------- */

    function keyHandler(e) {
        if (!dialog.$wrapper.is(":visible") || !table) return;

        const total = table.datamanager.data.length;
        if (!total) return;

        // ENTER
        if (e.key === "Enter") {
            e.preventDefault();
            select_and_return();
        }

        // UP
        if (e.key === "ArrowUp") {
            e.preventDefault();
            move_selection(Math.max(current_row - 1, 0));
        }

        // DOWN
        if (e.key === "ArrowDown") {
            e.preventDefault();
            move_selection(
                current_row === -1 ? 0 : Math.min(current_row + 1, total - 1)
            );
        }

        // LEFT (horizontal scroll)
        if (e.key === "ArrowLeft") {
            e.preventDefault();
            scroll_horizontal(-100);
        }

        // RIGHT (horizontal scroll)
        if (e.key === "ArrowRight") {
            e.preventDefault();
            scroll_horizontal(100);
        }
    }

    key_handler = keyHandler;
    document.addEventListener("keydown", key_handler, true);

    /* ---------------- Mouse handling ---------------- */
    dialog.$wrapper.on("click", ".dt-row", function () {
        const index = parseInt($(this).attr("data-row-index"));
        if (!isNaN(index)) {
            move_selection(index);
        }
    });

    /* ---------------- Focus Next Field ---------------- */
    function focus_next_field(frm, current_fieldname) {
        const fields = cur_frm.fields;
        const idx = fields.findIndex(f => f.df.fieldname === current_fieldname);
        if (idx === -1) return; 

        for (let i = idx + 1; i < fields.length; i++) {
            const f = fields[i];
            if (!f.df.read_only && f.$wrapper && f.$input) {
                f.$input.focus();
                break;
            }
        }
    }

    function focus_next_child_column(table_field, current_field, cdt, cdn) {
        const grid = cur_frm.fields_dict[table_field].grid;

         // find row index
        const row_index = cur_frm.doc[table_field].findIndex(d => d.name === cdn);
        if (row_index === -1) return;    
        
        grid.grid_rows[row_index].activate();       
    
        setTimeout(() => {
    
            const row_wrapper = $(grid.grid_rows[row_index].row);
    
            if (!row_wrapper.length) return;
    
            // get all editable inputs in that row
            const inputs = row_wrapper.find('input:visible, textarea:visible, select:visible');
    
            if (!inputs.length) return;
    
            // find current field input
            let current_input_index = -1;
    
            inputs.each(function (i) {
                if ($(this).attr("data-fieldname") === fieldname) {
                    current_input_index = i;
                }
            });
    
            if (current_input_index === -1) return;
    
            // focus next input
            const next_input = inputs.eq(current_input_index + 1);
            if (next_input.length) {
                next_input.focus();
            }
    
        }, 400); // wait for grid re-render

    }
    /* ---------------- Calculate Column Width ---------------- */
    function calculate_column_width(key, data, opts = {}) {
        const {
            min = 80,
            max = 320,
            char_px = 12,   // average character width
            sample = 10,
        } = opts;
    
        let max_len = key.length;
    
        for (let i = 0; i < Math.min(data.length, sample); i++) {
            const val = data[i][key];
            if (val !== null && val !== undefined) {
                max_len = Math.max(max_len, String(val).length);
            }
        }
    
        return Math.min(
            max,
            Math.max(min, max_len * char_px)
        );
    }    
    /* ---------------- data loading ---------------- */
    function load_data() {        
        frappe.call({
            method: search_method,
            args: {
                doctype: mst_doctype,
                txt: dialog.get_value("search") || "",
                filters: filters || {},
            },
            callback(r) {
                if (!Array.isArray(r.message) || !r.message.length) {
                    render_table([], []);
                    return;
                }
                
                const data = r.message;
                
                let final_columns = columns;
    
                if (!final_columns || !final_columns.length) {
                    final_columns = Object.keys(data[0]).map(key => ({
                        id: key,
                        name: frappe.model.unscrub(key),
                        width: calculate_column_width(key, data),
                    }));
                }                
                
                render_table(final_columns, data);

                
            },
        });
    }

    
    /* ---------------- Data Rendering ---------------- */

    function render_table(cols, data) {
        table?.destroy();
        current_row = -1;
    
        frappe.after_ajax(() => {
            table = new frappe.DataTable(
                dialog.fields_dict.table_html.$wrapper[0],
                {
                    columns: cols,
                    data,
                    layout: "fixed",
                    inlineFilters: true,
                    noDataMessage: __("No records found"),
                    getEditor: () => false,
                    events: {
                        onRowClick(row) {
                            move_selection(row.rowIndex);
                        },
                    },
                }
            );
    
            apply_styles();
    
            // auto select first row
            if (data.length) {
                move_selection(0);
            }
        });
    }    

    /* ---------------- Record Up/ Down Navigation ---------------- */
    function move_selection(index) {
        if (!table) return;

        dialog
            .$wrapper
            .find(".dt-row")
            .removeClass("dt-row--highlight");

        const row = dialog
            .$wrapper
            .find(`.dt-row[data-row-index="${index}"]`);

        if (!row.length) return;

        row.addClass("dt-row--highlight");
        row[0].scrollIntoView({ block: "nearest" });

        current_row = index;
    }

    /* ---------------- Select and Return Value ---------------- */
    function select_and_return() {
        if (!table) return;

        const data = table.datamanager.data;

        // auto select first row if none selected

        const row = current_row === -1 && data.length ? 0 : current_row;
        
        if (row === -1 || !data[row]) return;
        if (cdt && cdn){
            frappe.model.set_value(cdt, cdn, fieldname, data[row].name).then(() => {
                dialog.hide();
                setTimeout(() => {
                    focus_next_child_column(table_field, fieldname, cdt, cdn);
                },200)
            });
        }
        else{
            cur_frm.set_value(fieldname, data[row].name);
            focus_next_field(cur_frm, fieldname);
            dialog.hide();
        }
        
    }

    /* ---------------- Scrolling Horizontal ---------------- */
    function scroll_horizontal(px) {
        const scroller = dialog.$wrapper.find(".dt-scrollable")[0];
        if (scroller) scroller.scrollLeft += px;
    }

    /* ---------------- Apply Styles ---------------- */
    function apply_styles() {
        table.style.setStyle(".dt-scrollable", {
            "max-height": "340px",
            "overflow-y": "auto",
        });

        table.style.setStyle(".dt-row--highlight .dt-cell", {
            "background-color": "#bfd8ff",
        });

        table.style.setStyle(".dt-row:hover .dt-cell", {
            "background-color": "#73a7fa",
        });
    }    

    dialog.show();

    const debounced = frappe.utils.debounce(load_data, debounce);
    dialog.fields_dict.search.$input.on("input", debounced);
    /* ---------------- Dialog open after call ---------------- */

    setTimeout(() => {
        load_data();
    }, 100);

}


function set_args(get_query) {
        let args = {
            filters : {},
            query : "",
            columns : []
        }
		const is_valid_value = (value, key) => {
			if (value) return true;
			// check if empty value is valid
			if (this.frm) {
				let field = frappe.meta.get_docfield(cur_frm.doctype, key);
				// empty value link fields is invalid
				return !field || !["Link", "Dynamic Link"].includes(field.fieldtype);
			} else {
				return value !== undefined;
			}
		};

		const set_nulls = (obj) => {
			$.each(obj, (key, value) => {
				if (!is_valid_value(value, key)) {
					delete obj[key];
				}
			});
			return obj;
		};

		if (get_query) {
			if ($.isPlainObject(get_query)) {
				var filters = null;
				if (get_query.filters) {                    
					// passed as {'filters': {'key':'value'}}
                    if (typeof get_query.filters === "function") {
                        var q = get_query.filters(
                            (cur_frm && cur_frm.doc) || cur_frm.doc,
                            cur_frm.doctype,
                            cur_frm.docname
                        )
                        filters = q.filters;
                    }
                    else{
                        filters = get_query.filters;
                    }
				} else if (get_query.query) {
					// passed as {'query': 'path.to.method'}
					args.query = get_query;
				} else {
					// dict is filters
					filters = get_query;
				}

				if (filters) {
					filters = set_nulls(filters);

					// extend args for custom functions
					$.extend(args, filters);

					// add "filters" for standard query (search.py)
					args.filters = filters;
				}

                if (get_query.columns) {
                    args.columns = get_query.columns;
                }

                if (get_query.query) {
                    args.query = get_query.query;
                }

			} 
            else if (typeof get_query === "string") {
				args.query = get_query;
			}
            else {
				// get_query by function
                
				if (typeof get_query == "function") {
                    // returns a string
					// args.query = q;
                    var q = get_query(
                        (cur_frm && cur_frm.doc) || cur_frm.doc,
                        cur_frm.doctype,
                        cur_frm.docname
                    );
                    if ($.isPlainObject(q)) {
                        // returns a plain object with filters
                        if (q.filters) {
                            set_nulls(q.filters);
                        }

                        // // extend args for custom functions
                        // $.extend(args, q);

                        // add "filters" for standard query (search.py)
                        args.filters = q.filters;

                        if (q.columns) {
                            args.columns = q.columns;
                        }

                        if (q.query) {
                            args.query = q.query;
                        }
                    }
			    }
		    }
        }
        return args || {};
	}
    function apply_in_child(opt1, opt2){
        if (!opt2 && typeof opt1 === "string" && opt1){
            return true
        }
        else if (opt2){
            return true
        }
        return false;       
    }
    function get_field_meta(fieldname,opt1, opt2){
        
        if (apply_in_child(opt1, opt2)) {
            field_meta = cur_frm.fields_dict[opt1].grid.fields_map[fieldname]
        }
        else{
            field_meta = cur_frm.fields_dict[fieldname].df
        }
        return field_meta
    }

    