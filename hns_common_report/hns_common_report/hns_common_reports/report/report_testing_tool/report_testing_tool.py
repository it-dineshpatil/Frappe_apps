# Copyright (c) 2026, HNS and contributors
# For license information, please see license.txt


import os
import re
import json
import traceback

import frappe
from frappe import _


# ================================================================
# JS FILE READER
# ================================================================

def read_js_file(path):

    if not path:
        return None

    if not os.path.isfile(path):
        return None

    try:

        with open(
            path,
            "r",
            encoding="utf-8"
        ) as f:

            return f.read()

    except Exception:

        return None


# ================================================================
# GET STANDARD REPORT JS
# ================================================================

def get_standard_report_js(report):

    module = report.get("module")

    if not module:

        return None, "Module is empty"


    try:

        module_path = frappe.get_module_path(
                module
            )

    except Exception as e:

        return None, (
            "Module path error: "
            + str(e)
        )


    report_dir = os.path.join(

        module_path,

        "report",

        frappe.scrub(
            report.name
        )
    )


    js_file = os.path.join(

        report_dir,

        frappe.scrub(
            report.name
        ) + ".js"
    )


    js = read_js_file(
        js_file
    )


    if js:

        return js, js_file


    return None, (
        "JS NOT FOUND: "
        + js_file
    )


# ================================================================
# GET REPORT JS
# ================================================================

def get_report_js(report):

    # ------------------------------------------------------------
    # Custom Report.javascript
    # ------------------------------------------------------------

    if report.get(
        "javascript"
    ):

        return (

            report.get(
                "javascript"
            ),

            "Report.javascript"
        )


    # ------------------------------------------------------------
    # Standard report file
    # ------------------------------------------------------------

    js, source = get_standard_report_js(
            report
        )


    if js:

        return js, source


    return None, source


# ================================================================
# REMOVE COMMENTS
# ================================================================

def remove_comments(text):

    if not text:

        return ""


    # ------------------------------------------------------------
    # Block comments
    # ------------------------------------------------------------

    text = re.sub(

        r"/\*[\s\S]*?\*/",

        "",

        text
    )


    # ------------------------------------------------------------
    # Line comments
    # ------------------------------------------------------------

    text = re.sub(

        r"(^|[^:])//.*",

        r"\1",

        text
    )


    return text


# ================================================================
# EXTRACT BALANCED JS BLOCK
# ================================================================

def extract_balanced(
    text,
    start,
    opening,
    closing
):

    if (

        start < 0

        or start >= len(text)

        or text[start] != opening

    ):

        return None


    depth = 0

    quote = None

    escape = False

    i = start


    while i < len(text):

        ch = text[i]


        # --------------------------------------------------------
        # Inside quote
        # --------------------------------------------------------

        if quote:

            if escape:

                escape = False

            elif ch == "\\":

                escape = True

            elif ch == quote:

                quote = None

            i += 1

            continue


        # --------------------------------------------------------
        # New quote
        # --------------------------------------------------------

        if ch in (
            "'",
            '"',
            "`"
        ):

            quote = ch

            i += 1

            continue


        # --------------------------------------------------------
        # Opening
        # --------------------------------------------------------

        if ch == opening:

            depth += 1


        # --------------------------------------------------------
        # Closing
        # --------------------------------------------------------

        elif ch == closing:

            depth -= 1


            if depth == 0:

                return text[
                    start:i + 1
                ]


        i += 1


    return None


# ================================================================
# FIND FILTER ARRAY
# ================================================================

def find_filters_array(js):

    if not js:

        return None


    js = remove_comments(
        js
    )


    pattern = re.compile(

        r"""
        (?:
            ["']?filters["']?
        )
        \s*:\s*\[
        """,

        re.IGNORECASE |
        re.VERBOSE |
        re.MULTILINE
    )


    match = pattern.search(
            js
        )


    if not match:

        return None


    start = js.find(
            "[",
            match.start(),
            match.end() + 1
        )


    if start < 0:

        return None


    return extract_balanced(

        js,

        start,

        "[",

        "]"
    )


# ================================================================
# FIND TOP LEVEL FILTER OBJECTS
# ================================================================

def find_filter_objects(
    array_text
):

    if not array_text:

        return []


    result = []

    i = 1


    while i < len(
        array_text
    ) - 1:

        ch = array_text[i]


        if ch == "{":

            obj = extract_balanced(

                    array_text,

                    i,

                    "{",

                    "}"
                )


            if obj:

                result.append(
                    obj
                )


                i += len(
                    obj
                )


                continue


        i += 1


    return result


# ================================================================
# GET PROPERTY
# ================================================================

