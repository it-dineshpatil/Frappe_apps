import json
import frappe
from frappe import _
from pywebpush import webpush
from frappe.desk.doctype.notification_log.notification_log import enqueue_create_notification
from frappe.email.doctype.notification.notification import (
    Notification as _Notification,
    evaluate_alert,
    get_reference_doctype,
    get_reference_name,
    get_context
)
from frappe.utils.safe_exec import  safe_exec

VAPID_PRIVATE = "FU1ypWh_kXJFgU3-awaE40IAuEhmg37kNK-DlBZhM9s"
VAPID_PUBLIC = "BHU9NLzrT1UMoKE1yW6qo95BFAkTpbD-zeVykfaPaxNzMYy6emuWokNpGOPF0dGVP9vEoZS-TM4ArDQQ7gw0Z9Q"

class Notification(_Notification):
    

    # def send_an_email(self, doc, context):
    #     from email.utils import formataddr

    #     from frappe.core.doctype.communication.email import _make as make_communication

    #     subject = self.subject
    #     if "{" in subject:
    #         subject = frappe.render_template(self.subject, context)

    #     attachments = self.get_attachment(doc)
    #     recipients, cc, bcc = self.get_list_of_recipients(doc, context)
    #     if not (recipients or cc or bcc):
    #         return

    #     sender = None
    #     message = frappe.render_template(self.message, context)
    #     if self.sender and self.sender_email:
    #         sender = formataddr((self.sender, self.sender_email))

    #     communication = None
    #     # Add mail notification to communication list
    #     # No need to add if it is already a communication.
    #     if doc.doctype != "Communication":
    #         communication = make_communication(
    #             doctype=get_reference_doctype(doc),
    #             name=get_reference_name(doc),
    #             content=message,
    #             subject=subject,
    #             sender=sender,
    #             recipients=recipients,
    #             communication_medium="Email",
    #             send_email=False,
    #             attachments=attachments,
    #             cc=cc,
    #             bcc=bcc,
    #             communication_type="Automated Message",
    #         ).get("name")

    #     # We expect at most one print format attachment, but we don't know where it is.
    #     if attachments:
    #         print_letterhead = any(
    #             attachment.get("print_letterhead")
    #             for attachment in attachments
    #             if attachment.get("print_format_attachment") == 1
    #         )
    #     else:
    #         print_letterhead = []

    #     frappe.sendmail(
    #         recipients=recipients,
    #         subject=subject,
    #         sender=sender,
    #         cc=cc,
    #         bcc=bcc,
    #         message=message,
    #         reference_doctype=get_reference_doctype(doc),
    #         reference_name=get_reference_name(doc),
    #         attachments=attachments,
    #         expose_recipients="header",
    #         print_letterhead=print_letterhead,
    #         communication=communication,
    #     )
      
    @property
    def scrip_name(self):
        return f"{self.name}~Notification"

    
    @property
    def scheduled_jobs(self) -> list[dict[str, str]]:		
        return frappe.get_all("Server Script",filters={"name": self.scrip_name},fields=["name", "disabled"])

    def get_documents_for_cron(self):
        docs = []
        
        if self.event == "Custom" and self.custom_cron_format and self.custom_cron_query:
                               
                loc = {"bulk": None}
                safe_exec(self.custom_cron_query,None,loc,script_filename=f"Notification {self.name}")

                if doc_list := loc["bulk"]:

                    for d in doc_list:
                        doc = frappe.get_doc(self.document_type, d.strip())
                        
                        if self.condition and not frappe.safe_eval(self.condition, None, get_context(doc)):
                            continue

                        docs.append(doc)
        return docs

    def send_notification(self):
        if self.event == "Custom":
            for doc in self.get_documents_for_cron():
                evaluate_alert(doc, self.name, self.event)
                frappe.db.commit()
            
    def get_attachment(self, doc):
        """check print settings are attach the pdf"""
        if not self.attach_print:
            return None

        print_settings = frappe.get_doc("Print Settings", "Print Settings")
        if (doc.docstatus == 0 and not print_settings.allow_print_for_draft) or (
            doc.docstatus == 2 and not print_settings.allow_print_for_cancelled
        ):
            # ignoring attachment as draft and cancelled documents are not allowed to print
            status = "Draft" if doc.docstatus == 0 else "Cancelled"
            frappe.throw(
                _(
                    """Not allowed to attach {0} document, please enable Allow Print For {0} in Print Settings"""
                ).format(status),
                title=_("Error in Notification"),
            )
        else:
            if self.custom_hns_mutli_print_format:
                attechments = []
                print_formats = frappe.db.get_all("Hns Multi Print Format", filters={
                    'parent': self.name
                }, fields=['name', 'print_format'])
                if print_formats:
                    for record in print_formats:
                        attechments.append(
                            {
                                "print_format_attachment": 1,
                                "doctype": doc.doctype,
                                "name": doc.name,
                                "print_format": record.print_format,
                                "print_letterhead": print_settings.with_letterhead,
                                "lang": frappe.db.get_value("Print Format", record.print_format, "default_print_language")
                                if record.print_format
                                else "en",
                            }
                        )
                    return attechments
            else:
                return [
                    {
                        "print_format_attachment": 1,
                        "doctype": doc.doctype,
                        "name": doc.name,
                        "print_format": self.print_format,
                        "print_letterhead": print_settings.with_letterhead,
                        "lang": frappe.db.get_value("Print Format", self.print_format, "default_print_language")
                        if self.print_format
                        else "en",
                    }
                ]
                
    def create_system_notification(self, doc, context):

        def _render(template):
                # Templates (subject / notification_title / notification_message) come from the
                # System Notification rule, authored by System Managers — the same trusted source as
                # the other render_template calls in this controller.
                if not (template and "{" in template):
                    return template
                return frappe.render_template(  # nosemgrep: frappe-semgrep-rules.rules.security.frappe-ssti
                    template, context
                )
    
        # Title falls back to the email Subject so existing rules keep their headline.
        # Description, however, comes ONLY from the dedicated Notification Message — we do not
        # fall back to the email Message, whose default placeholder ("Add your message here")
        # would otherwise leak into the panel. This matches the older behaviour where the bell
        # showed just the headline when there was no body.
        subject = _render(self.subject)
        title = _render(self.notification_title) or subject
        description = _render(self.notification_message)

        attachments = self.get_attachment(doc)

        recipients, cc, bcc = self.get_list_of_recipients(doc, context)

        users = recipients + cc + bcc

        if not users:
            return

        notification_doc = {
            "type": self.notification_type or "Alert",
            "document_type": get_reference_doctype(doc),
            "document_name": get_reference_name(doc),
            # Scope the in-app notification to the rule's own app so it appears in that app's panel
            # even when the reference document belongs to a different app (or there is none).
            # Falls through to NotificationLog.before_insert's document_type derivation when unset.
            "app": frappe.db.get_value("Module Def", self.module, "app_name") if self.module else None,
            "title": title,
            "subject": subject,
            "description": description,
            # Email body comes from the rule's Message field (its dedicated purpose), not the
            # in-app Description: a non-skip notification_type can make the log email itself
            # (NotificationLog.after_insert), and a blank Notification Message must not produce a
            # body-less email. This restores the pre-split behaviour (email_content <- self.message).
            "email_content": _render(self.message) if self.channel != "System Notification" else _render(self.notification_message),
            "from_user": doc.modified_by or doc.owner,
            "attached_file": json.dumps(attachments) if attachments else None,
        }
        
        enqueue_create_notification(users, notification_doc)
        send_assignment_notification(users, doc, subject, _render(self.message))
        
        ### comment : nisha : 21-09-2026 : Discuss with Ashish Sir ###
        # subject = self.subject if self.subject else ""
        # if "{" in subject:
        #     subject = frappe.render_template(self.subject, context)
        # attachments = self.get_attachment(doc)

        # recipients, cc, bcc = self.get_list_of_recipients(doc, context)
            
        # users = recipients + cc + bcc
        # # print("line 77",users)
        
        # raw_msg = frappe.render_template(self.message, context)
        # email_content = frappe.utils.strip_html(raw_msg).strip()
        # # email_content = frappe.render_template(self.message, context)
        # if not users:
        #     return

        # notification_doc = {
        #     "type": "Alert",
        #     "document_type": get_reference_doctype(doc),
        #     "document_name": get_reference_name(doc),
        #     "subject": subject,
        #     "from_user": doc.modified_by or doc.owner,
        #     "email_content": frappe.render_template(self.message, context),
        #     "attached_file": attachments and json.dumps(attachments[0]),
        # }
        # enqueue_create_notification(users, notification_doc)
        # send_assignment_notification(users, doc, subject, email_content)
        # send_assignment_notification(doc, subject, email_content)
        ### comment : nisha : 21-09-2026 : Discuss with Ashish Sir ###
        


