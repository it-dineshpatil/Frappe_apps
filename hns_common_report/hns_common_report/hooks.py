app_name = "hns_common_report"
app_title = "Hns Common Reports"
app_publisher = "HNS"
app_description = "Hns Common Reports"
app_email = "hns.alpesh@gmail.com"
app_license = "mit"

after_migrate = ["hns_common_report.parameter.add_para"]

app_include_js = [
    "hns_common_report.bundle.js"
]

boot_session = "hns_common_report.boot.get_bootinfo"
extend_bootinfo = "hns_common_report.boot.extend_bootinfo"

override_doctype_class = {
    "Report": "hns_common_report.hns_common_reports.overrides.custom_report.Report"
}

fixtures=[
    {"dt":"Hns Period Master"},
    {"dt":"Hns CSS Master"},
    
    {"dt":"Custom Field", "filters": [["name", "in",(
        "Employee-custom_additional_reporting","Employee-custom_reportable_minutes","Employee-custom_ignore_timesheet","Leave Application-custom_holidays","Leave Application-custom_net_leave_days",
        "Stock Entry-custom_party","Stock Entry-custom_party_type","Stock Entry-custom_party_name",
    )]]}
]

after_migrate = [
    "hns_common_report.default_entry.add_default_entry",
    "hns_common_report.alter_view_default_entry.add_default_entry",
    "hns_common_report.timeline_default_entry.add_default_entry",
    "hns_common_report.utils.utils.disable_automations"
]



# required_apps = []

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/hns_common_report/css/hns_common_report.css"
# app_include_js = "/assets/hns_common_report/js/hns_common_report.js"

# include js, css files in header of web template
# web_include_css = "/assets/hns_common_report/css/hns_common_report.css"
# web_include_js = "/assets/hns_common_report/js/hns_common_report.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "hns_common_report/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {"Report" : "public/js/report.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}


# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "hns_common_report/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment

jinja = {
    "methods": [        
        "hns_common_report.utils.jinja.default_formatter",]
}
# jinja = {
# 	"methods": "hns_common_report.utils.jinja_methods",
# 	"filters": "hns_common_report.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "hns_common_report.install.before_install"
# after_install = "hns_common_report.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "hns_common_report.uninstall.before_uninstall"
# after_uninstall = "hns_common_report.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "hns_common_report.utils.before_app_install"
# after_app_install = "hns_common_report.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "hns_common_report.utils.before_app_uninstall"
# after_app_uninstall = "hns_common_report.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "hns_common_report.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"hns_common_report.tasks.all"
# 	],
# 	"daily": [
# 		"hns_common_report.tasks.daily"
# 	],
# 	"hourly": [
# 		"hns_common_report.tasks.hourly"
# 	],
# 	"weekly": [
# 		"hns_common_report.tasks.weekly"
# 	],
# 	"monthly": [
# 		"hns_common_report.tasks.monthly"
# 	],
# }


scheduler_events = {
    "cron": {
        "* * * * *": [
            "hns_common_report.hns_common_reports.doctype.hns_dashboard_master.hns_dashboard_master.gen_dashboard_at_1min"
        ],
        "*/5 * * * *": [
            "hns_common_report.hns_common_reports.doctype.hns_dashboard_master.hns_dashboard_master.gen_dashboard_at_5min",
            "hns_common_report.hns_common_reports.doctype.hns_info_robot_log.hns_info_robot_log.gen_queued_info_robot"
            
        ],
        "*/10 * * * *": [
            "hns_common_report.hns_common_reports.doctype.hns_dashboard_master.hns_dashboard_master.gen_dashboard_at_10min"
            
        ],
        "*/30 * * * *": [
            "hns_common_report.hns_common_reports.doctype.hns_dashboard_master.hns_dashboard_master.gen_dashboard_at_30min"
        ]
    },
    
    "hourly": [
		"hns_common_report.hns_common_reports.doctype.hns_dashboard_master.hns_dashboard_master.gen_dashboard_at_1hrs"
	],
    "daily": [
		"hns_common_report.hns_common_reports.doctype.hns_dashboard_master.hns_dashboard_master.gen_dashboard_at_1day"
	],    
}


# Testing
# -------

# before_tests = "hns_common_report.install.before_tests"

# Overriding Methods
# ------------------------------
#

override_whitelisted_methods = {
    "frappe.desk.query_report.get_script": "hns_common_report.query_report.get_script",
    "frappe.desk.query_report.run": "hns_common_report.query_report.run"
}

#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "hns_common_report.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["hns_common_report.utils.before_request"]
# after_request = ["hns_common_report.utils.after_request"]

# Job Events
# ----------
# before_job = ["hns_common_report.utils.before_job"]
# after_job = ["hns_common_report.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"hns_common_report.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

