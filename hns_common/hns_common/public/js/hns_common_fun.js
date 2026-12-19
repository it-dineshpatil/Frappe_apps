function get_text_transform() {
    let tt = frappe.boot['Global~Apply Text Transform in Form~Text Transform'];
    return tt ? tt.toLowerCase() : null;
}

function should_skip(df) {
    return (
        !['Data', 'Small Text', 'Text', 'Long Text'].includes(df.fieldtype) ||
        ['Email', 'Phone', 'URL', 'Barcode'].includes(df.options)
    );
}

function transform_value(value, mode) {
    if (!value || typeof value !== 'string') return value;

    if (mode === 'capitalize') {
        return value.toLowerCase().replace(/\b\w/g, c => c.toUpperCase());
    }
    if (mode === 'uppercase') return value.toUpperCase();
    if (mode === 'lowercase') return value.toLowerCase();

    return value;
}

function apply_text_transform(frm, fieldname) {
    const mode = get_text_transform();
    if (!mode) return;

    const df = frm.meta.fields.find(f => f.fieldname === fieldname);
    if (!df || should_skip(df)) return;

    let value = frm.doc[fieldname];
    let new_value = transform_value(value, mode);

    if (new_value !== value) {
        frm.set_value(fieldname, new_value);
    }
}

function bind_form_blur(frm) {
    frm.meta.fields.forEach(df => {
        const field = frm.fields_dict[df.fieldname];
        if (!field || !field.$input) return;

        field.$input.off('blur.text_transform');
        field.$input.on('blur.text_transform', () => {
            apply_text_transform(frm, df.fieldname);
        });
    });
}

function apply_text_transform_dialog(dialog, fieldname) {
    const mode = get_text_transform();
    if (!mode) return;

    const df = dialog.fields.find(f => f.fieldname === fieldname);
    if (!df || should_skip(df)) return;

    let value = dialog.get_value(fieldname);
    let new_value = transform_value(value, mode);

    if (new_value !== value) {
        dialog.set_value(fieldname, new_value);
    }
}

function bind_dialog_blur(dialog) {
    dialog.fields.forEach(df => {
        const field = dialog.fields_dict[df.fieldname];
        if (!field || !field.$input) return;

        field.$input.off('blur.text_transform');
        field.$input.on('blur.text_transform', () => {
            apply_text_transform_dialog(dialog, df.fieldname);
        });      
    }); 
}

let apply_doctype = frappe.boot['Global~Apply Text Transform in Form~Apply Doctype']
    ?.split(',')
    .map(d => d.trim());

apply_doctype?.forEach(dt => {
    frappe.ui.form.on(dt, {
        refresh(frm) {
            bind_form_blur(frm);
        },
        validate(frm) {
            frm.meta.fields.forEach(df => {
                apply_text_transform(frm, df.fieldname);
            });
        }
    });
});

frappe.after_ajax(() => {
    if (!frappe.ui || !frappe.ui.Dialog) return;

    const original_show = frappe.ui.Dialog.prototype.show;

    frappe.ui.Dialog.prototype.show = function () {
        const dialog = this;
        const result = original_show.apply(this, arguments);

        const doctype =
            result?.doc?.doctype ||
            result?.__parent?.doctype ||
            result?.fields_dict?.doctype?.value;
        // || (ALLOWED_DOCTYPES && !ALLOWED_DOCTYPES.has(doctype))
        if (!frappe.boot["Global~Apply Text Transform in Form~Apply Doctype"].includes(doctype)) {
            return result;
        }

        setTimeout(() => {
            bind_dialog_blur(dialog);
        }, 0);

        return result;
    };
});

