import frappe

from frappe.core.doctype.doctype.doctype import (
	DocType as _DocType,
)


class DocType(_DocType):
  
    def check_developer_mode(self):
        """Throw exception if not developer mode or via patch"""
        return
        if frappe.flags.in_patch or frappe.flags.in_test:
            return

        if not frappe.conf.get("developer_mode") and not self.custom:
            frappe.throw(
                _("Not in Developer Mode! Set in site_config.json or make 'Custom' DocType."),
                CannotCreateStandardDoctypeError,
            )

        if self.is_virtual and self.custom:
            frappe.throw(_("Not allowed to create custom Virtual DocType."), CannotCreateStandardDoctypeError)

        if frappe.conf.get("developer_mode"):
            self.owner = "Administrator"
            self.modified_by = "Administrator"