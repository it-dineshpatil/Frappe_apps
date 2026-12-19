// Copyright (c) 2026, hns.alpesh@gmail.com and contributors
// For license information, please see license.txt

frappe.ui.form.on("Hns Browse Editor", {
    refresh: function (frm) {
        frm.disable_save();

        frappe.ui.keys.on('ctrl+s', function(e) {
            e.preventDefault();
            return false;
        });
    },
	browse_view: function(frm) 
    {
        frappe.call({
            method: "get_all_detail",
            doc: frm.doc,
            freeze: true,
            async: true,
            callback: function(r) {
                if(r.message) 
                {
                    // console.log(r.message);
                    if (r.message) show_table(frm, r.message);
                }
            }
        });
	},
});

// Field Type ke hisaab se display + value parse
const HNS_TYPES = {
    Float:    { align: "right",  format: v => (v === "" || v == null ? "" : flt(v).toFixed(2)), parse: v => flt(v) },
    Currency: { align: "right",  format: v => format_currency(v), parse: v => flt(v) },
    Int:      { align: "right",  format: v => cint(v),            parse: v => cint(v) },
    Check:    { align: "center", format: v => (cint(v) ? "✔" : ""), parse: v => cint(v) },
    Date: {
        align: "left",
        format: v => (v ? frappe.datetime.str_to_user(v) : ""),
        parse: v => {
            if (!v) return null;
            return /^\d{4}-\d{2}-\d{2}$/.test(v) ? v : frappe.datetime.user_to_str(v);
        }
    },
    Data: { align: "left", format: v => v ?? "", parse: v => v },
};

async function show_table(frm, data) {
    const setting = await frappe.db.get_doc("Hns Browse View Setting", frm.doc.browse_view);
    const detail = setting.detail || [];
    const primary = setting.primary_field;
    const $wrap = frm.fields_dict["view_info"].$wrapper;

    const columns = detail.map(d => {
        const t = HNS_TYPES[d.field_type] || HNS_TYPES.Data;
        const editable = !!d.allow_edit;
        return {
            id: d.field_name,
            name: (editable ? "✏️ " : "") + frappe.model.unscrub(d.field_name),
            editable: editable,          // Allow Edit = 1 to editable
            align: t.align,
            width: 150,
            format: t.format,
            _parse: t.parse,
        };
    });

    const primary_idx = columns.findIndex(c => c.id === primary);
    if (primary_idx < 0) {
        frappe.msgprint(`Primary field <b>${primary}</b> Detail table mein bhi hona chahiye.`);
        return;
    }

    $wrap.html(`
        <div class="mb-2 text-right">
            <button class="btn btn-primary btn-sm hns-save">Save</button>
        </div>
        <div class="hns-dt"></div>
    `);

    // ---- DataTable ----
    if (frm.hns_dt) frm.hns_dt.destroy();
    frm.hns_dt = new frappe.DataTable($wrap.find(".hns-dt")[0], {
        columns: columns,
        data: data.map(r => columns.map(c => r[c.id] ?? "")),
        layout: "fluid",
        inlineFilters: true,
        checkboxColumn: false,
        serialNoColumn: false,
        cellHeight: 36,
        noDataMessage: "No records found",
    });

    $wrap.find(".hns-save").on("click", function () {
        const orig = {};
        data.forEach(r => (orig[r[primary]] = r));

        const changes = [];
        frm.hns_dt.datamanager.rows.forEach(row => {
            const key = row[primary_idx].content;
            const o = orig[key];
            if (!o) return;

            columns.forEach((c, j) => {
                if (!c.editable) return;
                const val = c._parse(row[j].content);
                if (String(val ?? "") !== String(o[c.id] ?? "")) {
                    changes.push({ name: key, fieldname: c.id, value: val });
                }
            });
        });

        if (!changes.length) {
            frappe.show_alert({ message: "No changes", indicator: "orange" });
            return;
        }

        frappe.call({
            method: "save_detail",
            doc: frm.doc,
            args: { changes: JSON.stringify(changes) },
            freeze: true,
            callback: function () {
                frappe.show_alert({ message: "Saved", indicator: "green" });
                frm.trigger("browse_view");
            }
        });
    });
}