def get_property(
    obj,
    property_name
):

    if not obj:

        return None


    pattern = re.compile(

        r"""
        (?:
            ["']?
        """
        + re.escape(
            property_name
        )
        + r"""
            ["']?
        )
        \s*:\s*
        """,

        re.IGNORECASE |
        re.VERBOSE
    )


    match = pattern.search(
            obj
        )


    if not match:

        return None


    pos = match.end()


    while (

        pos < len(obj)

        and obj[pos].isspace()

    ):

        pos += 1


    if pos >= len(obj):

        return None


    # ------------------------------------------------------------
    # Array
    # ------------------------------------------------------------

    if obj[pos] == "[":

        return extract_balanced(

            obj,

            pos,

            "[",

            "]"
        )


    # ------------------------------------------------------------
    # Object
    # ------------------------------------------------------------

    if obj[pos] == "{":

        return extract_balanced(

            obj,

            pos,

            "{",

            "}"
        )


    # ------------------------------------------------------------
    # String
    # ------------------------------------------------------------

    if obj[pos] in (
        "'",
        '"',
        "`"
    ):

        quote = obj[pos]

        escape = False

        i = pos + 1


        while i < len(obj):

            ch = obj[i]


            if escape:

                escape = False


            elif ch == "\\":

                escape = True


            elif ch == quote:

                return obj[
                    pos:i + 1
                ]


            i += 1


        return obj[pos:]


    # ------------------------------------------------------------
    # Function / expression
    # ------------------------------------------------------------

    round_depth = 0

    square_depth = 0

    curly_depth = 0

    quote = None

    escape = False

    i = pos


    while i < len(obj):

        ch = obj[i]


        if quote:

            if escape:

                escape = False

            elif ch == "\\":

                escape = True

            elif ch == quote:

                quote = None

            i += 1

            continue


        if ch in (
            "'",
            '"',
            "`"
        ):

            quote = ch

            i += 1

            continue


        if ch == "(":

            round_depth += 1


        elif ch == ")":

            round_depth -= 1


        elif ch == "[":

            square_depth += 1


        elif ch == "]":

            square_depth -= 1


        elif ch == "{":

            curly_depth += 1


        elif ch == "}":

            if curly_depth > 0:

                curly_depth -= 1


        elif (

            ch == ","

            and round_depth == 0

            and square_depth == 0

            and curly_depth == 0

        ):

            return obj[
                pos:i
            ].strip()


        i += 1


    return obj[
        pos:
    ].strip()


# ================================================================
# CLEAN JS STRING
# ================================================================

def clean_string(
    value
):

    if value is None:

        return ""


    value = value.strip()


    if (

        len(value) >= 2

        and value[0] ==
            value[-1]

        and value[0] in (
            "'",
            '"',
            "`"
        )

    ):

        value = value[1:-1]


    value =  value.replace(
            "\\n",
            "\n"
        )


    value = value.replace(
            "\\r",
            "\n"
        )


    value = value.replace(
            "\\t",
            "\t"
        )


    value = value.replace(
            '\\"',
            '"'
        )


    value = value.replace(
            "\\'",
            "'"
        )


    return value.strip()


# ================================================================
# PARSE ARRAY VALUES
# ================================================================

def parse_array_values(
    array_text
):

    if not array_text:

        return []


    result = []


    pattern = re.compile(

        r"""(['"])((?:\\.|(?!\1).)*)\1"""
    )


    for match in pattern.finditer(
        array_text
    ):

        value = match.group(2)


        value = value.replace(
                '\\"',
                '"'
            )


        value = value.replace(
                "\\'",
                "'"
            )


        value = value.replace(
                "\\n",
                "\n"
            )


        value = value.strip()


        if value:

            result.append(
                value
            )


    return result


# ================================================================
# PARSE OPTIONS
# ================================================================

def parse_options(
    raw_options
):

    if raw_options is None:

        return {

            "has_options":
                False,

            "option_type":
                "",

            "values":
                [],

            "display":
                ""
        }


    raw = raw_options.strip()


    if not raw:

        return {

            "has_options":
                False,

            "option_type":
                "",

            "values":
                [],

            "display":
                ""
        }


    # ------------------------------------------------------------
    # STATIC ARRAY
    # ------------------------------------------------------------

    if raw.startswith("["):

        values = parse_array_values(
                raw
            )


        return {

            "has_options":
                True,

            "option_type":
                "STATIC",

            "values":
                values,

            "display":
                ", ".join(
                    values
                )
        }


    # ------------------------------------------------------------
    # STRING
    # ------------------------------------------------------------

    if raw.startswith(
        ("'", '"', "`")
    ):

        value = clean_string(
                raw
            )


        values = [

            x.strip()

            for x in value.split(
                "\n"
            )

            if x.strip()
        ]


        return {

            "has_options":
                True,

            "option_type":
                "SOURCE",

            "values":
                values,

            "display":
                value
        }


    # ------------------------------------------------------------
    # DYNAMIC
    # ------------------------------------------------------------

    return {

        "has_options":
            True,

        "option_type":
            "DYNAMIC",

        "values":
            [],

        "display":
            raw
    }


