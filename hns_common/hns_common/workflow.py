import frappe
def before_save(doc,method):
    if frappe.db.field_exists("Workflow", "custom_enable_remark_popup"):
        if doc.custom_enable_remark_popup == 1:
            if doc.custom_remark_client_script:
                frappe.db.set_value("Client Script", doc.custom_remark_client_script, "enabled", 1)
            else:
                script_name = f"Workflow Remark Popup - {doc.document_type}"

                script_code = f"""frappe.ui.form.on('{doc.document_type}', {{
            async before_workflow_action(frm) {{
                let action = frm.selected_workflow_action;
                if (!action) return;
                const bypass_list = await frappe.xcall(
                    "hns_common.workflow.get_bypass_transitions",
                    {{ document_type: frm.doctype }}
                );
                const state_field = frappe.workflow.get_state_fieldname(frm.doctype);
                const current_state = frm.doc[state_field];
                if (bypass_list.some(t => t.state === current_state && t.action === action)) return;
                return new Promise((resolve, reject) => {{
                    let settled = false;
                    frappe.dom.unfreeze();

                    let d = new frappe.ui.Dialog({{
                        title: `Enter Remark for "${{action}}"`,
                        fields: [
                            {{ label: "Remark", fieldname: "remark", fieldtype: "Small Text", reqd: 1 }}
                        ],
                        primary_action_label: "Submit",
                        primary_action(values) {{
                            settled = true;
                            frm.__pending_remark = values.remark;
                            clearInterval(unfreezeInterval);
                            d.hide();
                            resolve();
                        }},
                        on_hide() {{
                            clearInterval(unfreezeInterval);
                            if (!settled) {{
                                settled = true;
                                frappe.show_alert({{ message: "Action cancelled", indicator: "orange" }});
                                reject();
                            }}
                        }}
                    }});

                    d.show();
                    d.$wrapper.css("z-index", 10001);
                    let unfreezeInterval = setInterval(() => frappe.dom.unfreeze(), 100);
                }});
            }},

            after_workflow_action(frm) {{
                if (frm.__pending_remark) {{
                    let remark = frm.__pending_remark;
                    frm.__pending_remark = null;

                    frappe.call({{
                        method: "hns_common.workflow.save_workflow_remark",
                        args: {{
                            reference_doctype: frm.doctype,
                            reference_name: frm.doc.name,
                            remark: remark
                        }}
                    }});
                }}
            }}
        }});"""

                new_script = frappe.get_doc({
                    "doctype": "Client Script",
                    "name": script_name,
                    "dt": doc.document_type,
                    "view": "Form",
                    "script": script_code,
                    "enabled": 1
                })
                new_script.insert(ignore_permissions=True)

                doc.custom_remark_client_script = new_script.name

        else:
            if doc.custom_remark_client_script:
                frappe.db.set_value("Client Script", doc.custom_remark_client_script, "enabled", 0)
                
def on_trash(doc, method):
    # delete only the client script linked to this workflow
    if frappe.db.field_exists("Workflow", "custom_remark_client_script"):
        if doc.custom_remark_client_script:
            if frappe.db.exists("Client Script", doc.custom_remark_client_script):
                frappe.delete_doc(
                    "Client Script",
                    doc.custom_remark_client_script,
                    ignore_permissions=True,
                    force=True
                )
    
@frappe.whitelist()
def save_workflow_remark(reference_doctype, reference_name, remark):
    wf_action = frappe.get_all(
        "Workflow Action",
        filters={
            "reference_doctype": reference_doctype,
            "reference_name": reference_name,
        },
        fields=["name"],
        order_by="creation desc",
        limit=1
    )
    if wf_action:
        frappe.db.set_value("Workflow Action", wf_action[0].name, "custom_workflow_remark", remark)
        frappe.db.commit()
    
@frappe.whitelist()
def get_bypass_transitions(document_type):
    workflow = frappe.db.get_value(
        "Workflow", {"document_type": document_type, "is_active": 1}, "name"
    )
    if not workflow:
        return []
    return frappe.get_all(
        "Workflow Transition",
        filters={"parent": workflow, "custom_bypass_remark_popup": 1},
        fields=["state", "action"],
        parent_doctype="Workflow",
    )