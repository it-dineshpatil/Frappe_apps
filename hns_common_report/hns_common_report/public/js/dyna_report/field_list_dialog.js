function open_field_list_dialog(report, base_report, options = {}) {
    let {
        title = 'Fields',
        fieldname = 'field_list_html',
        primary_action_label = 'Add New Field',
        open_editor
    } = options;

    let list_dialog = new frappe.ui.Dialog({
        title: title,
        size: 'small',
        fields: [
            {
                fieldtype: 'HTML',
                fieldname: fieldname
            }
        ],
        primary_action_label: primary_action_label,
        primary_action() {
            list_dialog.hide();

            if (open_editor) {
                open_editor(report, base_report, { edit_mode: false });
            }
        }
    });

    let $wrap = list_dialog.fields_dict[fieldname].$wrapper;

    return {
        dialog: list_dialog,
        wrapper: $wrap
    };
}

window.open_field_list_dialog = open_field_list_dialog;