# ================================================================
# HAS get_data
# ================================================================

def has_get_data(
    filter_object
):

    if not filter_object:

        return False


    return bool(

        re.search(

            r"\bget_data\s*:",

            filter_object,

            re.IGNORECASE
        )
    )


# ================================================================
# GET DEFAULT DISPLAY
# ================================================================

def get_default_display(
    obj
):

    raw = get_property(
            obj,
            "default"
        )


    if raw is None:

        return ""


    return clean_string(
        raw
    )


# ================================================================
# MAIN REPORT
# ================================================================

def execute(
    filters=None
):

    filters = frappe._dict(
            filters or {}
        )


    columns = [

        {
            "fieldname":
                "report_name",

            "label":
                _("Report"),

            "fieldtype":
                "Link",

            "options":
                "Report",

            "width":
                240
        },

        {
            "fieldname":
                "report_type",

            "label":
                _("Report Type"),

            "fieldtype":
                "Data",

            "width":
                110
        },

        {
            "fieldname":
                "ref_doctype",

            "label":
                _("Reference DocType"),

            "fieldtype":
                "Data",

            "width":
                140
        },

        {
            "fieldname":
                "module",

            "label":
                _("Module"),

            "fieldtype":
                "Data",

            "width":
                140
        },

        {
            "fieldname":
                "is_standard",

            "label":
                _("Is Standard"),

            "fieldtype":
                "Data",

            "width":
                80
        },

        {
            "fieldname":
                "filter_fieldname",

            "label":
                _("Filter"),

            "fieldtype":
                "Data",

            "width":
                170
        },

        {
            "fieldname":
                "filter_label",

            "label":
                _("Label"),

            "fieldtype":
                "Data",

            "width":
                190
        },

        {
            "fieldname":
                "fieldtype",

            "label":
                _("Field Type"),

            "fieldtype":
                "Data",

            "width":
                120
        },

        {
            "fieldname":
                "option_type",

            "label":
                _("Options Type"),

            "fieldtype":
                "Data",

            "width":
                130
        },

        {
            "fieldname":
                "options_count",

            "label":
                _("Count"),

            "fieldtype":
                "Int",

            "width":
                70
        },

        {
            "fieldname":
                "options",

            "label":
                _("Options"),

            "fieldtype":
                "Small Text",

            "width":
                420
        },

        {
            "fieldname":
                "get_data",

            "label":
                _("get_data"),

            "fieldtype":
                "Check",

            "width":
                80
        },

        {
            "fieldname":
                "default_value",

            "label":
                _("Default"),

            "fieldtype":
                "Data",

            "width":
                180
        },

        {
            "fieldname":
                "status",

            "label":
                _("Status"),

            "fieldtype":
                "Data",

            "width":
                120
        },

        {
            "fieldname":
                "js_source",

            "label":
                _("JS Source"),

            "fieldtype":
                "Small Text",

            "width":
                300
        }
    ]


    # ============================================================
    # DATABASE FILTERS
    # ============================================================

    db_filters = {}


    # ------------------------------------------------------------
    # Report name
    # ------------------------------------------------------------

    if filters.get(
        "report_name"
    ):

        db_filters[
            "name"
        ] = [

            "like",

            "%"
            + filters.report_name.strip()
            + "%"
        ]


    # ------------------------------------------------------------
    # Module
    # ------------------------------------------------------------

    if filters.get(
        "module"
    ):

        db_filters[
            "module"
        ] = [

            "like",

            "%"
            + filters.module.strip()
            + "%"
        ]


    # ------------------------------------------------------------
    # Standard
    # ------------------------------------------------------------

    if filters.get(
        "only_standard"
    ):

        db_filters[
            "is_standard"
        ] = "Yes"


    # ------------------------------------------------------------
    # Report type
    # ------------------------------------------------------------

    if filters.get(
        "report_type"
    ):

        db_filters[
            "report_type"
        ] = filters.report_type


    # ============================================================
    # GET REPORTS
    # ============================================================

    reports = frappe.get_all(

            "Report",

            filters=
                db_filters,

            fields=[

                "name",

                "report_name",

                "report_type",

                "ref_doctype",

                "module",

                "is_standard",

                "disabled",

                "javascript"
            ],

            order_by=
                "name asc",

            limit_page_length=
                0
        )


    data = []


    # ============================================================
    # SCAN
    # ============================================================

    for report in reports:

        js, source = get_report_js(
                report
            )


        # ========================================================
        # JS MISSING
        # ========================================================

        if not js:

            data.append({

                "report_name":
                    report.name,

                "report_type":
                    report.report_type,

                "ref_doctype":
                    report.ref_doctype,

                "module":
                    report.module,

                "is_standard":
                    report.is_standard,

                "filter_fieldname":
                    "",

                "filter_label":
                    "",

                "fieldtype":
                    "",

                "option_type":
                    "",

                "options_count":
                    0,

                "options":
                    "",

                "get_data":
                    0,

                "default_value":
                    "",

                "status":
                    "JS NOT FOUND",

                "js_source":
                    source
            })

            continue


        # ========================================================
        # FIND FILTER ARRAY
        # ========================================================

        filters_array = find_filters_array(
                js
            )


        if not filters_array:

            data.append({

                "report_name":
                    report.name,

                "report_type":
                    report.report_type,

                "ref_doctype":
                    report.ref_doctype,

                "module":
                    report.module,

                "is_standard":
                    report.is_standard,

                "filter_fieldname":
                    "",

                "filter_label":
                    "",

                "fieldtype":
                    "",

                "option_type":
                    "",

                "options_count":
                    0,

                "options":
                    "",

                "get_data":
                    0,

                "default_value":
                    "",

                "status":
                    "NO filters[]",

                "js_source":
                    source
            })

            continue


        filter_objects = find_filter_objects(
                filters_array
            )


        found = False


        # ========================================================
        # EACH FILTER
        # ========================================================

        for obj in filter_objects:

            fieldname = clean_string(
                    get_property(
                        obj,
                        "fieldname"
                    )
                )


            if not fieldname:

                continue


            label = clean_string(
                    get_property(
                        obj,
                        "label"
                    )
                )


            fieldtype = clean_string(
                    get_property(
                        obj,
                        "fieldtype"
                    )
                )


            raw_options = get_property(
                    obj,
                    "options"
                )


            option_info = parse_options(
                    raw_options
                )


            dynamic = has_get_data(
                    obj
                )


            default_value = get_default_display(
                    obj
                )


            # ----------------------------------------------------
            # Include filters with options/default/get_data
            # ----------------------------------------------------

            if (

                not option_info[
                    "has_options"
                ]

                and not dynamic

                and not default_value

            ):

                continue


            found = True


            option_type = option_info[
                    "option_type"
                ]


            option_display = option_info[
                    "display"
                ]


            option_count = len(
                    option_info[
                        "values"
                    ]
                )


            if dynamic:

                if option_type == "SOURCE":

                    option_type = "SOURCE + GET_DATA"

                elif not option_type:

                    option_type = "GET_DATA"


            data.append({

                "report_name":
                    report.name,

                "report_type":
                    report.report_type,

                "ref_doctype":
                    report.ref_doctype,

                "module":
                    report.module,

                "is_standard":
                    report.is_standard,

                "filter_fieldname":
                    fieldname,

                "filter_label":
                    label or fieldname,

                "fieldtype":
                    fieldtype,

                "option_type":
                    option_type,

                "options_count":
                    option_count,

                "options":
                    option_display,

                "get_data":
                    1 if dynamic else 0,

                "default_value":
                    default_value,

                "status":
                    "FOUND",

                "js_source":
                    source
            })


        # ========================================================
        # NO USABLE OPTIONS
        # ========================================================

        if not found:

            data.append({

                "report_name":
                    report.name,

                "report_type":
                    report.report_type,

                "ref_doctype":
                    report.ref_doctype,

                "module":
                    report.module,

                "is_standard":
                    report.is_standard,

                "filter_fieldname":
                    "",

                "filter_label":
                    "",

                "fieldtype":
                    "",

                "option_type":
                    "",

                "options_count":
                    0,

                "options":
                    "",

                "get_data":
                    0,

                "default_value":
                    "",

                "status":
                    "NO OPTIONS",

                "js_source":
                    source
            })


    return columns, data


