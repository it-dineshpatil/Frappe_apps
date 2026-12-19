# Copyright (c) 2025, HNS and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from hns_common_report.utils.report_common_report_func import hns_common_report_fun as common_fun

class HnsFavReportConfig(Document):
    pass


@frappe.whitelist()
def get_fav_link(fv_name):
    fav_doc = frappe.get_doc("Hns Fav Report Config", fv_name)
    report_url = f"/app/query-report/{fav_doc.report}"
    if fav_doc.period:
        fdat, tdat = common_fun.spl_period(fav_doc.period)
    filters = {}
    if fav_doc.filter:
        filters = frappe.parse_json(fav_doc.filter)    
    # filter_list = [f"{k}={v}" for k, v in filters.items() if v not in (None, "", [], {})]
    filter_list = []
    for k, v in filters.items():
        if k == fav_doc.from_date_field:
            filter_list.append(f"{k}={fdat}")            
        elif k == fav_doc.to_date_field:
            filter_list.append(f"{k}={tdat}")         
        elif v not in (None, "", [], {}):
            filter_list.append(f"{k}={v}")
            
    if filter_list:
        report_url += "?" + "&".join(filter_list)

    return report_url

@frappe.whitelist()
def get_fav_report_items():    
    if frappe.db.exists("DocType", "Hns Fav Report Config"):
        """Returns a list of latest 20 favorite report items"""
        fav_list = frappe.get_all(
            "Hns Fav Report Config",
            fields=["favourite_report_name as title","name"," '' as link","report_group", "creation"],
            filters={"user": frappe.session.user,"enabled":1},
            order_by="creation desc"            
        )
        
        if fav_list:
            for f in fav_list:
                f["link"] = get_fav_link(f["name"])

            return fav_list
        else:
            return []
    else:
        return []
    
