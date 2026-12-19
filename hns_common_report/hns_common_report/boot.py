from hns_common_report.hns_common_reports.doctype.hns_fav_report_config.hns_fav_report_config import get_fav_report_items
import frappe

def get_bootinfo(bootinfo):
    bootinfo.fav_report = get_fav_report_items()
    
def extend_bootinfo(bootinfo):
    queries = frappe.cache().get_value("global_report_queries") or {}
    bootinfo["report_queries"] = queries
    
    bootinfo["wiki_map"] = {}

    if frappe.db.exists("DocField", {"parent": "Hns Url Master", "fieldname": "wiki_url"}):
        wiki_data = frappe.db.sql("""
            SELECT link_doctype, link_to, wiki_url
            FROM `tabHns Url Master`
            WHERE wiki_url IS NOT NULL
            AND link_to IS NOT NULL
        """, as_dict=True)

        if wiki_data:
            wiki_map = {}
            for row in wiki_data:
                key = f"{row.link_doctype}:-{row.link_to}"
                wiki_map[key] = row.wiki_url

            bootinfo["wiki_map"] = wiki_map 