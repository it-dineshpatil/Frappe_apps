
import frappe
import requests
import json
import hashlib
from frappe import _
 
#--------------------------------------------------------------
# Ver 12 Sep 26
# To compare 2 sites reports
## If source or target is local site then IP will be same only Port will change
## e.g. http://127.0.0.1:96 here 96 is port.
## other live or QC sites will be respective sites e.g. https://shreejiyarn-qc.m.frappe.cloud/
## or https://rajgroup-qc.frappe.cloud/
# =============================================================

# =============================================================
# CONFIGURATION
# =============================================================

REPORT_FIELDS = [
    "name",
    "report_type",
    "is_standard",
    "ref_doctype",
    "module",
    "disabled",
    "prepared_report",
    "report_script",
    "javascript",
    "query"
]


# =============================================================
# EXECUTE
# =============================================================

def execute(filters=None):

    filters = frappe._dict(filters or {})

    columns = [

        {
            "fieldname": "report_name",
            "label": _("Report Name"),
            "fieldtype": "Data",
            "width": 300
        },

        {
            "fieldname": "source_status",
            "label": _("Source"),
            "fieldtype": "Data",
            "width": 100
        },

        {
            "fieldname": "target_status",
            "label": _("Target"),
            "fieldtype": "Data",
            "width": 100
        },

        {
            "fieldname": "status",
            "label": _("Status"),
            "fieldtype": "Data",
            "width": 130
        },

        {
            "fieldname": "modified_fields",
            "label": _("Modified Fields"),
            "fieldtype": "Data",
            "width": 350
        },

        {
            "fieldname": "report_type",
            "label": _("Report Type"),
            "fieldtype": "Data",
            "width": 150
        },

        {
            "fieldname": "is_standard",
            "label": _("Is Standard"),
            "fieldtype": "Data",
            "width": 120
        },

        {
            "fieldname": "ref_doctype",
            "label": _("Reference DocType"),
            "fieldtype": "Data",
            "width": 200
        },

        {
            "fieldname": "module",
            "label": _("Module"),
            "fieldtype": "Data",
            "width": 150
        }
    ]

    # =========================================================
    # VALIDATION
    # =========================================================

    if not filters.source_site:

        return columns, [{
            "report_name": "Please enter Source Site URL",
            "status": "ERROR"
        }]

    if not filters.target_site:

        return columns, [{
            "report_name": "Please enter Target Site URL",
            "status": "ERROR"
        }]

    # =========================================================
    # GET SOURCE REPORTS
    # =========================================================

    try:

        source_reports = get_reports_from_site(
            filters.source_site,
            filters.source_api_key,
            filters.source_api_secret
        )

    except Exception as e:

        frappe.log_error(
            frappe.get_traceback(),
            "Report Site Comparison - Source"
        )

        return columns, [{
            "report_name": "SOURCE SITE ERROR",
            "source_status": str(e),
            "target_status": "",
            "status": "ERROR"
        }]

    # =========================================================
    # GET TARGET REPORTS
    # =========================================================

    try:

        target_reports = get_reports_from_site(
            filters.target_site,
            filters.target_api_key,
            filters.target_api_secret
        )

    except Exception as e:

        frappe.log_error(
            frappe.get_traceback(),
            "Report Site Comparison - Target"
        )

        return columns, [{
            "report_name": "TARGET SITE ERROR",
            "source_status": "Connected",
            "target_status": str(e),
            "status": "ERROR"
        }]

    # =========================================================
    # SOURCE MAP
    # =========================================================

    source_map = {}

    for report in source_reports:

        report_name = report.get("name")

        if report_name:
            source_map[report_name] = report

    # =========================================================
    # TARGET MAP
    # =========================================================

    target_map = {}

    for report in target_reports:

        report_name = report.get("name")

        if report_name:
            target_map[report_name] = report

    data = []

    # =========================================================
    # COMPARE SOURCE -> TARGET
    # =========================================================

    for report_name, source_report in sorted(source_map.items()):

        target_report = target_map.get(report_name)

        # -----------------------------------------------------
        # MISSING
        # -----------------------------------------------------

        if not target_report:

            data.append({
                "report_name": report_name,
                "source_status": "Exists",
                "target_status": "Missing",
                "status": "MISSING",
                "modified_fields": "",
                "report_type": source_report.get("report_type"),
                "is_standard": source_report.get("is_standard"),
                "ref_doctype": source_report.get("ref_doctype"),
                "module": source_report.get("module")
            })

            continue

        # -----------------------------------------------------
        # COMPARE CONTENT
        # -----------------------------------------------------

        modified_fields = compare_report_contents(
            source_report,
            target_report
        )

        # -----------------------------------------------------
        # SAME / MODIFIED
        # -----------------------------------------------------

        if modified_fields:

            status = "MODIFIED"

        else:

            status = "SAME"

        # -----------------------------------------------------
        # SHOW EXISTING OPTION
        # -----------------------------------------------------

        if not filters.show_existing:

            if status == "SAME":

                continue

        # -----------------------------------------------------
        # DATA
        # -----------------------------------------------------

        data.append({

            "report_name": report_name,

            "source_status": "Exists",

            "target_status": "Exists",

            "status": status,

            "modified_fields": ", ".join(modified_fields),

            "report_type": source_report.get("report_type"),

            "is_standard": source_report.get("is_standard"),

            "ref_doctype": source_report.get("ref_doctype"),

            "module": source_report.get("module")
        })

    return columns, data


