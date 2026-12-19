from frappe.utils import safe_exec
import frappe
from frappe import _


def a_check_safe_sql_query(query: str, throw: bool = True) -> bool:
   
    import re

    """Check if SQL query is safe for running in restricted context.

    Safe queries:
            1. Read only 'select' or 'explain' queries
            2. CTE on mariadb where writes are not allowed.
    """
    if frappe.session.user == "Administrator":        
        return True

    query = query.strip().lower()
    whitelisted_statements = ("select", "explain")

    if re.search(r"\binto\s+(outfile|dumpfile)\b", query):
        if throw:
            frappe.throw(
                _("Read-Only queries are allowed"),
                title=_("Unsafe SQL query"),
                exc=frappe.PermissionError,
            )
        return False

    if query.startswith(whitelisted_statements) or (
        query.startswith("with") and frappe.db.db_type == "mariadb"
    ):
        return True

    if throw:
        frappe.throw(
            _("Read-Only queries are allowed"),
            title=_("Unsafe SQL query"),
            exc=frappe.PermissionError,
        )

    return False

safe_exec.check_safe_sql_query = a_check_safe_sql_query