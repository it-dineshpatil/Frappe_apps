import frappe
from frappe.utils.safe_exec import safe_exec
import requests
from frappe.core.doctype.server_script.server_script import (ServerScript as _ServerScript)

class ServerScript(_ServerScript):    
    def execute_scheduled_method(self):
        """Specific to Scheduled Jobs via Server Scripts
        Raises:
            frappe.DoesNotExistError: If script type is not a scheduler event
        """
        if self.script_type != "Scheduler Event":
            raise frappe.DoesNotExistError
        
        exec_globals = {
            "frappe_get": requests.get,
            "frappe_post": requests.post,
        }

        safe_exec(self.script, exec_globals, script_filename=self.name)