import frappe
from frappe import _

from frappe.core.doctype.file.file import File as _File


class File(_File):
    def validate_file_url(self):
        if self.is_remote_file or not self.file_url or self.file_url == "[]":
            return

        if not self.file_url.startswith(("/files/", "/private/files/")):
            # Probably an invalid URL since it doesn't start with http either
            frappe.throw(
                _("URL must start with http:// or https://"),
                title=_("Invalid URL"),
            )