# ================================================================
# API: GET REPORT JS
# ================================================================

@frappe.whitelist()
def get_report_js_source(
    report_name
):

    if not report_name:

        frappe.throw(
            _("Report name is required.")
        )


    report = frappe.get_doc(
            "Report",
            report_name
        )


    js, source = get_report_js(
            report
        )


    return {

        "success":
            bool(js),

        "report":
            report_name,

        "source":
            source,

        "javascript":
            js or "",

        "error":
            ""
            if js
            else source
    }


# ================================================================
# API: GET REPORT TEST INFORMATION
#
# This is optional.
#
# The actual filter execution is intentionally done in browser
# because get_data() belongs to the report's JavaScript.
# ================================================================

@frappe.whitelist()
def get_report_test_information(report_name):

    if not report_name:
        frappe.throw(_("Report name is required."))

    report = frappe.get_doc(
        "Report",
        report_name
    )

    js, source = get_report_js(
        report
    )

    if not js:
        return {
            "success": False,
            "error": source
        }

    filters_array = find_filters_array(
        js
    )

    filter_objects = (
        find_filter_objects(
            filters_array
        )
        if filters_array
        else []
    )

    return {
        "success": True,
        "report_name": report_name,
        "source": source,
        "filter_count": len(filter_objects),
        "filters": [
            {
                "fieldname": get_property(
                    obj,
                    "fieldname"
                ),
                "label": get_property(
                    obj,
                    "label"
                ),
                "fieldtype": get_property(
                    obj,
                    "fieldtype"
                ),
                "options": get_property(
                    obj,
                    "options"
                ),
                "default": get_property(
                    obj,
                    "default"
                ),
                "reqd": get_property(
                    obj,
                    "reqd"
                ),
                "has_get_data": (
                    "get_data" in obj
                )
            }
            for obj in filter_objects
        ]
    }


    filters_info = []


    for obj in filter_objects:

        fieldname = clean_string(
                get_property(
                    obj,
                    "fieldname"
                )
            )


        if not fieldname:

            continue


        label = clean_string(
                get_property(
                    obj,
                    "label"
                )
            )


        fieldtype = clean_string(
                get_property(
                    obj,
                    "fieldtype"
                )
            )


        options = get_property(
                obj,
                "options"
            )


        filters_info.append({

            "fieldname":
                fieldname,

            "label":
                label or fieldname,

            "fieldtype":
                fieldtype,

            "options":
                options or "",

            "has_get_data":
                has_get_data(
                    obj
                ),

            "default":
                get_default_display(
                    obj
                )
        })


    return {

        "success":
            True,

        "report":
            report_name,

        "source":
            source,

        "filters":
            filters_info
    }


