import frappe
from frappe.utils.data import now

def after_insert(doc, method):
    if doc.owner not in {"sales@chatbot.com", "purchase@chatbot.com", "stores@chatbot.com"}:
        message_text = (doc.content or "").strip().lower()
        user_email = (doc.owner or "").strip().lower()

        ai_rule = frappe.db.sql("""
            SELECT name, query, ai_agent, userdata
            FROM `tabHns AI Chat Master`
            WHERE keyword = %s
            LIMIT 1
        """, (message_text,), as_dict=True)

        if not ai_rule:
            pass
        else:
            ai_rule = ai_rule[0]
            allowed_users = [u.strip().lower() for u in (ai_rule.get("userdata") or "").split(",") if u.strip()]

            if user_email in allowed_users:
                bot_owner = (ai_rule.get("ai_agent") or "").strip().lower()

                if not bot_owner:
                    frappe.msgprint("⚠ No AI Agent assigned in Hns AI Chat Master.")
                    pass

                chat_check = frappe.db.sql("""
                    SELECT cm.channel_id
                    FROM `tabRaven Channel Member` cm
                    JOIN `tabRaven Channel` c ON c.name = cm.channel_id
                    WHERE cm.user_id = %s 
                    AND c.type = 'Private'
                    AND cm.channel_id IN (
                        SELECT cm2.channel_id 
                        FROM `tabRaven Channel Member` cm2 
                        WHERE cm2.user_id = %s
                    )
                    LIMIT 1
                """, (user_email, bot_owner), as_dict=True)

                sales_channel_id = None
                if chat_check and isinstance(chat_check, list) and len(chat_check) > 0:
                    sales_channel_id = chat_check[0].get("channel_id")

                if sales_channel_id and sales_channel_id == doc.channel_id:
                    base_query = ai_rule.get("query")
                    data = frappe.db.sql(base_query, as_dict=True)

                    if data:
                        headers = ["Sr.", "List", "Total", "Date"]
                        header_row = "<tr>" + "".join(
                            [f"<th style='background:#f0f0f0; padding:5px;'>{h}</th>" for h in headers]
                        ) + "</tr>"

                        data_rows = []
                        for i, row in enumerate(data, start=1):
                            list_val = row.get("List") or row.get("title") or "-"
                            total_val = row.get("Total") or row.get("total") or "-"
                            date_val = row.get("Date") or row.get("posting_date") or "-"
                            data_rows.append(
                                f"<tr><td>{i}</td><td>{list_val}</td><td>{total_val}</td><td>{date_val}</td></tr>"
                            )

                        rows_html = "".join(data_rows)
                        reply = (
                            "<table border='1' style='border-collapse: collapse; padding:5px; text-align:left;'>"
                            + header_row
                            + rows_html
                            + "</table>"
                        )
                    else:
                        reply = "No records found."

                    current_user = frappe.session.user
                    try:
                        # bot_owner = ai_rule.get("ai_agent")
                        frappe.set_user(bot_owner)

                        new_msg = frappe.get_doc({
                            "doctype": "Raven Message",
                            "owner": bot_owner,
                            "channel_id": sales_channel_id,
                            "text": reply or "",
                            "content": reply or ""
                        })
                        new_msg.insert(ignore_permissions=True)

                    finally:
                        # current_user = frappe.session.user
                        frappe.set_user(current_user)

                else:
                    pass
            else:
                frappe.msgprint("❌ You are not authorized to use this keyword.")


