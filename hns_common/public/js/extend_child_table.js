frappe.provide("hns");
let custom_items_columns = [];
let columns_loaded = false;
$.extend(hns, {
    gen_hns_item_table: function (frm, child_table) {
        frm.$custom_items_view?.remove();

        frm.$custom_items_view = $('<div class="custom-items-wrapper"></div>');

        frm.get_field(child_table).$wrapper.after(frm.$custom_items_view);

        if (!frm.doc[child_table] || !frm.doc[child_table].length) {
            frm.$custom_items_view.html(
                "<p class='text-muted'>No items added</p>"
            );
            return;
        }
        const grid = frm.get_field(child_table).grid;

        // watch row count change (covers add / delete / duplicate / keyboard shortcuts)
        if (!grid.hns_row_watch_added) {

            grid.hns_last_count = (frm.doc[child_table] || []).length;

            setInterval(() => {
                const current_count = (frm.doc[child_table] || []).length;

                if (current_count !== grid.hns_last_count) {
                    grid.hns_last_count = current_count;
                    hns.gen_hns_item_table(frm, child_table);
                }
            }, 300);

            grid.hns_row_watch_added = true;
        }
        load_custom_columns(frm, child_table);
    },
})

// komal --- 31-01-2026 --- start -- Hns Html Child Table Helper Function
function load_custom_columns(frm, child_table) {
    if (columns_loaded) {
        render_items_table_html(frm,child_table);
        return;
    }
    frappe.call({
    method: "hns_common.hns_common.doctype.hns_child_info.hns_child_info.get_items_columns",
    args: { doctype: frm.doc.doctype },
    callback(r) {

      if (r.message?.fields?.length) {
        custom_items_columns = r.message.fields.map(df => ({
          fieldname: df.column,
          label: get_label_from_meta(df.column, frm, child_table),
          group:df.column_group  || '',
          width: df.width || 1,
          sticky: !!df.sticky,
          apply_total: df.apply_total !== 0   // default true
        }));

      } else {
        const meta = frappe.get_meta(frm.get_field(child_table).df.options);
        custom_items_columns = meta.fields
          .filter(df => df.in_list_view)
          .map(df => ({
            fieldname: df.fieldname,
            label: df.label,
            group:'',
            width: df.columns || 1,
            sticky: false,
            apply_total: ["Currency","Float","Int"].includes(df.fieldtype) // default only numeric
          }));
      }
      columns_loaded = true;
      render_items_table_html(frm,child_table);
    }
  });
}

/* ---------------- TABLE RENDER  ---------------- */

