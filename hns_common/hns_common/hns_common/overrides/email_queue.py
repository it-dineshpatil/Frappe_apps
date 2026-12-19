
from frappe.email.doctype.email_queue.email_queue import (
    EmailQueue as _EmailQueue,
) 
from frappe.email.smtp import SMTPServer

class EmailQueue(_EmailQueue):
    def send(self, smtp_server_instance: SMTPServer = None, force_send: bool = False):
        from frappe.email.doctype.email_queue.email_queue import EmailQueue as _EmailQueue
        from frappe.model.base_document import BaseDocument
        from hns_common.monkey_patches.base_document import get_valid_dict
        BaseDocument.get_valid_dict = get_valid_dict
        _EmailQueue.send(self, smtp_server_instance, force_send)