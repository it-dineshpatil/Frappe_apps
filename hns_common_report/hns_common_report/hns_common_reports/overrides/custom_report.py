import frappe
from frappe.utils.safe_exec import safe_exec
from hns_common_report.utils.report import hns_common_report
from frappe.core.doctype.report.report import (Report as _Report)

class Report(_Report):
    # begin: auto-generated types
    # This code is auto-generated. Do not modify anything in this block.

    from typing import TYPE_CHECKING

    if TYPE_CHECKING:
        from frappe.core.doctype.doctype_to_sync.doctype_to_sync import DoctypeToSync
        from frappe.core.doctype.has_role.has_role import HasRole
        from frappe.core.doctype.report_column.report_column import ReportColumn
        from frappe.core.doctype.report_filter.report_filter import ReportFilter
        from frappe.types import DF

        add_total_row: DF.Check
        add_translate_data: DF.Check
        columns: DF.Table[ReportColumn]
        disable_prepared_report_automation: DF.Check
        disabled: DF.Check
        doctype_to_sync: DF.Table[DoctypeToSync]
        filters: DF.Table[ReportFilter]
        is_standard: DF.Literal["No", "Yes"]
        javascript: DF.Code | None
        json: DF.Code | None
        letter_head: DF.Link | None
        module: DF.Link | None
        prepared_report: DF.Check
        query: DF.Code | None
        ref_doctype: DF.Link
        reference_report: DF.Data | None
        report_name: DF.Data
        report_script: DF.Code | None
        report_type: DF.Literal["Report Builder", "Query Report", "Script Report", "Custom Report"]
        roles: DF.Table[HasRole]
        snapshot_report: DF.Check
        timeout: DF.Int
    # end: auto-generated types
    # # begin: auto-generated types
    # # This code is auto-generated. Do not modify anything in this block.

    # from typing import TYPE_CHECKING

    # if TYPE_CHECKING:
    #     from frappe.core.doctype.has_role.has_role import HasRole
    #     from frappe.core.doctype.report_column.report_column import ReportColumn
    #     from frappe.core.doctype.report_filter.report_filter import ReportFilter
    #     from frappe.types import DF

    #     add_total_row: DF.Check
    #     add_translate_data: DF.Check
    #     columns: DF.Table[ReportColumn]
    #     consignee_address: DF.Data | None
    #     disabled: DF.Check
    #     filters: DF.Table[ReportFilter]
    #     is_standard: DF.Literal["No", "Yes"]
    #     javascript: DF.Code | None
    #     json: DF.Code | None
    #     letter_head: DF.Link | None
    #     module: DF.Link | None
    #     prepared_report: DF.Check
    #     query: DF.Code | None
    #     ref_doctype: DF.Link
    #     reference_report: DF.Data | None
    #     report_name: DF.Data
    #     report_script: DF.Code | None
    #     report_type: DF.Literal["Report Builder", "Query Report", "Script Report", "Custom Report"]
    #     roles: DF.Table[HasRole]
    #     timeout: DF.Int
    # # end: auto-generated types
    def execute_script(self, filters):
        try:
            loc = {"filters": frappe._dict(filters), "data": None, "result": None}
            safe_exec(self.report_script, {"hns":hns_common_report}, loc, script_filename=f"Report {self.name}")
            if loc["data"]:
                return loc["data"]
            else:
                return self.get_columns(), loc["result"]
        except Exception as e:
            frappe.msgprint(f"Error : {e}")
            return []