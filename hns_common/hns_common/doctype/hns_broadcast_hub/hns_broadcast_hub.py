# Copyright (c) 2026, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class HNSBroadcastHub(Document):
    
    @frappe.whitelist()
    def send_broadcast_mail(doc):

        email_account = frappe.get_doc("Email Account", doc.sender_configuration)

        sender = email_account.email_id

        attachments = []
        if doc.attachment:
            fdoc = frappe.get_doc("File",{"attached_to_doctype": "HNS Broadcast Hub","attached_to_name": doc.name})
            attachments = [{"fname": fdoc.file_name, "fcontent": fdoc.get_content()}]


        recipients = []
        for email in (doc.email_ids or "").split("\n"):
            email = email.strip()
            if email:
                recipients.append(email)

        message = doc.body_message or ""

        if doc.footer:
            message += "<br><br><br>" + doc.footer

        frappe.sendmail(
            recipients=recipients,
            sender=sender,
            subject=doc.subject,
            message=message,
            attachments=attachments
        )
        return "Success"

    @frappe.whitelist()
    def get_recipients(doc):
        base_doctype = doc.base_doctype
        communication_mode = doc.communication_mode
        condition = (doc.condition or "").strip()


        if base_doctype not in ["Customer", "Supplier", "Contact"]:
            frappe.throw("Please select a valid Base Doctype.")

        if communication_mode not in ["E-mail", "WhatsApp"]:
            frappe.throw("Please select a valid Communication Mode.")


        filter_list = []

        if condition:

            lines = condition.split("\n")

            operators = [
                " not in ",
                " in ",
                " like ",
                ">=",
                "<=",
                "!=",
                "==",
                ">",
                "<",
                "="
            ]

            for line in lines:

                line = line.strip()

                if not line or line.startswith("#"):
                    continue

                operator = None

                for op in operators:
                    if op in line:
                        operator = op
                        break

                if not operator:
                    frappe.throw("Invalid condition: " + line)

                parts = line.split(operator, 1)

                field = parts[0].replace("doc.", "").strip()
                value = parts[1].strip()

                if operator in [" in ", " not in "]:

                    value = value.strip("()")

                    values = []

                    for v in value.split(","):

                        v = v.strip().strip("'").strip('"')

                        if v:
                            values.append(v)

                    if not values:
                        frappe.throw("Empty values in condition: " + line)

                    filter_list.append([
                        field,
                        operator.strip(),
                        values
                    ])

                else:

                    value = value.strip("'").strip('"')

                    frappe_operator = "=" if operator == "==" else operator.strip()

                    filter_list.append([
                        field,
                        frappe_operator,
                        value
                    ])


        meta = frappe.get_meta(base_doctype)

        valid_fields = ["name"]

        for field in meta.fields:
            if field.fieldname:
                valid_fields.append(field.fieldname)

        for filter_data in filter_list:

            field = filter_data[0]

            if field not in valid_fields:
                frappe.throw(
                    "Field <b>" + field + "</b> does not exist in <b>"
                    + base_doctype + "</b>."
                )

        emails = []
        mobiles = []

        if communication_mode == "E-mail":

            if base_doctype in ["Customer", "Supplier"]:

                records = frappe.get_all(
                    base_doctype,
                    filters=filter_list,
                    fields=["name", "email_id"],
                    limit_page_length=0
                )

                for record in records:

                    email = (record.get("email_id") or "").strip()

                    if email:
                        emails.append(email)

            elif base_doctype == "Contact":

                contacts = frappe.get_all(
                    "Contact",
                    filters=filter_list,
                    fields=["name"],
                    limit_page_length=0
                )

                contact_names = []

                for contact in contacts:
                    contact_names.append(contact.name)

                if contact_names:

                    email_rows = frappe.get_all(
                        "Contact Email",
                        filters={
                            "parent": ["in", contact_names],
                            "parenttype": "Contact"
                        },
                        fields=["email_id"],
                        limit_page_length=0
                    )

                    for row in email_rows:

                        email = (row.get("email_id") or "").strip()

                        if email:
                            emails.append(email)


        elif communication_mode == "WhatsApp":

            records = frappe.get_all(
                base_doctype,
                filters=filter_list,
                fields=["name", "mobile_no"],
                limit_page_length=0
            )

            for record in records:

                mobile = str(record.get("mobile_no") or "").strip()

                if not mobile:
                    continue

                mobile = mobile.replace(" ", "")
                mobile = mobile.replace("-", "")
                mobile = mobile.replace("(", "")
                mobile = mobile.replace(")", "")

                if mobile.startswith("+91"):
                    mobile = mobile[3:]

                elif mobile.startswith("0091"):
                    mobile = mobile[4:]

                elif len(mobile) == 12 and mobile.startswith("91"):
                    mobile = mobile[2:]

                if len(mobile) == 10 and mobile.isdigit():

                    if mobile[0] in ["6", "7", "8", "9"]:
                        mobiles.append(mobile)

        emails = list(dict.fromkeys(emails))
        mobiles = list(dict.fromkeys(mobiles))


        return {
            "email_ids": emails,
            "mobile_numbers": mobiles,
            "total_recipients": (
                len(emails)
                if communication_mode == "E-mail"
                else len(mobiles)
            )
        }
        
        # condition = (doc.condition or "").strip()
        # print("line 46",condition)
        # filter_list = []

        # if condition:

        #     lines = condition.split("\n")

        #     operators = [
        #         " not in ",
        #         " in ",
        #         " like ",
        #         ">=",
        #         "<=",
        #         "!=",
        #         "==",
        #         ">",
        #         "<",
        #         "="
        #     ]

        #     for line in lines:

        #         line = line.strip()

        #         if not line:
        #             continue

        #         if line.startswith("#"):
        #             continue

        #         operator = None

        #         for op in operators:
        #             if op in line:
        #                 operator = op
        #                 break

        #         if not operator:
        #             continue

        #         parts = line.split(operator, 1)

        #         if len(parts) != 2:
        #             continue
                
        #         field = parts[0]
        #         value = parts[1]

        #         field = field.replace("doc.", "").strip()
        #         value = value.strip()

        #         if operator in [" in ", " not in "]:

        #             value = value.strip("()")

        #             values = []

        #             for v in value.split(","):
                    
        #                 v = v.strip().strip("'").strip('"')
                    
        #                 if v:
        #                     values.append(v)

        #             filter_list.append([
        #                 field,
        #                 operator.strip(),
        #                 values
        #             ])

        #         else:

        #             value = value.strip("'").strip('"')

        #             frappe_operator = "=" if operator == "==" else operator.strip()

        #             filter_list.append([
        #                 field,
        #                 frappe_operator,
        #                 value
        #             ])

        # emails = []
        # print("line 129",filter_list)
        # if doc.base_doctype == "Customer":

        #     if filter_list:

        #         customers = frappe.get_all(
        #             "Customer",
        #             filters=filter_list,
        #             fields=["name", doc.to_field]
        #         )
        #         print("line 139",customers)
        #     else:

        #         customers = frappe.get_all(
        #             "Customer",
        #             fields=["name", doc.to_field]
        #         )
        #         print("line 146",customers)
        #     for d in customers:

        #         email = d.get(doc.to_field)
        #         print("line 150",email)
        #         if email:
        #             emails.append(email)

        # if doc.base_doctype == "Contact":
        #     print("line 155",filter_list)
        #     if filter_list:

        #         customers = frappe.get_all(
        #             "Contact",
        #             filters=filter_list,
        #             pluck="name"
        #         )
        #         print("line 163",customers)
        #     else:

        #         customers = frappe.get_all(
        #             "Contact",
        #             pluck="name"
        #         )
        #         print("170",customers)
        #     if customers:
        #         customers = set(customers)
        #         contact_links = frappe.get_all(
        #             "Dynamic Link",
        #             filters={
        #                 "link_doctype": "Customer",
        #                 "link_name": ["in", customers],
        #                 "parenttype": "Contact"
        #             },
        #             fields=["parent"]
        #         )
        #         print("line 182",contact_links)
        #         contact_names = []

        #         for d in contact_links:
        #             if d.parent not in contact_names:
        #                 contact_names.append(d.parent)
        #         print("line 188",contact_names)
        #         if contact_names:

        #             contact_emails = frappe.get_all(
        #                 "Contact Email",
        #                 filters={
        #                     "parent": ["in", contact_names]
        #                 },
        #                 fields=["email_id"]
        #             )

        #             for row in contact_emails:
        #                 if row.email_id:
        #                     emails.append(row.email_id)

        # emails = list(set(emails))
        # print("line 204",emails)
        # print("line 205",len(emails))
        # return {
        #     "email_ids": emails,
        #     "total_recipients": len(emails)
        # }