def send_assignment_notification(users, doc, subject, email_content):
    from frappe.utils.data import get_absolute_url

    if not users:
        return

    if doc.doctype == "ToDo":
        task_url = get_absolute_url(doc.reference_type, doc.reference_name)
    else:
        task_url = doc.get_url()

    for user in users:

        subscriptions = frappe.get_all(
            "Hns Push Subscription",
            filters={"user": user},
            fields=["subscription"]
        )

        for sub in subscriptions:
            try:
                subscription = json.loads(sub.subscription)

                webpush(
                    subscription_info=subscription,
                    data=json.dumps({
                        "title": subject,
                        "body": email_content,
                        "url": task_url
                    }),
                    vapid_private_key=VAPID_PRIVATE,
                    vapid_claims={
                        "sub": "mailto:admin@example.com"
                    }
                )

            except Exception as e:
                frappe.log_error(e, "Push Notification Error")
                

def cron_validate(cron):
    try:
        from cron_descriptor import get_description    
        get_description(cron)
        return True
    except Exception as e:
        return False
        
@frappe.whitelist()
def cron_to_text(cron):
    try:
        from cron_descriptor import get_description
        return get_description(cron)
    except Exception as e:
        return f"Invalid cron expression: {e}"                
    
def validate(self,method):
    if self.event == "Custom":
        if not cron_validate(self.custom_cron_format) or not self.custom_cron_format:
            frappe.throw(_("Invalid cron expression"))    
            
