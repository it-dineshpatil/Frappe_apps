import frappe
from erpnext.controllers.queries import get_match_cond,get_fields
import re
import json
from frappe import _

@frappe.whitelist()
def item_purchase_n_sales_data(item_code,doctype,party_name,limit):
    if item_code and limit and doctype:
        ref_doc = doctype.replace(r' ','_')
        child_doctype = doctype + " Item"

        query = f"""
                SELECT t2.name as {ref_doc}
                ,t2.posting_date as Date
                ,{party_name} as Party
                ,(CASE WHEN t1.qty > 0 THEN t1.qty ELSE 0 END) as Quantity
                ,(CASE WHEN t1.rate >= 0 THEN t1.rate ELSE 0 END) as Rate
                FROM `tab{child_doctype}` as t1
                LEFT JOIN `tab{doctype}` as t2 ON t1.parent = t2.name
                WHERE t1.item_code='{item_code}'
                and t2.docstatus = 1
                and t2.is_return = 0
                ORDER BY t2.creation
                LIMIT {limit}
                """
        sql_data = frappe.db.sql(query,as_dict=1)
        if sql_data:
            html_data = f"""\
                <table class='table table-bordered'>
                <thead>
                <tr style='color:black'>"""
            for index, data in enumerate(sql_data):
                if index == 0:
                    for header, value in data.items():
                        html_data += "<th>" + str(header) + "</th>"
                    html_data += "</tr></thead><tbody>"
            for header, data in enumerate(sql_data):
                html_data += "<tr>"
                for body, value in data.items():
                    html_data += "<td>"  + str(value) + "</td>"
            html_data += "</tbody></table>"

            return html_data
        
@frappe.whitelist()
def party_purchase_n_sales_data(doctype,party_type,party,limit):
    if party_type and party and limit and doctype:
        ref_doc = doctype.replace(r' ','_')
        conditions = "1=1"

        if "Order" in doctype:
            date_field = "transaction_date"
            conditions += " and t1.status != 'Closed' "
        else:
            date_field = "posting_date"
            conditions += " and t1.docstatus = 1 and t1.is_return = 0"

        query = f"""
                SELECT t1.name as {ref_doc}
                ,t1.{date_field} as Date
                ,(CASE WHEN t1.total_qty > 0 THEN t1.total_qty ELSE 0 END) as Quantity
                ,(CASE WHEN t1.rounded_total >= 0 THEN t1.rounded_total ELSE 0 END) as Amount
                ,t1.status as Status
                FROM `tab{doctype}` as t1
                WHERE {conditions}
                and t1.{party_type}='{party}'
                and t1.docstatus = 1
                ORDER BY t1.creation
                LIMIT {limit}
                """
        sql_data = frappe.db.sql(query,as_dict=1)
        if sql_data:
            html_data = f"""\
                <table class='table table-bordered'>
                <thead>
                <tr style='color:black'>"""
            for index, data in enumerate(sql_data):
                if index == 0:
                    for header, value in data.items():
                        html_data += "<th>" + str(header) + "</th>"
                    html_data += "</tr></thead><tbody>"
            for header, data in enumerate(sql_data):
                html_data += "<tr>"
                for body, value in data.items():
                    html_data += "<td>"  + str(value) + "</td>"
            html_data += "</tbody></table>"

            return html_data
        
def before_insert(self, method):
    docevent = "Insert"
    hns_info_display_event(self, docevent)
        
def validate(self, method):
    docevent = "Validate"
    hns_info_display_event(self, docevent)

def before_save(self, method):
    docevent = "Save"
    hns_info_display_event(self, docevent)

def before_submit(self, method):
    docevent = "Submit"
    hns_info_display_event(self, docevent)
    
def before_cancel(self, method):
    docevent = "Cancel"
    hns_info_display_event(self, docevent)

def before_delete(self, method):
    docevent = "Delete"
    hns_info_display_event(self, docevent)

def hns_info_display_event(self, docevent):
    if frappe.db.exists("HNS Info Display", {"document_type": self.doctype, "docevent": docevent, "mode": "Block/Show with Message", "enabled": 1}):
        hdoc = frappe.get_doc("HNS Info Display", {"document_type": self.doctype, "docevent": docevent, "mode": "Block/Show with Message", "enabled": 1})
        if hdoc.data_query:
            message = ""
            if hdoc.is_child == 1:
                child = hdoc.child_field
                items = self.get(child)
            else:
                items = [None]
                
            for i in items:
                sql = hdoc.data_query.format(self=self, items=i) if hdoc.is_child == 1 else hdoc.data_query.format(self=self)
                # print("Line No 125 : ", sql)
                result = frappe.db.sql(sql, as_dict=1)
                # print(result)
                if result:
                    msg = hdoc.message
                    # print("Line no 132  :", msg)
                    pattern = r"\{(\w+)\}"
                    result_data = re.findall(pattern, msg)
                    
                    if result_data:
                        n_values = {key: [] for key in result_data}
                        
                        for v in result:
                            for data in result_data:
                                if data in v:
                                    n_values[data].append(str(v[data]))

                        for key, value_list in n_values.items():
                            value_string = ', '.join(sorted(set(value_list)))
                            msg = msg.replace(f"{{{key}}}", f"<b>{value_string}</b>")
                        
                        message += msg + "<br>"
                        # print("Line no 145 : ", message)
                    else:
                        message += msg
            if message:
                if hdoc.message_type == "Message":
                    frappe.msgprint(message)
                elif hdoc.message_type == "Block":
                    frappe.throw(message)
                elif hdoc.message_type == "Confirmation":
                    args = {
                        'doctype': self.doctype,
                        'docname': self.name,
                        'message': message
                    }

                    frappe.msgprint(msg = message,
                        title = 'Error',
                        primary_action = {
                            'label': _('Yes'),
                            'server_action': 'hns_common.dynamic_info.insert_alert_log',
                            'hide_on_success': True,
                            'args': args
                        }
                    )

@frappe.whitelist()
def insert_alert_log(args):
    print("Line No 208 : ", args)
    data = json.loads(args)
    print("Line No 208 : ", data['doctype'])
    doc = frappe.new_doc("Hns Alert Log")
    doc.doc_type = data['doctype']
    doc.doc_name = data['docname']
    doc.message = data['message']
    doc.insert()
    
    
#### Nisha : Item Warehouse in Hns Item Category Filter ####
@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_item_category(doctype, txt, searchfield, start, page_len, filters):
    doctype = "Hns Item Category"
    
    fields = get_fields(doctype, ["name"])
    fields = [f"a.{f}" for f in fields]
    
    searchfields = frappe.get_meta(doctype).get_search_fields()
    searchfields = " or ".join("a."+field + " like %(txt)s" for field in searchfields)
    
    conditions = ""
    if filters.get("item_group"):
        item_group = filters.get("item_group")
        conditions += f" AND b.item_group = '{item_group}'"
        
    return frappe.db.sql("""SELECT {fields}, b.custom_hns_category 
                            FROM `tabHns Item Category` AS a
                            INNER JOIN `tabItem` AS b ON b.custom_hns_category = a.name
                            WHERE a.disable=0 {condition}
                            and ({key} like %(txt)s
                                or {scond})
                            {mcond}
                            GROUP BY b.custom_hns_category
                            limit %(page_len)s offset %(start)s""".format(condition=conditions,
                    **{
                        "fields": ", ".join(fields),
                        "key": f"a.{searchfield}",
                        "scond": searchfields,
                        "mcond": get_match_cond(doctype),
                    }
                ),
                {"txt": "%s%%" % txt, "_txt": txt.replace("%", ""), "start": start, "page_len": page_len})