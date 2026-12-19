# Copyright (c) 2024, hns.alpesh@gmail.com and contributors
# For license information, please see license.txt

import calendar
import datetime
from datetime import timedelta
from frappe.boot import get_bootinfo
from email.utils import formataddr, quote
import frappe
from frappe import _
from frappe.desk.query_report import build_xlsx_data
from frappe.model.document import Document
from frappe.utils import (
	add_to_date,
	cint,
	format_time,
	get_first_day,
	get_first_day_of_week,
	get_link_to_form,
	get_quarter_start,
	get_url_to_report,
	get_year_start,
	getdate,
	global_date_format,
	now,
	now_datetime,
	today,
	validate_email_address,	
	get_html_format,
	getdate,
	now_datetime
)
from frappe.utils.csvutils import to_csv
from frappe.utils.xlsxutils import make_xlsx
from hns_common_report.query_report import run
from frappe.utils.jinja_globals import bundled_asset,is_rtl
from frappe.utils.safe_exec import  safe_exec
from hns_common_report.hns_common_reports.doctype.hns_info_robot_log.hns_info_robot_log import info_robot_log
import json
import os, json, base64
from frappe.modules import get_module_path, scrub
from frappe.utils.pdf import get_pdf
from hns_common_report.utils.jinja import default_formatter

from playwright.sync_api import sync_playwright
from pypdf import PdfWriter
from urllib.parse import quote, urlencode
import io

is_numeric_field = ['Int', 'Float', 'Currency', 'Percent', 'Duration']


RENDER_JS = """
([tpl, css,landscape, start, end, first, last]) => {
    const qr = frappe.query_report;
    const filters_html = qr.get_filters_html_for_print();
    const columns = qr.datatable.datamanager.columns;
    const rows = qr.get_data_for_print().slice(start, end);
	const print_preview = landscape == "Auto" ? (columns.length > 10 ? "landscape" : "portrait") : landscape;
    const body = frappe.render_template(tpl, {
        title: qr.report_name,
        subtitle: filters_html,
        landscape: print_preview,
        filters: qr.get_filter_values(),
        columns: columns,
        data: rows,
        original_data: qr.data,
        report: qr,
        can_use_smaller_font: qr.report_doc.is_standard === "Yes" ? 0 : 1,
        first: first,
        last: last,
    });

    return `<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>${frappe.boot.print_css || ""}</style>
<style>${css || ""}</style>
</head>
<body>
<div class="print-format">${body}</div>
</body>
</html>`;
}
"""
CHUNK = 1500
    