# =============================================================
# GET REPORTS FROM REMOTE SITE
# =============================================================

def get_reports_from_site(
    site_url,
    api_key,
    api_secret
):

    site_url = normalize_site_url(site_url)

    if not api_key:

        raise Exception(
            f"API Key is missing for site: {site_url}"
        )

    if not api_secret:

        raise Exception(
            f"API Secret is missing for site: {site_url}"
        )

    url = site_url + "/api/resource/Report"

    headers = {
        "Authorization": f"token {api_key}:{api_secret}",
        "Accept": "application/json"
    }

    # ---------------------------------------------------------
    # First request
    # ---------------------------------------------------------

    params = {
        "fields": json.dumps(REPORT_FIELDS),
        "limit_page_length": 1000,
        "limit_start": 0
    }

    reports = []

    while True:

        try:

            response = requests.get(
                url,
                headers=headers,
                params=params,
                timeout=60
            )

        except requests.exceptions.Timeout:

            raise Exception(
                f"Connection timeout: {site_url}"
            )

        except requests.exceptions.ConnectionError as e:

            raise Exception(
                f"Unable to connect to {site_url}: {str(e)}"
            )

        except requests.exceptions.RequestException as e:

            raise Exception(
                f"Request failed for {site_url}: {str(e)}"
            )

        # -----------------------------------------------------
        # HTTP ERROR
        # -----------------------------------------------------

        if response.status_code != 200:

            error_text = response.text

            if len(error_text) > 500:
                error_text = error_text[:500]

            raise Exception(
                f"Unable to access {site_url}. "
                f"HTTP {response.status_code}: {error_text}"
            )

        # -----------------------------------------------------
        # JSON
        # -----------------------------------------------------

        try:

            result = response.json()

        except Exception:

            raise Exception(
                f"Invalid JSON response from {site_url}"
            )

        batch = result.get("data", [])

        reports.extend(batch)

        # -----------------------------------------------------
        # Pagination
        # -----------------------------------------------------

        if len(batch) < 1000:

            break

        params["limit_start"] += 1000

    return reports


# =============================================================
# COMPARE REPORT CONTENT
# =============================================================

def compare_report_contents(
    source_report,
    target_report
):

    modified_fields = []

    fields_to_compare = [

        "report_type",
        "is_standard",
        "ref_doctype",
        "module",
        "disabled",
        "prepared_report",
        "report_script",
        "javascript",
        "query"
    ]

    for fieldname in fields_to_compare:

        source_value = normalize_report_value(
            source_report.get(fieldname)
        )

        target_value = normalize_report_value(
            target_report.get(fieldname)
        )

        if source_value != target_value:

            modified_fields.append(fieldname)

    return modified_fields


# =============================================================
# NORMALIZE REPORT VALUE
# =============================================================

def normalize_report_value(value):

    if value is None:
        return ""

    # ---------------------------------------------------------
    # Boolean
    # ---------------------------------------------------------

    if isinstance(value, bool):

        return "1" if value else "0"

    # ---------------------------------------------------------
    # Dict / List
    # ---------------------------------------------------------

    if isinstance(value, (dict, list)):

        try:

            return json.dumps(
                value,
                sort_keys=True,
                ensure_ascii=False
            )

        except Exception:

            return str(value)

    # ---------------------------------------------------------
    # Text
    # ---------------------------------------------------------

    value = str(value)

    # Normalize Windows / Linux line endings

    value = value.replace("\r\n", "\n")
    value = value.replace("\r", "\n")

    # Remove trailing spaces from every line

    lines = []

    for line in value.split("\n"):

        lines.append(line.rstrip())

    value = "\n".join(lines)

    # Remove extra blank lines at beginning/end

    value = value.strip()

    return value


# =============================================================
# OPTIONAL HASH FUNCTION
# =============================================================

def get_report_hash(report):

    content = {}

    fields_to_compare = [

        "report_type",
        "is_standard",
        "ref_doctype",
        "module",
        "disabled",
        "prepared_report",
        "report_script",
        "javascript",
        "query"
    ]

    for fieldname in fields_to_compare:

        content[fieldname] = normalize_report_value(
            report.get(fieldname)
        )

    content_string = json.dumps(
        content,
        sort_keys=True,
        ensure_ascii=False
    )

    return hashlib.sha256(
        content_string.encode("utf-8")
    ).hexdigest()


# =============================================================
# NORMALIZE SITE URL
# =============================================================

def normalize_site_url(site_url):

    if not site_url:

        raise Exception("Site URL is empty")

    site_url = str(site_url).strip()

    site_url = site_url.rstrip("/")

    # ---------------------------------------------------------
    # Add protocol if omitted
    # ---------------------------------------------------------

    if not site_url.startswith("http://") and \
       not site_url.startswith("https://"):

        site_url = "http://" + site_url

    site_url = site_url.rstrip("/")

    return site_url