function render_items_table_html(frm, child_table) {

    const render_columns = build_render_columns(custom_items_columns);

    let html = `

    <table class="table table-bordered table-sm">
      <thead>
        <tr>
          <th class="sticky-col col-sr" style="left:0;width:50px">No.</th>
    `;

    let left = 50;

    render_columns.forEach(col => {
        const w = col.width * 100;
        const stickyStyle = col.sticky ? `left:${left}px;` : "";
        if (col.sticky) left += w;

        let is_num = false;
        let ft = "";

        if (col.is_group) {
            is_num = is_group_numeric(col.columns, frm, child_table);
            ft = is_num ? "Currency" : "";
        } else {
            is_num = is_numeric_field(col.fieldname, frm, child_table);
            ft = get_fieldtype(col.fieldname, frm, child_table);
        }

        html += `
          <th class="${col.sticky ? "sticky-col" : ""} ${is_num ? "text-right numeric currency" : ""}"
              data-fieldtype="${ft}"
              data-toggle="tooltip"
              data-placement="top"
              title="${frappe.utils.escape_html(
                  col.is_group
                      ? col.columns.map(c => c.label).join(" / ")
                      : col.label
              )}"
              style="width:${w}px;${stickyStyle}">
            ${col.label}
          </th>
        `;
    });

    html += `
      <th class="sticky-col" style="right:0;width:40px">
        <button type="button" class="btn btn-xs btn-default configure-cols">
          <i class="fa fa-cog"></i>
        </button>
      </th>
    </tr></thead><tbody>
    `;

    /* ---------------- ROWS ---------------- */

    (frm.doc[child_table] || []).forEach((row, i) => {

        let rowLeft = 50;

        html += `
          <tr>
            <td class="sticky-col col-sr" style="left:0;width:50px">${i + 1}</td>
        `;

        render_columns.forEach(col => {

            const w = col.width * 100;
            const stickyStyle = col.sticky ? `left:${rowLeft}px;` : "";

            if (col.sticky) rowLeft += w;

            if (col.is_group) {

                html += `
                <td class="${col.sticky ? "sticky-col" : ""}"
                    style="width:${w}px;${stickyStyle}">
                  <div class="group-cell">
                    ${col.columns.map(c => {

                        const ft = get_fieldtype(c.fieldname, frm, child_table);
                        const is_num = is_numeric_field(c.fieldname, frm, child_table);

                        return `
                        <div class="group-line ${is_num ? "numeric currency" : ""}"
                             data-fieldtype="${ft}">
                          ${row[c.fieldname] ?? ""}
                        </div>
                        `;

                    }).join("")}
                  </div>
                </td>
                `;

            } else {

                const ft = get_fieldtype(col.fieldname, frm, child_table);
                const is_num = is_numeric_field(col.fieldname, frm, child_table);

                html += `
                <td class="${col.sticky ? "sticky-col" : ""} ${is_num ? "text-right numeric currency" : ""}"
                    data-fieldtype="${ft}"
                    style="width:${w}px;${stickyStyle}">
                  ${row[col.fieldname] ?? ""}
                </td>
                `;
            }

        });

        html += `<td class="sticky-col" style="right:0;width:40px"></td></tr>`;
    });

    /* ---------------- TOTAL ROW ---------------- */

    const totals = get_column_totals(frm, child_table, render_columns);

    let totalLeft = 50;

    html += `<tr class="total-row">`;

    html += `
      <td class="sticky-col col-sr"
          style="left:0;width:50px;font-weight:bold">
        Total
      </td>
    `;

    render_columns.forEach(col => {

        const w = col.width * 100;
        const stickyStyle = col.sticky ? `left:${totalLeft}px;` : "";

        if (col.sticky) totalLeft += w;

        if (col.is_group) {

            html += `
            <td class="${col.sticky ? "sticky-col" : ""}"
                style="width:${w}px;${stickyStyle};font-weight:bold">
              <div class="group-cell">
                ${col.columns.map(c => {

                    const is_num = is_numeric_field(c.fieldname, frm, child_table);
                    const value = totals[c.fieldname] || 0;
                    const ft = get_fieldtype(c.fieldname, frm, child_table);

                    return `
                    <div class="group-line ${is_num ? "numeric currency text-right" : ""}">
                      ${is_num ? frappe.format(value, { fieldtype: ft }) : ""}
                    </div>
                    `;

                }).join("")}
              </div>
            </td>
            `;

        } else {

            const is_num = is_numeric_field(col.fieldname, frm, child_table);
            const value = totals[col.fieldname] || 0;
            const ft = get_fieldtype(col.fieldname, frm, child_table);

            html += `
            <td class="${col.sticky ? "sticky-col" : ""} ${is_num ? "text-right numeric currency" : ""}"
                style="width:${w}px;${stickyStyle};font-weight:bold">
              ${is_num ? frappe.format(value, { fieldtype: ft }) : ""}
            </td>
            `;
        }

    });

    html += `<td class="sticky-col" style="right:0;width:40px"></td>`;

    html += `</tr>`;

    html += `</tbody></table>`;

    frm.$custom_items_view.html(html);

    setTimeout(() => {
        frm.$custom_items_view
            .find('[data-toggle="tooltip"]')
            .tooltip({
                container: 'body',
                placement: 'top',
                boundary: 'window',
                trigger: 'hover'
            });
    }, 0);

    frm.$custom_items_view
        .off("click", ".configure-cols")
        .on("click", ".configure-cols", () => open_items_column_settings(frm, child_table));
}
/* ---------------- CONFIGURE COLUMNS DIALOG ---------------- */

function open_items_column_settings(frm,child_table) {
  const meta = frappe.get_meta(frm.get_field(child_table).df.options);

  let d = new frappe.ui.Dialog({
    title: "Configure Columns",
    fields: [{ fieldtype: "HTML", fieldname: "columns_html" }],
    size: 'medium',
    primary_action_label: "Update",
    primary_action() {
    
      const invalid_groups = validate_column_groups(custom_items_columns);
    
      if (invalid_groups.length) {
        frappe.msgprint({
          title: __("Invalid Column Group"),
          message: __(
            "Column Group <b>{0}</b> must have at least <b>2 columns</b>.",
            [invalid_groups.join(", ")]
          ),
          indicator: "red"
        });
    
        return;
      }
    
      frappe.call({
        method: "hns_common.hns_common.doctype.hns_child_info.hns_child_info.save_items_columns",
        args: {
          doctype: frm.doc.doctype,
          columns: JSON.stringify(custom_items_columns)
        },
        callback() {
          d.hide();
          render_items_table_html(frm,child_table);
        }
      });
    }

  });

  d.show();
  render_columns_config_html(d, meta);
}
function build_render_columns(columns) {
  const result = [];
  const used_groups = new Set();

  for (let i = 0; i < columns.length; i++) {
    const col = columns[i];

    if (!col.group || Number(col.group) <= 0) {
      result.push(col);
      continue;
    }

    if (!used_groups.has(col.group)) {
      const group_cols = columns.filter(
        c => Number(c.group) === Number(col.group)
      );

      result.push({
        is_group: true,
        group: col.group,
        columns: group_cols,
        label: group_cols.map(c => c.label).join(" / "),
        // width: group_cols.reduce((t, c) => t + (c.width || 1), 0),
        width:Math.max(...group_cols.map(c => c.width || 1)),
        sticky: group_cols.some(c => c.sticky)
      });

      used_groups.add(col.group);
    }
  }

  return [
    ...result.filter(c => c.sticky),
    ...result.filter(c => !c.sticky)
  ];
}