class HnsInfoRobot(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		data_modified_till: DF.Int
		day_of_week: DF.Literal["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
		description: DF.TextEditor | None
		dynamic_date_period: DF.Literal["","Today", "Daily", "Weekly", "Monthly", "Quarterly", "Half Yearly", "Yearly"]				
		email_to: DF.SmallText
		enabled: DF.Check
		filter_meta: DF.Text | None
		filters: DF.Text | None
		format: DF.Literal["HTML", "XLSX", "CSV","PDF"]
		frequency: DF.Literal["Daily", "Weekdays", "Weekly", "Monthly"]
		from_date_field: DF.Literal[None]
		no_of_rows: DF.Int
		reference_report: DF.Data | None
		report: DF.Link
		report_type: DF.ReadOnly | None
		send_if_data: DF.Check
		sender: DF.Link | None
		to_date_field: DF.Literal[None]
		use_first_day_of_period: DF.Check
		user: DF.Link
	# end: auto-generated types

	# def autoname(self):
	# 	self.name = _(self.report)
	# 	if frappe.db.exists("Hns Info Robot", self.name):
	# 		self.name = append_number_if_name_exists("Hns Info Robot", self.name)
	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		self.set_dynamic_date_filter = True
		self.from_report = False
		
	@property
	def scrip_name(self):
		return f"{self.name}~Info Robot"
     
	def validate(self):
		self.validate_report_count()
		self.validate_emails()
		self.validate_report_format()
		self.validate_mandatory_fields()
		self.validate_app()
		self.template_mandatroy()  
		self.sync_scheduled_jobs()
  
		if self.frequency == "Cron":
			if not cron_validate(self.cron_format) or not self.cron_format:
				frappe.throw(_("Invalid cron expression"))
		if self.frequency == "* * * * *":
			frappe.throw(_("Cron expression should not be set to run every minute"))    
 

		# if self.mail_merge_query:
		# 	check_safe_sql_query(self.mail_merge_query)

	@property
	def sender_email(self):
		return frappe.db.get_value("Email Account", self.sender, "email_id")	

	def validate_emails(self):
		if self.format != "WhatsApp" and not self.mail_merge_query:
			"""Cleanup list of emails"""
			if "," in self.email_to:
				self.email_to.replace(",", "\n")

			valid = []
			for email in self.email_to.split():
				if email:
					validate_email_address(email, True)
					valid.append(email)

			self.email_to = "\n".join(valid)

	def validate_report_count(self):
		count = frappe.db.count("Hns Info Robot", {"user": self.user, "enabled": 1})

		max_reports_per_user = (
			cint(frappe.local.conf.max_reports_per_user)  # kept for backward compatibilty
			or cint(frappe.db.get_single_value("System Settings", "max_auto_email_report_per_user"))
			or 20
		)

		if count > max_reports_per_user + (-1 if self.flags.in_insert else 0):
			msg = _("Only {0} emailed reports are allowed per user.").format(max_reports_per_user)
			msg += " " + _("To allow more reports update limit in System Settings.")
			frappe.throw(msg, title=_("Report limit reached"))

	def validate_report_format(self):
		"""check if user has select correct report format"""
		valid_report_formats = ["HTML", "XLSX", "CSV","PDF","WhatsApp"]
		if self.format not in valid_report_formats:
			frappe.throw(
				_("{0} is not a valid report format. Report format should one of the following {1}").format(
					frappe.bold(self.format), frappe.bold(", ".join(valid_report_formats))
				)
			)

	def validate_mandatory_fields(self):
		# Check if all Mandatory Report Filters are filled by the User
		filters = frappe.parse_json(self.filters) if self.filters else {}
		filter_meta = frappe.parse_json(self.filter_meta) if self.filter_meta else {}
		throw_list = [
			meta["label"] for meta in filter_meta if meta.get("reqd") and not filters.get(meta["fieldname"])
		]
		if throw_list:
			frappe.throw(
				title=_("Missing Filters Required"),
				msg=_("Following Report Filters have missing values:")
				+ "<br><br><ul><li>"
				+ " <li>".join(throw_list)
				+ "</ul>",
			)

	def validate_app(self):
		if not frappe.db.exists("Module Def", "HNS Whatsapp") and self.format == "WhatsApp":
			frappe.throw(_("HNS WhatsApp App missing — install the app to continue."))
   
	def template_mandatroy(self):
		if self.format == "WhatsApp" and not self.whatsapp_template:
			frappe.throw(_("Template is mandatory."))
   
	def set_apply_filters(self):
		"""Returns filters to be applied in the report"""
		if self.filters:
			if isinstance(self.filters,str):
				self.filters = frappe.parse_json(self.filters) 
		else:
			{}
		if self.report_type == "Report Builder" and self.data_modified_till:
			self.filters["modified"] = (">", now_datetime() - timedelta(hours=self.data_modified_till))

		
		if self.report_type != "Report Builder" and self.dynamic_date_filters_set() and self.set_dynamic_date_filter:
			self.prepare_dynamic_filters()
		
		return self.filters

	def get_report_content(self):
		
		# """Returns file in for the report in given format"""		
		# if self.filters:
		# 	if isinstance(self.filters,str):
		# 		self.filters = frappe.parse_json(self.filters) 
		# else:
		# 	{}
		# if self.report_type == "Report Builder" and self.data_modified_till:
		# 	self.filters["modified"] = (">", now_datetime() - timedelta(hours=self.data_modified_till))

		
		# if self.report_type != "Report Builder" and self.dynamic_date_filters_set() and self.set_dynamic_date_filter:
		# 	self.prepare_dynamic_filters()
  
		self.set_apply_filters()
  
		try:
			result = run(
				report_name = self.report,
				filters=self.filters,
				user=self.user,
				ignore_prepared_report=True,
				custom_columns=None,
				is_tree=False,
				parent_field=None,
				are_default_filters=True,
			)
		except Exception:
			frappe.throw(_("Error in Report Run"))

		
		data = result["result"]	
		mprepared_report,madd_total_row = frappe.get_value("Report",self.report,["prepared_report","add_total_row"])
		madd_tot_flag = False
		if mprepared_report and madd_total_row:
			madd_total_data = data[len(data)-1]
			if isinstance(madd_total_data,list):
				madd_tot_flag = True
				mstd_add_total = {}
				mstd_add_total["is_total_row"] = True
				mstd_add_total["_index"] = 0
				
				_sr = 0

		columns = []
		_index = 0				
		for column in result["columns"]:

			if madd_tot_flag:
				mstd_add_total[column.get("fieldname")] = madd_total_data[_sr]
				_sr += 1

			if not column.get("hidden"):
				column["_index"] = _index
				_index += 1
				columns.append(column)

		if madd_tot_flag:
			data[len(data)-1] = mstd_add_total

		
		if not data  and self.send_if_data:
			return None

		if self.format == "HTML":
			columns, data = make_links(columns, data)
			columns = update_field_types(columns)
			message = frappe.render_template(self.header_message, {"data": data , "filter":self.filters})
			html_data = self.get_html_table(columns, data)
			footer_message = self.description if self.description else ""
			return message + html_data + footer_message
			# return self.get_html_table(columns, data)

		elif self.format == "XLSX":
			report_data = frappe._dict()
			report_data["columns"] = columns
			report_data["result"] = data

			xlsx_data, column_widths = build_xlsx_data(report_data, [], 1, ignore_visible_idx=True)
			xlsx_file = make_xlsx(xlsx_data, "Hns Info Robot", column_widths=column_widths)
			return xlsx_file.getvalue()

		elif self.format == "CSV":
			report_data = frappe._dict()
			report_data["columns"] = columns
			report_data["result"] = data

			xlsx_data, column_widths = build_xlsx_data(report_data, [], 1, ignore_visible_idx=True)
			return to_csv(xlsx_data)

		elif self.format == "PDF" or self.format == "WhatsApp":
			columns, data = make_links(columns, data)
			columns = update_field_types(columns)			
			return self.get_report_pdf(columns,data,result)

		else:
			frappe.throw(_("Invalid Output Format"))


	def get_report_pdf(self,columns,data,result):
		
		bootinfo = get_bootinfo()
		# bootinfo = frappe.cache.hget("bootinfo", frappe.session.user)
		print_settings = frappe.db.get_singles_dict("Print Settings")
		print_css = frappe.www.printview.get_print_style(
			print_settings.print_style or "Redesign", for_legacy=True
		)
		
		# _row = 0
		# for row in data:
		# 	if isinstance(row,dict):
		# 		row["_index"] = _row
		# 	_row += 1

		
		filters = frappe.parse_json(self.filters) if self.filters else {}
		filter_meta = frappe.parse_json(self.filter_meta) if self.filter_meta else {}

		# check_field_list = []
		# date_field_list=[]
		# set_filters = {}
		fin_filters = {}
		filter_html = "<br>"  
  
		for meta in filter_meta:      
			if meta.get("fieldtype") == "Check" and result.get("hns_report_print_filters_except_checkbox") == 1:
				continue

			if filters.get(meta["fieldname"]):
				value = filters.get(meta["fieldname"])
				if meta.get("fieldtype") == "Date":
					value = getdate(value).strftime("%d-%m-%Y")				       
				fin_filters[meta["label"]] = value
    
				filter_html += f"""<div class="filter-row">\n<h6 style="margin-top: 0px !important;margin-bottom: 1px !important;"><b>{meta["label"]}: </b>{value}</h6>\n</div>"""
			# if meta.get("fieldtype") == "Check" and result.get("hns_report_print_filters_except_checkbox") == 1:
			# 	check_field_list.append(meta["label"])
			# if meta.get("fieldtype") == "Date":
			# 	date_field_list.append(meta["label"])


		# for k,v in set_filters.items():
		# 	if k in check_field_list:
		# 		continue
		# 	if k in date_field_list:
		# 		v = getdate(v).strftime("%d-%m-%Y")
			
		# 	filter_html += f"""<div class="filter-row">\n<h6 style="margin-top: 0px !important;margin-bottom: 1px !important;"><b>{k}: </b>{v}</h6>\n</div>"""
		# 	fin_filters[k] = v

		module_path = get_module_path("hns_common")
		print_path = os.path.join(module_path, "html", scrub("hns_report_mail.html"))
		html_format = get_html_format(print_path)

		if self.print_preview == "Auto":
			landscape = "portrait" if len(columns)<=10 else "landscape"
			print_orientation = landscape
		else:
			landscape = self.print_preview
			print_orientation = self.print_preview		

		content = frappe.render_template(html_format, {
			"title": _(self.report),
			"subtitle": filter_html,
			"filters": fin_filters, #applied_filters,
			"data": data,
			"columns": columns,
			"report": result,
			"boot":bootinfo,
			"now_datetime":frappe.utils.data.now_datetime().strftime("%d-%m-%Y %H:%M:%S"),
			"default_formatter":default_formatter,
			"is_numeric_field":is_numeric_field
		})
			
		module_path = get_module_path("hns_common")
		print_path = os.path.join(module_path, "html", scrub("hns_print_template.html"))
		html_format = get_html_format(print_path)
		mis_rtl = "rtl" if is_rtl() else "ltr"
		css_ref = f'{frappe.utils.get_url()}{bundled_asset("print.bundle.css",mis_rtl)}'

		html = frappe.render_template(html_format, {
			"title": _(self.report),
			"content": content,
			"base_url": frappe.utils.get_url(),
			"print_css": bootinfo.print_css or "",
			"print_settings": print_settings,
			"landscape": landscape,
			"columns": columns,
			"lang": bootinfo.lang or "en",
			"layout_direction": mis_rtl,
			"can_use_smaller_font":  0,
			"css_ref":css_ref,
			"columns_length":len(columns),
		})

		

		pdf_content = get_pdf(html,{"orientation": print_orientation})

		return pdf_content

	def get_html_table(self, columns=None, data=None):
		date_time = global_date_format(now()) + " " + format_time(now())
		report_doctype = frappe.db.get_value("Report", self.report, "ref_doctype")
  
		description = None if self.format == "HTML" else self.description

		return frappe.render_template(			
			"hns_common_report/templates/emails/info_robot_html.html",
			{
				"title": self.name,
				"description": description,
				"date_time": date_time,
				"columns": columns,
				"data": data,
				"report_url": get_url_to_report(self.report, self.report_type, report_doctype),
				"report_name": self.report,
				"edit_report_settings": get_link_to_form("Hns Info Robot", self.name),
			},
		)

	def get_file_name(self):
		format = "pdf" if self.format == "WhatsApp" else self.format.lower()
		return "{}.{}".format(self.report.replace(" ", "-").replace("/", "-"), format.lower())

	def prepare_dynamic_filters(self):
		self.filters = frappe.parse_json(self.filters)

		to_date = today()

		if self.use_first_day_of_period:
			from_date = to_date
			if self.dynamic_date_period == "Daily":
				from_date = add_to_date(to_date, days=-1)
				to_date = from_date
			elif self.dynamic_date_period == "Today":
				from_date = to_date
			elif self.dynamic_date_period == "Weekly":
				from_date = get_first_day_of_week(from_date,as_str=True)
			elif self.dynamic_date_period == "Monthly":
				from_date = get_first_day(from_date,as_str=True)
			elif self.dynamic_date_period == "Quarterly":
				from_date = get_quarter_start(from_date,True)
			elif self.dynamic_date_period == "Half Yearly":
				from_date = get_half_year_start(True)
			elif self.dynamic_date_period == "Yearly":
				from_date = get_year_start(from_date,as_str=True)

			self.set_date_filters(from_date, to_date)
		else:
			from_date_value = {
				"Today": ("days", 0),
				"Daily": ("days", -1),
				"Weekly": ("weeks", -1),
				"Monthly": ("months", -1),
				"Quarterly": ("months", -3),
				"Half Yearly": ("months", -6),
				"Yearly": ("years", -1),
			}[self.dynamic_date_period]		

			from_date = add_to_date(to_date, **{from_date_value[0]: from_date_value[1]})			
   
			if self.dynamic_date_period == "Daily":
				to_date = from_date
			elif self.dynamic_date_period == "Today":
				to_date = from_date
    
			self.set_date_filters(from_date, to_date)

	def set_date_filters(self, from_date, to_date):
		self.filters[self.from_date_field] = from_date
		self.filters[self.to_date_field] = to_date


	def bulk_send(self,is_enqueue=False):
		if self.filter_meta and not self.filters:
			frappe.throw(_("Please set filters value in Report Filter table."))

		if self.mail_merge_query:
			bulk_mail = self.execute_script()
			if bulk_mail and len(bulk_mail)>1:
				flt_field =  bulk_mail[0]
				_mail = bulk_mail[1]
				if self.report_type != "Report Builder" and self.dynamic_date_filters_set():
					self.prepare_dynamic_filters()
				for i in _mail:
					key = i
					value = _mail.get(i)
					if not (key and value):
						continue

					self.filters[flt_field] = [key]

					# print("Line 409",self.filters)				
					if self.filters.get(flt_field):
						if is_enqueue:
							info_robot_log(self.name,self.filters,value)
						else:
							self.send(value)
		


	def send(self,mbulk_send = None,set_dynamic_date_filter=True):
		if self.filter_meta and not self.filters:
			frappe.throw(_("Please set filters value in Report Filter table."))

		# body_msg = ""
		self.set_dynamic_date_filter = True
		if not set_dynamic_date_filter:
			self.set_dynamic_date_filter = False
  
		if self.print_format:			
			data = self.make_custom_print_report_pdf()	
		else:
			data = self.get_report_content()
  		
		if not data:
			return

		attachments = None

		if self.format == "WhatsApp":

			from hns_whatsapp.hns_whatsapp.doctype.hns_whatsapp_message_rule.hns_whatsapp_message_rule import send_whatsapp_message_11za
			
			mob = mbulk_send or self.whatsapp_to
			temp_para = self.execute_whatsapp_script()
			send_whatsapp_message_11za(self.whatsapp_template,mob,temp_para,self.get_file_name(),"Hns Info Robot",'',data,True,'','')
		else:

			if self.format == "HTML":
				message = data
			elif self.format == "PDF":
				context = {"data": data}
				message = frappe.render_template(self.description, context)       
			else:
				message = self.get_html_table()

			if not self.format == "HTML":
				attachments = [{"fname": self.get_file_name(), "fcontent": data}]

			# if self.format == "PDF":
			# 	context = {"data": data}
			# 	message = frappe.render_template(self.description, context)
			# 	# message = self.description
			# 	attachments = [{"fname": self.get_file_name(), "fcontent": data}]

			frappe.sendmail(
				recipients= mbulk_send or self.email_to.split(),
				sender=formataddr((self.sender, self.sender_email)) if self.sender else "",
				cc=self.cc.strip() if self.cc else "",
				bcc = self.bcc.strip() if self.bcc else "",
				subject=self.subject,
				message=message or "",
				attachments=attachments,
				reference_doctype=self.doctype,
				reference_name=self.name,
				delayed=False,
			)
	def dynamic_date_filters_set(self):
		return self.dynamic_date_period and (self.from_date_field or self.to_date_field)
	
	def execute_script(self):
		if self.mail_merge_query:

			if not self.filters:
				self.filters = {}

			if isinstance(self.filters,str):
				self.filters = frappe.parse_json(self.filters) if self.filters else {}
				
			loc = {"filters": frappe._dict(self.filters), "bulk": None}
			safe_exec(self.mail_merge_query, None, loc, script_filename=f"Report {self.name}")
			# print("Line 432 ",loc)
			if loc["bulk"]:
				return loc["bulk"]

	def execute_whatsapp_script(self):
		if self.template_message:

			if not self.filters:
				self.filters = {}

			if isinstance(self.filters,str):
				self.filters = frappe.parse_json(self.filters) if self.filters else {}
				
			loc = {"filters": frappe._dict(self.filters), "para": None}
			safe_exec(self.template_message, None, loc, script_filename=f"Info Robot WhatsApp Scrip {self.name}")			
			if loc["para"]:
				return loc["para"]
		else:
			return {}

	@frappe.whitelist()		
	def get_recepients_detail(self):
		if self.report_type != "Report Builder" and self.dynamic_date_filters_set():
			self.prepare_dynamic_filters()

		data = []
		if self.mail_merge_query:			
			bulk_mail = self.execute_script()
			if bulk_mail and len(bulk_mail)>1:
				_mail = bulk_mail[1]
				for i in _mail:
					data.append({
						"customer" : i,
						"email" : _mail.get(i)
					})
				return data

	def on_update(self):
		self.sync_scheduler_events()
  
	def on_trash(self):
		for job in self.scheduled_jobs:
			frappe.delete_doc("Server Script", job.name)

  
	@property
	def scheduled_jobs(self) -> list[dict[str, str]]:		
		return frappe.get_all("Server Script",filters={"name": self.scrip_name},fields=["name", "disabled"])
  
	def sync_scheduled_jobs(self):
		"""Sync Scheduled Job Type statuses if Info Robot disabled status is changed"""
  
		for scheduled_job in self.scheduled_jobs:
			doc_enable = 0 if self.enabled else 1
			if bool(scheduled_job.disabled) != bool(doc_enable):
				job = frappe.get_doc("Server Script", scheduled_job.name)
				job.disabled = 0 if self.enabled else 1
				job.save()
    
	def sync_scheduler_events(self):
		"""Create or update Server Scrip documents for Scheduler Event Info Robot"""
		if self.enabled and self.frequency:
			cron_format = self.cron_format if self.frequency == "Cron" else None
			setup_scheduler_events(
				script_name=self.scrip_name, frequency=self.frequency, cron_format=cron_format
			)
  
	def execute_method(self):
		if self.report_type != "Report Builder" and self.dynamic_date_filters_set():
			self.prepare_dynamic_filters()      
		if self.mail_merge_query:
			self.bulk_send(True)
		else:
			info_robot_log(self.name,self.filters)  
   

	def make_custom_print_report_pdf(self):    
      	
		filters = self.set_apply_filters()
  
		if isinstance(filters, str):
			filters = json.loads(self.filters)

		if not isinstance(filters, dict):
			frappe.throw("Filters must be a JSON object.")

		if frappe.session.user == "Guest":
			frappe.throw("Please log in before generating the PDF.")
		site_url = frappe.utils.get_url()
		
		# site_url = "http://127.0.0.1:1008" 
		if site_url.startswith("http://"):
			if site_url and len(site_url.split(":")) > 1:
				site_url = f"http://127.0.0.1:{site_url.split(':')[2]}"
	

		pf = frappe.db.get_value(
			"Print Format", self.print_format, ["html", "css"], as_dict=True
		)

		tpl = pf.html
		css = pf.css

		if not tpl:
			frappe.throw(
				f"Print Format '{self.print_format}' has no HTML."
			)
		url = (
			f"{site_url}/app/query-report/{quote(self.report)}?"
			f"{urlencode(filters)}"
		)

		writer = PdfWriter()
		
		with sync_playwright() as p:
			browser = p.chromium.launch(
				args=["--disable-dev-shm-usage", "--no-sandbox"]
			)

			try:
				context = browser.new_context()
						
				context.add_cookies([{
					"name": "sid",
					"value": frappe.session.sid,
					"url": site_url,
					"httpOnly": True,				
					"sameSite": "Lax",
				}])
				page = context.new_page()
				# page.set_default_timeout(300000)		   
			
				# Report
				page.goto(url, wait_until="domcontentloaded")
				page.wait_for_function("""
					window.frappe &&
					frappe.query_report &&
					frappe.query_report.datatable &&
					Array.isArray(frappe.query_report.data)
				""", timeout=300000)
				total = page.evaluate(
					"() => frappe.query_report.data.length"
				)
				# Existing RENDER_JS should be defined above.
				for start in range(0, total, CHUNK):
					end = min(start + CHUNK, total)

					html = page.evaluate(
						RENDER_JS,
						[tpl,css,self.print_preview, start, end, start == 0, end >= total]
					)

					page.set_content(html, wait_until="load")
					

					pdf_bytes = page.pdf(
         				prefer_css_page_size=False,
						format="A4",
						landscape=self.print_preview == "Landscape",      
						print_background=True,
						scale=0.8,
						margin={"top": "8mm", "bottom": "8mm", "left": "6mm", "right": "6mm"},
					)

					writer.append(io.BytesIO(pdf_bytes))

			finally:
				browser.close()

		out = io.BytesIO()
		writer.write(out)
		writer.close()

		# file_doc = frappe.get_doc({
		# 	"doctype": "File",
		# 	"file_name": (
		# 		"sales_invoice_details_"
		# 		f"{frappe.utils.now_datetime():%Y%m%d_%H%M%S}.pdf"
		# 	),
		# 	"content": out.getvalue(),
		# 	"is_private": 1,
		# }).insert(ignore_permissions=True)

		# frappe.db.commit()
		return out.getvalue()   


@frappe.whitelist()
def download(name):
	"""Download report locally"""
	doc = frappe.get_doc("Hns Info Robot", name)
	doc.check_permission()

	if doc.print_format:		
		data = doc.make_custom_print_report_pdf()	
	else:
		data = doc.get_report_content()

	if not data:
		frappe.msgprint(_("No Data"))
		return

	frappe.local.response.filecontent = data
	frappe.local.response.type = "download"
	frappe.local.response.filename = doc.get_file_name()
 



@frappe.whitelist()
def send_now(name,test_email=""):
	"""Send Hns Info Robot now"""
	auto_email_report = frappe.get_doc("Hns Info Robot", name)
	try:
		auto_email_report.check_permission()
		if auto_email_report.mail_merge_query and not test_email:
			auto_email_report.bulk_send(True)
		else:
			auto_email_report.send(test_email)
	except Exception:
		auto_email_report.log_error(f"Failed to send {auto_email_report.name} Hns Info Robot")


def send_daily():
	"""Check reports to be sent daily"""

	current_day = calendar.day_name[now_datetime().weekday()]
	enabled_reports = frappe.get_all(
		"Hns Info Robot", filters={"enabled": 1, "frequency": ("in", ("Daily", "Weekdays", "Weekly"))}
	)

	for report in enabled_reports:
		auto_email_report = frappe.get_doc("Hns Info Robot", report.name)

		# if not correct weekday, skip
		if auto_email_report.frequency == "Weekdays":
			if current_day in ("Saturday", "Sunday"):
				continue
		elif auto_email_report.frequency == "Weekly":
			if auto_email_report.day_of_week != current_day:
				continue
		try:
			auto_email_report.execute_method()
			# if auto_email_report.report_type != "Report Builder" and auto_email_report.dynamic_date_filters_set():
			# 	auto_email_report.prepare_dynamic_filters()      
			# if auto_email_report.mail_merge_query:
			# 	auto_email_report.bulk_send(True)
			# else:
			# 	info_robot_log(report.name,auto_email_report.filters)
		except Exception:
			auto_email_report.log_error(f"Failed to send daily {auto_email_report.name} Hns Info Robot")




def send_monthly():
	"""Check reports to be sent monthly"""
	for report in frappe.get_all("Hns Info Robot", {"enabled": 1, "frequency": "Monthly"}):
		auto_email_report = frappe.get_doc("Hns Info Robot", report.name)
		try:
			auto_email_report.execute_method()
			# if auto_email_report.report_type != "Report Builder" and auto_email_report.dynamic_date_filters_set():
			# 	auto_email_report.prepare_dynamic_filters()      
			# if auto_email_report.mail_merge_query:
			# 	auto_email_report.bulk_send(True)
			# else:
			# 	info_robot_log(report.name,auto_email_report.filters)
		except Exception:
			auto_email_report.log_error(f"Failed to send monthly {auto_email_report.name} Hns Info Robot")
   
def send_yearly():
	"""Check reports to be sent yearly"""
	for report in frappe.get_all("Hns Info Robot", {"enabled": 1, "frequency": "Yearly"}):
		auto_email_report = frappe.get_doc("Hns Info Robot", report.name)
		try:
			auto_email_report.execute_method()      
			# if auto_email_report.report_type != "Report Builder" and auto_email_report.dynamic_date_filters_set():
			# 	auto_email_report.prepare_dynamic_filters()      
			# if auto_email_report.mail_merge_query:
			# 	auto_email_report.bulk_send(True)
			# else:
			# 	info_robot_log(report.name,auto_email_report.filters)
		except Exception:
			auto_email_report.log_error(f"Failed to send yearly {auto_email_report.name} Hns Info Robot")   


def make_links(columns, data):
	_row = 0
	for row in data:
		# print("Line 453",row)
		if isinstance(row,list):
			continue
		
		if isinstance(row,dict):
			row["_index"] = _row
		_row += 1

		# if not row.get("name"):
		# 	continue

		
		for col in columns:
			# print("Line 617 ",col)
			if not row.get(col.fieldname):
				continue

			if col.fieldtype == "Link":
				if col.options and col.options != "Currency":
					row[col.fieldname] = frappe.format_value(row[col.fieldname], col) #get_link_to_form(col.options, row[col.fieldname])
			elif col.fieldtype == "Dynamic Link":
				if col.options and row.get(col.options):
					row[col.fieldname] = frappe.format_value(row[col.fieldname], col) #get_link_to_form(row[col.options], row[col.fieldname])
			elif col.fieldtype == "Currency":
				doc = None
				doc_name = row.get("name")
				if doc_name and col.get("parent") and not frappe.get_meta(col.parent).istable:
					if frappe.db.exists(col.parent, doc_name):
						doc = frappe.get_doc(col.parent, doc_name)

				# Pass the Document to get the currency based on docfield option
				row[col.fieldname] = frappe.format_value(row[col.fieldname], col, doc=doc)
			else:
				# print("Line 635 ",col,row[col.fieldname])
				row[col.fieldname] = frappe.format_value(row[col.fieldname], col)
	return columns, data


def update_field_types(columns):
	for col in columns:
		if col.fieldtype in ("Link", "Dynamic Link", "Currency") and col.options != "Currency":
			col.fieldtype = "Data"
			col.options = ""
	return columns


DATE_FORMAT = "%Y-%m-%d"


def get_half_year_start(as_str=False):
	"""
	Returns the first day of the current half-year based on the current date.
	"""
	today_date = getdate(today())

	half_year = 1 if today_date.month <= 6 else 2

	year = today_date.year if half_year == 1 else today_date.year + 1
	month = 1 if half_year == 1 else 7
	day = 1

	result_date = datetime.date(year, month, day)

	return result_date if not as_str else result_date.strftime(DATE_FORMAT)


@frappe.whitelist()
def merge_report_pdf(columns, data, result):
    

    # Parse incoming JSON strings safely
    if isinstance(columns, str):
        columns = json.loads(columns)
    if isinstance(data, str):
        data = json.loads(data)
    if isinstance(result, str):
        result = json.loads(result)
    result = result or {}
    # print("Line no 786 : ", columns)
    # print("Line no 787 : ", data)
    # print("Line no 788 : ", result)

    filters = result.get("filters", {}) or {}
    report_name = result.get("report_name") or result.get("name") or "Report"

    # Add index to rows
    for i, row in enumerate(data):
        if isinstance(row, dict):
            row["_index"] = i + 1

    # Build filter HTML
    filter_html = ""
    for k, v in filters.items():
        if v:
            try:
                # Try converting date-like strings
                v_date = getdate(v)
                v = v_date.strftime("%d-%m-%Y")
            except Exception:
                pass
            filter_html += f"<div><b>{k}:</b> {v}</div>"

    # Boot info and print settings
    # bootinfo = {
    #     "print_css": frappe.db.get_single_value("Print Settings", "print_style") or "",
    #     "lang": frappe.local.lang or "en"
    # }
    bootinfo = frappe.cache.hget("bootinfo", frappe.session.user)
    print_settings = frappe.db.get_singles_dict("Print Settings")

    # Get template paths
    module_path = get_module_path("hns_common")
    report_template = os.path.join(module_path, "html", scrub("hns_report_mail.html"))
    wrapper_template = os.path.join(module_path, "html", scrub("hns_print_template.html"))
    
    # module_path = get_module_path("hns_common")
    # report_template = os.path.join(module_path, "html", scrub("hns_report_mail.html"))
    # wrapper_template = get_html_format(report_template)

    if not os.path.exists(report_template):
        frappe.throw(f"Template not found: {report_template}")
    if not os.path.exists(wrapper_template):
        frappe.throw(f"Template not found: {wrapper_template}")

    report_html = get_html_format(report_template)
    wrapper_html = get_html_format(wrapper_template)
    # print("line 723",report_html)
    # print("line 724",wrapper_html)
	
    # Orientation: default to landscape if > 10 columns, allow override from result
    landscape = result.get("orientation") or ("portrait" if len(columns) <= 10 else "landscape")
    # print("line 847",data)
    # frappe.log_error("Line 848 Hns Infor Robot",data)
    # print("line 727",filters)
	
    # Render report content
    content = frappe.render_template(report_html, {
        "title": _(report_name),
        "subtitle": filter_html,
        "filters": filters,
        "data": data,
        "columns": columns,
        "report": result,
        "boot": bootinfo,
        "now_datetime": now_datetime().strftime("%d-%m-%Y %H:%M:%S"),
        "default_formatter": default_formatter
    })

    # Render wrapper template
    mis_rtl = "rtl" if is_rtl() else "ltr"
    # css_ref = f'{frappe.utils.get_url()}/assets/frappe/css/print.bundle.{mis_rtl}.css'
    css_ref = f'{frappe.utils.get_url()}{bundled_asset("print.bundle.css",mis_rtl)}'
    html = frappe.render_template(wrapper_html, {
        "title": _(report_name),
        "content": content,
        "base_url": frappe.utils.get_url(),
        "print_css": bootinfo["print_css"],
        "print_settings": print_settings,
        "landscape": landscape,
        "columns": columns,
        "lang": bootinfo["lang"],
        "layout_direction": mis_rtl,
        "can_use_smaller_font": 0,
        "css_ref": css_ref,
        "columns_length": len(columns),
    })
    # print("Line no 870 : ", html)

    # Generate PDF safely
    try:
        pdf_content = get_pdf(html, {"orientation": landscape})
    except Exception as e:
        frappe.throw(f"PDF generation failed: {e}")

    return base64.b64encode(pdf_content).decode()


def setup_scheduler_events(script_name: str, frequency: str, cron_format: str | None = None):
	"""Creates or Updates Server Scrip documents based on the specified script name and frequency

	Args:
	        script_name (str): Name of the Server Script document
	        frequency (str): Event label compatible with the Frappe scheduler
	"""
	scheduled_script = frappe.db.get_value("Server Script", {"name": script_name})
	info_name = script_name.split("~")[0]

	if not scheduled_script:
		frappe.get_doc(
			{
				"doctype": "Server Script",
				"__newname": script_name,
				"script_type":"Scheduler Event",
				"event_frequency":frequency,
				"cron_format": cron_format,
				"script":f'frappe.get_doc("Hns Info Robot","{info_name}").execute_method()'
			}
		).insert()

		frappe.msgprint(_("Enabled scheduled execution for script {0}").format(script_name))

	else:
		doc = frappe.get_doc("Server Script", scheduled_script)
		if doc.event_frequency == frequency:
			if doc.event_frequency == "Cron":
				if doc.cron_format == cron_format:
					return
			else:
				return

		doc.event_frequency = frequency
		doc.cron_format = cron_format
		doc.save()

		frappe.msgprint(_("Scheduled execution for script {0} has updated").format(script_name))

def cron_validate(cron):
    try:
        from cron_descriptor import get_description    
        get_description(cron)
        return True
    except Exception as e:
        return False
        
@frappe.whitelist()
def cron_to_text(cron):
    try:
        from cron_descriptor import get_description
        return get_description(cron)
    except Exception as e:
        return f"Invalid cron expression: {e}"