# ================================================================
# API: RUN ONE REPORT TEST
# ================================================================

@frappe.whitelist()
def run_report_test(
    report_name,
    test_name=None,
    filters=None
):

    if not report_name:

        return {

            "status":
                "FAIL",

            "error":
                "Report name is required."
        }


    try:

        # ========================================================
        # PARSE FILTERS
        # ========================================================

        if isinstance(
            filters,
            str
        ):

            filters = frappe.parse_json(
                    filters
                )


        filters = frappe._dict(
                filters or {}
            )


        # ========================================================
        # GET REPORT
        # ========================================================

        report = frappe.get_doc(
                "Report",
                report_name
            )


        # ========================================================
        # EXECUTE TARGET REPORT
        #
        # Use Frappe's own report execution mechanism.
        # ========================================================

        from frappe.desk.query_report import (
            run
        )


        result = run(
                report_name,
                filters=filters
            )


        if not result:

            return {

                "status":
                    "PASS",

                "report_name":
                    report_name,

                "test_name":
                    test_name,

                "filters":
                    dict(filters),

                "columns":
                    [],

                "data":
                    [],

                "row_count":
                    0
            }


        # ========================================================
        # COLUMNS
        # ========================================================

        columns = result.get(
                "columns",
                []
            )


        # ========================================================
        # DATA
        # ========================================================

        data = result.get(
                "result",
                result.get(
                    "data",
                    []
                )
            )


        if not isinstance(
            data,
            list
        ):

            data = []


        # ========================================================
        # RETURN
        # ========================================================

        return {

            "status":
                "PASS",

            "report_name":
                report_name,

            "test_name":
                test_name,

            "filters":
                dict(filters),

            "columns":
                columns,

            "data":
                data,

            "row_count":
                len(data),

            "message":
                result.get(
                    "message"
                ),

            "chart":
                result.get(
                    "chart"
                ),

            "report_summary":
                result.get(
                    "report_summary"
                )
        }


    except Exception:

        # ========================================================
        # REPORT FAILED
        # ========================================================

        return {

            "status":
                "FAIL",

            "report_name":
                report_name,

            "test_name":
                test_name,

            "filters":
                dict(
                    filters or {}
                ),

            "columns":
                [],

            "data":
                [],

            "row_count":
                0,

            "error":
                frappe.get_traceback()
        }