function render_columns_config_html(dialog, meta) {

  let html = `
  

  <div class="columns-list">
    <div class="column-header row align-center">
      <div class="col-1 text-muted"></div>
      <div class="col-3"><b>Field Name</b></div>
      <div class="col-2 text-center"><b>Column Width</b></div>
      <div class="col-1 text-center"><b>Sticky</b></div>
      <div class="col-2 text-center"><b>Column Group</b></div>
      <div class="col-1 text-center"><b>Apply Total</b></div>
    </div>
  `;

  custom_items_columns.forEach(col => {
    html += `
      <div class="column-row" data-field="${col.fieldname}" data-group="${col.group || 0}">
        <div class="row align-center">
            <div class="col-1 text-muted drag-handle" style="cursor:grab">
              ${frappe.utils.icon("drag", "sm")}
            </div>

          <div class="col-3 header-cell">${col.label}</div>
          <div class="col-2">
            <input type="number" class="form-control col-width"
              value="${col.width}" data-field="${col.fieldname}">
          </div>
          <div class="col-1 text-center">
            <input type="checkbox" class="col-sticky"
              data-field="${col.fieldname}" ${col.sticky ? "checked" : ""}>
          </div>
          <div class="col-2 text-center">
            <select class="form-control col-group" data-field="${col.fieldname}">
                <option value=""></option>
                ${[...Array(10)].map((_, i) =>
                `<option value="${i + 1}" ${col.group == i + 1 ? "selected" : ""}>
                    ${i + 1}
                </option>`
                ).join("")}
            </select>
          </div>
          <div class="col-1 text-center">
            <input type="checkbox"
                class="col-total"
                data-field="${col.fieldname}"
                ${
                ["Currency","Float","Int"].includes(
                    meta._field_map[col.fieldname]?.fieldtype
                )
                    ? (col.apply_total ? "checked" : "")
                    : ""
                }
                ${
                !["Currency","Float","Int"].includes(
                    meta._field_map[col.fieldname]?.fieldtype
                )
                    ? "disabled"
                    : ""
                }
            >
        </div>
          <div class="col-2 text-center">
            <i class="fa fa-trash text-muted remove-col"
               data-field="${col.fieldname}"></i>
          </div>
        </div>
      </div>
    `;
  });

  html += `
    </div>
    <p class="mt-2">
      <a class="add-cols text-muted">+ Add / Remove Columns</a>
    </p>
  `;

  dialog.fields_dict.columns_html.$wrapper.html(html);
  bind_column_events(dialog, meta);

    frappe.require("assets/frappe/js/lib/sortable.min.js");

    const list = dialog.$wrapper.find(".columns-list")[0];
    
    if (list) {
      new Sortable(list, {
        handle: ".drag-handle",
        animation: 150,
        ghostClass: "sortable-ghost",
        onEnd() {
          const col_map = get_column_map();
          let new_order = [];  
          dialog.$wrapper.find(".column-row").each(function () {
            const f = $(this).data("field");
            const col = col_map[f];
            if (col) new_order.push(col);
          });
          custom_items_columns = new_order;
        }
      });
    }
}
function bind_column_events(dialog, meta) {

  dialog.$wrapper.off(".custom");

  dialog.$wrapper.on("change.custom", ".col-width", function () {
    let f = $(this).data("field");
    const col_map = get_column_map();
    let col = col_map[f];
    if (col) col.width = cint(this.value || 1);
  });
  dialog.$wrapper.on("change", ".col-group", function () {
      const field = $(this).data("field");
      const value = parseInt($(this).val()) || 0;
    
      const col_map = get_column_map();
      const col = col_map[field];
      if (col) {
        col.group = value;
      }
    });

  dialog.$wrapper.on("change.custom", ".col-sticky", function () {
    let f = $(this).data("field");
    const col_map = get_column_map();
    let col = col_map[f];
    if (col) col.sticky = this.checked;
  });

  dialog.$wrapper.on("click.custom", ".remove-col", function () {
    let f = $(this).data("field");
    custom_items_columns = custom_items_columns.filter(c => c.fieldname !== f);
    render_columns_config_html(dialog, meta);
  });

  dialog.$wrapper.on("click.custom", ".add-cols", function () {
    open_column_selector_dialog(meta, dialog);
  });
  dialog.$wrapper.on("change.custom", ".col-total", function () {
    let f = $(this).data("field");
    const col_map = get_column_map();
    let col = col_map[f];
    if (col) col.apply_total = this.checked;
  });
}

