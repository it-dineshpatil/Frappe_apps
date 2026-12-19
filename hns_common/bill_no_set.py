import frappe
from frappe.model.naming import has_custom_parser,determine_consecutive_week_number
from frappe.utils import now_datetime
from frappe.utils.data import evaluate_filters
from frappe.model.naming import parse_naming_series

def set_bill_no(self):
    if self.name and self.naming_series:
        name = self.name
        series = get_series_number(self)

        print(series)
        print(name)

        if "{SEQ}" in series:
            prefix, suffix = series.split("{SEQ}", 1)

            value = name

            if prefix and value.startswith(prefix):
                value = value[len(prefix):]

            if suffix and value.endswith(suffix):
                value = value[:-len(suffix)]

            return value

        return find_mismatch(series, name)
    
def find_mismatch(series, name):
    mismatch = ""
    # print("line 349",series)
    # print("line 350",name)
    for i in range(len(series)):
        # print("line 352",i)
        # print("line 354",len(name))
        # print("line 355",series[i])
        # print("line 356",name[i])
        if i < len(name) and series[i] != name[i]:
            # print("line 357")
            mismatch = name[i:]
            # print("line 358",mismatch)
            break
    else:
        # print("line 361",name[len(series):])
        mismatch = name[len(series):]

    if '-' in mismatch:
        mismatch = mismatch.split('-')[0]
        # print("line 366",mismatch)
    return mismatch
    
def get_series_number(self):
    doc = self
    series_name=""
    _sentinel = object()    
    naming_series = self.naming_series
    parts=naming_series.split('.')     
    today = now_datetime()    
    
    for e in parts:
        if not e:
            continue
        
        if e == "YY":
            series_name += today.strftime("%y")
        elif e == "MM":
            series_name += today.strftime("%m")
        elif e == "DD":
            series_name += today.strftime("%d")
        elif e == "YYYY":
            series_name += today.strftime("%Y")
        elif e == "WW":
            series_name += determine_consecutive_week_number(today)
        elif e == "timestamp":
            series_name += str(today)
        elif doc and (e.startswith("{") or doc.get(e, _sentinel) is not _sentinel):
            e = e.replace("{", "").replace("}", "")
            # print("Line No 110 :",e)
            # print("Line No 111 : ",doc.get(e))
            if doc.get(e):
                series_name += doc.get(e)
        elif method := has_custom_parser(e):
            series_name += frappe.get_attr(method[0])(doc, e)
        elif e.startswith("#"):
            series_name += "{SEQ}"
        else:
            series_name += e

    # print("Line no 333 : ", series_name)
    return series_name

def get_document_rule_bill_no(self):
    if not self.name:
        return None

    rules = frappe.get_all(
        "Document Naming Rule",
        filters={
            "document_type": self.doctype,
            "disabled": 0
        },
        fields=["name", "prefix", "prefix_digits"],
        order_by="priority desc"
    )

    for row in rules:
        rule = frappe.get_cached_doc(
            "Document Naming Rule", row.name
        )

        digits = int(rule.prefix_digits or 0)

        if not digits:
            continue
        prefix = parse_naming_series(
            rule.prefix, doc=self
        )
        if not self.name.startswith(prefix):
            continue

        sequence = self.name[
            len(prefix):len(prefix) + digits
        ]

        if not sequence.isdigit():
            continue

        if rule.conditions:
            filters = [
                (
                    rule.document_type,
                    d.field,
                    d.condition,
                    d.value
                )
                for d in rule.conditions
            ]

            if not evaluate_filters(self, filters):
                continue

        return sequence

    return None