def on_update(self,method):
    sync_scheduled_jobs(self)
    sync_scheduler_events(self)

def on_trash(self,method):
    for scheduled_job in self.scheduled_jobs:
        frappe.get_doc("Server Script", scheduled_job.name).delete()                
            
def sync_scheduler_events(self):
    """Create or update Server Scrip documents for Scheduler Event Info Robot"""
    if self.enabled and self.event == "Custom" and self.custom_cron_format:
        setup_scheduler_events(
            script_name=self.scrip_name, frequency="Cron", cron_format=self.custom_cron_format
        )
            
            
def setup_scheduler_events(script_name: str, frequency: str, cron_format: str | None = None):
	"""Creates or Updates Server Scrip documents based on the specified script name and frequency

	Args:
	        script_name (str): Name of the Server Script document
	        frequency (str): Event label compatible with the Frappe scheduler
	"""
	scheduled_script = frappe.db.get_value("Server Script", {"name": script_name})
	info_name = script_name.split("~")[0]
	if not scheduled_script:
		frappe.get_doc(
			{
				"doctype": "Server Script",
				"__newname": script_name,
				"script_type":"Scheduler Event",
				"event_frequency":frequency,
				"cron_format": cron_format,
				"script":f"""
evaluate_alert = frappe.get_attr(
    "frappe.email.doctype.notification.notification.evaluate_alert"
)    
alert = frappe.get_doc("Notification", "{info_name}")  
for doc in alert.get_documents_for_today():
    evaluate_alert(doc, alert, alert.event)
    frappe.db.commit()
                    """
    
			}
		).insert()

		frappe.msgprint(_("Enabled scheduled execution for script {0}").format(script_name))

	else:
		doc = frappe.get_doc("Server Script", scheduled_script)

		if doc.cron_format == cron_format:
			return

		doc.event_frequency = frequency
		doc.cron_format = cron_format
		doc.save()

		frappe.msgprint(_("Scheduled execution for script {0} has updated").format(script_name))
  
def sync_scheduled_jobs(self):
        """Sync Scheduled Job Type statuses if notification disabled status is changed"""
  
        for scheduled_job in self.scheduled_jobs:
            doc_enable = 0 if self.enabled else 1
            if bool(scheduled_job.disabled) != bool(doc_enable):
                job = frappe.get_doc("Server Script", scheduled_job.name)
                job.disabled = 0 if self.enabled else 1
                # job.cron_format = self.custom_cron_format
                job.save()  
                
            if self.event != "Custom":
                frappe.get_doc("Server Script", scheduled_job.name).delete()