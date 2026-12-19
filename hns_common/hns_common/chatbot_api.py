import frappe
import requests
import re
import json
from datetime import datetime
from frappe import _
from urllib.parse import quote_plus

@frappe.whitelist()
def ask_gemini_exempt_api(question=None, sql_query=None, chat_id=None, user='Guest'):
    """
    This endpoint receives the generated SQL query and question from your PHP chatbot.
    It checks permissions, executes the SQL safely, and returns structured data
    that the PHP script can later convert into natural language.
    """
    frappe.log_error(f"Incoming Request: question={question}, chat_id={chat_id}", "Chatbot Entry")

    # -------------------------
    # 1️⃣ Validate Input
    # -------------------------
    if not sql_query or not question:
        return {"reply": "Missing required parameters: question or sql_query"}

    # -------------------------
    # 2️⃣ Extract SQL cleanly
    # -------------------------
    match = re.search(r"```(?:sql)?\s*(SELECT[\s\S]+?)```", sql_query, re.IGNORECASE)
    sql_clean = match.group(1).strip() if match else sql_query.strip()

    if not sql_clean.lower().startswith("select"):
        response_text = f"Invalid SQL generated: {sql_query}"
        frappe.log_error(response_text, "Chatbot SQL Error")
        return {"reply": response_text}

    # -------------------------
    # 3️⃣ Extract DocType (table) from SQL
    # -------------------------
    match_doctype = re.search(r"from\s+`?(tab\w+(?:\s\w+)*)`?", sql_clean, re.IGNORECASE)
    doctype = match_doctype.group(1).strip() if match_doctype else None

    if doctype and doctype.lower().startswith("tab"):
        doctype_name = doctype[3:].strip()
    else:
        doctype_name = doctype

    frappe.log_error(str(doctype_name), "Detected Doctype")

    # -------------------------
    # 4️⃣ Permission Check
    # -------------------------
    if doctype_name:
        module_name = frappe.get_value("DocType", doctype_name, "module")
        # user = frappe.session.user or "Guest"

        frappe.log_error(f"Module={module_name}, User={user}", "Permission Check")

        if module_name:
            # Check if user is blocked from module
            is_blocked = frappe.db.exists("Block Module", {
                "parent": user,
                "parenttype": "User",
                "parentfield": "block_modules",
                "module": module_name
            })
            frappe.log_error(f"Module={module_name}, permission={is_blocked}", "is_blocked Check")

            if is_blocked:
                response_text = f"You do not have permission to access module: {module_name}"
                return {"reply": response_text}

    # -------------------------
    # 5️⃣ Execute SQL
    # -------------------------
    try:
        result = frappe.db.sql(sql_clean, as_dict=True)
    except Exception as e:
        frappe.log_error(f"SQL Error: {str(e)} | Query: {sql_clean}", "Chatbot SQL Execution")
        return {"reply": f"SQL execution failed: {str(e)}"}

    # -------------------------
    # 6️⃣ Save Chat Context (optional)
    # -------------------------
    if chat_id:
        frappe.cache().hset(f"chat_context:{chat_id}", "context", {
            "last_sql_result": result,
            "last_question": question
        })

    # -------------------------
    # 7️⃣ Prepare Response
    # -------------------------
    if not result:
        response_text = "No results found for your query."
    else:
        # You can pass the raw JSON result to PHP for further Gemini formatting
        response_text = json.dumps(result, indent=2, default=str)

    frappe.log_error(response_text[:1000], "Chatbot SQL Result")  # Truncated for safety

    return {"reply": response_text}

def get_schema_for_gemini():
    schema = []
    doctypes = frappe.get_all("DocType", filters={"istable": 0}, pluck="name")
    for doctype in doctypes:
        try:
            meta = frappe.get_meta(doctype)
            fields = [f"{df.fieldname} ({df.fieldtype})" for df in meta.fields if df.fieldname]
            if fields:
                schema.append(f"{doctype}: {', '.join(fields)}")
        except Exception:
            continue
    return "\n".join(schema)

@frappe.whitelist()
def get_schema_for_gemini_all():
    return get_schema_for_gemini()