function validate_column_groups(columns) {
  const groups = {};

  columns.forEach(col => {
    if (col.group > 0) {
      groups[col.group] = groups[col.group] || [];
      groups[col.group].push(col.fieldname);
    }
  });

  const invalid_groups = Object.keys(groups)
    .filter(g => groups[g].length === 1);

  return invalid_groups;
}

function open_column_selector_dialog(meta, parent_dialog) {

  let options = meta.fields
    .filter(df =>
      !df.hidden &&
      df.fieldtype !== "Section Break" &&
      df.fieldtype !== "Column Break"
    )
    .map(df => ({
      label: __(df.label || frappe.unscrub(df.fieldname)),
      value: df.fieldname,
      checked: custom_items_columns.some(c => c.fieldname === df.fieldname)
    }));

  let d = new frappe.ui.Dialog({
    title: `${__(meta.label || meta.name)} Fields`,
    fields: [{
      fieldtype: "MultiCheck",
      fieldname: "fields",
      options,
      columns: 2
    }],
    primary_action_label: "Add",
    primary_action(values) {

      let selected = values.fields || [];
      let existing = custom_items_columns.map(c => c.fieldname);

      // ADD new fields at bottom
      selected.forEach(f => {
        if (!existing.includes(f)) {
          let df = meta._field_map[f];
          custom_items_columns.push({
            fieldname: f,
            label: df.label || frappe.unscrub(df.fieldname),
            width: df.columns || 1,
            sticky: false
          });
        }
      });

      // REMOVE unchecked fields
      custom_items_columns = custom_items_columns.filter(c =>
        selected.includes(c.fieldname)
      );

      d.hide();
      render_columns_config_html(parent_dialog, meta);
    }
  });

  d.show();
}
function get_label_from_meta(fieldname, frm, child_table) {
  const meta = get_meta_map(frm, child_table);
  return meta._field_map[fieldname]?.label || frappe.unscrub(fieldname);
}

function is_numeric_field(fieldname, frm, child_table) {
  const meta = get_meta_map(frm, child_table);
  const df = meta._field_map[fieldname];
  return ["Currency", "Float", "Int", "Percent"].includes(df?.fieldtype);
}

function get_fieldtype(fieldname, frm, child_table) {
  const meta = get_meta_map(frm, child_table);
  return meta._field_map[fieldname]?.fieldtype || "";
}
function is_group_numeric(group_cols, frm, child_table) {
  return group_cols.every(c => is_numeric_field(c.fieldname, frm, child_table));
}
function get_column_map() {
  const map = {};
  custom_items_columns.forEach(c => {
    map[c.fieldname] = c;
  });
  return map;
}
// function get_column_totals(frm, child_table, render_columns) {
//   const totals = {};

//   (frm.doc[child_table] || []).forEach(row => {

//     render_columns.forEach(col => {

//       if (col.is_group) {

//         col.columns.forEach(c => {
//           if (is_numeric_field(c.fieldname, frm, child_table) && c.apply_total) {
//             totals[c.fieldname] = (totals[c.fieldname] || 0) + flt(row[c.fieldname]);
//           }
//         });

//       } else {

//         if (is_numeric_field(col.fieldname, frm, child_table) && col.apply_total) {
//           totals[col.fieldname] = (totals[col.fieldname] || 0) + flt(row[col.fieldname]);
//         }

//       }

//     });

//   });

//   return totals;
// }
function get_column_totals(frm, child_table, render_columns) {

  const rows = frm.doc[child_table] || [];
  const totals = {};

  // flatten once
  const cols = [];
  render_columns.forEach(col => {
    col.is_group ? cols.push(...col.columns) : cols.push(col);
  });

  rows.forEach(row => {
    cols.forEach(c => {
      if (!c.apply_total || !is_numeric_field(c.fieldname, frm, child_table)) return;

      totals[c.fieldname] = (totals[c.fieldname] || 0) + flt(row[c.fieldname]);
    });
  });

  return totals;
}
function get_meta_map(frm, child_table) {
  const meta = frappe.get_meta(frm.get_field(child_table).df.options);

  if (!meta._field_map) {
    meta._field_map = {};
    meta.fields.forEach(f => {
      meta._field_map[f.fieldname] = f;
    });
  }

  return meta;
}
// komal --- 31-01-2026 --- end -- Hns Html Child Table Helper Function